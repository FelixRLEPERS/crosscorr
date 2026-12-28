# R2 Preregistration — null-calibration fallback rule

**Declared:** 2026-12-28, BEFORE any R2 run (pre-registration requirement —
declaring the fallback after seeing results would be post-hoc).
**Branch:** `fix/dst-parser`. **Task:** MAJOR-3 (external audit 2026-12-28):
type-I error of the residual permutation test is not proven; symptom:
held-out 15m raw p=0.258 vs residual p=8e-5.

## Design (frozen)

- Null generator: AR(1) innovations, ρ_b = (τ_b−1)/(τ_b+1) with τ_b read from
  `results/ess_tau_int.json` (authoritative; NOTE: the payload's illustrative
  τ values for 20m/40m were transposed relative to the JSON — the JSON governs:
  15m τ=14.59, 20m τ=20.38, 40m τ=17.45). T=4349 real Kp epochs, burn-in 100.
- Two null levels: N1 (idealized, μ_c=0), N2 (realistic, μ_c bootstrapped from
  the empirical real cell-mean distribution — NOT the real means themselves,
  which contain storm signal).
- Pipeline under test: in-sample cell-mean residualization (month × 3h-slot ×
  dow, 1008 cells) → block permutation (24 epochs = 72 h, Q0-fix: obs on the
  trimmed series, add-one p). Storm mask = (Kp ≥ 5) ∪ (Dst ≤ −50); quiet mask
  = (Kp < 3) ∩ (Dst > −20); unsettled excluded (implementation decision,
  consistent with project conventions R5/headline).
- Injection: Y_inj = Y_null − δ_b·1{storm(t)}, δ_b = pct_b × μ_data_b
  (real per-band epoch mean; N1 has ≈0 mean so scaling by mean(Y_null) would
  nullify the injection — implementation decision). pct: 15m 0.301, 20m 0.225,
  40m 0.239 (observed headline). 100 runs × 500 perm. Injection on N2 level.
- 1000 null runs × 1000 perm; per-run seed = seed_base + r (injection:
  seed_base + 1000000 + r). Bit-identical reruns required.

## Acceptance criteria (frozen)

| Metric | PASS | PROVISIONAL | FAIL |
|---|---|---|---|
| Type-I (residual) α=0.05 | ∈ [0.03, 0.07] | ∈ [0.025, 0.09] | <0.025 or >0.09 |
| Type-I (raw) α=0.05 | ∈ [0.03, 0.07] | — | >0.09 |
| KS uniformity p | > 0.05 | ∈ [0.01, 0.05] | < 0.01 |
| Injection power (δ = observed) | > 0.90 | ∈ [0.80, 0.90] | < 0.80 |
| Attenuation δ̂/δ_true | ∈ [0.85, 1.15] | ∈ [0.70, 1.30] | outside |

Verdict: PASS if all five PASS; FAIL if any FAIL; else PROVISIONAL.
Per-band metrics; overall = worst across bands (residual level; N2 primary,
N1 reported).

## Fallback rule (preregistered 2026-12-28, before R2 run)

1. **Type-I(resid) ∈ [0.03, 0.07] AND KS p > 0.05** → PAPER STANDS.
   Residual pipeline correctly calibrated. Add one Methods paragraph
   (calibration sentence). Held-out 15m residual p=8e-5 is genuine; raw
   p=0.258 legitimately misses the weak signal. R4 proceeds on current metric.
2. **Type-I(resid) > 0.07 (inflated)** → FALLBACK ACTIVATED: switch primary
   metric to cross-fitted cell baseline (`crossfit_cell_baseline_drop_pct`);
   re-run primary/trend/pairwise on cross-fitted baseline (R2b); paper numbers
   change; notify audit; R4 runs on cross-fitted. Expected: type-I drops into
   [0.03, 0.07].
3. **Type-I(resid) < 0.03 (conservative)** → paper stands; add note "pipeline
   is conservative under null; true effect may be larger than reported"; no
   fallback.
4. **Type-I(raw) > 0.09** → raw pipeline also inflated → investigate before
   R4; paper raw sensitivity numbers suspect.
5. **Attenuation ∉ [0.70, 1.30]** → flag as bias; report in paper Methods as
   limitation; R4 proceeds with "attenuated estimate; true effect may be
   X% larger".

The rule fires MECHANICALLY after the R2 report. No post-hoc renegotiation.

## Stopping rules

- STOP if type-I > 0.10 → fallback activated (rule 2), notify audit.
- STOP if KS p < 0.01 → clearly non-uniform; investigate before proceeding.
- STOP if injection power < 0.80 → pipeline underpowered; report, R4 deferred.
- INVESTIGATE if attenuation ∉ [0.70, 1.30] → bias, report in Methods.

## Outputs

- `audit/R2_null_calibration_2026-12-28.json` (schema per payload §7)
- `audit/R2_NULL_CALIBRATION_2026-12-28.md` (report per payload §8)
- Script: `scripts/r2_null_calibration.py` (tracked, CLI, deterministic).
