# R2b Preregistration — cross-fitted pipeline calibration + escalation

**Declared:** 2026-12-28, BEFORE any R2b-i run (pre-registration requirement;
R2 FAIL activated fallback rule 2 of `docs/R2_PREREG.md` mechanically).
**Branch:** `fix/dst-parser`. **Task:** MAJOR-3 follow-up: calibrate the
cross-fitted quiet-only pipeline; if it also fails, escalate per rules below.

## What changes vs R2 (single variable)

Residualization only: in-sample cell-mean (month x 3h-slot x dow, ALL
epochs) -> `crosscorr_lib/analysis/cell_baselines.py::
crossfit_quiet_cell_residuals` (leave-one-month-out hour x dow shape from
other months' QUIET epochs + own-month quiet level; committed `0c3aecc`,
equivalence with `scripts/round3_effect_sizes.py::crossfit_cell_baseline`
test-verified). Everything else identical to R2: same epoch grid (4349 real
Kp timestamps), same AR(1) null (rho from `results/ess_tau_int.json`), same
N1/N2 levels, same masks (storm = Kp>=5 | Dst<=-50; quiet = Kp<3 &
Dst>-20), same block permutation (24 epochs, Q0-fix, add-one), same
determinism (per-run seed = seed_base + r; injection + 1_000_000).

## Injection calibration change

R2 injected deltas matched the IN-SAMPLE headline (-30.1/-22.5/-23.9%).
R2b-i injects deltas matched to the CROSS-FITTED estimates
(`results/round3_effect_sizes.json`, training,
`crossfit_cell_baseline_drop_pct`): **15m -42.05%, 20m -33.86%,
40m -27.71%**. Rationale: after the fallback the "observed" effect size is
the cross-fitted one; power must be measured at the effect size the paper
will report.

## Acceptance criteria (frozen; same as R2 plus coverage)

| Metric | PASS | PROVISIONAL | FAIL |
|---|---|---|---|
| Type-I (residual, N2) alpha=0.05 | in [0.03, 0.07] | in [0.025, 0.09] | <0.025 or >0.09 |
| Type-I (raw) alpha=0.05 | in [0.03, 0.07] | — | >0.09 |
| KS uniformity p | > 0.05 | in [0.01, 0.05] | < 0.01 |
| Injection power (delta = crossfit estimate) | > 0.90 | in [0.80, 0.90] | < 0.80 |
| Attenuation delta_hat/delta_true | in [0.85, 1.15] | in [0.70, 1.30] | outside |
| CI coverage (block bootstrap 95%) | >= 0.85 | >= 0.70 | < 0.70 |

Verdict: PASS if all six PASS; FAIL if any FAIL; else PROVISIONAL.
Per-band; overall = worst across bands. N2 residual primary; N1 reported.

## Required diagnosis (stopping-rule carry-over)

Repeat the R2 A/B/C/D isolation (300 runs x 300 perms, band 15m) with the
cross-fitted residualizer. Key question: **does variant D (AR(1) + real
clustered masks) now land <= 0.07?** R2 measured D = 0.080 (A 0.043,
B 0.050, C 0.027). If D still > 0.07, cross-fitting does NOT close the
AR(1) x clustered-mask interaction and escalation applies.

## Escalation rule (preregistered, fires mechanically on R2b-i FAIL)

- **R2b-i-a: cross-fitted + longer blocks** (48 and 112 epochs). Longer
  blocks preserve more of the autocorrelation structure inside blocks;
  targets the AR(1) x mask interaction directly.
- **R2b-i-b: episode-level permutation** (shuffle whole storm episodes /
  contiguous episode groups instead of fixed 24-epoch blocks) if R2b-i-a
  fails. Changes the null construction; matched to clustered mask geometry.
- **R2b-i-c: NB GLM as primary** (audit R9 construction; permutation demoted
  to sensitivity) if R2b-i-a and R2b-i-b both fail.

Escalation steps are run ONE AT A TIME, each with its own mini-report; no
skipping ahead. If any step PASSes all six criteria, that construction
becomes the R2b-ii primary and later steps are not run.

## Stopping rules

- STOP if type-I(resid, N2) > 0.10 in any band -> escalation R2b-i-a.
- STOP if KS p < 0.01 -> investigate before proceeding (diagnosis mandatory).
- STOP if injection power < 0.80 -> report; R2b-ii deferred.
- INVESTIGATE if attenuation outside [0.70, 1.30] or coverage < 0.70.

## Outputs

- `audit/R2b_null_calibration_2026-12-28.json` (+ `_MD` report alongside)
- Harness: `scripts/r2_null_calibration.py` extended with
  `--residualizer {insample,crossfit}`, `--inj-pcts`, `--diagnostics`,
  coverage zone (R2 artifacts remain valid: they keep their own
  script_sha256 and were produced with the committed R2 defaults).

## Post-R2b-i action

- PASS: proceed to R2b-ii (primary/trend/pairwise/Dst/held-out re-run on
  cross-fitted baseline; paper numbers change then, not before).
- FAIL: escalation ladder above. R4 stays deferred until a PASS.
- Paper untouched until R2b-ii. Ghost G3 stays PROVISIONAL until R2b-i PASS.
