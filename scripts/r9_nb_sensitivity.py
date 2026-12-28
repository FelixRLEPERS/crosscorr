"""R9-b: NB GLM clustering sensitivity (audit 2026-12-28 MINOR-7 item 1).

The cited negative-binomial GLM adjusted drops (scripts/round3_effect_sizes.py,
``glm_adjusted``) use MIXED clustering: storm rows are clustered by storm
episode, quiet rows by calendar month (labels "ep<N>" / "m<YYYY-MM>"). The
audit asks to document this mixture and to test single-clustering
alternatives. This script refits the same model and recomputes inference on
the storm coefficient under three schemes:

  A  mixed (headline, replication): episode (storm rows) / month (quiet rows)
  B  wild cluster bootstrap (Cameron-Gelbach-Miller one-step; Rademacher
     weights on cluster score sums; alpha held at the MLE) on the A clusters
  C  single clustering: ISO week for all rows (storm + quiet)

STOP RULE (session GO 2026-12-28): if the significance zone (95% CI excludes
zero) of the storm coefficient differs across A/B/C for any band/period, the
script flags ``stop_rule.triggered = true`` -- the paper must NOT be updated
silently; report to the session for a decision.

Sanity checks (recorded in the artifact):
  1. variant A replicates results/round3_effect_sizes.json (rr + CI);
  2. total score at the MLE is ~0 (first-order condition);
  3. the hand-rolled cluster sandwich (Fisher bread x score meat) matches the
     statsmodels cluster-robust bse within the small-sample correction
     (ratio in [0.95, 1.05]).

Output: audit/R9_nb_sensitivity_2026-12-28.json (ASCII, LF).

Usage:
    python scripts/r9_nb_sensitivity.py [--n-wild 2000] [--seed 42] [--dry-run]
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
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.round3_effect_sizes import BANDS, load_epochs  # noqa: E402

FORMULA = "value ~ C(month) + C(hod) + C(dow) + storm"
HELDOUT_PARQUET = "heldout_3band_{band}_2026-10-15.parquet"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_frame(d: pd.DataFrame) -> tuple[pd.DataFrame, np.ndarray, np.ndarray]:
    """storm indicator + mixed/week cluster labels, mirroring glm_adjusted."""
    d = d[d["state"].isin(["storm", "quiet"])].copy()
    storm = (d["state"] == "storm").to_numpy()
    d["storm"] = storm.astype(int)
    ep = episode_ids_from_state(d)
    cluster_mixed = np.where(storm, "ep" + ep.astype(str), "m" + d["month"].astype(str))
    iso = d["hour"].dt.isocalendar()
    cluster_week = (
        iso["year"].astype(str) + "-W" + iso["week"].astype(str).str.zfill(2)
    ).to_numpy()
    return d, storm, np.column_stack([cluster_mixed, cluster_week])


def episode_ids_from_state(d: pd.DataFrame) -> np.ndarray:
    """Episode ids over the filtered frame (storm rows only, gap 12 h)."""
    storm_mask = (d["state"] == "storm").to_numpy()
    ids = np.full(len(d), -1, dtype=int)
    idx = np.where(storm_mask)[0]
    if not len(idx):
        return ids
    times = d["hour"].to_numpy()
    ep = 1
    ids[idx[0]] = ep
    for a, b in zip(idx[:-1], idx[1:], strict=False):
        if (times[b] - times[a]) / np.timedelta64(1, "h") > 12.0:
            ep += 1
        ids[b] = ep
    return ids


def fit_cluster(d: pd.DataFrame, groups: np.ndarray):
    return smf.negativebinomial(FORMULA, data=d).fit(
        disp=0, maxiter=200, cov_type="cluster", cov_kwds={"groups": groups}
    )


def storm_inference(res) -> dict:
    ci = np.exp(res.conf_int().loc["storm"]).to_numpy()
    drop = 100.0 * (np.exp(float(res.params["storm"])) - 1.0)
    return {
        "rr": float(np.exp(res.params["storm"])),
        "drop_pct": round(drop, 2),
        "drop_ci95": [round(100.0 * (ci[0] - 1.0), 2), round(100.0 * (ci[1] - 1.0), 2)],
        "p_value": round(float(res.pvalues["storm"]), 6),
        "bse": round(float(res.bse["storm"]), 4),
        "zone": "sig" if ci[0] > 1.0 or ci[1] < 1.0 else "ns",
    }


def wild_bootstrap(
    d: pd.DataFrame, storm: np.ndarray, cluster_mixed: np.ndarray, n_wild: int, seed: int
) -> tuple[dict, dict]:
    """CGM one-step wild cluster bootstrap; returns (inference, checks)."""
    res = smf.negativebinomial(FORMULA, data=d).fit(disp=0, maxiter=200)
    exog = np.asarray(res.model.exog, dtype=float)
    # statsmodels appends the dispersion parameter to exog_names; exog itself
    # does not carry it -- drop it so names align 1:1 with the design columns
    names = [n for n in res.model.exog_names if n != "alpha"]
    assert len(names) == exog.shape[1], (len(names), exog.shape)
    k = exog.shape[1]
    storm_idx = names.index("storm")
    y = d["value"].to_numpy(float)
    # NOTE: results.fittedvalues for statsmodels' discrete NegativeBinomial is
    # the LINEAR predictor (eta), not mu -- verified 2026-12-28 against
    # exog @ beta; mu comes from model.predict (link applied)
    mu = np.asarray(res.model.predict(res.params), dtype=float)
    alpha = float(res.params["alpha"])
    beta = np.asarray(res.params[names], dtype=float)

    # per-observation scores, NB2 log link: s_t = x_t * (y_t - mu_t)/(1 + alpha*mu_t)
    r = (y - mu) / (1.0 + alpha * mu)
    scores = exog * r[:, None]

    # check 1: total score at the MLE ~ 0 (relative to the score scale)
    total = scores.sum(axis=0)
    score_scale = float(np.abs(scores).sum(axis=0).mean()) or 1.0
    score_check = float(np.abs(total).max() / score_scale)

    # Fisher information for beta with alpha held fixed
    w = mu / (1.0 + alpha * mu)
    info = exog.T @ (exog * w[:, None])

    # cluster score sums
    sdf = pd.DataFrame(scores, columns=names)
    sdf["__c"] = cluster_mixed
    uc = sdf.groupby("__c", sort=True)[names].sum().to_numpy()
    g = uc.shape[0]

    # check 2: hand-rolled sandwich vs statsmodels cluster bse (within the
    # small-sample correction G/(G-1) * (N-1)/(N-K))
    res_cr = fit_cluster(d, cluster_mixed)
    meat = uc.T @ uc
    v_hand = np.linalg.solve(info, meat)
    v_hand = np.linalg.solve(info, v_hand)
    n, kk = len(y), k
    corr = (g / (g - 1.0)) * ((n - 1.0) / (n - kk))
    sm_bse = float(res_cr.bse["storm"])
    hand_bse = float(np.sqrt(v_hand[storm_idx, storm_idx] * corr))
    bse_ratio = hand_bse / sm_bse if sm_bse else float("nan")

    # wild draws
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, 2, size=(n_wild, g)) * 2 - 1
    u_star = draws @ uc  # (n_wild, k)
    beta_star = beta + np.linalg.solve(info, u_star.T).T
    b_star = beta_star[:, storm_idx]
    drop_star = 100.0 * (np.exp(b_star) - 1.0)
    ci = np.percentile(drop_star, [2.5, 97.5])
    p_lo = float((b_star <= 0.0).mean())
    p_hi = float((b_star >= 0.0).mean())
    p_two = round(min(1.0, 2.0 * min(p_lo, p_hi)), 4)
    inf = {
        "drop_pct": round(100.0 * (np.exp(float(beta[storm_idx])) - 1.0), 2),
        "drop_ci95": [round(float(ci[0]), 2), round(float(ci[1]), 2)],
        "p_value": p_two,
        "n_wild": n_wild,
        "n_clusters": int(g),
        "zone": "sig" if ci[0] > 0.0 or ci[1] < 0.0 else "ns",
    }
    checks = {
        "score_first_order_rel": round(score_check, 6),
        "sandwich_bse_ratio_vs_statsmodels": round(bse_ratio, 4),
    }
    return inf, checks


def run_one(
    d: pd.DataFrame,
    storm: np.ndarray,
    clusters: np.ndarray,
    n_wild: int,
    seed: int,
    ref: dict | None,
) -> dict:
    cluster_mixed, cluster_week = clusters[:, 0], clusters[:, 1]
    a = storm_inference(fit_cluster(d, cluster_mixed))
    c = storm_inference(fit_cluster(d, cluster_week))
    b, checks = wild_bootstrap(d, storm, cluster_mixed, n_wild, seed)
    out = {
        "N": int(len(d)),
        "N_storm": int(storm.sum()),
        "N_quiet": int((~storm).sum()),
        "A_mixed_episode_month": a,
        "B_wild_mixed": b,
        "C_week_all_rows": c,
        "checks": checks,
    }
    if ref is not None:
        out["sanity_vs_round3"] = {
            "ref_drop_pct": ref["adjusted_drop_pct"],
            "ref_ci95": ref["adjusted_drop_ci95"],
            "A_drop_pct": a["drop_pct"],
            "drop_abs_diff_pp": round(abs(a["drop_pct"] - ref["adjusted_drop_pct"]), 3),
            "ci_max_abs_diff_pp": round(
                max(
                    abs(a["drop_ci95"][0] - ref["adjusted_drop_ci95"][0]),
                    abs(a["drop_ci95"][1] - ref["adjusted_drop_ci95"][1]),
                ),
                3,
            ),
        }
    zones = {a["zone"], b["zone"], c["zone"]}
    out["zone_consistent"] = len(zones) == 1
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--n-wild", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    out_path = ROOT / "audit" / "R9_nb_sensitivity_2026-12-28.json"
    if args.dry_run:
        out_path = out_path.with_name(out_path.stem + ".dryrun.json")

    ref_all = json.loads(
        (ROOT / "results" / "round3_effect_sizes.json").read_text(encoding="utf-8")
    )

    result: dict = {
        "method": {
            "question": "audit 2026-12-28 MINOR-7 item 1: NB GLM mixed clustering "
            "(episode for storm, month for quiet) - sensitivity to the clustering scheme",
            "model": FORMULA + ", negative binomial (NB2, log link), alpha estimated",
            "variants": {
                "A": "mixed clusters (replication of the headline glm_adjusted)",
                "B": "wild cluster bootstrap, one-step CGM, Rademacher weights on "
                "cluster score sums, alpha fixed at the MLE",
                "C": "single clustering: ISO week for all rows",
            },
            "n_wild": args.n_wild,
            "seed": args.seed,
            "stop_rule": "zone (95% CI excludes zero) must agree across A/B/C for "
            "every cited result; otherwise STOP and report, do not update the paper",
            "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "script": "scripts/r9_nb_sensitivity.py",
            "script_sha256": sha256_file(Path(__file__).resolve()),
            "sha256_inputs": {
                "unified_parquet": sha256_file(ROOT / "data" / "processed" / "unified.parquet"),
                "round3_effect_sizes_json": sha256_file(
                    ROOT / "results" / "round3_effect_sizes.json"
                ),
            },
        },
        "training": {},
        "heldout": {},
        "stop_rule": {"triggered": False, "details": []},
    }

    for band in BANDS:
        m = load_epochs(band)
        d, storm, clusters = build_frame(m)
        ref = ref_all["training"][band].get("adjusted", {}).get("glm")
        result["training"][band] = run_one(d, storm, clusters, args.n_wild, args.seed, ref)

    for band in BANDS:
        path = ROOT / "results" / HELDOUT_PARQUET.format(band=band)
        if not path.exists():
            result["heldout"][band] = {"error": f"missing {path.name}"}
            continue
        h = pd.read_parquet(path)
        h = h.sort_values("hour").reset_index(drop=True)
        h["state"] = np.where(
            h["kp"] >= 5, "storm", np.where(h["kp"] < 3, "quiet", "other")
        ).astype(object)
        h["month"] = h["hour"].dt.strftime("%Y-%m")
        h["hod"] = h["hour"].dt.hour
        h["dow"] = h["hour"].dt.dayofweek
        try:
            d, storm, clusters = build_frame(h)
            ref = ref_all["heldout"][band].get("adjusted", {})
            if "error" in ref:
                ref = None
            result["heldout"][band] = run_one(d, storm, clusters, args.n_wild, args.seed, ref)
        except Exception as exc:  # noqa: BLE001 - mirror round3's guard
            result["heldout"][band] = {"error": str(exc)}

    for period in ("training", "heldout"):
        for band, entry in result[period].items():
            if "error" in entry:
                continue
            if not entry["zone_consistent"]:
                result["stop_rule"]["triggered"] = True
                result["stop_rule"]["details"].append(
                    f"{period}/{band}: zones A="
                    f"{entry['A_mixed_episode_month']['zone']} B="
                    f"{entry['B_wild_mixed']['zone']} C={entry['C_week_all_rows']['zone']}"
                )

    blob = json.dumps(result, indent=1, ensure_ascii=True, sort_keys=True)
    out_path.write_bytes(blob.encode("ascii") + b"\n")
    print(f"[OK] wrote {out_path}")
    if result["stop_rule"]["triggered"]:
        print("[STOP RULE TRIGGERED] zone disagreement:", result["stop_rule"]["details"])
    else:
        print("[OK] stop rule not triggered: zones agree across A/B/C everywhere")


if __name__ == "__main__":
    main()
