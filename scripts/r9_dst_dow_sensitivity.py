"""R9-c: Dst baseline day-of-week sensitivity (audit 2026-12-28 MINOR-7 item 2).

The original ``scripts/perm_test_dst.py`` residual baseline was the
month x hour-of-day cell mean WITHOUT a day-of-week term, while the Kp
analysis used month x hour x day-of-week cells -- the audit flagged the two
deltas as non-comparable on that ground. The headline Table tab:dst numbers
now come from the R2b-ii re-run (``scripts/r2b_ii_paper_numbers.py``,
``run_dst``) with a cross-fitted hour x day-of-week shape + own-month quiet
level, i.e. the dow factor is already aligned with the Kp baseline.

This script isolates the dow factor as a sensitivity: identical construction
(same data, masks, episode units, permutation machinery, seed), baseline WITH
dow (headline replication) vs WITHOUT dow (constant day-of-week column, so
the cell structure collapses to month x hour-of-day), and compares Delta and
p per band.

Output: audit/R9_dst_dow_2026-12-28.json (ASCII, LF).

Usage:
    python scripts/r9_dst_dow_sensitivity.py [--n-perm 50000] [--seed 42]
        [--dry-run]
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
from scripts.r2_null_calibration import episode_perm_p, episode_units  # noqa: E402

BANDS = ["20m", "40m", "15m"]
WINDOW_START = "2024-04-01"
WINDOW_END = "2025-10-01"  # exclusive
DST_STORM = -50.0
DST_QUIET = -20.0
N_PERM_DEFAULT = 50000
SEED = 42


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def dst_frame(full: pd.DataFrame, band: str) -> pd.DataFrame:
    """Same construction as r2b_ii run_dst: wspr_hourly band x hourly Dst."""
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
    return x


def run_band(x: pd.DataFrame, n_perm: int, seed: int) -> dict:
    storm = (x["dst"] < DST_STORM).to_numpy()
    quiet = (x["dst"] > DST_QUIET).to_numpy()
    units = episode_units(storm)
    v = x["value"].to_numpy(float)
    month = x["month"].to_numpy()
    hod = x["hod"].to_numpy()

    resid_dow = crossfit_quiet_cell_residuals(v, month, hod, x["dow"].to_numpy(), quiet)
    rng = np.random.default_rng(seed)
    p_dow, delta_dow = episode_perm_p(resid_dow, storm, quiet, units, n_perm, rng)

    dow_const = np.zeros(len(x), dtype=int)
    resid_nodow = crossfit_quiet_cell_residuals(v, month, hod, dow_const, quiet)
    rng2 = np.random.default_rng(seed)
    p_nodow, delta_nodow = episode_perm_p(resid_nodow, storm, quiet, units, n_perm, rng2)

    return {
        "N_total": int(len(x)),
        "N_storm": int(storm.sum()),
        "N_quiet": int(quiet.sum()),
        "N_episodes": int(len(units)),
        "with_dow": {
            "delta_resid_crossfit": round(float(delta_dow), 3),
            "p_value": round(float(p_dow), 8),
        },
        "without_dow": {
            "delta_resid_crossfit": round(float(delta_nodow), 3),
            "p_value": round(float(p_nodow), 8),
        },
        "delta_diff_pct_of_with_dow": round(
            100.0 * (float(delta_nodow) - float(delta_dow)) / abs(float(delta_dow)), 2
        ),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--unified", type=Path, default=ROOT / "data" / "processed" / "unified.parquet")
    ap.add_argument("--n-perm", type=int, default=N_PERM_DEFAULT)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    out_path = ROOT / "audit" / "R9_dst_dow_2026-12-28.json"
    if args.dry_run:
        out_path = out_path.with_name(out_path.stem + ".dryrun.json")

    df = pd.read_parquet(args.unified)
    full = df[(df["timestamp_utc"] >= WINDOW_START) & (df["timestamp_utc"] < WINDOW_END)]

    result = {
        "config": {
            "question": "audit 2026-12-28 MINOR-7 item 2: original Dst baseline "
            "month x hod (no dow) vs the Kp baseline month x hod x dow; the "
            "headline tab:dst numbers already use the dow-aligned crossfit "
            "shape (R2b-ii); this isolates the dow factor",
            "construction": "r2b_ii run_dst: no flare filter, no norm-tx, "
            "masks dst < -50 / > -20 nT, crossfit_quiet_cell_residuals, "
            "episode-level permutation (gap+episode units)",
            "without_dow_variant": "constant day-of-week column -> cell "
            "structure collapses to month x hod (LOO crossfit kept, so the "
            "only changed factor is dow)",
            "n_perm": args.n_perm,
            "seed": args.seed,
            "seed_note": "fresh default_rng(seed) per variant",
            "period": f"{WINDOW_START} .. 2025-09-30",
            "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "script": "scripts/r9_dst_dow_sensitivity.py",
            "script_sha256": sha256_file(Path(__file__).resolve()),
            "sha256_inputs": {"unified_parquet": sha256_file(args.unified)},
        },
        "bands": {},
    }

    for band in BANDS:
        x = dst_frame(full, band)
        result["bands"][band] = run_band(x, args.n_perm, args.seed)
        r = result["bands"][band]
        print(
            f"[{band}] with_dow: delta={r['with_dow']['delta_resid_crossfit']:.1f} "
            f"p={r['with_dow']['p_value']:.2e} | without_dow: "
            f"delta={r['without_dow']['delta_resid_crossfit']:.1f} "
            f"p={r['without_dow']['p_value']:.2e} | diff="
            f"{r['delta_diff_pct_of_with_dow']:.2f}%"
        )

    diffs = [abs(result["bands"][b]["delta_diff_pct_of_with_dow"]) for b in BANDS]
    result["summary"] = {
        "max_abs_delta_diff_pct": round(max(diffs), 2),
        "all_with_dow_p_at_floor": all(
            result["bands"][b]["with_dow"]["p_value"] <= 2.0e-5 for b in BANDS
        ),
        "all_without_dow_p_at_floor": all(
            result["bands"][b]["without_dow"]["p_value"] <= 2.0e-5 for b in BANDS
        ),
    }

    blob = json.dumps(result, indent=1, ensure_ascii=True, sort_keys=True)
    out_path.write_bytes(blob.encode("ascii") + b"\n")
    print(f"[OK] wrote {out_path}")


if __name__ == "__main__":
    main()
