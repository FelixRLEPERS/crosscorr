"""Block-bootstrap CI for the held-out/training absolute-loss ratio.

ratio = |mean(quiet) - mean(storm)| in the held-out period (Jan-Mar 2026)
      / |mean(quiet) - mean(storm)| in the training period (Apr 2024 - Sep 2025)

Both series use WSPR hourly spot counts assigned to the native 3-hourly Kp
epochs (one hourly count per epoch; storm kp >= 5, quiet kp < 3, unsettled
excluded), so one "epoch" is one 3-h slot. The training series is rebuilt from
data/processed/unified.parquet with the same construction as
scripts/perm_test_18mo_3band.py; the held-out series is read from the extract
results/heldout_3band_<band>_<src-suffix>.parquet.

Block bootstrap: non-overlapping blocks of 24 epochs (72 h); 1000 resamples;
seed 42; a fresh RNG(42) stream per series reproduces the component CIs of
Table 10 of the manuscript exactly. Training and held-out are resampled
independently; the ratio is formed per iteration index from SIGNED draws
(no abs(), no positive-only filtering; R1 audit 2026-12-28 BLOCKER-1) and the
reported ratio CI is the percentile (2.5/97.5) interval of the bootstrap
ratio distribution.

Output: results/abs_loss_ratio_ci.json (frozen Jan-Mar run, default) or
results/abs_loss_ratio_ci_<src-suffix>.json (--src-suffix 2026h1 = Jan-Jun).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BANDS = ("20m", "40m", "15m")
BLOCK_EPOCHS = 24  # one epoch = 3 h -> 72 h blocks
N_BOOT = 1000
SEED = 42


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--src-suffix",
        default="2026-10-15",
        help="held-out extract suffix: results/heldout_3band_<band>_<suffix>.parquet "
        "(default: 2026-10-15 = frozen Jan-Mar; use 2026h1 for Jan-Jun)",
    )
    p.add_argument(
        "--out",
        default=None,
        help="output JSON path (default: results/abs_loss_ratio_ci.json for the frozen "
        "run, results/abs_loss_ratio_ci_<src-suffix>.json otherwise)",
    )
    return p.parse_args()


def load_training_series(band: str) -> pd.DataFrame:
    """Rebuild the 3-hourly training series (hour, value, state) for one band."""
    df = pd.read_parquet(ROOT / "data" / "processed" / "unified.parquet")
    full = df[(df["timestamp_utc"] >= "2024-04-01") & (df["timestamp_utc"] < "2025-10-01")]
    wspr = full[full["detector_type"] == "wspr_hourly"].copy()
    wspr["band"] = wspr["detector_id"].astype(str).str.replace("wspr_hourly_", "")
    wspr = wspr[wspr["band"] == band].copy()
    wspr["hour"] = wspr["timestamp_utc"].dt.floor("1h")
    kp = full[full["detector_type"] == "kp"][["timestamp_utc", "value"]].copy()
    kp.columns = ["timestamp_utc", "kp"]
    kp["hour"] = kp["timestamp_utc"].dt.floor("1h")
    kp_h = kp.groupby("hour")["kp"].mean().reset_index()
    merged = pd.merge(wspr[["hour", "value"]], kp_h, on="hour", how="inner")
    merged = merged.sort_values("hour").reset_index(drop=True)
    merged["state"] = np.where(
        merged["kp"] >= 5, "storm", np.where(merged["kp"] < 3, "quiet", "unsettled")
    )
    return merged[["hour", "value", "state"]]


def load_heldout_series(band: str, src_suffix: str = "2026-10-15") -> pd.DataFrame:
    """Read the held-out series (hour, value, state) for one extract suffix."""
    path = ROOT / "results" / f"heldout_3band_{band}_{src_suffix}.parquet"
    df = pd.read_parquet(path)
    df = df.sort_values("hour").reset_index(drop=True)
    return df[["hour", "value", "state"]]


def loss_point(values: np.ndarray, states: np.ndarray) -> float:
    """mean(quiet) - mean(storm) on the observed series."""
    q = values[states == "quiet"]
    s = values[states == "storm"]
    return float(q.mean() - s.mean())


def quiet_mean(values: np.ndarray, states: np.ndarray) -> float:
    return float(values[states == "quiet"].mean())


def bootstrap_losses(
    values: np.ndarray,
    states: np.ndarray,
    rng: np.random.Generator,
    n_boot: int = N_BOOT,
    block: int = BLOCK_EPOCHS,
) -> np.ndarray:
    """Block-bootstrap distribution of mean(quiet) - mean(storm).

    Non-overlapping blocks; the tail shorter than one block is dropped,
    matching scripts/training_live_phaseD_2026-10-13.py.
    """
    values = np.asarray(values, dtype=float)
    is_storm = np.asarray(states) == "storm"
    is_quiet = np.asarray(states) == "quiet"
    n_blocks = len(values) // block
    v = values[: n_blocks * block].reshape(n_blocks, block)
    s = is_storm[: n_blocks * block].reshape(n_blocks, block)
    q = is_quiet[: n_blocks * block].reshape(n_blocks, block)
    out = np.full(n_boot, np.nan)
    for i in range(n_boot):
        idx = rng.integers(0, n_blocks, n_blocks)
        pool = v[idx].ravel()
        qm = q[idx].ravel()
        sm = s[idx].ravel()
        if qm.sum() and sm.sum():
            out[i] = pool[qm].mean() - pool[sm].mean()
    return out


def ratio_ci_from_draws(
    loss_train: np.ndarray,
    loss_hold: np.ndarray,
    point_train: float,
    point_hold: float,
    alpha: float = 0.05,
) -> dict:
    """Ratio CI per iteration index. NO abs(), NO positive-only filtering.

    Отрицательные loss-draws — валидные bootstrap-исходы (CI числителя
    пересекает 0, например 15m held-out). Обрезка/abs делает нижнюю границу
    отношения ложно положительной (BLOCKER-1 аудита 2026-12-28):
    ``np.abs(hd)/np.abs(tr)`` при CI числителя [-3738, +7171] давал
    [0.0467, 1.5748] вместо обязательной отрицательной нижней границы.

    Параметры
    ---------
    loss_train, loss_hold : signed bootstrap draws (quiet_boot - storm_boot),
        выровненные по индексу итерации (одна и та же rng-последовательность).
    point_train, point_hold : точечные оценки loss (для point-отношения).
    alpha : уровень значимости (95% CI по умолчанию).

    Возвращает
    ----------
    dict с ключами ``point``, ``ci95`` ([lo, hi], округл. до 4 знаков),
    ``n_valid_resamples`` (число конечных отношений — ничего не отфильтровано,
    кроме nan/inf от деления).
    """
    lt = np.asarray(loss_train, dtype=float)
    lh = np.asarray(loss_hold, dtype=float)
    if lt.shape != lh.shape:
        raise ValueError("train/hold draws must be aligned per index")
    with np.errstate(divide="ignore", invalid="ignore"):
        r = lh / lt  # знаменатель >0 w.h.p.; отрицательные r сохраняем
    r = r[np.isfinite(r)]
    lo, hi = np.percentile(r, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    # sign-consistency guard (ловит регрессию обрезки):
    if np.percentile(lh, 2.5) < 0 and np.percentile(lt, 2.5) > 0 and lo >= 0:
        raise AssertionError("ratio CI lower must be <0 when numerator CI crosses 0")
    return {
        "point": round(point_hold / point_train, 4),
        "ci95": [round(float(lo), 4), round(float(hi), 4)],
        "n_valid_resamples": int(r.size),
    }


def main() -> None:
    args = parse_args()
    src_suffix = args.src_suffix
    if args.out:
        out_path = Path(args.out)
    elif src_suffix == "2026-10-15":
        out_path = ROOT / "results" / "abs_loss_ratio_ci.json"
    else:
        out_path = ROOT / "results" / f"abs_loss_ratio_ci_{src_suffix}.json"
    results: dict = {
        "method": {
            "block_epochs": BLOCK_EPOCHS,
            "block_hours": BLOCK_EPOCHS * 3,
            "n_resamples": N_BOOT,
            "seed": SEED,
            "rng": "fresh default_rng(42) per series (reproduces Table 10 component CIs)",
            "resampling": "training and held-out independent; ratio formed per iteration index",
            "training_source": "data/processed/unified.parquet (3-hourly Kp epochs)",
            "heldout_source": f"results/heldout_3band_<band>_{src_suffix}.parquet",
        },
        "bands": {},
    }
    for band in BANDS:
        tr = load_training_series(band)
        hd = load_heldout_series(band, src_suffix)
        tr_values = tr["value"].to_numpy(dtype=float)
        tr_states = tr["state"].to_numpy(dtype=object)
        hd_values = hd["value"].to_numpy(dtype=float)
        hd_states = hd["state"].to_numpy(dtype=object)

        tr_loss = loss_point(tr_values, tr_states)
        hd_loss = loss_point(hd_values, hd_states)
        tr_quiet = quiet_mean(tr_values, tr_states)
        hd_quiet = quiet_mean(hd_values, hd_states)

        tr_dist = bootstrap_losses(tr_values, tr_states, np.random.default_rng(SEED))
        hd_dist = bootstrap_losses(hd_values, hd_states, np.random.default_rng(SEED))
        # R1 (audit 2026-12-28 BLOCKER-1): ratio из signed draws, без abs() и
        # без фильтра loss>0; component-бутстрап выше не тронут (Table 10).
        ratio = ratio_ci_from_draws(tr_dist, hd_dist, tr_loss, hd_loss)

        tr_ci = np.percentile(tr_dist[~np.isnan(tr_dist)], [2.5, 97.5])
        hd_ci = np.percentile(hd_dist[~np.isnan(hd_dist)], [2.5, 97.5])

        results["bands"][band] = {
            "training": {
                "point": round(tr_loss, 1),
                "ci95": [round(float(tr_ci[0]), 1), round(float(tr_ci[1]), 1)],
                "n_epochs": int(len(tr_values)),
            },
            "heldout": {
                "point": round(hd_loss, 1),
                "ci95": [round(float(hd_ci[0]), 1), round(float(hd_ci[1]), 1)],
                "n_epochs": int(len(hd_values)),
            },
            "quiet_mean_training": round(tr_quiet, 1),
            "quiet_mean_heldout": round(hd_quiet, 1),
            "expected_ratio_from_quiet_growth": round(hd_quiet / tr_quiet, 4),
            "ratio": {
                "point": ratio["point"],
                "ci95": ratio["ci95"],
                "n_valid_resamples": ratio["n_valid_resamples"],
            },
        }
        b = results["bands"][band]
        print(
            f"{band}: training={b['training']['point']:.0f} "
            f"CI=[{b['training']['ci95'][0]:.0f},{b['training']['ci95'][1]:.0f}] | "
            f"heldout={b['heldout']['point']:.0f} "
            f"CI=[{b['heldout']['ci95'][0]:.0f},{b['heldout']['ci95'][1]:.0f}] | "
            f"ratio={b['ratio']['point']:.4f} "
            f"CI=[{b['ratio']['ci95'][0]:.4f},{b['ratio']['ci95'][1]:.4f}] | "
            f"expected={b['expected_ratio_from_quiet_growth']:.4f} | "
            f"n_valid={b['ratio']['n_valid_resamples']}"
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
