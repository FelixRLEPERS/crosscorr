# R2 null-calibration report

Generated: 2026-12-28T09:00:41+00:00 | script sha256: ebc9797417d298ba...
unified.parquet sha256: 2eeb6cbf7f572787...
seed_base=42, null runs=1000, perm/run=1000, inj runs=100, perm/inj=500
rho per band (from ess_tau_int.json): 15m=0.8717, 20m=0.9064, 40m=0.8916
epochs=4349, cells=1008, occupancy=4.31

Prereg: docs/R2_PREREG.md (fallback declared before the run).

## Null metrics (N2 realistic; N1 in JSON)

| Band | Level | type-I a=.05 (resid) | KS p (resid) | type-I a=.05 (raw) | KS p (raw) |
|---|---|---|---|---|---|
| 15m | N2 | 0.092 | 0.000 | 0.072 | 0.018 |
| 20m | N2 | 0.081 | 0.000 | 0.077 | 0.000 |
| 40m | N2 | 0.073 | 0.138 | 0.062 | 0.084 |
| 15m | N1 | 0.088 | 0.000 | 0.072 | 0.002 |
| 20m | N1 | 0.089 | 0.000 | 0.087 | 0.000 |
| 40m | N1 | 0.089 | 0.000 | 0.086 | 0.001 |

## p-value histograms (N2, residual)

### 15m

```
[0.00,0.05)    92 ########################################
[0.05,0.10)    54 #######################
[0.10,0.15)    56 ########################
[0.15,0.20)    66 #############################
[0.20,0.25)    38 #################
[0.25,0.30)    57 #########################
[0.30,0.35)    45 ####################
[0.35,0.40)    50 ######################
[0.40,0.45)    50 ######################
[0.45,0.50)    45 ####################
[0.50,0.55)    37 ################
[0.55,0.60)    50 ######################
[0.60,0.65)    41 ##################
[0.65,0.70)    48 #####################
[0.70,0.75)    51 ######################
[0.75,0.80)    35 ###############
[0.80,0.85)    44 ###################
[0.85,0.90)    47 ####################
[0.90,0.95)    50 ######################
[0.95,1.00)    44 ###################
```

### 20m

```
[0.00,0.05)    81 ########################################
[0.05,0.10)    67 #################################
[0.10,0.15)    72 ####################################
[0.15,0.20)    46 #######################
[0.20,0.25)    56 ############################
[0.25,0.30)    51 #########################
[0.30,0.35)    59 #############################
[0.35,0.40)    55 ###########################
[0.40,0.45)    48 ########################
[0.45,0.50)    45 ######################
[0.50,0.55)    35 #################
[0.55,0.60)    45 ######################
[0.60,0.65)    40 ####################
[0.65,0.70)    40 ####################
[0.70,0.75)    47 #######################
[0.75,0.80)    37 ##################
[0.80,0.85)    47 #######################
[0.85,0.90)    38 ###################
[0.90,0.95)    36 ##################
[0.95,1.00)    55 ###########################
```

### 40m

```
[0.00,0.05)    73 ########################################
[0.05,0.10)    49 ###########################
[0.10,0.15)    45 #########################
[0.15,0.20)    54 ##############################
[0.20,0.25)    47 ##########################
[0.25,0.30)    56 ###############################
[0.30,0.35)    50 ###########################
[0.35,0.40)    60 #################################
[0.40,0.45)    47 ##########################
[0.45,0.50)    43 ########################
[0.50,0.55)    43 ########################
[0.55,0.60)    49 ###########################
[0.60,0.65)    36 ####################
[0.65,0.70)    54 ##############################
[0.70,0.75)    49 ###########################
[0.75,0.80)    44 ########################
[0.80,0.85)    42 #######################
[0.85,0.90)    49 ###########################
[0.90,0.95)    58 ################################
[0.95,1.00)    52 ############################
```

## Injection (N2 level)

| Band | delta_true % | delta_hat % | attenuation | power | CI coverage | p median |
|---|---|---|---|---|---|---|
| 15m | -30.1 | -21.2 | 0.705 | 0.68 | 0.00 | 1.40e-02 |
| 20m | -22.5 | -18.1 | 0.803 | 0.96 | 0.00 | 2.00e-03 |
| 40m | -23.9 | -18.8 | 0.786 | 1.00 | 0.00 | 2.00e-03 |

## Verdict

**FAIL** | fallback: cross_fitted_cell_baseline (prereg rule 2, fired
mechanically: type-I(resid, N2) > 0.07 in 15m/20m)

Stopping-rule flags:
- STOP: KS p < 0.01 -> non-uniform, investigate (investigated below)
- STOP: injection power < 0.80 -> underpowered, R4 deferred (15m power 0.68)

Note: CI coverage = 0.00 in all bands — the block-bootstrap 95% CI never
covered the injected delta. Consistent with systematic attenuation
(delta_hat 0.70-0.80 of delta_true) plus underdispersed CI: in-sample
cell-mean residualization absorbs part of the storm-concentrated effect,
so both the point estimate and the CI are biased. This is precisely the
failure mode the cross-fitted baseline is meant to remove.

## Diagnosis (stopping rule: KS p < 0.01)

Isolation experiment, 300 runs x 300 perms, band 15m (rho=0.872), add-one p:

| Variant | Y generator | Masks | type-I a=.05 | type-I a=.10 | KS p |
|---|---|---|---|---|---|
| A | iid normal | random (same proportions) | 0.043 | 0.100 | 0.140 |
| B | AR(1) | random | 0.050 | 0.100 | 0.322 |
| C | iid normal | real | 0.027 | 0.057 | 0.438 |
| D | AR(1) | real (= harness N1) | 0.080 | 0.163 | 0.037 |

Reading: the permutation machinery itself is sound (A uniform). Neither
ingredient alone inflates (B uniform, C conservative). The inflation is
the INTERACTION of AR(1) autocorrelation with the clustered real storm
mask (real storm: 382 epochs, 87 episodes, mean length 4.4 vs ~350
episodes for a random mask of the same size). Block permutation preserves
within-block correlation but reshuffles block-to-mask alignment; with
clustered masks the observed statistic's variance is not matched by the
permutation null, inflating small p. Not a harness bug — a genuine
property of block-permutation on this mask geometry, and the reason the
prereg fallback (cross-fitted cell baseline, which changes the residual
construction) is the pre-declared remedy rather than a post-hoc fix.

## Post-R2 action (per prereg section 13, FAIL branch)

1. Fallback ACTIVATED: primary metric switches to cross-fitted cell
   baseline (`crossfit_cell_baseline_drop_pct`).
2. R2b: re-run primary/trend/pairwise on cross-fitted baseline; paper
   numbers change; audit notified via this report.
3. R4 deferred until R2b complete.
4. No Methods paragraph is added for this run (the draft-paragraph slot
   is intentionally left empty: the PASS-branch text does not apply).

## Correction note (appended 2026-12-28, post-R2b; report body NOT rewritten)

Harness bug found while preparing R2b: `block_bootstrap_ci` in
`scripts/r2_null_calibration.py` resampled data blocks but kept the
storm/quiet masks at fixed positions, so the bootstrap distribution of the
storm-quiet difference was centered at ~0 by construction and the CI never
covered the true effect. **The CI coverage 0.00 reported in this document is
a harness artifact, not a pipeline property.** Fixed in commit `ed9b7dd`
(joint (value, mask) block resampling, mirroring
`scripts/round3_effect_sizes.py::block_bootstrap_loss` and
`scripts/abs_loss_ratio_ci.py`; regression test
`test_block_bootstrap_ci_centered_on_observed`). The paper CIs were never
affected - they always resampled values and masks jointly.

Determinism verified: R2 in-sample re-run with the fixed CI (same seed 42,
same params) reproduces every reported number bit-identically: type-I
0.092/0.081/0.073, KS p 4.19e-05/1.47e-07/0.1379, power 0.68/0.96/1.00,
attenuation 0.705/0.803/0.786. Only ci_lo/ci_hi change.

Corrected coverage (in-sample, fixed CI): 0.79 / 0.79 / 0.63 (15m/20m/40m)
- below nominal 0.95, consistent with the measured attenuation 0.70-0.80,
but far from the buggy 0.00.

The FAIL verdict and the fallback activation (rule 2) are UNCHANGED: they
are driven by type-I inflation and KS non-uniformity, which come from the
permutation test - a correctly-centered null by design and untouched by the
CI fix.
