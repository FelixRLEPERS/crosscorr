"""R2b-ii: paper numbers under the cross-fitted baseline + episode-level permutation.

Prereg: docs/R2B_PREREG.md (escalation ladder); session GO 2026-12-28 after
the R2b-i-b 2x2 attribution (audit/R2B_B_EPISODE_2026-12-28.md): episode
permutation fixes the type-I inflation, crossfit residualization fixes the
attenuation/coverage. This script recomputes the manuscript numbers with
that calibrated pipeline; committed artifacts (results/perm_test_18mo_3band*.json,
perm_test_dst_50k.json, heldout_resid_*.json, round3_*.json) are NOT touched.

Sections and bases (one factor at a time -- data basis stays as in paper 1):
- primary_kp: paper basis (GOES flare-hour exclusion + norm-tx value), Kp
  masks (storm kp>=5, quiet kp<3); crossfit quiet-only cell residuals;
  episode-level permutation p; raw drop (unchanged) + crossfit-adjusted drop
  (round3 convention: 100 * resid[storm].mean() / quiet_mean); block-bootstrap
  loss CI (joint (value, mask) resampling, round3 convention).
- pairwise: paper basis, 3 Kp-bin pairs per band, episode permutation of the
  high-minus-low residual difference.
- trend: ROUND3 basis (raw counts, no flare filter -- the paper's trend
  claims cite round3_episode_robustness, e.g. episode-level p=0.064 at 40m);
  ordinal-slope test with episode permutation + episode-level Spearman on
  crossfit residuals. Method-only change vs round3 (in-sample -> crossfit,
  block -> episode permutation).
- dst: original perm_test_dst.py construction (no flare filter, no norm-tx,
  Dst masks <-50 / >-20); crossfit residuals (hour x dow LOO shape + own-month
  quiet level -- note the original cell was month x hod without dow) + episode
  permutation. Block-72 sensitivity dropped: the episode design supersedes
  block-size tuning (R2b-i-a: blocks 24/48/112 all FAIL type-I).
- heldout: frozen Jan-Mar 2026 (paper Table 8) + extended Jan-Jun 2026
  (secondary); Kp masks; crossfit residuals (LOO over 3 / 6 held-out months
  -- thin folds, documented limitation) + episode permutation.

Episode permutation machinery is imported from scripts/r2_null_calibration.py
(single source; the R2/R2b artifacts keep their script_sha256 meaning).

Usage:
    python scripts/r2b_ii_paper_numbers.py --out results/r2b_ii_paper_numbers.json
    python scripts/r2b_ii_paper_numbers.py --dry-run --n-perm 200  # smoke
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from crosscorr_lib.analysis.cell_baselines import (  # noqa: E402
    crossfit_quiet_cell_residuals,
)
from scripts.r2_null_calibration import (  # noqa: E402
    _episode_permute,
    episode_perm_p,
    episode_units,
)

BANDS = ["20m", "40m", "15m"]
WINDOW_START = "2024-04-01"
WINDOW_END = "2025-10-01"  # exclusive
FLARE_THRESHOLD = 1e-5  # GOES XRS 1-8A hourly max, W/m2 (M1.0)
KP_STORM = 5.0
KP_QUIET = 3.0
DST_STORM = -50.0
DST_QUIET = -20.0
BOOT_BLOCK = 24
N_PERM_DEFAULT = 50000
N_PERM_TREND = 20000
N_BOOT = 2000
SEED = 42
BINS = [
    ((5, 6), (6, 7), "Kp 5-6 vs Kp 6-7"),
    ((6, 7), (7, 99), "Kp 6-7 vs Kp 7+"),
    ((5, 6), (7, 99), "Kp 5-6 vs Kp 7+"),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _parse_n_tx(meta_str: object) -> float:
    """n_unique_tx out of the unified.parquet meta JSON string (NaN if absent)."""
    try:
        obj = json.loads(meta_str) if isinstance(meta_str, str) else (meta_str or {})
    except (TypeError, ValueError):
        return float("nan")
    v = obj.get("n_unique_tx") if isinstance(obj, dict) else None
    try:
        return float(v)
    except (TypeError, ValueError):
        return float("nan")


def flare_hours_index(full: pd.DataFrame) -> pd.DatetimeIndex:
    """GOES XRS 1-8A hourly-max hours >= FLARE_THRESHOLD (paper 1 exclusion)."""
    goes = full[full["detector_type"] == "goes_xray"][["timestamp_utc", "value"]].copy()
    goes["hour"] = goes["timestamp_utc"].dt.floor("1h")
    goes_h = goes.groupby("hour")["value"].max().reset_index()
    goes_h.columns = ["hour", "flux_long"]
    return pd.DatetimeIndex(goes_h.loc[goes_h["flux_long"] >= FLARE_THRESHOLD, "hour"])


def load_paper_basis(unified_path: Path) -> tuple[pd.DataFrame, pd.DatetimeIndex, dict]:
    """Training window, flare-filtered, norm-tx normalised (paper 1 basis).

    Mirrors scripts/perm_test_18mo_3band.py with --norm-tx (the run behind
    the headline -23.9/-22.5/-30.1 % numbers). Returns (kp_h, flare_hours,
    flare_info); the flare hours must ALSO be applied per band in band_frame
    (BUG FIX 2026-12-28: the first R2b-ii run forgot them there and silently
    used the unfiltered basis N=4349/storm=198 instead of N=3920/storm=169).
    """
    df = pd.read_parquet(unified_path)
    full = df[(df["timestamp_utc"] >= WINDOW_START) & (df["timestamp_utc"] < WINDOW_END)]
    wspr = full[full["detector_type"] == "wspr_hourly"].copy()
    wspr["band"] = wspr["detector_id"].astype(str).str.replace("wspr_hourly_", "")
    wspr["hour"] = wspr["timestamp_utc"].dt.floor("1h")

    flare_hours = flare_hours_index(full)
    n_before = wspr["hour"].nunique()
    wspr = wspr[~wspr["hour"].isin(flare_hours)]
    flare_info = {
        "threshold_w_m2": FLARE_THRESHOLD,
        "n_hours_excluded": int(n_before - wspr["hour"].nunique()),
    }

    n_tx = wspr["meta"].apply(_parse_n_tx)
    bad = n_tx.isna() | (n_tx <= 0)
    if bad.any():
        raise SystemExit(f"norm-tx: {int(bad.sum())} rows have n_unique_tx missing or <= 0")
    wspr["value"] = wspr["value"] / n_tx

    kp = full[full["detector_type"] == "kp"][["timestamp_utc", "value"]].copy()
    kp.columns = ["timestamp_utc", "kp"]
    kp["hour"] = kp["timestamp_utc"].dt.floor("1h")
    kp_h = kp.groupby("hour")["kp"].mean().reset_index()
    return kp_h, flare_hours, flare_info


def band_frame(
    kp_h: pd.DataFrame,
    full: pd.DataFrame,
    band: str,
    flare_hours: pd.DatetimeIndex,
    norm_tx: bool = True,
) -> pd.DataFrame:
    """Per-band merged frame on the paper basis (flare-filtered, norm-tx value
    + hourly Kp). The flare exclusion MUST be applied here too (see the
    BUG FIX note in load_paper_basis)."""
    wspr = full[full["detector_type"] == "wspr_hourly"].copy()
    wspr["band"] = wspr["detector_id"].astype(str).str.replace("wspr_hourly_", "")
    wspr["hour"] = wspr["timestamp_utc"].dt.floor("1h")
    wspr = wspr[~wspr["hour"].isin(flare_hours)]
    if norm_tx:
        n_tx = wspr["meta"].apply(_parse_n_tx)
        wspr = wspr.assign(value=wspr["value"] / n_tx)
    sub = wspr[wspr["band"] == band][["hour", "value"]]
    m = pd.merge(sub, kp_h, on="hour", how="inner").sort_values("hour").reset_index(drop=True)
    m["month"] = (m["hour"].dt.year * 12 + m["hour"].dt.month).to_numpy()
    m["hod"] = m["hour"].dt.hour.to_numpy()
    m["dow"] = m["hour"].dt.dayofweek.to_numpy()
    return m


def block_bootstrap_loss_ci(
    resid: np.ndarray, storm: np.ndarray, quiet: np.ndarray, n_boot: int, rng
) -> list[float]:
    """95% CI of mean(quiet)-mean(storm) on residuals, joint (value, mask)
    block resampling -- the corrected convention (round3 block_bootstrap_loss;
    the pre-fix harness version decoupled masks and was centered at ~0)."""
    n = len(resid)
    nb = n // BOOT_BLOCK
    vb = resid[: nb * BOOT_BLOCK].reshape(nb, BOOT_BLOCK)
    sb = storm[: nb * BOOT_BLOCK].reshape(nb, BOOT_BLOCK)
    qb = quiet[: nb * BOOT_BLOCK].reshape(nb, BOOT_BLOCK)
    out = np.full(n_boot, np.nan)
    for i in range(n_boot):
        idx = rng.integers(0, nb, nb)
        v, s, q = vb[idx].ravel(), sb[idx].ravel(), qb[idx].ravel()
        if s.sum() and q.sum():
            out[i] = v[q].mean() - v[s].mean()
    lo, hi = np.nanpercentile(out, [2.5, 97.5])
    return [float(lo), float(hi)]


def episode_perm_stat_p(
    y: np.ndarray, units: list[tuple[int, int]], stat, n_perm: int, rng
) -> tuple[float, float]:
    """Add-one p for an arbitrary statistic under episode-unit shuffling
    (generic twin of episode_perm_p for pairwise/trend statistics)."""
    obs = float(stat(y))
    cnt = 0
    for _ in range(n_perm):
        yp = _episode_permute(y, units, rng)
        if abs(float(stat(yp))) >= abs(obs):
            cnt += 1
    return obs, (1 + cnt) / (1 + n_perm)


def crossfit_resid(m: pd.DataFrame, quiet: np.ndarray) -> np.ndarray:
    return crossfit_quiet_cell_residuals(
        m["value"].to_numpy(float),
        m["month"].to_numpy(),
        m["hod"].to_numpy(),
        m["dow"].to_numpy(),
        quiet,
    )


def run_primary(kp_h, full, flare_hours, n_perm, n_boot, seed) -> dict:
    out = {}
    for band in BANDS:
        m = band_frame(kp_h, full, band, flare_hours)
        v = m["value"].to_numpy(float)
        storm = (m["kp"] >= KP_STORM).to_numpy()
        quiet = (m["kp"] < KP_QUIET).to_numpy()
        resid = crossfit_resid(m, quiet)
        units = episode_units(storm)
        rng = np.random.default_rng(seed)
        p, delta = episode_perm_p(resid, storm, quiet, units, n_perm, rng)
        rng_ci = np.random.default_rng(seed + 1)
        ci = block_bootstrap_loss_ci(resid, storm, quiet, n_boot, rng_ci)
        storm_mean = float(v[storm].mean())
        quiet_mean = float(v[quiet].mean())
        out[band] = {
            "N": int(len(m)),
            "N_storm": int(storm.sum()),
            "N_quiet": int(quiet.sum()),
            "N_episodes": int(len(units)),
            "delta_resid_crossfit": round(float(delta), 3),
            "p_value": round(float(p), 8),
            "drop_pct_raw": round(100.0 * (storm_mean - quiet_mean) / quiet_mean, 1),
            "drop_pct_crossfit_adj": round(100.0 * float(resid[storm].mean()) / quiet_mean, 1),
            "loss_ci95_crossfit": [round(x, 1) for x in ci],
            "storm_mean": round(storm_mean, 3),
            "quiet_mean": round(quiet_mean, 3),
        }
    return out


def run_pairwise(kp_h, full, flare_hours, n_perm, seed) -> dict:
    out = {}
    for band in BANDS:
        m = band_frame(kp_h, full, band, flare_hours)
        resid = crossfit_resid(m, (m["kp"] < KP_QUIET).to_numpy())
        storm = (m["kp"] >= KP_STORM).to_numpy()
        units = episode_units(storm)
        out[band] = {}
        for (lo0, lo1), (hi0, hi1), label in BINS:
            kpv = m["kp"].to_numpy(float)
            s_low = (kpv >= lo0) & (kpv < lo1)
            s_high = (kpv >= hi0) & (kpv < hi1)
            if s_low.sum() < 3 or s_high.sum() < 3:
                continue
            rng = np.random.default_rng(seed)

            def stat(y: np.ndarray, _lo=s_low, _hi=s_high) -> float:
                return float(y[_hi].mean() - y[_lo].mean())

            diff, p = episode_perm_stat_p(resid, units, stat, n_perm, rng)
            out[band][label] = {
                "delta": round(diff, 3),
                "p_value": round(float(p), 8),
                "p_significant": bool(p < 0.05),
                "N_low": int(s_low.sum()),
                "N_high": int(s_high.sum()),
            }
    return out


def run_trend(full, n_perm, seed) -> dict:
    """Round3 basis (raw counts, no flare filter) + crossfit residuals +
    episode permutation; method-only change vs round3_episode_robustness.py."""
    out = {}
    for band in BANDS:
        wspr = full[full["detector_type"] == "wspr_hourly"].copy()
        wspr["band"] = wspr["detector_id"].astype(str).str.replace("wspr_hourly_", "")
        wspr["hour"] = wspr["timestamp_utc"].dt.floor("1h")
        sub = wspr[wspr["band"] == band][["hour", "value"]]
        kp = full[full["detector_type"] == "kp"][["timestamp_utc", "value"]].copy()
        kp.columns = ["timestamp_utc", "kp"]
        kp["hour"] = kp["timestamp_utc"].dt.floor("1h")
        kp_h = kp.groupby("hour")["kp"].mean().reset_index()
        m = pd.merge(sub, kp_h, on="hour", how="inner").sort_values("hour")
        m = m.reset_index(drop=True)
        m["month"] = (m["hour"].dt.year * 12 + m["hour"].dt.month).to_numpy()
        m["hod"] = m["hour"].dt.hour.to_numpy()
        m["dow"] = m["hour"].dt.dayofweek.to_numpy()

        kpv = m["kp"].to_numpy(float)
        score = np.full(len(m), np.nan)
        score[(kpv >= 5) & (kpv < 6)] = 0.0
        score[(kpv >= 6) & (kpv < 7)] = 1.0
        score[kpv >= 7] = 2.0
        sm = ~np.isnan(score)
        resid = crossfit_resid(m, (kpv < KP_QUIET))
        xx = score[sm]
        xm = xx.mean()
        denom = float(((xx - xm) ** 2).sum())
        units = episode_units(kpv >= KP_STORM)
        rng = np.random.default_rng(seed)

        def slope_stat(y: np.ndarray, _sm=sm, _xx=xx, _xm=xm, _den=denom) -> float:
            yy = y[_sm]
            return float(((_xx - _xm) * (yy - yy.mean())).sum() / _den)

        slope, p = episode_perm_stat_p(resid, units, slope_stat, n_perm, rng)

        # Episode-level Spearman (round3 construction) on crossfit residuals.
        ep_ids = np.full(len(m), -1, dtype=int)
        idx = np.where(kpv >= KP_STORM)[0]
        times = m["hour"].to_numpy()
        ep = 1
        if len(idx):
            ep_ids[idx[0]] = ep
            for a, b in zip(idx[:-1], idx[1:], strict=False):
                if (times[b] - times[a]) / np.timedelta64(1, "h") > 12.0:
                    ep += 1
                ep_ids[b] = ep
        d = m[ep_ids > 0].copy()
        d["ep"] = ep_ids[ep_ids > 0]
        d["resid_cf"] = resid[ep_ids > 0]
        rows = [(float(g["kp"].max()), float(g["resid_cf"].mean())) for _, g in d.groupby("ep")]
        e = pd.DataFrame(rows, columns=["max_kp", "mean_resid"])
        rho = float(e["max_kp"].corr(e["mean_resid"], method="spearman"))
        rng2 = np.random.default_rng(seed)
        vals = e["mean_resid"].to_numpy()
        cnt = 0
        for _ in range(N_PERM_TREND):
            r = np.corrcoef(e["max_kp"].rank(), pd.Series(rng2.permutation(vals)).rank())[0, 1]
            if abs(r) >= abs(rho):
                cnt += 1
        out[band] = {
            "basis": "round3 (raw counts, no flare filter)",
            "slope_spots_per_bin": round(slope, 1),
            "p_episode_perm": round(float(p), 8),
            "n_perm": n_perm,
            "episode_spearman": {
                "n_episodes": int(len(e)),
                "rho": round(rho, 3),
                "p_perm": round((1 + cnt) / (1 + N_PERM_TREND), 8),
            },
        }
    return out


def run_dst(full, n_perm, seed) -> dict:
    """perm_test_dst.py construction (no flare filter, no norm-tx) + crossfit
    residuals + episode permutation."""
    out = {}
    for band in BANDS:
        wspr = full[full["detector_type"] == "wspr_hourly"].copy()
        wspr["band"] = wspr["detector_id"].astype(str).str.replace("wspr_hourly_", "")
        wspr["hour"] = wspr["timestamp_utc"].dt.floor("1h")
        dst = full[full["detector_type"] == "dst"][["timestamp_utc", "value"]].copy()
        dst.columns = ["timestamp_utc", "dst"]
        dst["hour"] = dst["timestamp_utc"].dt.floor("1h")
        dst_h = dst.groupby("hour")["dst"].mean().reset_index()
        x = pd.merge(wspr[wspr["band"] == band][["hour", "value"]], dst_h, on="hour", how="inner")
        x = x.sort_values("hour").reset_index(drop=True)
        x["month"] = (x["hour"].dt.year * 12 + x["hour"].dt.month).to_numpy()
        x["hod"] = x["hour"].dt.hour.to_numpy()
        x["dow"] = x["hour"].dt.dayofweek.to_numpy()
        storm = (x["dst"] < DST_STORM).to_numpy()
        quiet = (x["dst"] > DST_QUIET).to_numpy()
        resid = crossfit_resid(x, quiet)
        units = episode_units(storm)
        rng = np.random.default_rng(seed)
        p, delta = episode_perm_p(resid, storm, quiet, units, n_perm, rng)
        out[band] = {
            "delta_resid_crossfit": round(float(delta), 3),
            "p_value": round(float(p), 8),
            "N_total": int(len(x)),
            "N_storm": int(storm.sum()),
            "N_quiet": int(quiet.sum()),
        }
    return out


def run_heldout(unified_path: Path, n_perm: int, seed: int, extended: bool) -> dict:
    out = {}
    windows = {"2026-10-15": "2026-01-01 .. 2026-04-01"}
    if extended:
        windows["2026h1"] = "2026-01-01 .. 2026-07-01"
    for suffix, period in windows.items():
        out[suffix] = {}
        for band in BANDS:
            path = ROOT / "results" / f"heldout_3band_{band}_{suffix}.parquet"
            if not path.exists():
                out[suffix][band] = {"error": f"missing {path.name}"}
                continue
            d = pd.read_parquet(path)
            d["hour"] = pd.to_datetime(d["hour"])
            d = d.sort_values("hour").reset_index(drop=True)
            d["month"] = (d["hour"].dt.year * 12 + d["hour"].dt.month).to_numpy()
            d["hod"] = d["hour"].dt.hour.to_numpy()
            d["dow"] = d["hour"].dt.dayofweek.to_numpy()
            v = d["value"].to_numpy(float)
            storm = (d["kp"] >= KP_STORM).to_numpy()
            quiet = (d["kp"] < KP_QUIET).to_numpy()
            resid = crossfit_resid(d, quiet)
            units = episode_units(storm)
            rng = np.random.default_rng(seed)
            p, delta = episode_perm_p(resid, storm, quiet, units, n_perm, rng)
            out[suffix][band] = {
                "period": period,
                "delta_resid_crossfit": round(float(delta), 3),
                "p_value": round(float(p), 8),
                "drop_pct_raw": round(
                    100.0 * (v[storm].mean() - v[quiet].mean()) / v[quiet].mean(), 2
                ),
                "N_total": int(len(d)),
                "N_storm": int(storm.sum()),
                "N_quiet": int(quiet.sum()),
                "N_episodes": int(len(units)),
            }
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--unified", type=Path, default=ROOT / "data" / "processed" / "unified.parquet")
    ap.add_argument("--n-perm", type=int, default=N_PERM_DEFAULT)
    ap.add_argument("--n-perm-trend", type=int, default=N_PERM_TREND)
    ap.add_argument("--n-boot", type=int, default=N_BOOT)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--out", type=Path, default=ROOT / "results" / "r2b_ii_paper_numbers.json")
    ap.add_argument("--dry-run", action="store_true", help="write <out stem>.dryrun.json instead")
    ap.add_argument("--skip-extended", action="store_true", help="skip held-out 2026h1 window")
    args = ap.parse_args()

    out_path = args.out
    if args.dry_run:
        out_path = out_path.with_name(out_path.stem + ".dryrun.json")

    df = pd.read_parquet(args.unified)
    full = df[(df["timestamp_utc"] >= WINDOW_START) & (df["timestamp_utc"] < WINDOW_END)]
    kp_h, flare_hours, flare_info = load_paper_basis(args.unified)

    print("[1/5] primary (paper basis: flare-filtered, norm-tx, crossfit+episode)...")
    primary = run_primary(kp_h, full, flare_hours, args.n_perm, args.n_boot, args.seed)
    print("[2/5] pairwise (9 tests)...")
    pairwise = run_pairwise(kp_h, full, flare_hours, args.n_perm, args.seed)
    print("[3/5] trend (round3 basis, method-only change)...")
    trend = run_trend(full, args.n_perm_trend, args.seed)
    print("[4/5] Dst (original construction, crossfit+episode)...")
    dst = run_dst(full, args.n_perm, args.seed)
    print("[5/5] held-out (frozen + extended)...")
    heldout = run_heldout(args.unified, args.n_perm, args.seed, not args.skip_extended)

    result = {
        "config": {
            "residualizer": "crossfit_quiet_cell_baseline (leave-one-month-out hour x dow "
            "shape from other months' QUIET epochs + own-month quiet level)",
            "perm_design": "episode (whole gap+episode units shuffled among fixed slots)",
            "n_perm": args.n_perm,
            "n_perm_trend": args.n_perm_trend,
            "n_boot": args.n_boot,
            "boot_block": BOOT_BLOCK,
            "seed": SEED,
            "seed_note": "fresh default_rng(seed) per test",
            "add_one": True,
            "period": f"{WINDOW_START} .. 2025-09-30",
            "flare_filter": flare_info,
            "norm_tx": True,
            "kp_masks": f"storm kp>={KP_STORM:.0f}, quiet kp<{KP_QUIET:.0f}",
            "dst_masks": f"storm dst<={DST_STORM:.0f} nT, quiet dst>{DST_QUIET:.0f} nT",
            "trend_basis": "round3 (raw counts, no flare filter) - method-only change",
            "prereg_ref": "docs/R2B_PREREG.md",
            "session_go": "2026-12-28 (after R2b-i-b 2x2 attribution, audit/R2B_B_EPISODE_2026-12-28.md)",
            "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "script": "scripts/r2b_ii_paper_numbers.py",
            "script_sha256": sha256_file(Path(__file__).resolve()),
            "sha256_inputs": {"unified_parquet": sha256_file(args.unified)},
        },
        "primary_kp": primary,
        "pairwise": pairwise,
        "trend": trend,
        "dst": dst,
        "heldout": heldout,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(result, indent=2, ensure_ascii=True) + "\n"
    out_path.write_bytes(payload.encode("ascii"))

    print("\n=== primary (norm-tx, crossfit+episode) ===")
    for band in BANDS:
        r = primary[band]
        print(
            f"  {band}: delta={r['delta_resid_crossfit']:.3f} p={r['p_value']:.2e} "
            f"drop_raw={r['drop_pct_raw']:.1f}% drop_cf_adj={r['drop_pct_crossfit_adj']:.1f}% "
            f"CI={r['loss_ci95_crossfit']}"
        )
    print("=== trend (round3 basis) ===")
    for band in BANDS:
        t = trend[band]
        es = t["episode_spearman"]
        print(
            f"  {band}: slope={t['slope_spots_per_bin']:.1f} p={t['p_episode_perm']:.2e} "
            f"| ep-spearman rho={es['rho']:.3f} p={es['p_perm']:.2e} (n={es['n_episodes']})"
        )
    print("=== Dst ===")
    for band in BANDS:
        r = dst[band]
        print(f"  {band}: delta={r['delta_resid_crossfit']:.1f} p={r['p_value']:.2e}")
    print("=== held-out frozen ===")
    for band in BANDS:
        r = heldout["2026-10-15"][band]
        print(
            f"  {band}: delta={r['delta_resid_crossfit']:.1f} p={r['p_value']:.2e} "
            f"drop_raw={r['drop_pct_raw']:.2f}%"
        )
    print(f"\n[OK] {out_path}")


if __name__ == "__main__":
    main()
