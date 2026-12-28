# R2b-ii: paper numbers under crossfit baseline + episode-level permutation

Generated: 2026-12-28T11:09:38+00:00
Script: `scripts/r2b_ii_paper_numbers.py` sha256 `e89d045598a23349...` (commit `24102ee`)
Artifact: `audit/R2b_ii_paper_numbers_2026-12-28.json` (generated with `--out results/r2b_ii_paper_numbers.json`, moved byte-identical here for audit-trail consistency with the R2/R2b artifacts; re-run reproduces identical content — deterministic seeds)
unified.parquet sha256: `2eeb6cbf7f572787...` (same input as R2/R2b)

Method (prereg `docs/R2B_PREREG.md`, session GO 2026-12-28 after the R2b-i-b
2x2 attribution in `audit/R2B_B_EPISODE_2026-12-28.md`):

- residualizer: cross-fitted quiet-only cell baseline
  (`crosscorr_lib/analysis/cell_baselines.py`, leave-one-month-out hour x dow
  shape from other months' QUIET epochs + own-month quiet level);
- permutation: episode-level (whole gap+episode units shuffled among fixed
  slots; `scripts/r2_null_calibration.py`, vectorized `805218b`);
- N_ITER=50000 (trend 20000), seed 42 (fresh `default_rng(seed)` per test),
  add-one p = (1 + #|null| >= |obs|) / (1 + n_iter);
- block-bootstrap loss CI: 2000 resamples, block 24, joint (value, mask)
  resampling (corrected convention, `ed9b7dd`);
- primary/pairwise basis = paper 1 (`perm_test_18mo_3band.py --norm-tx`:
  GOES flare-hour exclusion >= 1e-5 W/m2 -> 1325 h excluded; norm-tx value;
  Kp masks storm kp>=5 / quiet kp<3). Basis anchor verified:
  N=3920, storm=169, quiet=2738, 76 episodes — identical to
  `results/perm_test_18mo_3band_norm_tx.json`;
- trend basis = round3 (raw counts, no flare filter — the paper's trend
  claims cite `round3_episode_robustness`); method-only change vs round3
  (in-sample -> crossfit, block -> episode);
- Dst = original `perm_test_dst.py` construction (no flare filter, no
  norm-tx, Dst masks <-50 / >-20) + crossfit + episode. Documented
  difference: the original cell was month x hod without dow; the crossfit
  baseline uses hour x dow LOO shape + own-month quiet level;
- held-out = frozen Jan-Mar 2026 (paper Table 8) + extended Jan-Jun 2026
  (secondary), Kp masks, LOO over 3/6 held-out months (thin folds —
  documented limitation).

## Bug note (transparency; first-run artifact never committed)

The first R2b-ii run (script `647df66`) computed primary/pairwise on the
UNFILTERED basis: `band_frame` re-derived the WSPR frame from the raw window
and the flare-hour exclusion (computed in `load_paper_basis` for
`flare_info`) was never applied per band — silently N=4349/storm=198 instead
of the paper basis N=3920/storm=169. Detected via `drop_pct_raw` mismatch
(−26.1/−24.4/−32.0 vs paper −23.9/−22.5/−30.1; raw drop is basis-only and
method-independent). Fixed in `24102ee` (flare hours threaded into
`band_frame`; regression anchor N/N_storm/N_quiet in the e2e smoke test).
All numbers below are from the fixed run. The buggy first-run JSON was
overwritten and never committed.

## 1. Primary Kp (paper basis; crossfit + episode)

| Band | drop_raw (paper 1) | drop_cf_adj | delta_resid | p (episode) | loss CI95 |
|---|---|---|---|---|---|
| 20m | −23.9 % | −27.4 % | −29.828 | 2.00e-05 | [23.9, 34.9] |
| 40m | −22.5 % | −24.2 % | −35.139 | 2.00e-05 | [28.2, 41.8] |
| 15m | −30.1 % | −29.2 % | −12.483 | 2.00e-05 | [8.9, 15.2] |

`drop_raw` reproduces paper 1 exactly (basis check). `drop_cf_adj` =
100 * resid[storm].mean() / quiet_mean (round3 convention). p at the
add-one floor (1+0)/(1+50000) — honest under the conservative episode test
(type-I 0.031–0.036, R2b-i-b).

## 2. Pairwise Kp bins (9 tests; crossfit + episode)

| Band | Comparison | old delta / p (in-sample block) | new delta / p | sig old -> new |
|---|---|---|---|---|
| 20m | Kp 5-6 vs 6-7 | −7.115 / 6.23e-02 | −7.340 / 1.75e-01 | no -> no |
| 20m | Kp 6-7 vs 7+ | −10.580 / 5.61e-02 | −15.275 / 6.06e-02 | no -> no |
| 20m | Kp 5-6 vs 7+ | −17.695 / 2.12e-03 | −22.615 / 4.42e-03 | yes -> yes |
| 40m | Kp 5-6 vs 6-7 | −5.058 / 1.69e-01 | −5.543 / 3.39e-01 | no -> no |
| 40m | Kp 6-7 vs 7+ | −17.954 / 1.52e-03 | −25.917 / 3.60e-03 | yes -> yes |
| 40m | Kp 5-6 vs 7+ | −23.012 / 2.00e-04 | −31.460 / 3.60e-04 | yes -> yes |
| 15m | Kp 5-6 vs 6-7 | −3.220 / 1.45e-01 | −3.723 / 2.73e-01 | no -> no |
| 15m | Kp 6-7 vs 7+ | −3.212 / 2.90e-01 | −3.601 / 4.63e-01 | no -> no |
| 15m | Kp 5-6 vs 7+ | −6.433 / 3.81e-02 | −7.324 / 1.23e-01 | **yes -> no** |

Significant set 4/9 -> 3/9. Deltas grow (crossfit residuals, no absorption);
the 15m Kp gradient (5-6 vs 7+) no longer reaches significance. The 20m and
40m end-to-end gradients survive.

## 3. Trend (round3 basis; method-only change)

| Band | old block p (round3) | old ep p (round3) | new slope p (episode perm) | new ep-Spearman rho / p |
|---|---|---|---|---|
| 20m | 5.50e-04 | 3.64e-02 | 8.05e-03 | −0.326 / 1.26e-02 |
| 40m | 1.00e-04 | 6.38e-02 | 2.45e-03 | −0.183 / 1.68e-01 |
| 15m | 1.29e-02 | 4.20e-02 | 1.08e-01 | −0.296 / 2.48e-02 |

(58 episodes; ordinal slope on Kp scores 0/1/2 for bins 5-6/6-7/7+.)

Paper statement (main_marked.tex): "trend test is significant for 20 m and
15 m, but marginal for 40 m at the episode level (p = 0.064)". Under the
new episode-level Spearman: 20m 0.0126 (sig), 15m 0.0248 (sig), 40m 0.168
(NOT sig — the existing "not resolved at episode level" caveat strengthens
from marginal to non-significant). The two new trend statistics disagree at
40m (slope sig, Spearman not) and 15m (slope not, Spearman sig); the
paper's trend paragraph needs a revision pass in the paper-update step.

## 4. Dst (original construction; crossfit + episode)

| Band | R5 delta (in-sample block) | new delta | R5 p | new p |
|---|---|---|---|---|
| 20m | −25260.5 | −26772.4 | 2.00e-05 | 2.00e-05 |
| 40m | −17846.0 | −19120.3 | 2.00e-05 | 2.00e-05 |
| 15m | −6009.1 | −6273.9 | 2.00e-05 | 2.00e-05 |

Conclusions unchanged (all at the honest floor). Deltas in raw spot units
(no norm-tx by construction, as in `perm_test_dst.py`).

## 5. Held-out

Frozen Jan–Mar 2026 (paper Table 8):

| Band | old p_resid (in-sample block) | new p (crossfit + episode) | drop_raw |
|---|---|---|---|
| 20m | 2.00e-05 | 9.80e-04 | −26.73 % |
| 40m | 2.00e-04 | 6.00e-05 | −29.00 % |
| 15m | 8.00e-05 (disputed) | 1.20e-03 | −22.13 % |

All three bands remain significant under honest p; the disputed 15m
in-sample p is replaced. Extended Jan–Jun 2026 (secondary; N_storm=70,
33 episodes): 20m 3.60e-04, 40m 2.00e-05, 15m 2.33e-02 — all significant.

## 6. Discussion vs session expectations

Session expectations (2026-12-28, recorded before the run): effect sizes
larger (15m ~ −35–40 %, 20m ~ −26–30 %, 40m ~ −28–32 %), p may stay at the
2e-05 floor (honest, test conservative), held-out 15m likely significant.

- **p floor: confirmed.** All primary/held-out-frozen/extended/Dst p at
  (1+0)/(1+N) — honest under the conservative episode design.
- **Held-out 15m: confirmed** (p = 1.20e-03).
- **Effect sizes: NOT confirmed for 40m/15m.** drop_cf_adj = −27.4 / −24.2 /
  −29.2 % vs expected −26–30 / −28–32 / −35–40. Only 20m lands in range.
  The injection-based attenuation (0.70–0.80 in-sample, R2) did not
  materialize on real data: crossfit-adjusted drops are close to raw drops
  (+3.5 / +1.7 / −0.9 pp). Reading: the injected-delta attenuation measured
  in the calibration runs overstates how much the in-sample cell means
  absorb the REAL storm signal. Consequence for the paper: raw drops remain
  the headline effect sizes; crossfit-adjusted drops are reported as the
  calibrated secondary metric (no inflation of claims).

## 7. Verdict

Numbers finalizable for the paper-update step (paper numbers + Methods +
figures + `docs/AI_ASSISTANCE.md` sync). No prereg change: R2b-ii is a
paper-number re-run under the session-accepted method (crossfit + episode,
conservatism documented as limitation). Awaiting user GO on these numbers.

## Reproduction

```
python scripts/r2b_ii_paper_numbers.py --out audit/r2b_ii_paper_numbers_2026-12-28.json
```

(~10 min, CPU-only; 50000 perms primary/pairwise/Dst/held-out, 20000 trend,
2000 bootstrap per band.)
