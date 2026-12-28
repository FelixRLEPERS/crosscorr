"""R4: trend on the PRIMARY basis (norm-tx, flare-free) as sensitivity.

Context: R2b-ii computed the trend on the ROUND3 basis (raw counts, no flare
filter; audit/R2B_II_REPORT.md section "Method": "trend basis = round3 ...
method-only change vs round3"). The paper's trend claims cite
round3_episode_robustness (58 episodes). R4 re-runs the SAME trend machinery
(ordinal slope with episode permutation + episode-level Spearman, crossfit
residuals) on the PRIMARY paper basis (GOES flare-hour exclusion + norm-tx
value; N=3920 / storm=169 / quiet=2738 anchor), so the trend claim can be
checked for basis-dependence instead of only being documented.

Decision fork (session GO 2026-12-28, user instruction):
- AGREES with round3 pattern (episode-level Spearman significant for 20m and
  15m, NOT significant for 40m) -> artifact-only sensitivity; one Methods
  sentence may be added ("trend on primary basis confirms round3 pattern").
- CONTRADICTS (40m significant, or 20m/15m not significant) -> STOP; the
  paper claim may require a basis-dependence discussion.

This script does NOT touch any committed artifact. Output:
    audit/R4_trend_primary_2026-12-28.json

Usage:
    python scripts/r4_trend_primary.py --out audit/R4_trend_primary_2026-12-28.json
    python scripts/r4_trend_primary.py --dry-run --n-perm-trend 200  # smoke
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.r2_null_calibration import episode_units  # noqa: E402
from scripts.r2b_ii_paper_numbers import (  # noqa: E402
    BANDS,
    KP_QUIET,
    KP_STORM,
    N_PERM_TREND,
    SEED,
    WINDOW_END,
    WINDOW_START,
    band_frame,
    crossfit_resid,
    episode_perm_stat_p,
    load_paper_basis,
    sha256_file,
)

R2B_II_JSON = ROOT / "audit" / "R2b_ii_paper_numbers_2026-12-28.json"


def run_trend_primary(
    kp_h: pd.DataFrame,
    full: pd.DataFrame,
    flare_hours: pd.DatetimeIndex,
    n_perm: int,
    seed: int,
    anchor: dict | None = None,
) -> dict:
    """Primary basis (flare-filtered, norm-tx) + crossfit residuals +
    episode permutation; identical trend construction to r2b_ii run_trend
    (ordinal slope + episode-level Spearman), only the data basis changes."""
    out = {}
    for band in BANDS:
        m = band_frame(kp_h, full, band, flare_hours)
        kpv = m["kp"].to_numpy(float)
        storm = kpv >= KP_STORM
        quiet = kpv < KP_QUIET
        if anchor is not None:
            a = anchor[band]
            assert int(len(m)) == a["N"], f"{band}: N {len(m)} != anchor {a['N']}"
            assert int(storm.sum()) == a["N_storm"], f"{band}: storm anchor mismatch"
            assert int(quiet.sum()) == a["N_quiet"], f"{band}: quiet anchor mismatch"

        score = np.full(len(m), np.nan)
        score[(kpv >= 5) & (kpv < 6)] = 0.0
        score[(kpv >= 6) & (kpv < 7)] = 1.0
        score[kpv >= 7] = 2.0
        sm = ~np.isnan(score)
        resid = crossfit_resid(m, quiet)
        xx = score[sm]
        xm = xx.mean()
        denom = float(((xx - xm) ** 2).sum())
        units = episode_units(storm)
        rng = np.random.default_rng(seed)

        def slope_stat(y: np.ndarray, _sm=sm, _xx=xx, _xm=xm, _den=denom) -> float:
            yy = y[_sm]
            return float(((_xx - _xm) * (yy - yy.mean())).sum() / _den)

        slope, p = episode_perm_stat_p(resid, units, slope_stat, n_perm, rng)

        # Episode-level Spearman (round3 construction, crossfit residuals).
        ep_ids = np.full(len(m), -1, dtype=int)
        idx = np.where(storm)[0]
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
        for _ in range(n_perm):
            r = np.corrcoef(e["max_kp"].rank(), pd.Series(rng2.permutation(vals)).rank())[0, 1]
            if abs(r) >= abs(rho):
                cnt += 1
        out[band] = {
            "basis": "primary (norm-tx, flare-free; paper basis)",
            "N": int(len(m)),
            "N_storm": int(storm.sum()),
            "N_quiet": int(quiet.sum()),
            "N_episode_units": int(len(units)),
            "slope_spots_per_bin": round(slope, 4),
            "p_episode_perm": round(float(p), 8),
            "n_perm": n_perm,
            "episode_spearman": {
                "n_episodes": int(len(e)),
                "rho": round(rho, 3),
                "p_perm": round((1 + cnt) / (1 + n_perm), 8),
            },
            "note": "slope on norm-tx flare-free values; units are spots/tx per bin",
        }
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--unified", type=Path, default=ROOT / "data" / "processed" / "unified.parquet")
    ap.add_argument("--n-perm-trend", type=int, default=N_PERM_TREND)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--out", type=Path, default=ROOT / "audit" / "R4_trend_primary_2026-12-28.json")
    ap.add_argument("--dry-run", action="store_true", help="write <out stem>.dryrun.json instead")
    args = ap.parse_args()

    out_path = args.out
    if args.dry_run:
        out_path = out_path.with_name(out_path.stem + ".dryrun.json")

    kp_h, flare_hours, flare_info = load_paper_basis(args.unified)
    full = pd.read_parquet(args.unified)
    full = full[(full["timestamp_utc"] >= WINDOW_START) & (full["timestamp_utc"] < WINDOW_END)]

    # Anchor: per-band N/storm/quiet from the committed R2b-ii primary block.
    anchor = None
    if R2B_II_JSON.exists():
        r2b = json.loads(R2B_II_JSON.read_text(encoding="ascii"))
        anchor = {b: r2b["primary_kp"][b] for b in BANDS}

    print("[1/2] trend on primary basis (norm-tx, flare-free, crossfit+episode)...")
    trend = run_trend_primary(kp_h, full, flare_hours, args.n_perm_trend, args.seed, anchor)

    # Round3-basis reference (committed R2b-ii artifact) for self-contained comparison.
    round3_ref = None
    if R2B_II_JSON.exists():
        r2b = json.loads(R2B_II_JSON.read_text(encoding="ascii"))
        round3_ref = r2b["trend"]

    result = {
        "config": {
            "residualizer": "crossfit_quiet_cell_baseline (leave-one-month-out hour x dow "
            "shape from other months' QUIET epochs + own-month quiet level)",
            "perm_design": "episode (whole gap+episode units shuffled among fixed slots)",
            "n_perm_trend": args.n_perm_trend,
            "seed": SEED,
            "seed_note": "fresh default_rng(seed) per test",
            "add_one": True,
            "period": f"{WINDOW_START} .. 2025-09-30",
            "flare_filter": flare_info,
            "norm_tx": True,
            "kp_masks": f"storm kp>={KP_STORM:.0f}, quiet kp<{KP_QUIET:.0f}",
            "basis": "primary paper basis (same as R2b-ii primary_kp/pairwise); "
            "trend construction identical to r2b_ii run_trend (method-only basis change)",
            "purpose": "R4 sensitivity: check the paper's trend claim for "
            "basis-dependence vs the round3 basis (58 episodes, raw flare-included)",
            "decision_fork": "agrees (20m/15m sig, 40m not sig) -> artifact-only "
            "sensitivity; contradicts -> STOP, discuss paper claim",
            "prereg_ref": "docs/R2B_PREREG.md",
            "session_go": "2026-12-28 (user GO on (b) primary-basis trend sensitivity)",
            "anchor_source": str(R2B_II_JSON.relative_to(ROOT)),
            "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "script": "scripts/r4_trend_primary.py",
            "script_sha256": sha256_file(Path(__file__).resolve()),
            "sha256_inputs": {"unified_parquet": sha256_file(args.unified)},
        },
        "trend_primary": trend,
        "round3_basis_reference": round3_ref,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(result, indent=2, ensure_ascii=True) + "\n"
    out_path.write_bytes(payload.encode("ascii"))

    print("=== trend (primary basis) vs round3 reference ===")
    for band in BANDS:
        t = trend[band]
        es = t["episode_spearman"]
        ref = (round3_ref or {}).get(band, {})
        ref_es = ref.get("episode_spearman", {})
        print(
            f"  {band}: N={t['N']} storm={t['N_storm']} quiet={t['N_quiet']} "
            f"ep_units={t['N_episode_units']} | slope={t['slope_spots_per_bin']:.4f} "
            f"p={t['p_episode_perm']:.2e} | ep-spearman rho={es['rho']:.3f} "
            f"p={es['p_perm']:.2e} (n={es['n_episodes']})"
        )
        if ref_es:
            print(
                f"      round3 ref: rho={ref_es.get('rho')} p={ref_es.get('p_perm')} "
                f"(n={ref_es.get('n_episodes')}) slope p={ref.get('p_episode_perm')}"
            )
    print(f"\n[OK] {out_path}")


if __name__ == "__main__":
    main()
