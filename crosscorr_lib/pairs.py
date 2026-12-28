"""Cross-correlation pair analysis with parallel surrogate generation via shared memory.

This module provides `cross_correlation_pairs_with_max_stat`, which computes
max-statistic cross-correlations between all detector pairs using phase-randomization
surrogate tests, with FDR correction via Benjamini–Hochberg.

Surrogates and the data matrix X are pre-generated once in the main process and
shared across worker processes via `multiprocessing.shared_memory`. This avoids
pickling large arrays into each loky worker.

Architecture:
    - shm_surr : (N, B, T) float32 — ALL surrogates for ALL detectors in ONE block.
    - shm_X    : (T, N)   float64  — the full data matrix.

Worker receives TWO shared memory names and slices views into them.

Methods:
    - "shuffle": random permutation of time axis per surrogate.
    - "iaaft":   iterative amplitude-adjusted Fourier transform (preserves spectrum + distribution).
    - "phase":   phase-randomization in Fourier domain (preserves spectrum).
    - "ar":      AR(1) surrogate via IIR filter (scipy.signal.lfilter).

Output verdicts:
    - "INVARIANT" if q_value < 0.01
    - "CANDIDATE" if 0.01 <= q_value < 0.05
    - "NOISE" otherwise
"""

import multiprocessing.shared_memory as shm_module
from collections.abc import Callable
from contextlib import ExitStack

import numpy as np
import pandas as pd

try:
    from joblib import Parallel, delayed

    _HAS_JOBLIB = True
except ImportError:
    _HAS_JOBLIB = False
    Parallel = None
    delayed = None

from scipy.signal import lfilter

from crosscorr_lib.analysis.surrogate import iaaft_surrogate  # noqa: F401

# R1b (audit 2026-12-28): cap окна лагов для max-stat cross-correlation.
# Overlap-нормировка (T-|lag|) применена ко всем лагам ломает детекцию:
# null-stat доминируется лагами с overlap~1 (probe 2026-12-28). Замерено
# (T=400, B=2000): cap 0.2T -> shared p=0.0005 / noise p=0.464; cap 0.5T
# -> fat null tail (noise p=0.014). Решение пользователя 2026-12-28.
DEFAULT_MAX_LAG_FRACTION = 0.2


def _close_and_unlink(shm: shm_module.SharedMemory) -> None:
    """Release an owner handle and unlink even when close fails."""
    try:
        shm.close()
    finally:
        try:
            shm.unlink()
        except FileNotFoundError:
            pass


def _make_surrogates(x: np.ndarray, method: str, B: int, seed: int) -> np.ndarray:
    """Generate B surrogates for a single detector.

    Args:
        x: 1D array of length T.
        method: "shuffle" | "phase" | "iaaft" | "ar".
        B: number of surrogates.
        seed: RNG sub-seed.

    Returns:
        (B, T) float64 array of surrogate samples.
    """
    rng = np.random.default_rng(seed)

    # B35: ветка интерполяции NaN удалена как мёртвая — публичный вход
    # cross_correlation_pairs_with_max_stat отклоняет NaN (raise ValueError)
    # до вызова _make_surrogates.
    x = np.asarray(x, dtype=float)

    T = len(x)

    if method == "shuffle":
        out = np.empty((B, T), dtype=np.float64)
        for b in range(B):
            perm = rng.permutation(T)
            out[b] = x[perm]
        return out

    if method == "phase":
        F = np.fft.rfft(x)
        mag = np.abs(F)
        K = len(F)
        out = np.empty((B, T), dtype=np.float64)
        for b in range(B):
            ph = rng.uniform(-np.pi, np.pi, size=K)
            ph[0] = 0.0
            if T % 2 == 0:
                ph[-1] = 0.0
            out[b] = np.fft.irfft(mag * np.exp(1j * ph), n=T)
        return out

    if method == "iaaft":
        out = np.empty((B, T), dtype=np.float64)
        for b in range(B):
            out[b] = iaaft_surrogate(x, rng)
        return out

    if method == "ar":
        if x.std() > 0:
            phi = float(np.corrcoef(x[:-1], x[1:])[0, 1])
        else:
            phi = 0.0
        sigma = float(x.std() * np.sqrt(max(1e-12, 1 - phi**2)))

        eps = rng.normal(0, sigma, size=(B, T))
        out = lfilter([1.0], [1.0, -phi], eps, axis=1)

        return out

    raise ValueError(f"Unknown method: {method!r}")


def _batch_max_stat_corr(
    si: np.ndarray, sj: np.ndarray, max_lag_fraction: float = DEFAULT_MAX_LAG_FRACTION
) -> np.ndarray:
    """Compute max-statistic correlation for B surrogates of two detectors.

    Uses FFT-based convolution (no loop over B). Both inputs are z-scored.

    Args:
        si: (B, T) surrogate samples for detector i.
        sj: (B, T) surrogate samples for detector j.
        max_lag_fraction: lag window cap |lag| <= max_lag_fraction*T
            (R1b, audit 2026-12-28). Beyond the window the overlap-normalized
            statistic is dominated by overlap-instability noise in the null.

    Returns:
        (B,) array of max(|corr|) values over lags inside the window.
    """
    B, T = si.shape
    EPS = 1e-12

    # C6: при T=1 срез cc[:, -(T-1):] == cc[:, 0:] не пуст, поэтому
    # конкатенация давала 3 столбца вместо 1. При одном отсчёте линейная
    # корреляция не определена (std == 0) — корректный ответ 0.
    if T < 2:
        return np.zeros(B, dtype=float)

    std_i = si.std(axis=1, keepdims=True)
    std_j = sj.std(axis=1, keepdims=True)
    degenerate = (std_i <= EPS) | (std_j <= EPS)

    si_z = (si - si.mean(axis=1, keepdims=True)) / (std_i + EPS)
    sj_z = (sj - sj.mean(axis=1, keepdims=True)) / (std_j + EPS)

    n_fft = 2 * T
    Fsi = np.fft.rfft(si_z, n=n_fft, axis=1)
    Fsj = np.fft.rfft(sj_z, n=n_fft, axis=1)
    cc = np.fft.irfft(Fsi * np.conj(Fsj), n=n_fft, axis=1)

    # Circular shift to linear correlation: [(T-1) tail, T head].
    # R1b (audit 2026-12-28): overlap-norm (T-|lag|) В OKНЕ лагов
    # |lag| <= max_lag_fraction*T. Лаги вне окна исключены из max-stat:
    # при overlap~1 статистика вырождается в 1-2 произведения z-оценок,
    # и null-распределение доминируется лагами у +-T (probe 2026-12-28:
    # full-range norm роняла shared-signal p 0.0005 -> 0.68). Обсуждено
    # с пользователем: отклонение от буквального audit payload — cap окна.
    T = si.shape[1]
    lags = np.arange(-(T - 1), T)
    max_lag = max(0, int(T * max_lag_fraction))
    keep = np.abs(lags) <= max_lag
    overlap = T - np.abs(lags[keep])
    cc = np.concatenate([cc[:, -(T - 1) :], cc[:, :T]], axis=1)
    cc = cc[:, keep] / overlap[None, :]

    out = np.max(np.abs(cc), axis=1)
    out[degenerate[:, 0]] = 0.0
    return out


def _max_stat_corr(
    x: np.ndarray, y: np.ndarray, max_lag_fraction: float = DEFAULT_MAX_LAG_FRACTION
) -> float:
    """Compute max absolute correlation over all lags for two scalar signals.

    Uses FFT-based convolution (O(T log T)) to match the batch version's scale.

    Args:
        x: 1D array (T,).
        y: 1D array (T,).
        max_lag_fraction: lag window cap |lag| <= max_lag_fraction*T
            (R1b, audit 2026-12-28): overlap-normalized C_obs is computed
            only inside this window; beyond it overlap instability dominates
            the null distribution.

    Returns:
        float: max(|corr|) over lag ∈ [-max_lag, max_lag].
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)

    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        return float("nan")

    # C6: при длине < 2 линейная корреляция не определена (срез
    # cc[-(len-1):] при len==1 дал бы лишний столбец).
    if x.size < 2 or y.size < 2:
        return 0.0

    x_std = x.std()
    y_std = y.std()
    if x_std <= 1e-12 or y_std <= 1e-12:
        return 0.0

    x = (x - x.mean()) / (x_std + 1e-12)
    y = (y - y.mean()) / (y_std + 1e-12)

    n_fft = 2 * len(x)
    Fx = np.fft.rfft(x, n=n_fft)
    Fy = np.fft.rfft(y, n=n_fft)
    cc = np.fft.irfft(Fx * np.conj(Fy), n=n_fft)

    # Circular shift to linear correlation: [(T-1) tail, T head].
    # R1b (audit 2026-12-28): overlap-norm (T-|lag|) в OKНЕ лагов
    # |lag| <= max_lag_fraction*T (cap согласован с _batch_max_stat_corr;
    # lag 0 не задет, overlap = T в центре окна).
    T = len(x)
    lags = np.arange(-(T - 1), T)
    max_lag = max(0, int(T * max_lag_fraction))
    keep = np.abs(lags) <= max_lag
    cc = np.concatenate([cc[-(T - 1) :], cc[:T]])
    cc = cc[keep] / (T - np.abs(lags[keep]))

    return float(np.max(np.abs(cc)))


def cross_correlation_pairs_with_max_stat(
    wide: pd.DataFrame,
    *,
    seed: int = 42,
    method: str = "iaaft",
    B: int = 200,
    n_jobs: int = -1,
    pair_filter: Callable[[str, str], bool] | None = None,
    dtype: np.dtype = np.dtype(np.float32),
) -> pd.DataFrame:
    """Compute max-statistic cross-correlations between all detector pairs.

    Surrogates and the data matrix X are pre-generated once in the main process
    and shared across worker processes via `multiprocessing.shared_memory`. This
    avoids pickling large arrays into each loky worker.

    Args:
        wide: DataFrame with shape (T, N), where columns are detectors.
        seed: global RNG seed for reproducibility.
        method: surrogate generation method ("shuffle" | "phase" | "iaaft" | "ar").
        B: number of surrogate replicates per detector.
        n_jobs: number of parallel workers (-1 = all CPUs).
        pair_filter: optional callable(name_a, name_b) → bool to filter pairs.
        dtype: storage dtype for surrogates (float32 recommended).

    Returns:
        DataFrame with columns:
            - detector_a, detector_b: column names from `wide`.
            - C_obs: observed max-statistic correlation.
            - p_value: empirical p-value via Davison–Hinkley rule (+1 in num/denom).
            - q_value: FDR-corrected q-value (Benjamini–Hochberg with monotonicity).
            - verdict: "INVARIANT" if q < 0.01, "CANDIDATE" if q < 0.05, else "NOISE".

    Notes:
        - The observed statistic C_obs is computed from the original data (not a surrogate).
        - p_value = (sum(C_null >= C_obs) + 1) / (B + 1), following Davison & Hinkley (1997).
        - FDR uses Benjamini–Hochberg with monotonicity enforcement via np.minimum.accumulate[::-1].
    """

    if B < 1:
        raise ValueError(f"B must be >= 1, got {B}. Number of surrogates must be positive.")
    if seed < 0:
        raise ValueError(
            f"seed must be >= 0, got {seed}. Use any non-negative integer for reproducibility."
        )

    X = wide.values.astype(np.float64)
    if np.isnan(X).any():
        raise ValueError(
            "wide contains NaN; interpolate or drop missing rows "
            "before calling cross_correlation_pairs_with_max_stat"
        )
    T, N = X.shape
    detectors = list(wide.columns)

    # --- Step 0: Build pair list ---
    pairs = [(i, j) for i in range(N) for j in range(i + 1, N)]
    if pair_filter is not None:
        pairs = [pair for pair in pairs if pair_filter(detectors[pair[0]], detectors[pair[1]])]

    if len(pairs) == 0:
        return pd.DataFrame(
            columns=["detector_a", "detector_b", "C_obs", "p_value", "q_value", "verdict"]
        )

    # --- Step 1: Pre-generate surrogates and data in shared memory ---
    surr_shape = (N, B, T)
    rng = np.random.default_rng(seed)
    sub_seeds = rng.integers(0, 2**31 - 1, size=N)

    # ExitStack ensures BOTH shm blocks are unlinked even if the second
    # allocation, the view copy, or the worker pool fails.
    with ExitStack() as stack:
        # C3: раньше создавался `out` в куче (N,B,T) и копировался в shm,
        # что давало пик памяти ~2x. Теперь view_surr выделяется первым и
        # заполняется напрямую — без промежуточного массива.
        shm_surr = shm_module.SharedMemory(create=True, size=N * B * T * np.dtype(dtype).itemsize)
        stack.callback(_close_and_unlink, shm_surr)

        view_surr = np.ndarray(surr_shape, dtype=dtype, buffer=shm_surr.buf)
        try:
            for i in range(N):
                view_surr[i] = _make_surrogates(X[:, i], method, B, int(sub_seeds[i]))
        finally:
            del view_surr

        # Wrap X in shared memory.
        shm_X = shm_module.SharedMemory(create=True, size=X.nbytes)
        stack.callback(_close_and_unlink, shm_X)

        view_X = np.ndarray(X.shape, dtype=np.float64, buffer=shm_X.buf)
        try:
            view_X[:] = X
        finally:
            del view_X

        # --- Step 2 & 3: Parallel computation over pairs using shared memory ---
        if _HAS_JOBLIB and n_jobs != 1:
            results = Parallel(n_jobs=n_jobs, prefer="processes")(
                delayed(_worker)(
                    shm_surr.name,
                    shm_X.name,
                    surr_shape,
                    X.shape,
                    i,
                    j,
                    detectors[i],
                    detectors[j],
                    B,
                    dtype,
                )
                for (i, j) in pairs
            )
        else:
            results = [
                _worker(
                    shm_surr.name,
                    shm_X.name,
                    surr_shape,
                    X.shape,
                    i,
                    j,
                    detectors[i],
                    detectors[j],
                    B,
                    dtype,
                )
                for (i, j) in pairs
            ]

    # --- Step 4: Assemble results and compute FDR ---
    df = pd.DataFrame(results, columns=["detector_a", "detector_b", "C_obs", "p_value"])

    if len(df) == 0:
        return pd.DataFrame(
            columns=["detector_a", "detector_b", "C_obs", "p_value", "q_value", "verdict"]
        )

    # FDR via Benjamini–Hochberg with monotonicity enforcement.
    p = df["p_value"].to_numpy()
    n = len(p)
    order = np.argsort(p)  # <-- preserve original order!
    p_sorted = p[order]
    q_sorted = p_sorted * n / np.arange(1, n + 1)
    q_sorted = np.minimum.accumulate(q_sorted[::-1])[::-1]
    q_sorted = np.clip(q_sorted, 0.0, 1.0)
    q = np.empty_like(q_sorted)
    q[order] = q_sorted  # <-- restore original order

    df["q_value"] = q

    def _verdict(q_val: float) -> str:
        if q_val < 0.01:
            return "INVARIANT"
        elif q_val < 0.05:
            return "CANDIDATE"
        else:
            return "NOISE"

    df["verdict"] = df["q_value"].apply(_verdict)

    return df


def _worker(
    shm_surr_name: str,
    shm_X_name: str,
    surr_shape: tuple[int, int, int],
    X_shape: tuple[int, int],
    i: int,
    j: int,
    name_a: str,
    name_b: str,
    B: int,
    dtype: np.dtype,
) -> dict:
    """Worker function for a single pair (i, j).

    Connects to two shared memory blocks and slices views into them.
    Computes C_obs from original data and p_value from surrogates.

    Args:
        shm_surr_name:   name of the surrogate shared memory block.
        shm_X_name:      name of the data shared memory block.
        surr_shape:      shape (N, B, T) of the surrogate block.
        X_shape:         shape (T, N) of the data block.
        i:               index of first detector in X.
        j:               index of second detector in X.
        name_a:          column name for detector i.
        name_b:          column name for detector j.
        B:               number of surrogates per detector.
        dtype:           storage dtype (float32 or float64) to use when reading from shm.

    Returns:
        dict with keys "detector_a", "detector_b", "C_obs", "p_value".
    """
    shm_s = shm_module.SharedMemory(name=shm_surr_name, create=False)
    shm_x = None
    surr = X = si = sj = None

    try:
        shm_x = shm_module.SharedMemory(name=shm_X_name, create=False)
        surr = np.ndarray(surr_shape, dtype=dtype, buffer=shm_s.buf)
        X = np.ndarray(X_shape, dtype=np.float64, buffer=shm_x.buf)

        si = surr[i]  # (B, T) — view, no copy
        sj = surr[j]

        C_obs = _max_stat_corr(X[:, i], X[:, j])
        if not np.isfinite(C_obs):
            return {
                "detector_a": name_a,
                "detector_b": name_b,
                "C_obs": float("nan"),
                "p_value": 1.0,
            }
        C_null = _batch_max_stat_corr(si, sj)

        count_ge = np.sum(C_null >= C_obs)
        p_value = (float(count_ge) + 1.0) / (B + 1.0)

        return {
            "detector_a": name_a,
            "detector_b": name_b,
            "C_obs": float(C_obs),
            "p_value": float(p_value),
        }

    finally:
        # Drop every ndarray view before closing the underlying mappings.
        si = sj = surr = X = None
        try:
            shm_s.close()
        finally:
            if shm_x is not None:
                shm_x.close()


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    T, N = 5000, 5
    wide = pd.DataFrame(rng.standard_normal((T, N)), columns=[f"det_{i:02d}" for i in range(N)])

    s1 = rng.standard_normal(T) * 0.5
    wide["det_00"] += s1
    wide["det_04"] += s1

    s2 = rng.standard_normal(T) * 0.5
    wide["det_01"] += s2
    wide["det_03"] += s2

    df = cross_correlation_pairs_with_max_stat(wide, B=2000, seed=42)
    top = df.sort_values("q_value").head(5)
    print(top)
    # Ожидание: det_00/det_04 и det_01/det_03 — топ-2, verdict=INVARIANT (B=2000, пар=10, q_min ≈ 0.005 < 0.01).
