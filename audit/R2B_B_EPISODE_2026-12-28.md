# R2 null-calibration report

Generated: 2026-12-28T10:25:37+00:00 | script sha256: 8a7625aaa835e8f1...
unified.parquet sha256: 2eeb6cbf7f572787...
seed_base=42, null runs=1000, perm/run=1000, inj runs=100, perm/inj=500
rho per band (from ess_tau_int.json): 15m=0.8717, 20m=0.9064, 40m=0.8916
epochs=4349, cells=1008, occupancy=4.31

Residualizer: **crossfit** | perm design: **episode** | prereg: docs/R2B_PREREG.md (declared before the run)

## Null metrics (N2 realistic; N1 in JSON)

| Band | Level | type-I a=.05 (resid) | KS p (resid) | type-I a=.05 (raw) | KS p (raw) |
|---|---|---|---|---|---|
| 15m | N2 | 0.031 | 0.000 | 0.026 | 0.000 |
| 20m | N2 | 0.031 | 0.004 | 0.031 | 0.000 |
| 40m | N2 | 0.036 | 0.012 | 0.025 | 0.000 |
| 15m | N1 | 0.039 | 0.001 | 0.032 | 0.000 |
| 20m | N1 | 0.041 | 0.014 | 0.031 | 0.001 |
| 40m | N1 | 0.043 | 0.009 | 0.034 | 0.000 |

## p-value histograms (N2, residual)

### 15m

```
[0.00,0.05)    31 ##################
[0.05,0.10)    39 #######################
[0.10,0.15)    34 ####################
[0.15,0.20)    52 ##############################
[0.20,0.25)    45 ##########################
[0.25,0.30)    48 ############################
[0.30,0.35)    41 ########################
[0.35,0.40)    48 ############################
[0.40,0.45)    54 ###############################
[0.45,0.50)    52 ##############################
[0.50,0.55)    50 #############################
[0.55,0.60)    42 ########################
[0.60,0.65)    49 ############################
[0.65,0.70)    54 ###############################
[0.70,0.75)    64 #####################################
[0.75,0.80)    63 #####################################
[0.80,0.85)    56 ################################
[0.85,0.90)    45 ##########################
[0.90,0.95)    69 ########################################
[0.95,1.00)    64 #####################################
```

### 20m

```
[0.00,0.05)    31 #####################
[0.05,0.10)    44 ##############################
[0.10,0.15)    43 #############################
[0.15,0.20)    52 ###################################
[0.20,0.25)    50 ##################################
[0.25,0.30)    31 #####################
[0.30,0.35)    48 #################################
[0.35,0.40)    48 #################################
[0.40,0.45)    59 ########################################
[0.45,0.50)    58 #######################################
[0.50,0.55)    52 ###################################
[0.55,0.60)    54 #####################################
[0.60,0.65)    51 ###################################
[0.65,0.70)    59 ########################################
[0.70,0.75)    50 ##################################
[0.75,0.80)    54 #####################################
[0.80,0.85)    52 ###################################
[0.85,0.90)    54 #####################################
[0.90,0.95)    55 #####################################
[0.95,1.00)    55 #####################################
```

### 40m

```
[0.00,0.05)    36 ########################
[0.05,0.10)    44 #############################
[0.10,0.15)    43 #############################
[0.15,0.20)    55 #####################################
[0.20,0.25)    42 ############################
[0.25,0.30)    51 ##################################
[0.30,0.35)    41 ###########################
[0.35,0.40)    48 ################################
[0.40,0.45)    50 #################################
[0.45,0.50)    52 ###################################
[0.50,0.55)    45 ##############################
[0.55,0.60)    43 #############################
[0.60,0.65)    59 #######################################
[0.65,0.70)    60 ########################################
[0.70,0.75)    56 #####################################
[0.75,0.80)    59 #######################################
[0.80,0.85)    54 ####################################
[0.85,0.90)    54 ####################################
[0.90,0.95)    52 ###################################
[0.95,1.00)    56 #####################################
```

## Injection (N2 level)

| Band | delta_true % | delta_hat % | attenuation | power | CI coverage | p median |
|---|---|---|---|---|---|---|
| 15m | -42.0 | -38.7 | 0.920 | 0.88 | 0.90 | 3.99e-03 |
| 20m | -33.9 | -34.1 | 1.008 | 1.00 | 0.89 | 2.00e-03 |
| 40m | -27.7 | -27.6 | 0.994 | 1.00 | 0.91 | 2.00e-03 |

## Verdict

**FAIL** | fallback: not activated

Escalation next (prereg docs/R2B_PREREG.md): R2b-i-c (NB GLM as primary)

Stopping-rule flags:
- STOP: KS p < 0.01 -> non-uniform, investigate

## Diagnostics (A/B/C/D isolation, band 15m)

| Variant | type-I a=.05 | type-I a=.10 | KS p |
|---|---|---|---|
| A_iid_random | 0.063 | 0.113 | 0.289 |
| B_ar1_random | 0.043 | 0.093 | 0.045 |
| C_iid_real | 0.000 | 0.007 | 0.000 |
| D_ar1_real | 0.040 | 0.073 | 0.187 |
| D_raw | 0.033 | 0.060 | 0.065 |

## Draft Methods paragraph

(intentionally empty: non-PASS verdict — the PASS-branch text does
not apply; see Verdict and the prereg escalation ladder)

## 2x2 attribution (post-run, 2026-12-28)

Four arms, all seed 42, 1000x1000 null + 100x500 injection, inj-pcts
0.4205/0.3386/0.2771 (crossfit training drops, R2B_PREREG.md):

| Design | Residualizer | type-I 15m/20m/40m (N2 resid) | KS p 15m | atten 15m/20m/40m | cov 15m/20m/40m | power 15m | verdict |
|---|---|---|---|---|---|---|---|
| block | insample | 0.092/0.081/0.073 | ~0 | 0.705/0.803/0.786 | 0.79/0.79/0.63 | 0.68 | FAIL (R2) |
| block | crossfit | 0.095/0.092/0.092 | ~0 | 0.919/1.011/1.021 | 0.91/0.91/0.94 | 0.95 | FAIL (R2b-i) |
| episode | crossfit (this run) | 0.031/0.031/0.036 | 0.000 | 0.920/1.008/0.994 | 0.90/0.89/0.91 | 0.88 | FAIL (KS, conservative) |
| episode | insample | 0.032/0.030/0.033 | 0.003 | 0.726/0.790/0.782 | 0.70/0.60/0.56 | 0.86 | FAIL (KS, conservative) |

Attribution:

1. **Type-I inflation is fixed by the episode permutation design,
   independently of the residualizer** (0.092-0.095 -> 0.030-0.036 in BOTH
   episode arms; block arms both FAIL). The C_iid_real signature (type-I
   0.000, KS 0.000 over 300 runs) is IDENTICAL in both episode arms -> the
   residual conservatism is a property of the shuffle (length-matching
   truncate/tile-pad across heterogeneous unit durations inflates null
   variance), not of the residualization.
2. **Quantile signature: null too wide, not signal destroyed.** Lower
   hemisphere of the p-distribution shifted right (median 0.53-0.57 vs 0.50;
   5th pct 0.068-0.089 vs 0.05), upper tail near-uniform (0.75/0.95/0.999
   pct ~ 0.77/0.95/0.999). p-values stochastically dominate uniform ->
   conservative (reported p would be LARGER, significance claims stronger),
   anti-conservative leakage impossible.
3. **Attenuation fix is the crossfit residualizer**: 0.92-1.01 (crossfit)
   vs 0.73-0.79 (insample, ~= R2's 0.70-0.80). In-sample cell means absorb
   part of the injected storm drop; crossfit quiet-only baseline does not.
4. **Coverage**: crossfit 0.89-0.91 (PASS, bar 0.85); insample 0.56-0.70
   (reported, not gated for insample runs; lower than R2's because the
   injected crossfit-scale deltas are larger and in-sample attenuates them).
5. Both episode arms FAIL KS uniformity on the CONSERVATIVE side; stopping
   rule "KS p < 0.01 -> investigate" fired in both. Session decision
   2026-12-28: accept conservatism as a documented limitation, do NOT
   escalate to R2b-i-c (NB GLM) as primary; R2b-ii (paper-number re-run)
   to use crossfit baseline + episode-level permutation. D_ar1_real stays
   well-calibrated in both arms (0.040/KS 0.187 crossfit; 0.047/KS 0.465
   insample).
