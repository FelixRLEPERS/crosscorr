# R2 null-calibration report

Generated: 2026-12-28T09:55:05+00:00 | script sha256: 44f7203e8e2e0668...
unified.parquet sha256: 2eeb6cbf7f572787...
seed_base=42, null runs=1000, perm/run=1000, inj runs=100, perm/inj=500
rho per band (from ess_tau_int.json): 15m=0.8717, 20m=0.9064, 40m=0.8916
epochs=4349, cells=1008, occupancy=4.31

Residualizer: **crossfit** | prereg: docs/R2B_PREREG.md (declared before the run)

## Null metrics (N2 realistic; N1 in JSON)

| Band | Level | type-I a=.05 (resid) | KS p (resid) | type-I a=.05 (raw) | KS p (raw) |
|---|---|---|---|---|---|
| 15m | N2 | 0.095 | 0.000 | 0.072 | 0.018 |
| 20m | N2 | 0.092 | 0.000 | 0.077 | 0.000 |
| 40m | N2 | 0.092 | 0.000 | 0.062 | 0.084 |
| 15m | N1 | 0.100 | 0.000 | 0.072 | 0.002 |
| 20m | N1 | 0.117 | 0.000 | 0.087 | 0.000 |
| 40m | N1 | 0.095 | 0.000 | 0.086 | 0.001 |

## p-value histograms (N2, residual)

### 15m

```
[0.00,0.05)    95 ########################################
[0.05,0.10)    68 #############################
[0.10,0.15)    56 ########################
[0.15,0.20)    56 ########################
[0.20,0.25)    53 ######################
[0.25,0.30)    51 #####################
[0.30,0.35)    51 #####################
[0.35,0.40)    45 ###################
[0.40,0.45)    46 ###################
[0.45,0.50)    33 ##############
[0.50,0.55)    43 ##################
[0.55,0.60)    46 ###################
[0.60,0.65)    43 ##################
[0.65,0.70)    40 #################
[0.70,0.75)    47 ####################
[0.75,0.80)    50 #####################
[0.80,0.85)    53 ######################
[0.85,0.90)    45 ###################
[0.90,0.95)    46 ###################
[0.95,1.00)    33 ##############
```

### 20m

```
[0.00,0.05)    92 ########################################
[0.05,0.10)    74 ################################
[0.10,0.15)    79 ##################################
[0.15,0.20)    51 ######################
[0.20,0.25)    59 ##########################
[0.25,0.30)    36 ################
[0.30,0.35)    65 ############################
[0.35,0.40)    51 ######################
[0.40,0.45)    54 #######################
[0.45,0.50)    37 ################
[0.50,0.55)    40 #################
[0.55,0.60)    52 #######################
[0.60,0.65)    43 ###################
[0.65,0.70)    37 ################
[0.70,0.75)    35 ###############
[0.75,0.80)    43 ###################
[0.80,0.85)    36 ################
[0.85,0.90)    37 ################
[0.90,0.95)    41 ##################
[0.95,1.00)    38 #################
```

### 40m

```
[0.00,0.05)    92 ########################################
[0.05,0.10)    58 #########################
[0.10,0.15)    49 #####################
[0.15,0.20)    54 #######################
[0.20,0.25)    58 #########################
[0.25,0.30)    45 ####################
[0.30,0.35)    43 ###################
[0.35,0.40)    45 ####################
[0.40,0.45)    48 #####################
[0.45,0.50)    47 ####################
[0.50,0.55)    52 #######################
[0.55,0.60)    52 #######################
[0.60,0.65)    48 #####################
[0.65,0.70)    49 #####################
[0.70,0.75)    34 ###############
[0.75,0.80)    47 ####################
[0.80,0.85)    47 ####################
[0.85,0.90)    45 ####################
[0.90,0.95)    43 ###################
[0.95,1.00)    44 ###################
```

## Injection (N2 level)

| Band | delta_true % | delta_hat % | attenuation | power | CI coverage | p median |
|---|---|---|---|---|---|---|
| 15m | -42.0 | -38.6 | 0.919 | 0.95 | 0.91 | 2.00e-03 |
| 20m | -33.9 | -34.2 | 1.011 | 1.00 | 0.91 | 2.00e-03 |
| 40m | -27.7 | -28.3 | 1.021 | 1.00 | 0.94 | 2.00e-03 |

## Verdict

**FAIL** | fallback: not activated

Escalation next (prereg docs/R2B_PREREG.md): R2b-i-a (crossfit + longer blocks 48/112)

Stopping-rule flags:
- STOP: KS p < 0.01 -> non-uniform, investigate

## Diagnostics (A/B/C/D isolation, band 15m)

| Variant | type-I a=.05 | type-I a=.10 | KS p |
|---|---|---|---|
| A_iid_random | 0.060 | 0.103 | 0.289 |
| B_ar1_random | 0.050 | 0.097 | 0.063 |
| C_iid_real | 0.040 | 0.100 | 0.293 |
| D_ar1_real | 0.097 | 0.180 | 0.000 |
| D_raw | 0.080 | 0.163 | 0.037 |

## Draft Methods paragraph

(intentionally empty: non-PASS verdict — the PASS-branch text does
not apply; see Verdict and the prereg escalation ladder)

## Post-run note (2026-12-28)

This report was regenerated after harness fix `ed9b7dd` (block-bootstrap CI
was centered at ~0 due to mask/value decoupling - see the correction note in
`R2_NULL_CALIBRATION_2026-12-28.md`). Coverage numbers above (0.91/0.91/0.94)
use the fixed joint (value, mask) resampling. All other metrics are
bit-identical to the first R2b-i run of the same day (type-I 0.095/0.092/0.092,
diag D_ar1_real 0.097, D_raw 0.080) - determinism of the harness confirmed.
Verdict FAIL stands (type-I/KS driven; coverage criterion now valid: passes
at 0.91-0.94 vs required 0.85).

Escalation step R2b-i-a (prereg: crossfit + longer blocks) executed:

| Run | type-I 15m/20m/40m | KS p max | verdict | artifact |
|---|---|---|---|---|
| crossfit block 48 | 0.091 / 0.096 / 0.083 | <0.0001 | FAIL | `R2b_a_block48_2026-12-28.json` |
| crossfit block 112 | 0.077 / 0.082 / 0.077 | 0.0006 | FAIL | `R2b_a_block112_2026-12-28.json` |

Longer blocks reduce type-I monotonically but do NOT calibrate it: typical
storm episodes (~13 h) are shorter than even the 112-epoch (336 h) block, so
block shuffling preserves within-block clustering at every block size tried.
Next escalation per prereg section 6: **R2b-i-b (episode-level permutation)**.
