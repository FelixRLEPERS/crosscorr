"""Dst-driven block-permutation test (tracked; R5, audit 2026-12-28 BLOCKER-2).

Reproduces the Dst-based check of the manuscript (Table tab:dst) as a
tracked, versioned script. Lineage: section 3 of the untracked
``tmp_audit5_stats.py`` (audit round 5, 2026-10-19) — same construction,
now reproducible from the tracked tree:

- window 2024-04-01 .. 2025-10-01 (18-month training period),
- WSPR hourly spot counts (detector_type == "wspr_hourly") merged
  (inner, on hour) with hourly-mean Dst (detector_type == "dst"),
- residual = value - mean(month, hour_of_day) cell baseline (no day-of-week
  term, as in tab:dst),
- storm: Dst < -50 nT, quiet: Dst > -20 nT, mid-range hours excluded,
- block permutation: non-overlapping blocks of 24 hourly steps (one
  diurnal cycle), 50000 resamples, seed 42, Davison-Hinkley add-one
  p = (1 + #|null| >= |obs|) / (1 + n_iter),
- sensitivity: block = 72 (72 h).

Q0-audit fix (2026-11-01) preserved: obs is computed on the SAME trimmed
series (nb*block prefix) as the null distribution.

Usage:
    python scripts/perm_test_dst.py --out results/perm_test_dst_50k.json
    python scripts/perm_test_dst.py --dry-run --n-perm 100   # smoke, no clobber

Output JSON keeps the pre-fix schema (config + tests[]) so the 2026-10-19
snapshot stays comparable, and adds provenance fields (generated,
sha256_inputs, script_sha256, n_epochs_analysed/excluded).
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_UNIFIED = ROOT / "data" / "processed" / "unified.parquet"
DEFAULT_OUT = ROOT / "results" / "perm_test_dst_50k.json"

WINDOW_START = "2024-04-01"
WINDOW_END = "2025-10-01"  # exclusive
STORM_THRESHOLD = -50.0  # nT
QUIET_THRESHOLD = -20.0  # nT
BANDS = ["20m", "40m", "15m"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_training_frame(unified_path: Path) -> pd.DataFrame:
    df = pd.read_parquet(unified_path)
    return df[(df["timestamp_utc"] >= WINDOW_START) & (df["timestamp_utc"] < WINDOW_END)]


def prepare_band(full: pd.DataFrame, band: str) -> pd.DataFrame:
    """WSPR hourly rows of `band` inner-merged with hourly-mean Dst + residual."""
    wspr = full[full["detector_type"] == "wspr_hourly"].copy()
    wspr["band"] = wspr["detector_id"].astype(str).str.replace("wspr_hourly_", "")
    wspr["hour"] = wspr["timestamp_utc"].dt.floor("1h")
    # tz-naive для Period: все метки UTC, группировка month не меняется;
    # убирает UserWarning tz-aware to_period (семантика та же, что в
    # tmp_audit5_stats.py section 3).
    wspr["month"] = wspr["timestamp_utc"].dt.tz_localize(None).dt.to_period("M")
    wspr["hod"] = wspr["timestamp_utc"].dt.hour

    dst = full[full["detector_type"] == "dst"][["timestamp_utc", "value"]].copy()
    dst.columns = ["timestamp_utc", "dst"]
    dst["hour"] = dst["timestamp_utc"].dt.floor("1h")
    dst_h = dst.groupby("hour")["dst"].mean().reset_index()

    x = pd.merge(wspr[wspr["band"] == band], dst_h, on="hour", how="inner").sort_values("hour")
    x = x.reset_index(drop=True)
    x["resid"] = x["value"] - x.groupby(["month", "hod"])["value"].transform("mean")
    return x


def block_perm(
    values: np.ndarray,
    storm_mask: np.ndarray,
    quiet_mask: np.ndarray,
    n_iter: int = 50000,
    block: int = 24,
    seed: int = 42,
    add_one: bool = True,
) -> tuple[float, float, int]:
    """Block-permutation p for the storm-vs-quiet residual difference.

    Q0-audit fix (2026-11-01): obs is computed on the SAME trimmed series
    (the nb*block prefix) as the null distribution.
    """
    n = len(values)
    nb = n // block
    v_t = values[: nb * block]
    vb = v_t.reshape(nb, block)
    sm = storm_mask[: nb * block]
    qm = quiet_mask[: nb * block]
    obs = v_t[sm].mean() - v_t[qm].mean()
    rng = np.random.default_rng(seed)
    cnt = 0
    for _ in range(n_iter):
        order = rng.permutation(nb)
        rp = vb[order].ravel()
        if sm.sum() == 0 or qm.sum() == 0:
            continue
        if abs(rp[sm].mean() - rp[qm].mean()) >= abs(obs):
            cnt += 1
    p = (1 + cnt) / (1 + n_iter) if add_one else cnt / n_iter
    return float(obs), float(p), int(cnt)


def run(
    unified_path: Path = DEFAULT_UNIFIED,
    n_iter: int = 50000,
    block: int = 24,
    sens_block: int = 72,
    seed: int = 42,
) -> dict:
    full = load_training_frame(unified_path)
    tests = []
    for band in BANDS:
        x = prepare_band(full, band)
        values = x["resid"].to_numpy(float)
        storm = (x["dst"] < STORM_THRESHOLD).to_numpy()
        quiet = (x["dst"] > QUIET_THRESHOLD).to_numpy()

        delta, p, cnt = block_perm(values, storm, quiet, n_iter=n_iter, block=block, seed=seed)
        sens_delta, sens_p, sens_cnt = block_perm(
            values, storm, quiet, n_iter=n_iter, block=sens_block, seed=seed
        )
        n_storm = int(storm[: (len(values) // block) * block].sum())
        n_quiet = int(quiet[: (len(values) // block) * block].sum())
        tests.append(
            {
                "band": band,
                "delta": delta,
                "p_raw": p,
                "exceedances": cnt,
                "N_storm": n_storm,
                "N_quiet": n_quiet,
                "N_total": int(len(x)),
                "n_epochs_analysed": n_storm + n_quiet,
                "n_epochs_excluded": int(len(x)) - n_storm - n_quiet,
                "sensitivity_block_72": {
                    "delta": sens_delta,
                    "p_raw": sens_p,
                    "exceedances": sens_cnt,
                },
            }
        )

    script_path = Path(__file__).resolve()
    return {
        "config": {
            "n_iter": n_iter,
            "block_size": block,
            "block_size_note": f"{block} hourly steps = {block} h (diurnal cycle) for hourly Dst",
            "sensitivity_block_size": sens_block,
            "sensitivity_block_note": f"{sens_block} hourly steps = {sens_block} h",
            "add_one": True,
            "seed": seed,
            "residual_model": "value - mean(month, hour_of_day)",
            "storm": f"Dst < {STORM_THRESHOLD:.0f} nT",
            "quiet": f"Dst > {QUIET_THRESHOLD:.0f} nT",
            "period": f"{WINDOW_START} .. 2025-09-30",
            "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "script": "scripts/perm_test_dst.py",
            "script_sha256": sha256_file(script_path),
            "sha256_inputs": {"unified_parquet": sha256_file(unified_path)},
            "backs": "Dst p = 2e-5 claims (Table 5, Section 4.3, Section 3.4)",
            "lineage": "tracked reproduction of tmp_audit5_stats.py section 3 (R5, audit 2026-12-28 BLOCKER-2)",
        },
        "tests": tests,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--unified", type=Path, default=DEFAULT_UNIFIED)
    ap.add_argument("--n-perm", type=int, default=50000, dest="n_iter")
    ap.add_argument("--block", type=int, default=24)
    ap.add_argument("--sens-block", type=int, default=72)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="write <out stem>.dryrun.json instead of overwriting the canonical file",
    )
    args = ap.parse_args()

    out = args.out
    if args.dry_run:
        out = out.with_name(out.stem + ".dryrun.json")

    result = run(args.unified, args.n_iter, args.block, args.sens_block, args.seed)
    payload = json.dumps(result, indent=2, ensure_ascii=True) + "\n"
    out.write_bytes(payload.encode("ascii"))  # LF, explicit (repo rule)
    for t in result["tests"]:
        print(
            f"{t['band']}: delta={t['delta']:.1f} p={t['p_raw']:.3e} "
            f"exceed={t['exceedances']} N={t['N_total']} "
            f"(analysed={t['n_epochs_analysed']}, excluded={t['n_epochs_excluded']})"
        )
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
