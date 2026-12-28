"""R2 (audit 2026-12-28 MAJOR-3): empirical null-calibration of the residual
permutation test + injection attenuation/power.

Preregistered in docs/R2_PREREG.md (committed BEFORE this run — fallback rule
is declared up front, fires mechanically after the report).

Design (frozen in the prereg):
- Epoch grid: the 4349 real 3-h Kp timestamps of the training window
  (2024-04-01 .. 2025-10-01) from unified.parquet; NOT resampled.
- Null generator: AR(1) innovations with rho_b = (tau_b - 1)/(tau_b + 1),
  tau_b read from results/ess_tau_int.json (authoritative; the payload's
  illustrative 20m/40m taus were transposed relative to the JSON), marginal
  std sigma_b = std of the real per-band WSPR values at the epoch grid,
  burn-in 100 epochs. T = 4349 epochs.
- Two null levels:
    N1 (idealized): Y = eps (zero cell means).
    N2 (realistic): Y = mu_boot[cell] + eps, mu_boot bootstrapped (with
      replacement) from the EMPIRICAL real cell-mean distribution — not the
      real means themselves, which contain storm signal.
  Cells: month x 3-h slot x day-of-week (18 x 8 x 7 = 1008, occupancy ~4.31).
- Pipeline under test: in-sample cell-mean residualization -> block
  permutation (24 epochs = 72 h, Q0-fix: obs on the trimmed prefix, add-one
  p). Storm mask = (Kp >= 5) | (Dst <= -50); quiet = (Kp < 3) & (Dst > -20);
  unsettled excluded (prereg implementation decision).
- p_raw: same permutation on Y without residualization.
- Injection (N2 level): Y_inj = Y_null - delta_b * 1{storm(t)},
  delta_b = pct_b * mu_data_b (real per-band epoch mean; N1 has ~0 mean so
  scaling by mean(Y_null) would nullify the injection). pct: 15m 0.301,
  20m 0.225, 40m 0.239 (observed headline drops). Metrics: power (p<0.05),
  attenuation delta_hat/delta_true, CI coverage (block bootstrap, 500
  resamples, percentile 95% CI of the residual storm-quiet difference).
- Determinism: per-run seed = seed_base + r (injection: + 1_000_000); one
  RNG stream per run for generation and permutations; reruns bit-identical.

Usage (full):
    python scripts/r2_null_calibration.py --n-null-runs 1000 --n-perm 1000
        --n-inj-runs 100 --n-perm-inj 500 --seed-base 42 --n-jobs 24
        --out audit/R2_null_calibration_2026-12-28.json
Smoke (CI):
    python scripts/r2_null_calibration.py --n-null-runs 20 --n-perm 100
        --n-inj-runs 5 --n-perm-inj 50 --dry-run --out %TEMP%\\r2_smoke.json

R2b (docs/R2B_PREREG.md, after the R2 FAIL activated fallback rule 2):
    python scripts/r2_null_calibration.py --residualizer crossfit
        --inj-pcts "15m=0.4205,20m=0.3386,40m=0.2771" --diagnostics
        --prereg-ref docs/R2B_PREREG.md
        --out audit/R2b_null_calibration_2026-12-28.json
R2b-i-b (episode-level permutation, escalation step after blocks 24/48/112):
    python scripts/r2_null_calibration.py --residualizer crossfit
        --perm-design episode --inj-pcts "15m=0.4205,20m=0.3386,40m=0.2771"
        --prereg-ref docs/R2B_PREREG.md
        --out audit/R2b_b_episode_2026-12-28.json
Defaults unchanged (insample + INJ_PCT + block), so the R2 artifact remains
reproducible with the committed defaults.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import lfilter
from scipy.stats import kstest

from crosscorr_lib.analysis.cell_baselines import crossfit_quiet_cell_residuals

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_UNIFIED = ROOT / "data" / "processed" / "unified.parquet"
DEFAULT_TAU = ROOT / "results" / "ess_tau_int.json"

WINDOW_START = "2024-04-01"
WINDOW_END = "2025-10-01"
BANDS = ["15m", "20m", "40m"]
INJ_PCT = {"15m": 0.301, "20m": 0.225, "40m": 0.239}  # observed headline drops
BURN_IN = 100
N_CELLS = 1008  # 18 months x 8 slots x 7 dow (upper bound; actual <= this)
INJ_SEED_OFFSET = 1_000_000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- data prep


def cell_index(ts: pd.Series) -> tuple[np.ndarray, int]:
    """month x 3h-slot x dow cell ids (0-based, contiguous)."""
    ts_naive = ts.dt.tz_localize(None)
    month = ts_naive.dt.year * 12 + ts_naive.dt.month
    month_idx = {m: i for i, m in enumerate(sorted(month.unique()))}
    m = month.map(month_idx).to_numpy()
    slot = (ts_naive.dt.hour // 3).to_numpy()
    dow = ts_naive.dt.dayofweek.to_numpy()
    return (m * 8 + slot) * 7 + dow, len(month_idx) * 8 * 7


def load_inputs(unified_path: Path, tau_path: Path) -> dict:
    tau_json = json.loads(tau_path.read_text(encoding="utf-8"))
    tau = {b: float(tau_json["results"][b]["tau_int"]) for b in BANDS}
    rho = {b: (tau[b] - 1.0) / (tau[b] + 1.0) for b in BANDS}

    df = pd.read_parquet(unified_path)
    full = df[(df["timestamp_utc"] >= WINDOW_START) & (df["timestamp_utc"] < WINDOW_END)]

    kp = full[full["detector_type"] == "kp"][["timestamp_utc", "value"]].copy()
    kp.columns = ["timestamp_utc", "kp"]
    kp = kp.sort_values("timestamp_utc").reset_index(drop=True)

    dst = full[full["detector_type"] == "dst"][["timestamp_utc", "value"]].copy()
    dst.columns = ["timestamp_utc", "dst"]

    merged = kp.merge(dst, on="timestamp_utc", how="left")
    n_dst_missing = int(merged["dst"].isna().sum())

    cells, n_cells = cell_index(merged["timestamp_utc"])

    band_data = {}
    for band in BANDS:
        w = full[full["detector_type"] == "wspr_hourly"]
        w = w[w["detector_id"] == f"wspr_hourly_{band}"][["timestamp_utc", "value"]]
        w = w.merge(kp[["timestamp_utc"]], on="timestamp_utc", how="inner")
        w = w.sort_values("timestamp_utc").reset_index(drop=True)
        y = w["value"].to_numpy(float)
        cell_means = np.bincount(cells, weights=y, minlength=n_cells)
        counts = np.bincount(cells, minlength=n_cells).astype(float)
        with np.errstate(invalid="ignore", divide="ignore"):
            cm = np.where(counts > 0, cell_means / np.maximum(counts, 1), 0.0)
        band_data[band] = {
            "y_real": y,
            "sigma": float(np.std(y)),
            "mu_data": float(np.mean(y)),
            "cell_means": cm,
        }

    storm = ((merged["kp"] >= 5.0) | (merged["dst"] <= -50.0)).to_numpy()
    quiet = ((merged["kp"] < 3.0) & (merged["dst"] > -20.0)).to_numpy()
    # NaN-сравнения в pandas/numpy уже дают False: эпоха без Dst не может быть
    # ни storm (Dst-клауза), ни quiet — остаётся только Kp-клауза storm.

    ts_naive = merged["timestamp_utc"].dt.tz_localize(None)
    return {
        "n_epochs": int(len(merged)),
        "kp": merged["kp"].to_numpy(float),
        "cells": cells,
        "n_cells": int(n_cells),
        "months": (ts_naive.dt.year * 12 + ts_naive.dt.month).to_numpy(),
        "hods": ts_naive.dt.hour.to_numpy(),
        "dows": ts_naive.dt.dayofweek.to_numpy(),
        "storm": storm,
        "quiet": quiet,
        "tau": tau,
        "rho": rho,
        "bands": band_data,
        "n_dst_missing": n_dst_missing,
    }


# ---------------------------------------------------------------- generators


def ar1(rng: np.random.Generator, T: int, rho: float, sigma: float) -> np.ndarray:
    """AR(1) with marginal std sigma; burn-in BURN_IN discarded."""
    innov_std = sigma * np.sqrt(max(1e-12, 1.0 - rho**2))
    eps = rng.normal(0.0, innov_std, size=T + BURN_IN)
    out = lfilter([1.0], [1.0, -rho], eps)
    return out[BURN_IN:]


def cell_residualize(y: np.ndarray, cells: np.ndarray, n_cells: int) -> np.ndarray:
    counts = np.bincount(cells, minlength=n_cells).astype(float)
    sums = np.bincount(cells, weights=y, minlength=n_cells)
    with np.errstate(invalid="ignore", divide="ignore"):
        cm = np.where(counts > 0, sums / np.maximum(counts, 1), 0.0)
    return y - cm[cells]


def block_perm_p(
    y: np.ndarray,
    storm: np.ndarray,
    quiet: np.ndarray,
    block: int,
    n_perm: int,
    rng: np.random.Generator,
) -> tuple[float, float]:
    """Block-permutation add-one p and observed stat (storm-quiet mean diff).

    Q0-fix (2026-11-01): obs computed on the SAME trimmed prefix as the null.
    """
    n = len(y)
    nb = n // block
    v_t = y[: nb * block]
    vb = v_t.reshape(nb, block)
    sm = storm[: nb * block]
    qm = quiet[: nb * block]
    n_st, n_qt = int(sm.sum()), int(qm.sum())
    if n_st == 0 or n_qt == 0:
        return 1.0, float("nan")
    obs = v_t[sm].mean() - v_t[qm].mean()
    cnt = 0
    for _ in range(n_perm):
        rp = vb[rng.permutation(nb)].ravel()
        if abs(rp[sm].mean() - rp[qm].mean()) >= abs(obs):
            cnt += 1
    return (1 + cnt) / (1 + n_perm), float(obs)


def episode_units(storm: np.ndarray) -> list[tuple[int, int]]:
    """(gap_start, episode_end) units: each storm episode plus its preceding gap.

    R2b-i-b (docs/R2B_PREREG.md): the shuffle atom is the contiguous
    gap+episode group, not a fixed 24-epoch block. The trailing gap after
    the last episode is not a unit and stays in place.
    """
    T = len(storm)
    starts = [i for i in range(T) if storm[i] and (i == 0 or not storm[i - 1])]
    units: list[tuple[int, int]] = []
    prev = -1
    for s in starts:
        e = s
        while e + 1 < T and storm[e + 1]:
            e += 1
        units.append((prev + 1, e))
        prev = e
    return units


def _episode_permute(
    y: np.ndarray, units: list[tuple[int, int]], rng: np.random.Generator
) -> np.ndarray:
    """Move unit contents among unit slots (mask geometry fixed).

    Reference implementation (explicit truncate/pad loop); the production
    path in episode_perm_p uses the equivalent vectorized _episode_perm_tables.
    Contents are truncated or tile-padded to the slot length; slot lengths
    (hence the storm/quiet mask) are unchanged, so the storm/quiet epoch
    counts are identical in obs and null.
    """
    y_out = y.copy()
    perm = rng.permutation(len(units))
    for slot_i, src_i in enumerate(perm):
        lo_s, hi_s = units[slot_i]
        lo_d, hi_d = units[src_i]
        L = hi_s - lo_s + 1
        src = y[lo_d : hi_d + 1]
        if len(src) >= L:
            y_out[lo_s : hi_s + 1] = src[:L]
        else:
            reps = -(-L // len(src))  # ceil division
            y_out[lo_s : hi_s + 1] = np.tile(src, reps)[:L]
    return y_out


def _episode_perm_tables(
    y: np.ndarray, storm: np.ndarray, quiet: np.ndarray, units: list[tuple[int, int]]
) -> tuple[np.ndarray, np.ndarray, float, float, int, int]:
    """Per-(slot, source-unit) storm/quiet value sums for vectorized shuffling.

    Slot s fed by source unit u receives y[u][off mod L_u] at in-slot offset
    off: truncation when L_u >= L_s (off < L_s <= L_u, so mod is identity) and
    tile-padding when L_u < L_s - one mod rule covers both, matching
    _episode_permute exactly. Returns (Ts, Tq, fix_st, fix_qt, n_st, n_qt);
    fix_* carry the FIXED trailing-gap contributions (positions after the last
    episode are not units and never move), n_st/n_qt the fixed mask counts.
    """
    n_u = len(units)
    Ts = np.empty((n_u, n_u))
    Tq = np.empty((n_u, n_u))
    for s, (lo_s, hi_s) in enumerate(units):
        offs = np.arange(hi_s - lo_s + 1)
        s_off = offs[storm[lo_s : hi_s + 1]]
        q_off = offs[quiet[lo_s : hi_s + 1]]
        for u, (lo_u, hi_u) in enumerate(units):
            L_u = hi_u - lo_u + 1
            su = y[lo_u : hi_u + 1]
            Ts[s, u] = su[s_off % L_u].sum() if s_off.size else 0.0
            Tq[s, u] = su[q_off % L_u].sum() if q_off.size else 0.0
    trail = slice(units[-1][1] + 1, len(y))
    fix_st = float(y[trail][storm[trail]].sum())
    fix_qt = float(y[trail][quiet[trail]].sum())
    return Ts, Tq, fix_st, fix_qt, int(storm.sum()), int(quiet.sum())


def episode_perm_p(
    y: np.ndarray,
    storm: np.ndarray,
    quiet: np.ndarray,
    units: list[tuple[int, int]],
    n_perm: int,
    rng: np.random.Generator,
) -> tuple[float, float]:
    """Episode-level permutation add-one p and observed stat (storm-quiet diff).

    R2b-i-b structural fix: shuffling whole gap+episode groups keeps the
    within-episode clustering AND the episode-length distribution in BOTH
    obs and null, unlike fixed-block shuffling - which preserved clustering
    but mismatched the null's effective-n to the observed clustered stat
    (type-I 0.077-0.096 for blocks 24/48/112, all FAIL). Full series used
    (no block trimming): the unit geometry already defines the shuffle.

    Vectorized via _episode_perm_tables: one rng.permutation(n_units) per
    iteration (same RNG consumption as the _episode_permute reference) plus
    two (slot x source) table gathers - the explicit per-slot copy loop was
    ~40x too slow for 1000x1000 runs (SIGTERM at the 600 s harness cap).
    """
    if not units or storm.sum() == 0 or quiet.sum() == 0:
        return 1.0, float("nan")
    obs = y[storm].mean() - y[quiet].mean()
    Ts, Tq, fix_st, fix_qt, n_st, n_qt = _episode_perm_tables(y, storm, quiet, units)
    cols = np.arange(len(units))
    cnt = 0
    for _ in range(n_perm):
        perm = rng.permutation(len(units))
        d = (Ts[cols, perm].sum() + fix_st) / n_st - (Tq[cols, perm].sum() + fix_qt) / n_qt
        if abs(d) >= abs(obs):
            cnt += 1
    return (1 + cnt) / (1 + n_perm), float(obs)


def block_bootstrap_ci(
    y_resid: np.ndarray,
    storm: np.ndarray,
    quiet: np.ndarray,
    block: int,
    n_boot: int,
    rng: np.random.Generator,
) -> tuple[float, float]:
    """Percentile 95% CI of the storm-quiet residual difference (block boot).

    BUG FIX 2026-12-28 (R2b): values and masks are resampled TOGETHER
    (joint (value, mask) blocks). The previous version resampled values only
    and applied the fixed mask, which decouples mask positions from block
    content: the bootstrap distribution was centered at ~0 by construction
    (E[storm mean] ~= E[quiet mean] ~= overall mean), so the CI never covered
    the true effect (coverage 0.00 in R2 / first R2b-i run was this artifact,
    not a pipeline property). Joint resampling mirrors
    scripts/round3_effect_sizes.py::block_bootstrap_loss (the paper CI, which
    was never affected). The permutation test (block_perm_p) is a different
    object — it is SUPPOSED to be centered at 0 under the null — and was not
    touched by this fix.
    """
    n = len(y_resid)
    nb = n // block
    vb = y_resid[: nb * block].reshape(nb, block)
    sb = storm[: nb * block].reshape(nb, block)
    qb = quiet[: nb * block].reshape(nb, block)
    diffs = np.full(n_boot, np.nan)
    for i in range(n_boot):
        idx = rng.integers(0, nb, nb)
        vr = vb[idx].ravel()
        sm = sb[idx].ravel()
        qm = qb[idx].ravel()
        if sm.sum() and qm.sum():
            diffs[i] = vr[sm].mean() - vr[qm].mean()
    if np.isnan(diffs).all():
        return float("nan"), float("nan")
    lo, hi = np.nanpercentile(diffs, [2.5, 97.5])
    return float(lo), float(hi)


# ---------------------------------------------------------------- runs


def residualize_y(
    y: np.ndarray,
    data: dict,
    storm: np.ndarray,
    quiet: np.ndarray,
    residualizer: str,
) -> np.ndarray:
    """Residualize one synthetic series with the selected residualizer.

    ``insample``: in-sample cell-mean (month x 3h-slot x dow, ALL epochs).
    ``crossfit``: leave-one-month-out hour x dow shape from other months'
    QUIET epochs + own-month quiet level (R2b fallback, docs/R2B_PREREG.md).
    The quiet mask passed by the caller defines which epochs feed the
    baseline (real masks in the main runs; variant masks in diagnostics).
    """
    if residualizer == "crossfit":
        return crossfit_quiet_cell_residuals(y, data["months"], data["hods"], data["dows"], quiet)
    return cell_residualize(y, data["cells"], data["n_cells"])


def null_run(
    r: int,
    seed_base: int,
    data: dict,
    block: int,
    n_perm: int,
    residualizer: str = "insample",
    perm_design: str = "block",
) -> dict:
    """One null run: N1+N2 x 3 bands, residual and raw p."""
    rng = np.random.default_rng(seed_base + r)
    cells, n_cells = data["cells"], data["n_cells"]
    storm, quiet = data["storm"], data["quiet"]
    units = episode_units(storm) if perm_design == "episode" else None
    out = {"run": r}
    for level in ("N1", "N2"):
        for band in BANDS:
            bd = data["bands"][band]
            eps = ar1(rng, data["n_epochs"], data["rho"][band], bd["sigma"])
            if level == "N2":
                mu_boot = rng.choice(bd["cell_means"], size=n_cells, replace=True)
                y = mu_boot[cells] + eps
            else:
                y = eps
            if perm_design == "episode":
                p_resid, d_resid = episode_perm_p(
                    residualize_y(y, data, storm, quiet, residualizer),
                    storm,
                    quiet,
                    units,
                    n_perm,
                    rng,
                )
                p_raw, d_raw = episode_perm_p(y, storm, quiet, units, n_perm, rng)
            else:
                p_resid, d_resid = block_perm_p(
                    residualize_y(y, data, storm, quiet, residualizer),
                    storm,
                    quiet,
                    block,
                    n_perm,
                    rng,
                )
                p_raw, d_raw = block_perm_p(y, storm, quiet, block, n_perm, rng)
            out[f"{level}_{band}"] = {
                "p_resid": p_resid,
                "delta_resid": d_resid,
                "p_raw": p_raw,
                "delta_raw": d_raw,
            }
    return out


def inj_run(
    r: int,
    seed_base: int,
    data: dict,
    block: int,
    n_perm: int,
    n_boot: int,
    residualizer: str = "insample",
    inj_pcts: dict[str, float] | None = None,
    perm_design: str = "block",
) -> dict:
    """One injection run on the N2 (realistic) null; per-band metrics."""
    rng = np.random.default_rng(seed_base + INJ_SEED_OFFSET + r)
    cells, n_cells = data["cells"], data["n_cells"]
    storm, quiet = data["storm"], data["quiet"]
    units = episode_units(storm) if perm_design == "episode" else None
    pcts = inj_pcts if inj_pcts is not None else INJ_PCT
    out = {"run": r}
    for band in BANDS:
        bd = data["bands"][band]
        eps = ar1(rng, data["n_epochs"], data["rho"][band], bd["sigma"])
        mu_boot = rng.choice(bd["cell_means"], size=n_cells, replace=True)
        y = mu_boot[cells] + eps
        delta_true = -pcts[band] * bd["mu_data"]  # signed drop during storms
        y_inj = y + delta_true * storm.astype(float)
        y_resid = residualize_y(y_inj, data, storm, quiet, residualizer)
        if perm_design == "episode":
            p_inj, d_hat = episode_perm_p(y_resid, storm, quiet, units, n_perm, rng)
        else:
            p_inj, d_hat = block_perm_p(y_resid, storm, quiet, block, n_perm, rng)
        lo, hi = block_bootstrap_ci(y_resid, storm, quiet, block, n_boot, rng)
        out[band] = {
            "p_inj": p_inj,
            "delta_true": float(delta_true),
            "delta_hat": float(d_hat),
            "ci_lo": lo,
            "ci_hi": hi,
            "mu_data": bd["mu_data"],
        }
    return out


def diagnostics(
    seed_base: int,
    data: dict,
    block: int,
    residualizer: str,
    n_runs: int = 300,
    n_perm: int = 300,
    band: str = "15m",
    perm_design: str = "block",
) -> dict:
    """A/B/C/D isolation (R2 stopping-rule carry-over, docs/R2B_PREREG.md).

    Variants residualize with the SELECTED residualizer (variant masks feed
    the baseline); ``D_raw`` skips residualization for direct comparability
    with the R2 diagnosis (which had none). Band 15m, 300 runs x 300 perms.
    """
    rng_masks = np.random.default_rng(999)
    T = data["n_epochs"]
    p_st, p_qt = float(data["storm"].mean()), float(data["quiet"].mean())
    storm_rand = rng_masks.random(T) < p_st
    quiet_rand = (rng_masks.random(T) < p_qt) & ~storm_rand
    bd = data["bands"][band]
    rho = data["rho"][band]

    variants: dict[str, tuple] = {
        "A_iid_random": (lambda rng: rng.standard_normal(T), storm_rand, quiet_rand, True),
        "B_ar1_random": (lambda rng: ar1(rng, T, rho, bd["sigma"]), storm_rand, quiet_rand, True),
        "C_iid_real": (lambda rng: rng.standard_normal(T), data["storm"], data["quiet"], True),
        "D_ar1_real": (
            lambda rng: ar1(rng, T, rho, bd["sigma"]),
            data["storm"],
            data["quiet"],
            True,
        ),
        "D_raw": (lambda rng: ar1(rng, T, rho, bd["sigma"]), data["storm"], data["quiet"], False),
    }
    out: dict[str, dict] = {}
    for name, (gen, storm, quiet, do_resid) in variants.items():
        units = episode_units(storm) if perm_design == "episode" else None
        ps = []
        for r in range(n_runs):
            rng = np.random.default_rng(seed_base + r)
            y = gen(rng)
            if do_resid:
                y = residualize_y(y, data, storm, quiet, residualizer)
            if perm_design == "episode":
                p, _ = episode_perm_p(y, storm, quiet, units, n_perm, rng)
            else:
                p, _ = block_perm_p(y, storm, quiet, block, n_perm, rng)
            ps.append(p)
        ps_arr = np.asarray(ps)
        out[name] = {
            "type_I_a05": float(np.mean(ps_arr < 0.05)),
            "type_I_a10": float(np.mean(ps_arr < 0.10)),
            "ks_p": float(kstest(ps_arr, "uniform").pvalue),
        }
    return out


# ---------------------------------------------------------------- metrics


def _zone_type_i(t: float) -> str:
    if 0.03 <= t <= 0.07:
        return "PASS"
    if 0.025 <= t <= 0.09:
        return "PROVISIONAL"
    return "FAIL"


def _zone_type_i_raw(t: float) -> str:
    # Acceptance table: raw type-I has NO provisional zone; only >0.09 is FAIL
    # (prereg rule 4). Conservative (<0.03) maps to PROVISIONAL (middle ground).
    if 0.03 <= t <= 0.07:
        return "PASS"
    if t > 0.09:
        return "FAIL"
    return "PROVISIONAL"


def _zone_ks(k: float) -> str:
    if k > 0.05:
        return "PASS"
    if k >= 0.01:
        return "PROVISIONAL"
    return "FAIL"


def _zone_power(p: float) -> str:
    if p > 0.90:
        return "PASS"
    if p >= 0.80:
        return "PROVISIONAL"
    return "FAIL"


def _zone_atten(a: float) -> str:
    if 0.85 <= a <= 1.15:
        return "PASS"
    if 0.70 <= a <= 1.30:
        return "PROVISIONAL"
    return "FAIL"


def _zone_coverage(c: float) -> str:
    # R2b acceptance (docs/R2B_PREREG.md): coverage >= 0.85 PASS, >= 0.70
    # PROVISIONAL, else FAIL. (R2 had no coverage criterion; measured 0.00.)
    if c >= 0.85:
        return "PASS"
    if c >= 0.70:
        return "PROVISIONAL"
    return "FAIL"


_RANK = {"PASS": 0, "PROVISIONAL": 1, "FAIL": 2}


def _worst(*zones: str) -> str:
    return max(zones, key=lambda z: _RANK[z])


def aggregate(
    null_results: list[dict],
    inj_results: list[dict],
    meta: dict,
    diag_results: dict | None = None,
) -> dict:
    bands_out = {}
    for level in ("N1", "N2"):
        bands_out[level] = {}
        for band in BANDS:
            key = f"{level}_{band}"
            ps_resid = np.array([x[key]["p_resid"] for x in null_results])
            ps_raw = np.array([x[key]["p_raw"] for x in null_results])
            ks_resid = float(kstest(ps_resid, "uniform").pvalue)
            ks_raw = float(kstest(ps_raw, "uniform").pvalue)
            bands_out[level][band] = {
                "residual": {
                    "type_I_a05": float(np.mean(ps_resid < 0.05)),
                    "type_I_a10": float(np.mean(ps_resid < 0.10)),
                    "ks_p": ks_resid,
                    "q": [
                        float(v) for v in np.percentile(ps_resid, [0.001, 5, 25, 50, 75, 95, 99.9])
                    ],
                },
                "raw": {
                    "type_I_a05": float(np.mean(ps_raw < 0.05)),
                    "type_I_a10": float(np.mean(ps_raw < 0.10)),
                    "ks_p": ks_raw,
                    "q": [
                        float(v) for v in np.percentile(ps_raw, [0.001, 5, 25, 50, 75, 95, 99.9])
                    ],
                },
            }

    pcts = meta.get("inj_pcts") or INJ_PCT
    inj_out = {}
    for band in BANDS:
        rows = [x[band] for x in inj_results]
        d_true = np.array([r["delta_true"] for r in rows])
        d_hat = np.array([r["delta_hat"] for r in rows])
        ps = np.array([r["p_inj"] for r in rows])
        covered = np.array(
            [r["ci_lo"] <= t <= r["ci_hi"] for t, r in zip(d_true, rows, strict=True)]
        )
        atten = float(np.mean(d_hat) / np.mean(d_true)) if np.mean(d_true) != 0 else float("nan")
        inj_out[band] = {
            "delta_true_pct": -pcts[band] * 100.0,
            "delta_hat_pct": float(np.mean(d_hat) / np.mean([r["mu_data"] for r in rows]) * 100.0),
            "attenuation": atten,
            "power_a05": float(np.mean(ps < 0.05)),
            "ci_coverage": float(np.mean(covered)),
            "p_median": float(np.median(ps)),
        }

    # Verdict (prereg docs/R2_PREREG.md / docs/R2B_PREREG.md): N2 residual is
    # primary; worst across bands. Coverage zone applies to R2b runs
    # (residualizer=crossfit); for R2 runs it is reported but not gated.
    zones = []
    for band in BANDS:
        n2 = bands_out["N2"][band]["residual"]
        zones.append(_zone_type_i(n2["type_I_a05"]))
        zones.append(_zone_ks(n2["ks_p"]))
    for band in BANDS:
        zones.append(_zone_type_i_raw(bands_out["N2"][band]["raw"]["type_I_a05"]))
        zones.append(_zone_power(inj_out[band]["power_a05"]))
        zones.append(_zone_atten(inj_out[band]["attenuation"]))
        if meta.get("residualizer") == "crossfit":
            zones.append(_zone_coverage(inj_out[band]["ci_coverage"]))
    verdict = (
        "PASS"
        if all(z == "PASS" for z in zones)
        else ("FAIL" if "FAIL" in zones else "PROVISIONAL")
    )

    type_i_max = max(bands_out["N2"][b]["residual"]["type_I_a05"] for b in BANDS)
    if meta.get("residualizer") == "crossfit":
        # R2b: crossfit IS the fallback; on FAIL the prereg escalation ladder
        # fires mechanically (docs/R2B_PREREG.md): blocks -> episode -> GLM.
        fallback = None
        design = meta.get("perm_design", "block")
        block_sz = meta.get("block_size_epochs", 24)
        if verdict != "FAIL":
            escalation = None
        elif design == "block" and block_sz <= 24:
            escalation = "R2b-i-a (crossfit + longer blocks 48/112)"
        elif design == "block":
            escalation = "R2b-i-b (episode-level permutation)"
        else:
            escalation = "R2b-i-c (NB GLM as primary)"
    else:
        fallback = "cross_fitted_cell_baseline" if type_i_max > 0.07 else None
        escalation = None

    stops = []
    if type_i_max > 0.10:
        stops.append("STOP: type-I > 0.10 -> fallback activated (prereg rule 2)")
    if min(bands_out["N2"][b]["residual"]["ks_p"] for b in BANDS) < 0.01:
        stops.append("STOP: KS p < 0.01 -> non-uniform, investigate")
    if min(inj_out[b]["power_a05"] for b in BANDS) < 0.80:
        stops.append("STOP: injection power < 0.80 -> underpowered, R4 deferred")
    if any(not (0.70 <= inj_out[b]["attenuation"] <= 1.30) for b in BANDS):
        stops.append("INVESTIGATE: attenuation outside [0.70, 1.30] -> bias, Methods limitation")
    if (
        meta.get("residualizer") == "crossfit"
        and min(inj_out[b]["ci_coverage"] for b in BANDS) < 0.70
    ):
        stops.append("INVESTIGATE: CI coverage < 0.70 -> bias, Methods limitation")

    result = {
        "null_metrics": bands_out,
        "injection": inj_out,
        "verdict": verdict,
        "fallback_activated": fallback,
        "escalation_next": escalation,
        "stopping_rule_flags": stops,
        "prereg_fallback_rule_ref": meta.get("prereg_ref", "docs/R2_PREREG.md"),
        "_meta": meta,
    }
    if diag_results is not None:
        result["diagnostics"] = diag_results
    return result


# ---------------------------------------------------------------- report


def ascii_hist(values: np.ndarray, bins: int = 20, width: int = 40) -> str:
    counts, edges = np.histogram(values, bins=bins, range=(0.0, 1.0))
    mx = counts.max() if counts.max() > 0 else 1
    lines = []
    for c, lo, hi in zip(counts, edges[:-1], edges[1:], strict=True):
        bar = "#" * max(0, round(c / mx * width))
        lines.append(f"[{lo:.2f},{hi:.2f}) {c:5d} {bar}")
    return "\n".join(lines)


def write_report(path: Path, result: dict, null_results: list[dict]) -> None:
    meta = result["_meta"]
    nm = result["null_metrics"]
    inj = result["injection"]
    lines = [
        "# R2 null-calibration report",
        "",
        f"Generated: {meta['generated']} | script sha256: {meta['script_sha256'][:16]}...",
        f"unified.parquet sha256: {meta['unified_parquet_sha256'][:16]}...",
        f"seed_base={meta['seed_base']}, null runs={meta['n_null_runs']}, "
        f"perm/run={meta['n_perm_per_run']}, inj runs={meta['n_inj_runs']}, "
        f"perm/inj={meta['n_perm_inj']}",
        "rho per band (from ess_tau_int.json): "
        + ", ".join(f"{b}={meta['rho_per_band'][b]:.4f}" for b in BANDS),
        f"epochs={meta['n_epochs_total']}, cells={meta['n_cells']}, "
        f"occupancy={meta['occupancy_mean']:.2f}",
        "",
        f"Residualizer: **{meta.get('residualizer', 'insample')}** | "
        f"perm design: **{meta.get('perm_design', 'block')}** | "
        f"prereg: {meta.get('prereg_ref', 'docs/R2_PREREG.md')} (declared before the run)",
        "",
        "## Null metrics (N2 realistic; N1 in JSON)",
        "",
        "| Band | Level | type-I a=.05 (resid) | KS p (resid) | type-I a=.05 (raw) | KS p (raw) |",
        "|---|---|---|---|---|---|",
    ]
    for level in ("N2", "N1"):
        for band in BANDS:
            m = nm[level][band]
            lines.append(
                f"| {band} | {level} | {m['residual']['type_I_a05']:.3f} "
                f"| {m['residual']['ks_p']:.3f} | {m['raw']['type_I_a05']:.3f} "
                f"| {m['raw']['ks_p']:.3f} |"
            )
    lines += ["", "## p-value histograms (N2, residual)", ""]
    for band in BANDS:
        ps = np.array([x[f"N2_{band}"]["p_resid"] for x in null_results])
        lines += [f"### {band}", "", "```", ascii_hist(ps), "```", ""]
    lines += [
        "## Injection (N2 level)",
        "",
        "| Band | delta_true % | delta_hat % | attenuation | power | CI coverage | p median |",
        "|---|---|---|---|---|---|---|",
    ]
    for band in BANDS:
        i = inj[band]
        lines.append(
            f"| {band} | {i['delta_true_pct']:.1f} | {i['delta_hat_pct']:.1f} "
            f"| {i['attenuation']:.3f} | {i['power_a05']:.2f} "
            f"| {i['ci_coverage']:.2f} | {i['p_median']:.2e} |"
        )
    lines += [
        "",
        "## Verdict",
        "",
        f"**{result['verdict']}** | fallback: {result['fallback_activated'] or 'not activated'}",
        "",
    ]
    if result.get("escalation_next"):
        lines += [
            f"Escalation next (prereg {meta.get('prereg_ref', 'docs/R2_PREREG.md')}): {result['escalation_next']}",
            "",
        ]
    if result["stopping_rule_flags"]:
        lines += ["Stopping-rule flags:"] + [f"- {s}" for s in result["stopping_rule_flags"]] + [""]
    if "diagnostics" in result:
        lines += [
            "## Diagnostics (A/B/C/D isolation, band 15m)",
            "",
            "| Variant | type-I a=.05 | type-I a=.10 | KS p |",
            "|---|---|---|---|",
        ]
        for name, d in result["diagnostics"].items():
            lines.append(
                f"| {name} | {d['type_I_a05']:.3f} | {d['type_I_a10']:.3f} | {d['ks_p']:.3f} |"
            )
        lines.append("")
    ks_min = min(nm["N2"][b]["residual"]["ks_p"] for b in BANDS)
    ti_max = max(nm["N2"][b]["residual"]["type_I_a05"] for b in BANDS)
    pw_min = min(inj[b]["power_a05"] for b in BANDS)
    at_min = min(inj[b]["attenuation"] for b in BANDS)
    if result["verdict"] == "PASS":
        lines += [
            "## Draft Methods paragraph",
            "",
            "> Type-I error of the residual permutation test was calibrated",
            "> empirically via null simulations with real Kp epoch labels, real",
            "> (month x hour x dow) cell occupancy, and AR(1) innovations matched",
            "> to per-band tau_int. Under the null, permutation p-values were",
            f"> uniform (KS p = {ks_min:.2f}, type-I at alpha=0.05 = {ti_max:.3f}).",
            "> Injection of a known effect matched to the observed headline yielded",
            f"> power = {pw_min:.2f} and attenuation = {at_min:.2f}.",
            "",
        ]
    else:
        lines += [
            "## Draft Methods paragraph",
            "",
            "(intentionally empty: non-PASS verdict — the PASS-branch text does",
            "not apply; see Verdict and the prereg escalation ladder)",
            "",
        ]
    path.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))


# ---------------------------------------------------------------- main


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--unified", type=Path, default=DEFAULT_UNIFIED)
    ap.add_argument("--ess-tau", type=Path, default=DEFAULT_TAU)
    ap.add_argument("--n-null-runs", type=int, default=1000)
    ap.add_argument("--n-perm", type=int, default=1000)
    ap.add_argument("--n-inj-runs", type=int, default=100)
    ap.add_argument("--n-perm-inj", type=int, default=500)
    ap.add_argument("--n-boot-inj", type=int, default=500)
    ap.add_argument("--seed-base", type=int, default=42)
    ap.add_argument("--bands", type=str, default="15m,20m,40m")
    ap.add_argument("--block-size", type=int, default=24)
    ap.add_argument("--n-jobs", type=int, default=24)
    ap.add_argument("--dry-run", action="store_true", help="skip the MD report")
    ap.add_argument(
        "--residualizer",
        choices=("insample", "crossfit"),
        default="insample",
        help="insample: in-sample cell-mean (R2); crossfit: leave-one-month-out "
        "quiet-only (R2b fallback, docs/R2B_PREREG.md)",
    )
    ap.add_argument(
        "--inj-pcts",
        type=str,
        default=None,
        help='injection deltas, e.g. "15m=0.4205,20m=0.3386,40m=0.2771"; '
        "default: INJ_PCT (in-sample headline)",
    )
    ap.add_argument(
        "--perm-design",
        choices=("block", "episode"),
        default="block",
        help="block: fixed-size block permutation (R2/R2b-i/-a); episode: shuffle "
        "whole gap+episode groups (R2b-i-b, docs/R2B_PREREG.md). Block size "
        "still governs the bootstrap CI in both designs.",
    )
    ap.add_argument(
        "--diagnostics",
        action="store_true",
        help="run the A/B/C/D isolation (300x300, band 15m) with the selected residualizer",
    )
    ap.add_argument(
        "--prereg-ref", type=str, default="docs/R2_PREREG.md", help="prereg document reference"
    )
    ap.add_argument(
        "--out", type=Path, default=ROOT / "audit" / "R2_null_calibration_2026-12-28.json"
    )
    ap.add_argument("--report", type=Path, default=None)
    args = ap.parse_args()

    global BANDS
    BANDS = [b.strip() for b in args.bands.split(",")]

    inj_pcts = dict(INJ_PCT)
    if args.inj_pcts:
        for part in args.inj_pcts.split(","):
            k, v = part.split("=")
            inj_pcts[k.strip()] = float(v)
        missing = [b for b in BANDS if b not in inj_pcts]
        if missing:
            raise SystemExit(f"--inj-pcts missing bands: {missing}")

    data = load_inputs(args.unified, args.ess_tau)
    meta = {
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "script_sha256": sha256_file(Path(__file__).resolve()),
        "unified_parquet_sha256": sha256_file(args.unified),
        "seed_base": args.seed_base,
        "n_null_runs": args.n_null_runs,
        "n_perm_per_run": args.n_perm,
        "n_inj_runs": args.n_inj_runs,
        "n_perm_inj": args.n_perm_inj,
        "bands": BANDS,
        "block_size_epochs": args.block_size,
        "rho_per_band": {b: round(data["rho"][b], 4) for b in BANDS},
        "tau_per_band": {b: round(data["tau"][b], 4) for b in BANDS},
        "n_epochs_total": data["n_epochs"],
        "n_cells": data["n_cells"],
        "occupancy_mean": round(data["n_epochs"] / data["n_cells"], 2),
        "storm_mask": "(Kp >= 5) | (Dst <= -50)",
        "quiet_mask": "(Kp < 3) & (Dst > -20)",
        "n_dst_missing_epochs": data["n_dst_missing"],
        "residualizer": args.residualizer,
        "perm_design": args.perm_design,
        "inj_pcts": {b: inj_pcts[b] for b in BANDS},
        "prereg_ref": args.prereg_ref,
    }

    from joblib import Parallel, delayed

    null_results = Parallel(n_jobs=args.n_jobs)(
        delayed(null_run)(
            r,
            args.seed_base,
            data,
            args.block_size,
            args.n_perm,
            args.residualizer,
            args.perm_design,
        )
        for r in range(args.n_null_runs)
    )
    inj_results = Parallel(n_jobs=args.n_jobs)(
        delayed(inj_run)(
            r,
            args.seed_base,
            data,
            args.block_size,
            args.n_perm_inj,
            args.n_boot_inj,
            args.residualizer,
            inj_pcts,
            args.perm_design,
        )
        for r in range(args.n_inj_runs)
    )
    diag_results = None
    if args.diagnostics:
        diag_results = diagnostics(
            args.seed_base, data, args.block_size, args.residualizer, perm_design=args.perm_design
        )

    result = aggregate(null_results, inj_results, meta, diag_results)
    payload = json.dumps(result, indent=2, ensure_ascii=True) + "\n"
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(payload.encode("ascii"))

    if not args.dry_run:
        report_path = args.report or args.out.with_name(args.out.stem.upper() + ".md")
        write_report(report_path, result, null_results)
        print(f"Wrote report {report_path}")

    print(
        f"Verdict: {result['verdict']} | fallback: {result['fallback_activated']} "
        f"| escalation: {result.get('escalation_next')}"
    )
    if diag_results:
        for name, d in diag_results.items():
            print(f"  diag {name}: typeI={d['type_I_a05']:.3f} ks={d['ks_p']:.3f}")
    for band in BANDS:
        n2 = result["null_metrics"]["N2"][band]["residual"]
        i = result["injection"][band]
        print(
            f"{band}: typeI(resid,N2)={n2['type_I_a05']:.3f} ks={n2['ks_p']:.3f} "
            f"power={i['power_a05']:.2f} atten={i['attenuation']:.3f}"
        )
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
