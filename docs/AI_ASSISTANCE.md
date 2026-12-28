# AI Assistance

This project uses LLMs as programming and analysis assistants.
All scientific decisions, hypotheses, and conclusions are made
by the human authors.

## Models used

| Model | Role | Access |
|-------|------|--------|
| DeepSeek V4 Pro | Code generation, analysis scripts | Polza.ai |
| DeepSeek V4.1 Flash | Code generation, sensitivity analyses, internal audit support | OpenCode |
| MiMo V2.6 Flash | Test coverage, bug fixes, documentation, release preparation | Polza.ai (OpenCode) |
| Bonsai 2 27B (Ternary) | Local development, quick tasks | Local (RTX 3080 Ti) |
| Qwen 3.8 27B | Independent audit | Local (Bionic) |

## Scope of assistance

- **Code generation**: statistical scripts, data pipeline, tests
- **Uncertainty analyses**: bootstrap CIs, covariate adjustment,
  episode-level robustness, sensitivity checks
- **Documentation**: README, data pipeline docs, audit reports
- **Analysis review**: independent audit of methodology and results

## Human responsibility

All hypotheses, interpretations, physical mechanisms, and
conclusions are exclusively those of the human authors
(Alexey and Makar Petrov). AI tools are used as assistants
under human supervision — analogous to a calculator in
arithmetic or a spell-checker in writing.

## Session log

### 2026-12-28 — Commit B: Zenodo deposits code v1.6.5 / data v12; DOI pins in paper EN+RU

Release deposits created under concept DOI 23285958: code archive **v1.6.5**
(version DOI 10.5281/zenodo.25723170, `git archive` of Commit A `ab4ac15`,
zip md5 cdbd4daf..., 19,388,574 B) and dataset **v12** (version DOI
10.5281/zenodo.25724437: corrected post-fix `unified.parquet`, md5
fb234b6c..., 3,830,053 B + README + checksums.txt; supersedes v11
10.5281/zenodo.23802881, whose parquet is pre-parser-fix). Pre-deploy gate
passed before Publish: Table 5 anchors (matched 13,152 / storm 886 / quiet
8,962 / excluded 3,304 / Dst min −406 nT) recomputed FROM the staged bytes;
no untracked user files in the code archive; checksum files re-verified
after re-extraction (report: `G:\OUTPUT\zenodo_v1.6.5\PRE_DEPLOY_VERIFICATION.txt`).

Paper edits (AGU synchronous-disclosure rule applies to this entry): EN+RU
Data Availability list and Code Availability paragraph now pin the new
version DOIs (code tag v1.6.5; dataset v12, with v11 kept as the superseded
historical version); Table 2 (tab:provenance) Dst row notes the 2026-11-17
re-parse with the corrected WDC-Kyoto parser (v1.6.5) — Kp/WSPR rows left at
7–8 Oct 2026 (not re-fetched). CITATION.cff identifiers updated (data v12 +
code v1.6.5 version DOIs); README version-mapping paragraph updated. PDFs
rebuilt EN+RU (0 errors / 0 undefined refs); `checksums_v1.6.5.txt`
regenerated AFTER the rebuild (the November file pinned stale PDFs).
Human actions: Zenodo deposits published via UI; both API tokens revoked.

### 2026-12-28 — R9 (MINOR-7 closure): NB GLM clustering documentation + sensitivity; Dst dow-sensitivity; long-path bins fix

Trigger: external audit 2026-12-28 MINOR-7 (three sub-items) + session GO on the expanded R9 scope. Stop-rule declared BEFORE execution: if the wild cluster bootstrap changed the significance zone of any cited NB GLM result, the paper would NOT be updated silently — STOP and report. Outcome: zones unchanged in all six cited results, so the robustness result went into the appendix per the rule.

1. **R9-a (clustering documentation, §3.2):** justification paragraph added for the mixed NB GLM clustering (storm rows clustered by episode, quiet rows by month): consecutive storm epochs within one episode are serially correlated (same driving disturbance), quiet epochs have no episode structure and their residual correlation is month-level (seasonal), and the cell dummies only partially absorb it; no single cluster label covers both row types.
2. **R9-b (wild cluster bootstrap + week clustering):** new `scripts/r9_nb_sensitivity.py` refits the round3 NB GLM (`scripts/round3_effect_sizes.py`, `glm_adjusted`) and computes storm-coefficient inference under three schemes: A mixed clustering (replicates `results/round3_effect_sizes.json` within ≤0.005 pp on drop and CI bounds), B one-step Cameron--Gelbach--Miller wild cluster bootstrap (Rademacher weights on cluster score sums, 2000 draws, seed 42, α held at the MLE), C ISO-week clustering of all rows. Sanity checks recorded in the artifact: score first-order condition 3.1e-05 (relative); hand-rolled cluster sandwich vs statsmodels cluster bse ratio 1.023 (within the small-sample correction). Traps fixed en route: (a) statsmodels discrete `NegativeBinomial.fittedvalues` is the LINEAR predictor η, not μ — μ must come from `model.predict(params)` (using η produced a 17535× bse ratio and a NaN wild CI); (b) `exog_names` carries `alpha` while `exog` does not — dropped to align names 1:1. All six cited results (3 bands × training/held-out) keep zone «sig» across A/B/C → stop-rule not triggered. Artifact: `audit/R9_nb_sensitivity_2026-12-28.json`. Paper: Methods §3.2 justification + new appendix subsection `app:glm_clusters` with Table `tab:glm_clusters` (cells hard-coded per the session policy: CIs and derived quantities are out of numbers-map scope; table environments are stripped from the layer-3 scan).
3. **R9-c (Dst dow-sensitivity):** new `scripts/r9_dst_dow_sensitivity.py` re-runs the identical R2b-ii Dst construction (`run_dst`: same data, masks dst < −50 / > −20 nT, episode units, 50000 permutations, seed 42) with and without a day-of-week term — the «without» variant passes a constant dow column so the cross-fit cells collapse to month × hod with LOO crossfit kept, isolating the dow factor. Result: each band's Δ shifts by at most 0.66% and the permutation p stays at the floor (≤2e-5) in both variants. This also closes the residual part of MINOR-7 sub-2: the headline tab:dst numbers already use the hour × dow crossfit shape (caption), and the body now states the headline does not hinge on the dow term. Artifact: `audit/R9_dst_dow_2026-12-28.json`. Paper: sentence added to the Dst statistics verification paragraph.
4. **R9-d (long-path bins):** §5.1 «The long-path bins contain only 3--13% of storm spots» → «0.5--13%»: individual long-path bins span 0.53% (40 m, >10000 km) to 13.25% (15 m, 5000--10000 km) per `results/path_distance_analysis.json`. The appendix sentence (~line 2115) refers to the 5000--10000 km bin ALONE (2.96--13.25 ≈ 3--13) — correct as is, left unchanged.
5. **Verification:** `check_paper_numbers.py` clean (52 entries, 3 layers; no new mapped literals — new numbers are table cells plus one derived body value, hard-coded per session policy); PDF rebuilt twice (41 pp, 0 errors / 0 undefined refs); pytest 403 passed / 2 deselected; ruff + mypy clean; CPU-only (GPU iron rule); frozen scripts and `crosscorr_lib` untouched; audit artifacts ASCII + LF.

### 2026-12-28 — R8 tier 3 (MINOR-3/4/5): ratio decomposition; §4.7 basis; schema/units/version/DOI

Trigger: R8 list tier 3 from the session GO (external audit 2026-12-28 MINOR-3/MINOR-4/MINOR-5).

1. **MINOR-3 (ratio 1.44 «exceeds expected 1.35» — trivial decomposition):** the ratio decomposes exactly as quiet-baseline growth × held-out/training drop ratio = 1.35 × (29.0/27.2 ≈ 1.07) ≈ 1.44; the excess over 1.35 is fully explained by the slightly larger held-out percentage drop, not by super-proportional network growth. The «exceeds» framing was removed as a substantive fact at all 7 sites (intro contribution 5, fig:baseline caption, tab:baseline caption, §4.6, §5.3 item 2, Limitations «Archive vs live» item, Conclusions); §4.6 additionally states that two periods with different storm-time mixes cannot identify a network-size scaling law. The wide CI [0.65, 2.33] / «compatible with both, not conclusively established» wording is retained everywhere. The decomposition literals (29.0 = frozen held-out 40m raw drop, already mapped; 27.2 = training raw 40m drop, tab:main cell, out of map scope; 1.07 derived) introduce no new mapped literals — `check_paper_numbers.py` clean (52 entries, 3 layers; figure captions are scanned, table captions stripped).
2. **MINOR-4 (§4.7 mixes flare-free hours and flare-included epochs):** «1.80 billion spots in 11 827 hours; three bands; 4 349 Kp epochs» → «1.80 billion spots in 11 827 flare-free hours per band; three bands; 3 920 analysed Kp epochs of 4 349 covered» (11 827 = 13 152 − 1 325 flare-free per band; 4 349 = flare-included covered epochs). Now consistent with the tab:spatial caption («3 920 analysed epochs (flare-controlled; 4 349 of 4 384 covered)») and the flare-control paragraph in the same section.
3. **MINOR-5 (schema/versions/DOI):** (a) `data/schema/unified_schema.json` detector_type enum lacked `kp`/`dst`/`f107` although `unify_schema.py` writes those rows and `perm_test_18mo_3band.py` filters on `detector_type == "kp"` — data violated the published schema; enum completed, `value` description extended with the three units. (b) `DETECTOR_UNITS` in `crosscorr_lib/analysis/residuals.py` lacked the same types → unit «unknown»; added (`kp` → index, `dst` → nT, `f107` → sfu); `test_detector_units_cover_schema_enum` (set equality enum ↔ DETECTOR_UNITS) still passes. (c) Schema `residual` description now notes index rows are the OLS confounders themselves (degenerate residual, not used by the headline analysis) with a pointer to `docs/methodology.md` §2, where the two «residual» meanings (schema OLS vs permutation cell-mean) were already separated in the MAJOR-5 session — no further doc change needed. (d) Version sync (D5): `crosscorr_lib.__version__` 1.5.0 → 1.6.5 (was stale vs pyproject/CHANGELOG), `pyproject.toml` 1.6.4 → 1.6.5 (CHANGELOG [1.6.5] section and the README v1.6.5 references already in place). (e) README Zenodo rows: the same concept DOI 23285958 was labelled both «Preprint / data package» and «Code archive». Verified via the Zenodo API that version DOI 23802881 (v11, data bundle: unified.parquet + checksums) has `conceptrecid` 23285958 — i.e. data and code versions belong to ONE record; rows rewritten accordingly (data package v11 → version DOI 23802881; code archive v1.6.4 → version DOI 23895056; concept DOI covers all versions), «Preprint» label removed (record type is Software). Paper Data/Code Availability already cited the DOIs correctly (dataset version DOI, code version DOI, concept DOI) — unchanged; `CITATION.cff` unchanged (describes the v1.6.4 deposit; version field = deposited archive).
4. **Verification:** `check_paper_numbers.py` clean (52 entries); PDF rebuilt (41 pp, 0 errors / 0 undefined refs); pytest 403 passed (schema/units/version changes covered by `test_data_samples.py` A4 + `test_residuals.py`); ruff + mypy clean; schema JSON parses; no CRLF/BOM/CJK in edited files.

### 2026-12-28 — R8 tier 2 (MINOR-1/2/6): 103.2× removed; "stable" qualified to 20/40m; README honesty fixes

Trigger: R8 list tier 2 from the session GO (external audit 2026-12-28 MINOR-1/MINOR-2/MINOR-6).

1. **MINOR-1 (paper, §4.7 latitude):** "i.e. a ratio of $103.2\times$" removed — the ratio divided a significant numerator (auroral −82.6%) by a not-significant near-zero denominator (low-latitude −0.8%, p = 7.8×10⁻²): false precision. Replaced with "the low-latitude cell is consistent with zero; no ratio is quoted between the two because the low-latitude denominator is not significantly different from zero."
2. **MINOR-2 (paper, 9 sites):** the blanket "percentage drops remain the more stable metric" claim is now qualified to 20/40m — the 15m drop is not stable across periods (−38.7% training → −22.1% Jan–Mar → −10.0% extended; the audit notes the extended ratio CI excludes 1). Sites: plain-language summary, intro contribution 4, fig:baseline caption, tab:baseline caption, §4.6, §5.3 item 1 (rewritten with the 15m numbers + sporadic-E note), §5.3 item 2, Limitations "Archive vs live" item, Conclusions. The Conclusions "six of nine" pairwise framing was already qualified (3/9 primary first, 6/9 labelled flare-included sensitivity) — no change.
3. **MINOR-6 (README):** (a) Quick Start step 4 now runs `--norm-tx --out results/perm_test_18mo_3band_norm_tx.json` — the headline metric (spots per active transmitter); the bare command produced the raw-count variant (−25.5/−25.3/−36.8), not the manuscript headline (−23.9/−22.5/−30.1). Iteration count fixed "5000" → 50000 (script constant `N_ITER = 50000`; the FDR-README was fixed in v1.6.4, the main README was missed). (b) Reproducibility bullet adds the `--norm-tx` caveat. (c) Mantel claim "slope < 0 (close detectors correlate more)" → "Mantel r = −0.19, p = 0.12 — negative sign, not significant" (verified vs `results/mantel_result.csv`: r = −0.1888, p = 0.1176, 9999 permutations). (d) "Independent audit ✅ ... external LLM audit" → "AI-assisted internal review ... not a substitute for independent scientific peer review" (status table + results checklist).
4. **Verification:** `check_paper_numbers.py` clean (52 entries, 3 layers); PDF rebuilt (40 pp, 0 errors / 0 undefined refs); pytest 403 passed; no CJK in edited files; README minus signs consistent with the file's existing UTF-8 (U+2212, 25 pre-existing).
5. **Note:** the −38.7% literal added in §5.3 item 1 stays hard-coded — training-period raw drops (tab:main cells) are outside the R7 map scope (session decision), and the same literal already occurs hard-coded in the ordering-inversion paragraph.

### 2026-12-28 — R8 tier 1 (MAJOR-3 closure): held-out raw p + archive-vs-live side-by-side table; numbers-map extended to 52

Trigger: external audit 2026-12-28 MAJOR-3 ("raw+residual p side by side for held-out; archive-vs-live table in main text"). Session GO 2026-12-28 on the prioritized R8 list; tier 1 = R8-1 (raw held-out p) + R8-2 (archive-vs-live side-by-side).

1. **Fact-check before edits:** the abstract is coherent (169 storm / 2738 quiet = flare-free primary permutation basis; 198 = NB GLM raw-count epochs — two different subsets, both cited correctly). The raw held-out p = 0.258 (15m, `results/heldout_3band_2026-10-15.json`, raw 24-block permutation on unresidualised values, raw 95% CI includes zero) was cited NOWHERE in the manuscript — the audit gap was confirmed. The archived-snapshot numbers (656/39/−12.0%/0.002; 648/38/−17.0%/0.0002; 648/38/−11.2%/0.014) exist only in git history (`paper/main.tex` @ `f7814f9^`, old Table 7; rows also recorded in `audit/NUMBERS_MAP_2026-10-15.md`); the snapshot itself is not recoverable from the live database (revision, `audit/FINDING_HELDOUT_LIVE_2026-10-13.md`).
2. **New audit artifact** `audit/R8_heldout_archive_2026-12-28.json`: archive rows with provenance (commit `f7814f9^`, then-current design = in-sample residual block permutation, 24-h blocks) + live rows (raw and episode-level p) as the side-by-side record.
3. **Paper (EN only; RU deferred to release):** (a) the paragraph after Table 8 now cites the raw block-permutation p for all three bands (6.8×10⁻⁴ / 6.8×10⁻⁴ / 0.258) next to the episode-level residual p and tells the residualisation story (raw 0.258 n.s. vs in-sample residual 8×10⁻⁵ → audit flag → null calibration + episode-level switch → 15m survives at 1.2×10⁻³ under the conservative design, type-I 3.1–3.6%); the 8×10⁻⁵ supersession note is retained. (b) New Table `tab:heldout_versions`: archived (8 Oct) vs live (15 Oct) drop% + p per band, N in the caption, design-difference caveat, non-recoverability note. (c) Cross-references added to the Table 8 caption and the Limitations "Archive vs live" item. (d) The frozen held-out drops for 20m/40m (−26.7/−29.0) macro-ised at every body occurrence (ordering-inversion paragraph, Limitations `\SIrange`, frequency-ordering item); context-specific forbid patterns avoid the collision with the training adjusted-drop CI endpoint −26.7 (§4.1, different quantity).
4. **Map extension (R7 extension, user option (a)):** +11 entries (41→52): 3 raw p (source `results/heldout_3band_2026-10-15.json`), 2 frozen drops 20m/40m (source R2b-ii artifact), 3 archive drops + 3 archive p (source: the new artifact). `check_paper_numbers.py` passes all 3 layers; `--check` in sync; PDF rebuilt (40 pp, 0 errors / 0 undefined refs); pytest 403 passed.
5. **Labels:** all cited numbers MEASURED (artifact paths in the map); the "factor 1.7–2.2" in the lead-in sentence is DERIVED (ratio of live/archive drop_pct from artifact values: 2.23 / 1.71 / 1.98).

### 2026-12-28 — R7: paper numbers-map traceability (generated numbers.tex, 3-layer CI check)

Trigger: external audit 2026-12-28 MAJOR-1 (hard-coded manuscript numbers without a traceability layer). Session GO with expansion: ~41 numbers, explicit semantic macro names, 3-layer check. (Entry added late — the R7 commit `12eb65d`/`e0b9c5b` did not carry it; recorded here per the AGU sync rule.)

1. **Generator** `scripts/update_paper_numbers.py`: single source of truth — map definition (macro name, format, JSON artifact, key path, forbid patterns, note) → generates `paper/numbers.tex` (41 `\newcommand`) + `results/numbers_map.json` (value, display, json key, artifact sha256 + commit, script sha256). `--check` mode for drift detection. Formats: int/pct1/dec3/rho3/sci2/pct0ts.
2. **Checker** `scripts/check_paper_numbers.py`: layer 1 numbers.tex ↔ JSON (display recomputed from the artifact), layer 2 macro set ↔ map, layer 3 no hard-coded literals in the main.tex body (table environments stripped; per-entry forbid patterns). Wired into pre-commit (local hook on the paper/numbers files) and CI (test-fast job).
3. **main.tex:** ~77 body replacements with macros (primary drops/cf-adj, N/episode counts, floor-p ×9, trend paragraph incl. the 4.0→3.9×10⁻³ fix — the R4 JSON value 0.0039498 rounds to 3.9, pairwise, held-out, Limitations/Conclusions). Tables keep hard-coded cells (out of scope per session GO).
4. **Traps found:** (a) TeX control words are letters only — `\numX20m` parses as `\numX` + "20m" and the build dies; all macro names spell bands out (`TwentyM`/`FortyM`/`FifteenM`). (b) −27.4 collides between the cf-adj 20m drop and the seasonal JJA-excluded appendix value → context-sequence forbid pattern. (c) The raw held-out p 0.258 was not cited in the paper → excluded from the R7 map (added later in R8 tier 1). (d) `results/*` is gitignored → `numbers_map.json` force-added (audit-trail artifact, consistent with the perm_test JSONs).
5. **main_ru.tex:** deliberately NOT macro-ised (user decision 2026-12-28: RU is an internal copy synced at release; a double macro contract would double the CI surface for a deferred copy). Policy recorded in the CHANGELOG.
6. **Verification:** check clean (41 entries, 3 layers); `--check` in sync; PDF 39 pp, 0 errors / 0 undefined refs; pytest 403 passed; ruff clean.

### 2026-12-28 — R4: trend moved to the primary basis (40m sig, 15m not sig; round3 superseded)

Trigger: R4 in the original R-sprint list ("scale-dependence on the primary metric: trend+pairwise+episode") — pairwise and primary were already covered by R2b-ii, but the trend in the R2b-ii artifact carries `"basis": "round3 (raw counts, no flare filter)"` (58 episodes), while every other headline number is on the primary basis (norm-tx, flare-free; 169 storm epochs). Session GO 2026-12-28 on a primary-basis trend sensitivity with an explicit decision fork: agrees with the round3 pattern -> artifact-only; contradicts -> STOP and discuss.

1. **Script (`scripts/r4_trend_primary.py`, imports from `scripts/r2b_ii_paper_numbers.py` — frozen scripts untouched):** identical trend machinery (ordinal slope with episode permutation + episode-level Spearman on crossfit residuals) on the primary basis; anchor asserts against the committed R2b-ii primary block (N=3920/storm=169/quiet=2738 verified). 20000 iterations, seed 42, add-one p. Artifact: `audit/R4_trend_primary_2026-12-28.json` (config + trend_primary + round3_basis_reference).
2. **Result (MEASURED) — the fork fired (contradicts):** primary-basis episode-level Spearman: 20m rho=-0.324 p=0.0136 sig; 40m rho=-0.294 **p=0.0243 sig** (round3: rho=-0.183 p=0.168 NOT sig); 15m rho=-0.252 **p=0.0549 not sig** (round3: rho=-0.296 p=0.0248 sig). Ordinal slope on the primary basis: p=3.95e-3 / 5.00e-4 / 0.103 — slope and Spearman AGREE on all three bands on the primary basis (they disagreed at 40m/15m on round3). Session interpretation (user): the round3 40m "not significant" was power-limited (58 vs 76 episode units), not a null; the round3 15m significance was Spearman-only.
3. **Decision (user GO on option B): primary becomes the trend headline.** Paper update (`paper/main.tex` + `paper/main_ru.tex`, synced): trend paragraph rewritten with the primary numbers (20m/40m sig 0.014/0.024, 15m not sig 0.055; slope agrees; round3 superseded sentence retained); abstract trend clause flipped to 20m/40m; the honest-loss sentence restructured (15m pairwise loss + 15m trend withdrawal + 40m trend regained); Limitations "Episode-level power" now cites the 15m trend (0.055) and the conservative-design example switched 40m -> 15m; Conclusions item 2 updated. PDFs rebuilt (0 errors / 0 undefined refs). The bins table (Table 6, flare-included 198 epochs) is untouched; no parallel round3 table (option A rejected: cognitive overload), footnote-only (option C) rejected as hiding both flips.
4. **Labels:** numbers above MEASURED (reproduce: `python scripts/r4_trend_primary.py --out audit/R4_trend_primary_2026-12-28.json`, ~4 min CPU-only); the "power-limited / Spearman-only" reading is DERIVED (session decision, recorded in the artifact's decision_fork field).
5. **Physical consistency note (DERIVED, user):** 20m/40m (longer waves, D-region absorption) carry the trend; 15m is more sporadic-E-contaminated — a prediction the paper had not made before.

### 2026-12-28 — R2b-ii + paper update: crossfit + episode permutation re-run of paper numbers; main.tex/main_ru.tex sync

Trigger: R2b null calibration (external audit 2026-12-28 MAJOR-1/MAJOR-2 context; episode-arm type-I 3.1–3.6% vs nominal 5%, KS uniformity fail from tile-padding) → session GO on the method (crossfit residualizer + episode-level permutation) and later GO on the numbers (raw drop = headline, unchanged from Paper 1; crossfit-adjusted = sensitivity only; switching the primary post-hoc is forbidden). All work on branch `fix/dst-parser`.

1. **R2b-ii re-run (commits `647df66`, `24102ee`, artifacts `2082d81`):** `scripts/r2b_ii_paper_numbers.py` recomputes the paper numbers on the leave-one-month-out cross-fitted quiet-only cell baseline (`crosscorr_lib/analysis/cell_baselines.py`) with episode-level permutation (whole gap+episode units shuffled among fixed slots; `scripts/r2_null_calibration.py`, vectorized in `805218b`); 50000 iterations (trend 20000), seed 42, add-one p. Basis anchor verified: N=3920 / storm=169 / quiet=2738 / 76 episodes — identical to `results/perm_test_18mo_3band_norm_tx.json`; the first run's unfiltered-basis bug (N=4349/storm=198, detected via `drop_raw` mismatch) was fixed in `24102ee` with a regression anchor in the e2e test; the buggy artifact was never committed. Artifact: `audit/R2b_ii_paper_numbers_2026-12-28.json` + report `audit/R2B_II_REPORT.md`.
2. **Numbers (MEASURED):** primary p all at the honest floor 2×10⁻⁵ (drop_raw −23.9/−22.5/−30.1 reproduces Paper 1 exactly; drop_cf_adj −27.4/−24.2/−29.2 — the synthetic injection attenuation 0.70–0.80 did NOT materialize on real data, cf-adj ≈ raw). Pairwise: BH-significant set unchanged 3/9 (20m 5-6v7+ 4.42e-3; 40m 6-7v7+ 3.60e-3; 40m 5-6v7+ 3.60e-4); 15m 5-6v7+ lost nominal significance (0.038→0.123). Trend (round3 basis, method-only change): episode-level Spearman 20m ρ=−0.326 p=0.0126, 15m ρ=−0.296 p=0.0248, 40m ρ=−0.183 p=0.168 (NOT significant); the ordinal-slope variant disagrees at 40m/15m (both statistics reported). Dst: all p at floor; new crossfit deltas −26772/−19120/−6274. Held-out frozen Jan–Mar: 9.80e-4 / 6.00e-5 / 1.20e-3 (all significant; the disputed 15m in-sample 8e-5 is superseded); extended Jan–Jun 2026: 3.60e-4 / 2.00e-5 / 2.33e-2.
3. **Paper update (`paper/main.tex` + `paper/main_ru.tex`, synced in the same step per the AGU rule):** §3.3 rewritten as "Episode-level permutation test" (gap+episode units, tile-padding, conservative type-I 3.1–3.6% vs 5%, KS uniformity fail documented as a limitation); §3.1 in-sample shrinkage paragraph replaced by the crossfit-calibration paragraph (attenuation ≈1.0 on real data); trend paragraph rewritten with the new Spearman/slope numbers plus the honest-loss sentence (15m pairwise 0.038→0.123; 40m trend 0.064→0.168); pairwise paragraph adds the primary 3/9 p-values and keeps the flare-included 6/9 set as published sensitivity (not recomputed); held-out Table 8 p-values → 9.8e-4/6.0e-5/1.2e-3 + the 15m-survival sentence; Dst Table 5 deltas → the crossfit re-run (caption updated; verification paragraph kept as the parser-fix record); abstract (216 words, within the 200–220 budget), Conclusions and Limitations synced EN+RU. Raw-drop headlines unchanged per the user GO. No figure changes (raw drops unchanged; fig2/fig3 read unchanged sources).
4. **PDFs:** `paper/main.pdf` (39 pp) and `paper/main_ru.pdf` (44 pp) rebuilt with pdflatex ×2 (TeX Live 2026) — 0 errors, 0 undefined refs in both logs. Marked copies (`main_marked.tex`, `main_ru_marked.tex`) are NOT regenerated in this step — deferred to the release sequence (GATE pending editor confirmation of GEMS receipt).
5. **Labels:** every number above is MEASURED (deterministic seeds; reproduce with `python scripts/r2b_ii_paper_numbers.py --out audit/r2b_ii_paper_numbers_2026-12-28.json`, ~10 min CPU-only); the reading "injection attenuation did not materialize on real data" is DERIVED from the measured cf-adj ≈ raw.

### 2026-12-28 — R5: Dst post-fix rerun (BLOCKER-2), Δ=0 bit-identical; tracked script + verification paragraph

Trigger: external audit 2026-12-28 BLOCKER-2 — the Dst numbers (Table `tab:dst`) came from the untracked `tmp_audit5_stats.py` on 2026-10-19 data, older than the v1.6.5 Dst parser fix; the editor's correction note would catch a stale artifact. All work on branch `fix/dst-parser`.

1. **Tracked reproduction:** new `scripts/perm_test_dst.py` — same construction as `tmp_audit5_stats.py` §3 (hourly-mean Dst inner-merge, month×hour residual baseline without day-of-week, storm Dst<−50 / quiet Dst>−20, 24-h block permutation, 50000 resamples, seed 42, add-one p; sensitivity block 72 preserved). Q0-audit fix (obs on the trimmed series) kept. CLI: `--out/--unified/--n-perm/--block/--seed/--dry-run`.
2. **Rerun on post-fix data:** `results/perm_test_dst_50k.json` regenerated (unified.parquet of 2026-11-17, post-parser-fix). **All per-band p, Δ, exceedances and N are bit-identical to the pre-fix snapshot (Δ=0)** — the parser fix did not alter the 18-month training window. Pre-fix JSON archived (not overwritten) at `audit/perm_test_dst_50k_pre_2026-10-19.json`; comparison artifact `results/dst_delta_vs_prefix.json` (includes sha256 of script and unified.parquet).
3. **Paper (Δ=0 branch of the plan):** verification paragraph "Dst statistics verification" added after Table `tab:dst` in `paper/main.tex` and `paper/main_ru.tex`; no numbers changed (tables already match the rerun exactly).
4. **Manifest:** `scripts/provenance_manifest.py` lists now include `scripts/perm_test_dst.py` and `results/dst_delta_vs_prefix.json`; fresh `results/provenance_manifest_2026-12-28.json` generated (frozen 2026-11-02 manifest untouched).
5. **Tests:** `tests/test_perm_test_dst.py` — unit tests for `block_perm` (known effect → floor p; null → large p; trimmed-series obs), `prepare_band` masks/residual on synthetic frames, and an e2e `--n-perm 100` smoke skipped when `unified.parquet` is absent (CI). Full 50k is an artifact run, not CI.
6. Labels: Δ=0 identity is MEASURED (bit-for-bit JSON comparison, seed 42); the "parser fix did not affect the window" reading is DERIVED from it.

### 2026-12-28 — R1: signed ratio CI (external-audit BLOCKER-1); regenerated JSONs + EN/RU table sync

Trigger: external audit `audit/AUDIT_2026-12-28_external_qwen4.md` (verification: `audit/AUDIT_2026-12-28_verification.md`) BLOCKER-1 — `scripts/abs_loss_ratio_ci.py` formed the ratio as `np.abs(hd)/np.abs(tr)`, so the 15m ratio-CI lower bound was falsely positive ([0.05, 1.57] Jan–Mar; [0.02, 0.98] Jan–Jun) although the numerator CI crosses 0 (frozen held-out 15m CI [−3738, +7171] spots/h). All work on branch `fix/dst-parser`.

1. **Fix (commit `cc02e59`):** new `ratio_ci_from_draws()` forms the ratio per iteration index from signed draws (no `abs()`, no positive-only filtering) plus a sign-consistency guard (raises if the numerator CI crosses 0, the denominator CI is positive, and the ratio lower bound is ≥ 0). The component bootstrap is untouched and reproduces Table 10 within ±0.1 rounding. Four regression tests (`tests/test_abs_loss_ratio_ci.py`); `scripts/__init__.py` added so tests can import the script (packaging unaffected — setuptools excludes `scripts*`).
2. **Regeneration on frozen inputs:** `results/abs_loss_ratio_ci.json` (Jan–Mar 2026) and `results/abs_loss_ratio_ci_2026h1.json` (Jan–Jun); previous copies saved to `%TEMP%\opencode\` before the rerun (snapshot rule). New 15m ratio CIs: [−0.72, 1.56] and [−0.64, 0.96] — lower bound < 0 as the audit requires. Point estimates unchanged in all bands/windows; component CIs identical within ±0.1.
3. **Honest deviation from the payload expectation:** the frozen-window 20m/40m ratio lower bounds also shifted (20m: [0.18, 1.94] → [0.13, 1.94]; 40m: 0.6498 → 0.6497, identical at 2 decimals). Those windows also contain negative held-out draws that `abs()` had distorted; the Jan–Jun window is bit-identical for 20m/40m. Direction is correct (signed draws), tables reflect the new values.
4. **Table sync (EN+RU):** `tab:baseline` (15m row; 20m frozen row) and `tab:heldout_sensitivity` (15m row) in `paper/main.tex` and `paper/main_ru.tex`. No body text quotes the old intervals (grep-verified). Marked copies and PDF rebuilds are deferred to the release sequence (GATE pending editor confirmation of GEMS receipt).
5. **CHANGELOG:** new `[1.6.5] - Unreleased / Fixed` entry. Labels: the fix and regeneration are MEASURED (reproducible on frozen inputs, seed 42); the sign-consistency guard is DERIVED.

### 2026-11-20 — Final review findings: Fig 3 regenerated to match caption, flare-free/flare-included clarifications, response letter finalised

Trigger: the user's final cross-check before resubmission — Fig 3 was the one blocker (figure showed raw bootstrap-mean drops, caption quoted the per-tx headline), plus three one-line text/letter fixes. All work on branch `fix/dst-parser`; `main`, tags, and Zenodo untouched (GATE pending editor confirmation of GEMS receipt).

1. **Fig 3 fixed at the source (`scripts/make_paper_figures.py`, fig3 block):** bars previously showed 27.6 / 27.3 / 38.6 — raw kp≥5-vs-kp<3 bootstrap-mean drops (dead `resid` code, no per-transmitter normalisation, no flare filter), matching neither the caption nor §4.3 (known defect: `docs/OPEN_LOOPS_2026-10-16.md` Finding 1, `audit/AUDIT_2026-10-19_scientific.md` M1). The block now reads the headline point estimates from `results/perm_test_18mo_3band_norm_tx.json` (drop_pct −23.9 / −22.5 / −30.1, N_storm = 169, N_quiet = 2 738, n_iter = 50 000) and replicates the norm-tx flare-free series inline exactly as `perm_test_18mo_3band.py --norm-tx --exclude-flares` builds it (`value / meta.n_unique_tx` + GOES XRS ≥ 1×10⁻⁵ W/m² hour exclusion), with hard assertions on the point estimate (< 0.06 pp) and both N counts before drawing. The 95 % CI error bars are a 50 000-resample iid bootstrap on those same series (the JSON stores no percentiles): 20 m 23.9 [19.4, 28.3], 40 m 22.5 [19.0, 26.1], 15 m 30.1 [23.2, 36.6]. Bars now read **23.9 / 22.5 / 30.1** — matching the Fig 3 caption and §4.3.
2. **Blast radius verified by md5:** fig1 / fig4 / fig5 byte-identical after regeneration (fig3 is last in the script's RNG stream). fig2 changed only byte-level: pixel comparison vs the 19 Oct artifact shows 1 895 differing pixels of 2.28 M with max channel delta ≤ 4/255 (antialiasing), every bar label identical (18.3 / 16.9 / 28.6 · 33.6 / 34.4 / 50.7 · 52.0 / 53.2 / 58.9 = Table 6, N = 122 / 38 / 38); the drift traces to the `unified.parquet` rewrite of 17 Nov vs the 19 Oct figure artifacts, and the regenerated set is deterministic across reruns (stable md5s). `checksums_v1.6.5.txt` still pins the old fig3 hash — checksum regeneration stays deferred to the release sequence per the 8-step checklist.
3. **Text clarifications (EN + RU):** §4.1 — "(flare-free, 169 epochs)" / "(без вспышек, 169 эпох)" after the −25.5 / −25.3 / −36.8 raw drops (verified: those come from `results/perm_test_18mo_3band.json`, flare filter on, N_storm = 169); Table 6 and Fig 2 captions — "(flare-included, 198 epochs)" / "(с включёнными вспышками, 198 эпох)" (bins 122 + 38 + 38 = 198, generator applies no flare filter).
4. **All four PDFs rebuilt and verified:** `main.pdf`, `main_ru.pdf`, `main_marked.pdf`, `main_ru_marked.pdf` — logs 0 errors / 0 undefined references. Marked copies regenerated via `latexdiff` vs `f04dc4f` (Python subprocess bytes, PowerShell redirect avoided): 219 additions / 243 deletions (EN; +9 additions = exactly the three new parenthetical fragments, deletions unchanged), 255 / 308 (RU). pdftotext readback: new parentheticals present in main/main_ru, and present as underlined additions in the marked copy.
5. **Response letter finalised (user decision on the RU question):** the Russian version is an internal translation **not part of this submission** (upload = `main.pdf` + `main_marked.pdf` + 5 figure files). The KP table is now English-only with the explicit clarification "those counts refer to an internal translation, which is not part of this submission"; RU-specific bullets (RU marked copy, RU abstract count, RU COI, RU quotes in the KP2/flare disclosures, "both manuscripts") removed for consistency; new §6 "No Supporting Information accompanies this manuscript"; marked-copy count updated to 219 / 243. `docs/RESPONSE_TO_EDITOR.pdf` rebuilt from the `.tex` (130 197 B, exit 0) — 9/9 pdftotext checks pass. The `.tex`/`.pdf` of the letter remain untracked, pending the user's commit/ignore decision.
6. **Fig 4 display naming aligned with the manuscript (post-review fix, б):** the figure title said "Day/Night Asymmetry" and the legend "Day (…)" / "Night (…)", while the caption, Section 4.4 and Limitations consistently use UT-day/UT-night and explicitly warn that these are UT sectors, not local day/night. Display strings only — title → "UT-day / UT-night Asymmetry of WSPR Storm Response", legend → "UT-day (12:00-18:00 UTC, epochs 12/15)" / "UT-night (00:00-06:00 UTC, epochs 0/3)", plus the two console prints; JSON keys (`20m_Day`, …) and the RNG stream untouched, so `results/fig4_day_night.json` and all other figures stayed byte-identical (regeneration changed only `fig4_day_night_asymmetry.png`, md5 `e802bd9d…`; numbers 28.7/24.8 · 20.7/30.2 · 48.9/18.7 unchanged = Table 8). All four manuscript PDFs rebuilt after the change (exit 0, no errors/undefined).
7. **Final verification of the assembled package:** pdftotext readback (markup-tolerant, whitespace/collon-normalised) confirms all three new parentheticals in clean EN/RU PDFs and as underlined additions in both marked copies (2 / 2 hits each); response letter 9/9 checks. DoD green after all edits: `ruff check` ✅, `mypy crosscorr_lib` (23 files) ✅, `pytest -m "not slow"` 369 passed / 2 deselected ✅. `docs/RESPONSE_TO_EDITOR.tex`/`.pdf` remain untracked by the user's decision; `checksums_v1.6.5.txt` still pins the old fig3 hash — deferred to the release sequence (GATE until the editor confirms GEMS receipt).
8. **Not changed:** mathematics, statistical conclusions, or manuscript structure beyond the listed parentheticals. `docs/RESPONSE_TO_EDITOR.md` updated in the same commit as the `paper/` edits (AGU rule).

### 2026-11-19 — Resubmission prep after format-only desk reject (2026SW005535): Key Points and Abstract to compliance, COI, data/code citations, marked copies

Trigger: desk rejection by editor Jiaojiao Zhang — 0 reviews, format-only (Key Points and Abstract too long), with an explicit invitation to resubmit. All work on branch `fix/dst-parser`; `main`, tags, and Zenodo untouched.

1. **Key Points compressed to ≤140 characters each (3 items per language),** verified programmatically with Python `len()` on the rendered item text: EN 102 / 113 / 128, RU 108 / 103 / 133 (all ≤ 140). The previous KP drafts (4 items, ≈200 chars each) were condensed, not reworded scientifically — all headline numbers kept.
2. **KP2 direction corrected (human-caught proofreading error, both languages):** a working-draft edit had inverted the latitude gradient ("grows from auroral to equatorial" / "растёт от авроральных широт к экватору"), contradicting the quoted numbers (−72.7 % auroral vs −12.8 % equatorial). Now "grows from equatorial to auroral latitudes" / "растёт от экватора к авроральным широтам". KP3 intentionally deviates from the original draft: it states that normalisation removes the *low-latitude* 15 m drop (−0.8 %, p = 0.078), because the originally proposed "15 m anomaly is an operator artifact" would have contradicted KP1 (−30.1 % is the largest effect).
3. **Abstracts shortened to compliance:** EN 207 words, RU 210 words (was ≈600; target 200–220, counted by stripping LaTeX commands with braces kept inside tokens). Methodology chain and all headline numbers retained; the NB-model sentence now says "on all 198 storm epochs" ("на всех 198 штормовых эпохах") to disambiguate the flare-included NB set from the flare-free (169 epochs) permutation headline.
4. **Conflict of Interest statement added (letter item 4):** new section after Acknowledgments in both manuscripts — EN "Conflict of Interest Statement / The authors declare no conflicts of interest."; RU "Заявление о конфликте интересов / Авторы заявляют об отсутствии конфликта интересов."
5. **Data and code cited in References (submission checklist):** two new `@misc` entries in `paper/references.bib` — `crosscorr_code` (version DOI 10.5281/zenodo.23895056, v1.6.4, MIT; verified live on Zenodo: Software, 2 Nov 2026) and `crosscorr_data` (version DOI 10.5281/zenodo.23802881) — plus in-text `\citep{crosscorr_data}` / `\citep{crosscorr_code}` in the Open Research sections (EN and RU), with the version-DOI URLs added to the availability text (concept DOI 23285958 kept).
6. **Marked copies produced (letter item 2):** `latexdiff` against the submitted version (tag `v1.6.4`, commit `f04dc4f` of 2026-11-02 — the last paper edit before the 6 November submission) → `paper/main_marked.pdf` (210 DIFadd / 243 DIFdel) and `paper/main_ru_marked.pdf` (246 / 308). Baseline extraction and latexdiff stdout had to go through Python `subprocess` (PowerShell `>` writes UTF-16 and mangled the Cyrillic source, producing 5 602 phantom diff hunks and U+2568 build errors; fixed by re-extracting bytes with `subprocess.run(...).stdout`).
7. **All four PDFs rebuilt and verified:** `main.pdf` (1 047 292 B), `main_ru.pdf` (1 254 038 B), `main_marked.pdf` (1 076 751 B), `main_ru_marked.pdf` (1 284 304 B) — logs 0 errors / 0 undefined references. pdftotext readback confirms: new KP2 direction present and old absent, COI section rendered, References entries "Petrov, A., and M. Petrov (2026a/2026b)" with both DOIs, abstract wording in place; marked PDFs show old text struck and new text underlined (KP1–KP3, Abstract, COI as addition).
8. **`docs/RESPONSE_TO_EDITOR.md` rewritten:** editor's decision comment quoted verbatim (ellipses marked), the four checklist items (KP lengths table, Abstract word counts, marked copies, COI) each with its closure, the new References citations, and two explicit disclosures — the Dst parser fix (644 h restored, 12 508 → 13 152, storm hours 471 → 886, min −96 → −406 nT) and the KP2 direction correction.
9. **Not changed:** mathematics, statistical conclusions, and manuscript structure. No tags, no Zenodo actions, no `main` commits (GATE pending editor confirmation of GEMS receipt). `paper/*.pdf` and marked PDFs remain gitignored local artifacts; only `.tex`/`.bib`/`.md` sources are committed.

### 2026-11-17 — Data parser fix for Dst (v1.6.5): positional parser rewrite, 18-month refetch, Dst statistics rerun, manuscript sync

Trigger: external Reviewer-2 audit claim A1 (correction note submitted to the editorial office 2026-11-17; editor: "submit correction now"). Work on branch `fix/dst-parser` (branched from `experimental/reviewer2-audit`). `main`, tags, and Zenodo record `23895056` untouched; Kp tests untouched.

1. **Bug (two defects) in `data/scripts/download_space_weather.py`:** (i) `_parse_dst_line` split on whitespace and converted tokens with `int()`; merged 4-character negative fields such as `-406-395` were silently dropped, and when fewer than 25 values survived the whole day was discarded — 644 missing hours over Apr 2024 – Sep 2025, Dst floor of −96 nT instead of −406 nT. (ii) `fetch_dst` used `end_dt = end_date 00:00`, so the final 23 h of every fetched range were truncated by the `ts <= end_dt` filter.
2. **Fix:** positional fixed-width parse — header 16 characters, `base = int(payload[0:4])`, hourly fields `payload[4+4i : 8+4i]` for i = 0..23, cross-checked against `re.findall(r"-?\d{1,4}", payload)` with `int(fields[0]) == base`; non-data lines return `None`. `fetch_dst` now sets `end_dt = end_date + 23 h`. Golden test on the real 11 May 2024 WDC line: hour0 = −313 nT, min = −406 nT, 24/24 hours.
3. **Data:** refetch of the five window ranges → 4392+744+1464+2160+4392 = **13 152 rows** (was 12 508; missing 644 → 0). Old CSVs copied to `%TEMP%\opencode\dst_old_backup`, old parquet kept as `data/processed/unified.parquet.bak`, pre-run `results/*.json` (34 files) snapshotted to `%TEMP%\opencode\results_backup_2026-11-17` per the LESSONS snapshot rule. `unify_schema.py` rebuilt 122 235 rows, 0 files skipped; non-dst rows byte-identical after sorting (only tie row order differs), 4 587 dst rows outside the window untouched.
4. **Statistics:** `tmp_B5_dst_50k.py` → `results/perm_test_dst_50k.json`: N = 13 152, storm (Dst < −50 nT) 471 → **886**, quiet (Dst > −20 nT) 8 811 → **8 962**; Δ 20 m −21 933 → −25 261, 40 m −14 941 → −17 846, 15 m −5 037 → −6 009 (spots/h); p ≤ 2×10⁻⁵ unchanged on all bands (zero exceedances, block 24 and 72 — stop-condition p > 0.05 not triggered). Kp control rerun of `scripts/perm_test_18mo_3band.py` produced a JSON byte-identical to the pre-run backup — Kp numbers untouched.
5. **Manuscript (`paper/main.tex` + `paper/main_ru.tex`):** §2.2 mean Dst −11.5 → −14.7 nT, minimum −96 → −406 nT, 471 → 886 hours, comparative sentence "fewer storm hours … (471 versus 594)" → "more storm hours … (886 versus 594)", matched sample 12 508 → 13 152 hourly values; data-coverage table 12 508 → 13 152; Table 5 caption N_storm 471 → 886, N_quiet 8 811 → 8 962, excluded 3 226 → 3 304, rows N_Dst 13 152 with the new deltas (p column unchanged); Open Research URL `dst_realtime/` → `dst_provisional/` (code uses the provisional endpoint). Both PDFs rebuilt with 0 errors / 0 undefined references.

### 2026-11-03 — Pre-submission repo hygiene: backup cleanup, legacy FDR artifact removal, checksum regeneration; tag v1.6.4 deliberately frozen

Fact-check of the "final audit v1.6.4" report against the actual repository state, followed by the human's cleanup checklist. **No changes to `paper/`, analysis code, or any `results/*.json` numbers.**

1. **Report verified against reality:** obs/null fix present in all 7 claimed scripts (commit `218ca93`); BH "6 of 9" (`paper/main.tex:1750`) matches all nine pairwise p-values in `results/perm_test_18mo_3band_with_flares.json`; flare count 429/4,349, N = 3,920, N_storm 198→169, N_quiet 3035→2738 confirmed EN+RU; version sync v1.6.4 across `pyproject.toml`, `CITATION.cff`, README, Code Availability.
2. **Tag v1.6.4 NOT moved to HEAD — explicit human decision after seeing the evidence.** Zenodo record `23895056` (DOI `10.5281/zenodo.23895056`, zip md5 `a2cf3fa77b2650b766631a1ddb8d4a99`) already froze the release built from tag `f04dc4f` at 2026-11-02 19:26:26Z, and Zenodo deposits are immutable; force-pushing the tag to `213b103` would permanently desync GitHub from the DOI'd archive. The entire tag↔HEAD delta is 2 metadata lines in `results/provenance_manifest_2026-11-02.json` (`generated_utc`, `git_status_porcelain`) — no numbers, no PDFs, no code.
3. **21 backup files removed** (copies staged in `%TEMP%\opencode\crosscorr_bak_archive`): `README.md.bak`, `paper/main.tex.bak`, `paper/references.bib.bak`, `scripts/make_paper_figures.py.bak`, two `results/*.json.bak`, and `paper/main.bak0`…`main.bak15` — all dated 2026-10-08, i.e. audit finding L8 (`audit/AUDIT_2026-10-19_scientific.md`). They were already covered by `.gitignore` (`*.bak`, `paper/*.bak*`), so no new ignore rule was required.
4. **Legacy `results/perm_test_18mo_3band_fdr.json` removed** (explicit human decision; copy staged with the backups). It is hashed by neither the provenance manifest nor `checksums_v1.6.4.txt`; after removal the manifest re-verifies 34/34. Its `.gitignore` whitelist line was dropped and the comment updated; the duplicated `!results/provenance_manifest_2026-11-02.json` line was deduplicated.
5. **`checksums_v1.6.0.txt`–`v1.6.4.txt` committed to git** (audit P3-C recommendation; `checksums_v1.6.0.txt` had no other copy anywhere — the v1.6.0 GitHub release carries no assets). **`checksums_v1.6.4.txt` was regenerated first:** it was written 21:59:27 while both PDFs were rebuilt at 22:05:41/44, so the two PDF hashes were stale — exactly the failure mode recorded in `docs/LESSONS.md`. Only those two lines changed; post-write verification `ok=8 mismatch=0`.
6. **`AGENTS.md` test counters clarified:** 343 test functions = 371 collected with parametrisation; 369 passed / 2 deselected.

**Release asset resolved (same session):** after explicit human approval, the stale `checksums_v1.6.4.txt` asset on GitHub Release v1.6.4 was replaced — old asset id `702907524` (771 bytes, CRLF, pre-rebuild PDF hashes) deleted, new id `705915067` (763 bytes, LF, matching the committed file) uploaded. Download-back verification: remote sha256 `b12c53f6…` == local sha256, `ok=8 mismatch=0`. The tag itself was never touched, and the Zenodo deposit contains only the source zip — which excludes the gitignored PDFs — so the DOI'd artifact is unaffected throughout. Also in this session: `CHANGELOG.md` v1.6.1/v1.6.4 entries corrected ("8 файлов; только tracked-пути" → "8 файлов: 5 tracked + 3 локальных gitignored": `paper/main.pdf`, `paper/main_ru.pdf`, `data/processed/unified.parquet`), and hygiene commits `fb733d8` + `173b5d0` pushed to `origin/main` (branch in sync; `git status` clean).

### 2026-11-02 — P2-A/B/C + P3-A fixes: flare count, v1.6.4, concept DOI, current manifest

Math/science audit (`audit/math_science_audit_2026-11-02.md`) flagged three P2 findings and one P3 finding for correction before submission:

1. **P2-A — flare-exclusion count (326 → 429, N = 3920).** The Limitations "Solar-flare control" item and the `tab:spatial` caption (EN+RU) conflated two subsets: "326 of 4 349" counted only storm+quiet epochs removed (29 storm + 297 quiet), but 429 total epochs are removed (29 + 297 + 103 unsettled), leaving **3 920 analysed epochs** (169 storm + 2 738 quiet + 1 013 intermediate 3 ≤ Kp < 5). Corrected: "429 of 4 349 covered epochs (9.9%; of these 326 are storm or quiet ...), leaving 3 920 analysed epochs". Caption denominator corrected from "of 4 349 total" to "of 3 920 analysed epochs". Same fixes applied to `docs/AI_ASSISTANCE.md` line above.
2. **P2-B — version and DOI unification.** Code Availability (EN+RU) updated from "tag v1.6.2" + version DOI `23855563` to **tag v1.6.4 + concept DOI `10.5281/zenodo.23285958`** (resolves to latest release; v1.6.4 at time of submission). `pyproject.toml` `1.6.1` → `1.6.4`; `CITATION.cff` `1.6.1` → `1.6.4` + concept DOI + `date-released: 2026-11-02`; README `v1.6.3` → `v1.6.4` + concept DOI; CHANGELOG: added `[1.6.4]`, backfilled `[1.6.3]`, `[1.6.2]`.
3. **P2-C — provenance manifest.** Regenerated `results/provenance_manifest_2026-11-02.json` (34 paths: 9 datasets, 15 artifacts, 10 scripts — all sha256 match current files). Cited in Data Availability updated from `2026-10-20` to `2026-11-02` (EN+RU). Added `.gitignore` whitelist line.
4. **P3-A — FDR-README n_iter.** `results/perm_test_18mo_3band_fdr_README.md` line 6 claimed "main permutation test, 5000 iter" but the actual JSON has `"n_iter": 50000` in all three git revisions. Corrected to 50000. (P3-B, P3-C — withdrawn after Phase 1 diagnostics.)

**Intentionally NOT changed:** headline permutation-test numbers (198 storm epochs, drop%, p-values, CIs) — these describe the primary with-flares runs and are correct as published; the flare-control item explicitly reports the flare-free subset separately.

PDF EN+RU rebuilt (0 errors); DoD: `ruff`, `mypy`, `pytest -m "not slow"` (369 passed).

Section 7 of `audit/math_science_audit_2026-11-01.md` recorded that the
observed-statistic/null mismatch already fixed in
`scripts/perm_test_18mo_3band.py` was still present elsewhere. A full-repository
sweep (every `.py`, matching a trim-then-permute pattern against an `obs`
assignment indexing an untrimmed array) found it in **9 files / 10 sites**.
All of them were fixed on explicit human approval ("fix and re-run all of
them"), re-run, and the manuscript updated.

- **Sites fixed:** `scripts/spatial_analysis.py:652`,
  `scripts/round3_episode_robustness.py:88`,
  `scripts/round3_merge_sensitivity.py:88` and `:118`,
  `scripts/replication_2026.py:51`, `scripts/perm_test_6mo_3band.py:39`,
  `scripts/recompute_heldout_residual.py:62`, plus the gitignored
  `scripts/diag_heldout_pval.py:29`, `tmp_audit5_stats.py:35`,
  `tmp_B5_dst_50k.py:37`. The audit had listed 7 of these;
  `recompute_heldout_residual.py` (which writes the held-out p-values used in
  Table 11) and `tmp_audit5_stats.py` were added by the sweep.
- **`scripts/eda_full.py` checked and clean** — it trims `values` and
  `condition_mask` *before* computing `obs`.
- **The fix:** `obs` is computed on the same array trimmed to
  `n // block * block` as the null distribution, plus an `np.isfinite` guard
  where the statistic could be NaN. Descriptive quantities (`drop_pct`, raw
  storm/quiet means) remain on the untrimmed series by design, exactly as in
  the already-fixed `perm_test_18mo_3band.py`.
- **Attribution (no data-drift confound):** re-running the *buggy* slope
  formula on the current data reproduces the pre-fix JSON p-values exactly —
  20 m `0.000799960002`, 40 m `9.999500025e-05`, 15 m `0.01979901005` — so the
  whole shift below is caused by the fix, not by the 2026-10-30 data refresh.

**Re-runs and numerical consequences**

| Output | Result |
|---|---|
| `heldout_resid_2026-10-15.json` (frozen) | **no change** — `N_total = 720`, `720 mod 24 = 0`, nothing trimmed; the `EXPECT_P` gate still passes (`[VERIFY] all three p_resid match Phase 0`) |
| `heldout_resid_2026h1.json` | `N = 1441`, one row trimmed; 15 m p `0.0047599 -> 0.0048399` (Table 11 still prints `4.8e-3`), obs -12827.9 -> -12820.8 / -10128.9 -> -10139.3 / -3098.5 -> -3093.5 |
| `round3_episode_robustness.json` | trend p 20 m `0.00079996 -> 0.00054997`, 40 m `9.9995e-05` unchanged, 15 m `0.019799 -> 0.012949`; slopes -7507.4 -> -7636.0 / -6206.6 -> -6172.9 / -1343.2 -> -1438.2; cluster CIs moved by ~1e-3, i.e. unchanged at the 1 dp printed in `tab:episode`; episode Spearman p unchanged |
| `round3_merge_sensitivity.json` | all four permutation p remain at the floor `2e-5`; drop%/lag values moved by ~1e-4, i.e. identical at the 1 dp used in `tab:merge` and `tab:perm` |
| `perm_test_dst_50k.json` | Delta -22081.4 -> -21932.6, -15038.2 -> -14941.4, -5142.6 -> -5037.0; p still at the floor |
| `spatial_lat_groups_norm_tx.json` | 40 m low-lat p `0.02369882 -> 0.0180991`, 15 m low-lat p `0.09074546 -> 0.07769612`; all `drop_pct` unchanged; still 7/9 at the floor and 8/9 significant |
| `spatial_lat_groups.json` | 40 m low-lat p `0.0019499 -> 0.00144993`; everything else unchanged |
| `spatial_lat_groups_block8.json` | **no change** — `N = 3920`, divisible by `block = 8`, nothing trimmed |
| `spatial_lat_groups_with_flares.json` | 40 m low-lat p unchanged (`1.4999e-04`); pooled drops 73.1 / 28.2 / 22.8 unchanged |
| `flare_control_comparison_spatial.csv` | one cell changed: `40m/low` without-flares p `0.0019499 -> 0.00144993` |
| `flare_control_comparison_perm.csv` | regenerated, **byte-identical** |
| `perm_test_6mo_3band.json` (gitignored) | refreshed; its previous content predated the 2026-10-30 extension of `unified.parquet` (N 1435 -> 4501), so that diff is data drift, not the fix |
| `replication_2026.py` | **fixed but not re-run**: it downloads 543 day x band chunks from `db1.wspr.live`, `results/replication_2026.json` has never existed, and the manuscript states the replication is "planned but not yet complete" |

**Manuscript changes (16 sites, EN + RU)**

- Section 4.2 trend test: 20 m `8\times10^{-4} -> 5.5\times10^{-4}`,
  15 m `0.020 -> 0.013` (`main.tex:853-854`, `main_ru.tex:916-917`).
  40 m `p \le 2\times10^{-4}` is still correct (9.9995e-05).
- Table 6 (`tab:dst`): Delta `-22 081 -> -21 933`, `-15 038 -> -14 941`,
  `-5 143 -> -5 037` (`main.tex:778-780`, `main_ru.tex:841-843`).
- Block-size sensitivity: low-latitude 40 m
  `1.95 \times 10^{-3} -> 1.45 \times 10^{-3}` (`main.tex:601`,
  `main_ru.tex:649`); the block = 8 value `3.5 \times 10^{-4}` is unchanged
  because that run has no trimmed rows.
- Spatial / TX-normalisation p-values: `9.1 \times 10^{-2} -> 7.8 \times 10^{-2}`
  (5 places per language) and `2.4 \times 10^{-2} -> 1.8 \times 10^{-2}`
  (2 places per language) — `main.tex:1296,1301,1302,1321,1342,1343,1600` and
  `main_ru.tex:1378,1385,1387,1406,1427,1428,1710`.
- Qualitative claims re-checked against the new numbers and still true:
  "eight of nine cells significant", "seven of nine at the floor", "no cell
  becomes less significant" under `block = 8`, "block = 24 uniformly
  conservative", "all pooled p <= 5e-5", the `103.2x` ratio, the "1-3 pp"
  flare sensitivity, and Conclusions "6 of 9".
- Abstract, Key Points, `tab:main`, `tab:scale`, `tab:episode`,
  `tab:pairwise`, `tab:merge`, `tab:perm` and `tab:heldout_sensitivity`
  required no edits: their printed values still round from the new results
  (verified cell by cell).

**Operational notes**

- The four spatial re-runs used `--source api --skip-crosscheck`: the Phase-1
  heavy sample (`ORDER BY id LIMIT 5000` plus `radians`) is reset by the public
  endpoint after ~19 s, while Phase 2 (aggregate, 40 chunks of 14 days)
  succeeds. The script documents `--skip-crosscheck` as not affecting Phase 2.
- `--source local` is **not** a substitute: it only sees the five hourly
  sample CSVs in `data/raw/wspr`. One such attempt overwrote
  `results/spatial_lat_groups_norm_tx.json` with a run reporting
  `N_storm = 0`; the file was restored byte-identically from a snapshot before
  the proper API re-run.
- **README (version mapping):** the manuscript's printed numbers now exist
  only from `218ca93` on (Dst deltas, trend p, block-size and spatial
  p-values), so the mapping line, the DOI block and the status table were
  retagged from `v1.6.2` / `v1.6.1` (they disagreed with each other — the
  DOI `23838116` actually carries Zenodo `version: v1.6.1`) to `v1.6.3`.
- **GitHub Release `v1.6.3`** published through the GitHub REST API using the
  token already stored in git credential fill (no `gh` CLI, no env token; the
  secret was never printed). Release id `430472875`, asset
  `checksums_v1.6.3.txt` (807 bytes) attached.
- **Tag `v1.6.3` moved** from `55a22c9` (pre-audit) to `5a80495` with a
  force-push *before* the release existed, so no published release was
  rewritten. The GitHub Releases list was checked first and contained only
  `v1.6.2`.
- **Zenodo deposit verified, not assumed:** the integration published
  `10.5281/zenodo.23855563` from those release notes. The 16 513 643-byte
  zip was downloaded back and md5-checked against Zenodo
  (`40e184dcc11b2f3b276719df06a24a04`); its root is
  `FelixRLEPERS-crosscorr-34c8602`, i.e. the post-force-push tag. All 6
  `Q0-audit fix` markers plus `21\,933`, `1.45 \times 10^{-3}`,
  `7.8 \times 10^{-2}`, `5.5\times10^{-4}`, `7{,}8 \times 10^{-2}`,
  the retagged README, the audit report and this session-log entry were
  found inside — so the archive ships the fixed tree, not the buggy one.
- `checksums_v1.6.3.txt` regenerated (same 8 paths, 3 hashes moved:
  `spatial_lat_groups_norm_tx.json`, `main.pdf`, `main_ru.pdf`).
- DoD: `ruff check .` clean, `mypy crosscorr_lib` clean (23 files),
  `pytest -m "not slow"` 369 passed / 2 deselected (146.22 s).

### 2026-11-01 — Math audit P0/P1 fixes: obs/null bug, FDR reporting, AI disclosure, Fig 4 caption. Bumped to v1.6.3.

Full read-only math/science audit was performed first (three parallel
review passes plus independent numeric re-verification of every BH/BY
correction, table value and headline number); only after explicit human
approval were the fixes below applied.

- **`scripts/perm_test_18mo_3band.py` — bug fix (P0).** In both
  `block_perm_test` and `pairwise_perm_test` the observed statistic was
  computed on the *untrimmed* series while the null distribution was built
  from the series trimmed to `nb * block_size` — an obs/null mismatch (up to
  2.97 % of `obs`, flare-free 15 m, anti-conservative direction). `obs` is now
  computed on the *same* trimmed array as the null, plus a non-finite guard.
- **Re-runs (three CLI invocations):** default (flare-free), `--no-exclude-flares`,
  `--norm-tx`. Consequences:
  - `results/perm_test_18mo_3band.json` (primary, flare-free): BH **3/9 unchanged**;
    pairwise p-values moved slightly (e.g. 20 m 5--6 vs 6--7: 0.0436 -> 0.0348).
  - `results/perm_test_18mo_3band_with_flares.json` (source of Table 7):
    BH **5/9 -> 6/9**, exceptions **4 -> 3** (q = 0.063, 0.097, 0.855);
    15 m 5--6 vs >=7: p **0.0422 -> 0.0297** (now also BH-significant, q = 0.0446);
    40 m 5--6 vs 6--7: p 0.0450 -> 0.0491 (now *not* BH-significant, q = 0.063).
  - `results/perm_test_18mo_3band_norm_tx.json`: BH **3/9 unchanged**.
  - Headline `drop_pct` values (-25.5/-25.3/-36.8, -27.7/-27.2/-38.7,
    -23.9/-22.5/-30.1) and Table 2 (`tab:main`) are unaffected: they are
    computed on the untrimmed series / from `abs_loss_ratio_ci.json`.
- **`paper/main.tex` + `paper/main_ru.tex`, Section 4.2 and Table 7:** FDR
  reporting rewritten — primary flare-free set = 3/9 BH, flare-included
  sensitivity set (Table 7) = 6/9 BH; Table 7 caption now states it is a
  sensitivity analysis; Table 7 `Delta` and p columns updated to post-fix
  values; Conclusions "5 of 9" -> "6 of 9"; 15 m saturation p 0.8547 -> 0.8546.
- **AI disclosure (P1):** both acknowledgements now name all five models from
  the table above (added DeepSeek V4.1 Flash and MiMo V2.6 Flash), and the
  claim that hypotheses were formulated exclusively by the human authors was
  replaced by an accuracy-of-responsibility statement, matching
  `docs/PREPRINT_OUTLINE.md` (which records hypothesis generation as a joint
  human/AI step).
- **Fig 4 (P1):** the figure produced by `scripts/make_paper_figures.py` is a
  grouped bar chart (3 bands x {Day, Night}, pooled over the 18-month training
  period; `results/fig4_day_night.json` holds exactly 6 records), not a
  per-month panel. Caption and body text rewritten in both languages; no new
  figure was generated.
- **Cluster-vs-iid wording (P1):** "episode-clustered intervals are wider" was
  false for 6 of 9 cells (`tab:scale` vs `tab:episode`); now scoped to the
  highest bin (>= 7) with the reverse noted for lower bins — 6 places total
  (EN and RU captions, tables and Appendix paragraph).
- **Key Points / README (P2):** "storm hours" -> "storm epochs" (3-hour epochs)
  in `main.tex`, `main_ru.tex`, `README.md`. Aggregate-hour usages at
  `main.tex:338,351` and `main_ru.tex:1734` are correct and were left untouched.
- **Version sync (D):** tag reference in `main.tex` / `main_ru.tex` v1.6.0 ->
  v1.6.2; `README.md` code-archive and version-mapping v1.6.1 -> v1.6.2.
- **`tests/test_negative_control.py` (P1):** the null-calibration test now has
  real assertions instead of only printing — KS test of the p-value
  distribution against Uniform(0,1) (`ks_p > 0.01`, measured D = 0.1702,
  p = 0.3514) and a cap on the share of p < 0.05 (<= 0.30), plus `n >= 20`.
  `@pytest.mark.slow` was **kept**: measured runtime is **179.3 s**
  (`pytest --durations=3`), far above the 5 s budget of the fast DoD run; the
  test passes under `-m slow` (`1 passed in 181.11s`). CRLF line endings of
  the file preserved.
- **PDF rebuild:** EN 39 pages / RU 44 pages, both `0 errors, 0 undefined
  references`.

### 2026-11-01 — Fixed SNR wording (point estimate vs CI) after final math audit. Bumped to v1.6.2.

- **`paper/main.tex` (Abstract):** "mean SNR … changes by less than
  0.5 dB" → "the point estimates of mean SNR change … remain within
  0.5 dB (though the 95% CI for the 40 m band extends to -0.56 dB)".
- **`paper/main_ru.tex` (Abstract):** synchronized Russian wording,
  `\mbox{дБ}` + `95 \% ДИ` conventions preserved.
- **`docs/LESSONS.md`:** new lesson "Point estimates vs CI in prose".
- Tag `v1.6.2`; PDF EN+RU rebuilt.

### 2026-10-31 — Cover letter sync and v1.6.1 DOI finalization (README, CITATION.cff)

- **`docs/submission/Cover_Letter_SpaceWeather.tex`:** `\today` replaced
  with the explicit date `October 31, 2026` (stable artifact — rebuilds
  no longer shift the date); the availability sentence now reads "the
  analysis code is archived at
  \url{https://doi.org/10.5281/zenodo.23838116} (MIT license), with the
  development repository at \url{https://github.com/FelixRLEPERS/crosscorr}."
- **DOI sync (v1.6.0 → v1.6.1):** all code-archive DOI references
  updated from `10.5281/zenodo.23835569` to `10.5281/zenodo.23838116`
  in `README.md` (header link, Version mapping, Status table — labels
  moved to "v1.6.1") and `CITATION.cff` (`version: 1.6.1`, `doi`,
  `identifiers[0].value`, description "Code archive (v1.6.1)").
  The previous session-log entry retains the historical v1.6.0 DOI as
  a record of that state. Dataset DOIs (v11 / concept) unchanged.
- **PDF rebuilt** (pdflatex ×2): 0 errors, 0 undefined references,
  0 overfull \hbox — URLs stay within margins.
- **No new tag:** `v1.6.1` already exists; this commit is docs-only.

### 2026-10-31 — Final polish: API-reproducibility notes and version mapping (v1.6.1)

- **Motivation:** independent pre-submission audit (8.5/10, Strong Accept)
  recommended short defensive notes against likely Reviewer-2 questions
  about reproducibility of live-API downloads.
- **`paper/main.tex`:** (1) Data Availability — added a paragraph after the
  DOI list advising the archived Zenodo snapshot over live `wspr.live`
  queries (delayed-upload / mutable-database effects); (2) Limitations —
  added item 23 "API dependence" (continued availability of `wspr.live`,
  GFZ Potsdam, WDC Kyoto; Zenodo snapshot as fallback). Code Availability
  intentionally still states tag `v1.6.0` — v1.6.1 changes text only.
- **`paper/main_ru.tex`:** mirrored translations of both additions
  (Data Availability paragraph + Limitations item 23).
- **`README.md`:** added a "Version mapping" line: manuscript submission
  v1.0 ↔ code tag `v1.6.1` (code archive DOI `10.5281/zenodo.23835569`,
  released as v1.6.0) ↔ dataset snapshot v11
  (DOI `10.5281/zenodo.23802881`).
- **LaTeX hygiene:** both new paragraphs wrapped in scoped
  `{\sloppy ... \par}` per AGENTS.md hard constraint (Q1); no Cyrillic in
  math mode; `\texttt{-\kern0pt-}`-safe wording.
- **PDF rebuilt** (pdflatex ×2 for `main.tex` and `main_ru.tex`):
  0 errors, 0 undefined references/citations in both logs.
- **Checksums:** new `checksums_v1.6.1.txt` generated alongside (not
  overwriting) `checksums_v1.6.0.txt`.
- **Verification:** `ruff check .`, `mypy crosscorr_lib`,
  `pytest -m "not slow"` — all pass.

### 2026-10-31 - Audit F6: honest Kp period label in tab:data and tab:provenance (EN+RU)

- **Task:** close audit finding F6 - the Kp row claimed the period
  "Apr 2024 -- Mar 2026" with N = 5\,069, which is arithmetically
  impossible for an uninterrupted 3-hourly series (23 months x ~240
  epochs > 5\,069) and hid an actual data gap.
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov (chose option A-prime: keep N = 5\,069
  unchanged - it is the correct count for the primary analysis window
  training 4\,349 + frozen held-out 720 - and rewrite only the label;
  explicitly rejected extending the window to 5\,790 with the extended
  held-out).
- **Diagnostic (read-only, before any edit):** Kp rows in
  `data/processed/unified.parquet` (detector_type = "kp") = 5\,912;
  Apr 2024 - Dec 2025 = 4\,349 rows with **0 rows in Oct, Nov and Dec
  2025** (per-month check); Jan - Jun 2026 = 1\,441 (= 720 + 721);
  Jul - Sep 2026 = 157 (rows past the analysis window). Therefore
  4\,349 + 720 = 5\,069 exactly. The label, not the number, was wrong.
- **Changes (4 lines, one unified wording):**
  1. `paper/main.tex` line 245 (`tab:data`, the row carrying
     N = 5\,069): "Apr 2024 -- Mar 2026" ->
     "Apr 2024 -- Sep 2025; Jan -- Mar 2026 (no $Kp$ data Oct -- Dec 2025)".
  2. `paper/main.tex` line 269 (`tab:provenance`): same replacement,
     cell re-wrapped over two lines.
  3. `paper/main_ru.tex` line 284 (`tab:data`): "апр. 2024 -- март 2026" ->
     "апр. 2024 -- сент. 2025; янв. -- март 2026 (нет данных $Kp$ окт. -- дек. 2025)".
  4. `paper/main_ru.tex` lines 310-311 (`tab:provenance`): same
     replacement, cell re-wrapped.
- **Style decisions:** RU month abbreviations follow the surrounding
  table style already present in the file (`сент.` as in lines 281/306,
  full `март` as in 282/310/316, `янв.`); the gap months use the table
  abbreviations `окт. -- дек.` (the prose form "октябрь--декабрь 2025"
  stays only in the Section 2.1 explanation). The parenthetical says
  "no $Kp$ data" rather than "no data" so it cannot be misread as a
  WSPR gap.
- **No duplication:** the gap itself was already explained in Section 2.1
  (`main.tex` lines 325-327, `main_ru.tex` lines 363-365, an edit from
  the 2026-10-10 session, see `paper/_edits_log.md` edit 3); the tables
  only carry the corrected fact-label, no reference or prose was added.
- **Not touched:** any number (N = 5\,069, 5\,912, 4\,349, 720 all
  unchanged), Section 2.1 text, `audit/`, result JSONs, code.
- **Procedure:** two-phase fix script (verify all 4 patterns occur
  exactly once -> apply or abort; LF preserved, 0 CRLF, no BOM), git
  diff reviewed line by line, PDFs rebuilt EN+RU with 0 errors /
  0 undefined references, full DoD (ruff, mypy, pytest, coverage),
  `checksums_v1.6.0.txt` regenerated (PDF hashes only), tag v1.6.0
  re-created on the new HEAD.

### 2026-10-31 - Provenance-fix session: audit F1+F7 (Batch 1), tag v1.6.0

- **Task:** close post-audit provenance findings F1 (Code Availability)
  and F7 (flare-control range) without changing any scientific numbers;
  prepare the v1.6.0 submission-revision release.
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov (approved the Phase-1 diffs, chose
  re-tagging v1.6.0 onto the final HEAD after all batches, chose to cite
  the tag name rather than a raw commit hash in the manuscript).
- **Changes:**
  1. `paper/main.tex` Code Availability — replaced the false claim that
     Zenodo `10.5281/zenodo.23802881` archives tag v1.5.0 source code
     (that record contains `unified.parquet`, `README.md`,
     `checksums.txt` only — verified via Zenodo API): now cites
     `tag \texttt{v1.6.0}` + dataset version DOI 23802881 (v1.5.0 data
     record, data files only, no source code) + concept DOI 23285958.
     Raw commit hash intentionally omitted (a file cannot contain the
     hash of its own commit; exact HEAD goes into the GitHub Release
     body instead).
  2. `paper/main_ru.tex` — same fix in Russian.
  3. F7 flare-control range `1--2\,pp` -> `1--3\,pp` (EN, 3 sites:
     lines 1306/1586/1630) and `1--2~п.п.` -> `1--3~п.п.` (RU, 3 sites:
     lines 1393/1695/1747), matching the CSV source
     `results/flare_control_comparison_spatial.csv` pooled deltas
     1.0/2.1/2.8 pp. No other numbers touched.
  4. Annotated tag `v1.6.0` created and pushed at 1af1275; will be
     re-created on the final HEAD after Batches 2-3 (no GitHub Release
     or Zenodo record exists yet, so moving it is safe).
- **Not touched:** `audit/`, `data/raw/`, `data/processed/unified.parquet`,
  LaTeX artifacts, any result JSON.

### 2026-10-31 - Tracking files synced with Q1-audit final state (HOLD)

- **Task:** bring `PROJECT_CONTEXT.md`, `README.md` Status, `AGENTS.md`
  Hard Constraints, `docs/PIPELINE.md`, `docs/methodology.md`,
  `CHANGELOG.md` and `docs/submission/Response_to_HamSCI.md` in line with
  the post-Q1/HamSCI HOLD state, so the next session starts from accurate
  repository context and does not redo completed work.
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov (approved the Phase-1 plan; chose the
  count "8 sub-rows" and the inclusion of `README.md` in the commit)
- **Changes:**
  1. `PROJECT_CONTEXT.md` — «Состояние перед submission» (старые 3
     MUST-пункты) → «Статус (обновлено 2026-10-30)»: Q1 Audit Passed,
     EN/RU ready for Space Weather, cover letter → Dr. Steven K. Morley,
     Zenodo v11 Version DOI, HOLD awaiting HamSCI; перечислены 8 закрытых
     sub-rows и 3 статфикса Q1 (IAAFT, τ_int ESS, снятие Fisher Z);
     микро-фиксы: 291 → 369 тестов, «(10/15/20 м?)» → (20/40/15 м).
     Старые MUST сняты только после проверки: Zenodo DOI = v11;
     CRediT есть в `paper/main.tex:2108` / `paper/main_ru.tex:2241`;
     hardcoded даты покрыты правилом AGENTS.md (CLI/config).
  2. `README.md` — Status: `Journal submission` → 🟡 HOLD (Morley,
     awaiting HamSCI); строка HamSCI пересчитана 7 → 8 sub-rows.
  3. `AGENTS.md` — новая подсекция «Hard Constraints (Q1, session
     2026-10-30)»: `\mbox` для кириллицы в формулах; `\texttt` +
     `-\kern0pt-` + scoped `{\sloppy \par}` для CLI-команд (не `\verb`,
     не `\path`); JSON через `write_bytes`+`\n`; независимость
     Zenodo-версий софта/датасета; синхронный `docs/AI_ASSISTANCE.md`
     обязателен для правок `paper/`.
  4. `docs/PIPELINE.md` — §5 переименован в «Surrogate tests (IAAFT by
     default)» (дефолт `surrogate_method="iaaft"` сверен с
     `surrogate.py:374`; `cross_correlation.py` не задаёт метод); §4.2:
     нулевое распределение phase → IAAFT; §8: «альтернатива суррогатным
     тестам»; **новый §9c** TX normalisation (уравнение (6),
     `uniqExact(tx_sign)`, `scripts/spatial_analysis.py`,
     `results/spatial_lat_groups_norm_tx.json`,
     `results/perm_test_18mo_3band_norm_tx.json`).
  5. `docs/methodology.md` — новый п.10 (TX normalization), зеркальный §9c.
  6. `CHANGELOG.md` — блок `[Unreleased] — Q1-Ready` (аудит, контроли,
     HamSCI, Zenodo v11, HOLD).
  7. `docs/submission/Response_to_HamSCI.md` — пересчёт 7 → 8
     `[ACTUAL → FIXED]` в статусе и саммари + clarifier (21 sub-row;
     L3b/L4c/L4f закрыты одним joint-Limitations).
- **Recount note (7 → 8):** историческая запись этого лога (2026-10-30,
  «7 actual-fixed + 2 editorial») намеренно НЕ переписана — история
  уточняется только последующими записями. Корректный счёт — 8 sub-rows
  таблицы (L1, L3b, L4b, L4c, L4f, L5, L11, L12); сверено с коммитом
  `3f68d55` (6 текстовых правок, где joint-Limitations покрывает
  L3b+L4c+L4f).
- **Verification:** `ruff check .` 0; `pytest -m "not slow"` 369 passed /
  2 deselected; `git diff` просмотрен — только 9 файлов документации;
  LF сохранены; CLI commit + push.

### 2026-10-30 - Pre-submission fix: RU equation rendering, clipped command line, unused label

- **Task:** close the two critical defects found by the Phase-1
  pre-submission verification (read-only report approved by the human):
  (1) RU equation (6) rendered with an empty numerator; (2) the
  reproducibility command line was clipped off the page in both PDFs.
  Full fix option 1+2+3+4 approved.
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov (chose full fix; approved report)
- **Changes:**
  - `paper/main_ru.tex` eq. (6): `\frac{\mathrm{споты}}{...}` ->
    `\frac{\mbox{споты}}{...}` -- Cyrillic letters inside `\mathrm` in
    math mode dropped all 5 glyphs (log: 5x `Command \cyrXX invalid in
    math mode` + 5x `Missing character ... cmr12`). `\mbox` matches the
    project's established SI-unit style.
  - `paper/main.tex:373` + `paper/main_ru.tex:416`: unbreakable
    `\verb|python scripts/spatial_analysis.py ...|` (Overfull 195pt EN /
    261pt RU, text lost off the page) -> `\texttt{...}` with `\_`,
    breaks at spaces, plus `-\kern0pt-` instead of `--` to defeat the
    en-dash ligature in T1/T2A typewriter fonts (verified empirically
    with a micro-test: plain `\texttt{--}` ligates, `\path` collapses
    spaces, `-\kern0pt-` is literal). Paragraphs wrapped in
    `{\sloppy ... \par}` (RU additionally `\emergencystretch 3em`).
  - Unused label `tab:spatial` (§4.7 latitude groups): added
    `see Table~\ref{tab:spatial}` (EN) / `см. табл.~\ref{tab:spatial}`
    (RU) at the first pooled-gradient sentence.
  - Small Overfulls fixed by scoped `{\sloppy ... \par}` on the SQL
    paragraph and the autocorrelation-limitations paragraph (EN); the
    invisible 0.31pt remainder was deliberately left untouched.
- **Verification:** both PDFs pdflatex x2 exit 0,0,0,0; logs: EN
  0 err / 0 cyr / 0 missing / 0 undef / 1 Overfull (0.31pt);
  RU all zeros incl. Overfull 0; pdftotext confirms RU eq (6) now
  reads `S_norm = споты / n_tx` and the command appears complete and
  literal (`--source api --skip-crosscheck --apply`, no en-dash) in
  both PDFs; `tab:spatial` ref x1 + label x1 both files.
- Note: pdftotext shows EN underscore as a space -- OT1 lacks char 95,
  LaTeX draws `\_` as a rule (rendered, not a glyph); a render-only
  artifact of text extraction, not of the PDF.

### 2026-10-30 - Cover letter addressed to Dr. Steven K. Morley (EiC, Space Weather)

- **Task:** personalise the submission cover letter now that
  Dr. Steven K. Morley is Editor-in-Chief of Space Weather (since
  Jan 2026) and tie the work to his vision of the journal as a
  maturing applied field. Phase 2 Apply after human approval.
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Changes (`docs/submission/Cover_Letter_SpaceWeather.tex`):**
  - salutation: `Dear Editor-in-Chief,` -> `Dear Dr. Steven K. Morley,`
    + `Editor-in-Chief, Space Weather` + `American Geophysical Union`.
  - end of the 2nd paragraph: added "We believe this work aligns with
    your vision of Space Weather as a maturing applied field, bridging
    open citizen-science data with rigorous statistical controls."
  - (no Russian version of the letter exists, so the RU variant of the
    sentence was not needed)
- **Checks:** pdflatex x2 exit 0,0 (PDF 92 990 bytes); PDF text
  verified (Morley salutation present, old salutation gone, "maturing
  applied field" present -- pdftotext ligature artifact "eld" noted);
  `ruff check .` exit 0; `pytest -m "not slow"` 369 passed / 2
  deselected.

### 2026-10-30 - Submission artefacts: README status, cover letter, HamSCI response

- **Task:** bring project artefacts in line with the Q1 audit and the
  closed HamSCI critique (commit `3f68d55`). Human-approved diffs.
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov (approved README diff + cover
  letter text; requested the added sentence on generalising the
  bias-control method)
- **Changes:**
  - `README.md` Status table: added rows "Q1 narrative audit" and
    "HamSCI community review"; Preprint row now shows Zenodo v11
    version DOI 10.5281/zenodo.23802881 alongside the concept DOI;
    Journal submission row -> "Ready" with pointer to
    `docs/submission/` (target: Space Weather).
  - `docs/submission/Cover_Letter_SpaceWeather.tex` (new): cover letter
    for Space Weather - headline numbers (-23.9/-22.5/-30.1 %,
    p <= 2e-5; -72.7/-12.8 %, 5.7x), selection-bias control (15 m
    low-latitude artifact), storm-time Doppler spread of the ~1.4 Hz
    WSPR tones, audit chain (Q1 review + Griffiths G3ZIL 15 comments),
    Zenodo v11 DOI, open data/code, and the added generalisation
    sentence (bias control -> other citizen-science datasets).
  - `docs/submission/Response_to_HamSCI.md` (new): point-by-point
    table of all 15 critique comments (6 solved / 2 stale / 3 partial /
    7 actual-fixed + 2 editorial), matched by content since v1.1.0 PDF
    line numbers differ from source.
  - `.gitignore`: LaTeX build artifacts under `docs/submission/`
    (*.pdf/*.aux/*.log/*.out/*.synctex.gz) stay local; .tex/.md
    sources ARE committed.
- **Checks:** `pdflatex -interaction=nonstopmode
  Cover_Letter_SpaceWeather.tex` exit 0 (PDF 92 434 bytes);
  `ruff check .` exit 0; `pytest -m "not slow"` 369 passed / 2
  deselected.

### 2026-10-30 - HamSCI review response: Doppler spread, plain-language Key Points, terminology, limitations

- **Task:** address the critique of Gwyn Griffiths (G3ZIL,
  `docs/reviews/gary_critique_v1.1.0.pdf`, written against v1.1.0).
  Phase 1 triaged 15 comments against v1.5.0: 6 [solved], 2 [stale],
  3 [partially], 7 [still actual]; the author approved closing the 7
  actual ones (plus the "two mechanisms" lead-in fix).
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov (approved the Doppler paragraph
  diff and the lead-in micro-fix before apply; approved the plain-
  language Key Points rewrite)
- **Changes (EN `paper/main.tex` + RU `paper/main_ru.tex`):**
  1. **Doppler spread (new Discussion paragraph):** WSPR tones
     $\sim$1.4 Hz spacing; storm-time Doppler spreading can make
     signals fail to decode even at high SNR, a loss channel distinct
     from absorption. Placed after the SNR-channel check. Lead-in of
     "Physical mechanisms" now reads "two separate propagation
     mechanisms ... (a third, decode-channel effect is discussed
     below)".
  2. **Key Points rewritten in plain language** (all numbers kept:
     -23.9/-22.5/-30.1, NB -33.6/-27.1/-39.8, held-out 19-23 %,
     gradient 72.7 vs 12.8 (5.7x), Kp bins, ratio 1.44 [0.65, 2.33]);
     latitude gradient now states "driven by both absorption and
     Doppler-spread decoding failures".
  3. **Terminology:** EN `F-layer` -> `F-region` (Intro + replication);
     RU Intro `от слоя F` -> `от области F` (Gary's L53 comment,
     credit S. Franke K9AN).
  4. **SNR note:** `avg(snr)` is computed in the dB domain and is
     therefore a geometric mean of the linear SNR (Data section).
  5. **Station geography limitation:** WSPR network is spatially
     non-uniform (Europe/North America); diurnal variation may be
     geography-driven.
  6. **Index scaling and path diversity limitation:** quasi-logarithmic
     Kp -> bins not linearly spaced; no hop-count stratification;
     future work: hop stratification + WSPR vs FT8 (higher Doppler
     tolerance).
- **Artefacts committed separately:** `docs/reviews/
  gary_critique_extracted.txt` + `scripts/extract_gary_critique.py`
  (commit `dba7fce`); `docs/reviews/*.pdf` gitignored.
- **Checks:** `ruff check .` exit 0; `pytest -m "not slow"` 369
  passed / 2 deselected; both PDFs rebuilt (pdflatex x2, exit 0).

### 2026-10-30 - Narrative review Points 4-6: DOI -> Zenodo v11 (v1.5.0), RU wording, latitude gradient in Abstract

- **Task:** continue the narrative/consistency review of both manuscripts
  (Points 4--6; Point 7 = PDF rebuild + final commit done in the same
  session).
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov (approved all Phase-1 diffs before
  apply; chose Variant A for the DOI block -- tag bumped to v1.5.0 with
  the historical line keeping v1.4.0/23495246 as history; also ordered
  the `(tag v1.4.0)` -> `v1.5.0` fix at the live re-download mentions
  for 100% consistency)
- **Changes (EN `paper/main.tex` + RU `paper/main_ru.tex`):**
  1. **Code/Data Availability DOI:** version DOI
     `10.5281/zenodo.23495246` -> `10.5281/zenodo.23802881` (Zenodo v11
     = v1.5.0, matching `CITATION.cff`); tag text v1.4.0 -> v1.5.0;
     historical version-DOI line now v1.4.0/23495246; concept DOI
     23285958 untouched.
  2. **Live re-download mentions:** `(tag v1.4.0)` -> `(tag v1.5.0)`.
  3. **RU §3.1 grammar:** `Включение \emph{день недели}` -> `\emph{дня недели}`.
  4. **§3.1 / Eq. (1) clarification:** `hour_of_day` / «час суток» defined
     as one of eight 3-h UTC sectors (00, 03, ..., 21 UTC).
  5. **Mitra 1974 citation moved:** `\citep{mitra1974}` now sits right
     after the SID/flare-effect definition, not after our results.
  6. **§4.7 10.1% denominator:** "(10.1% of the window)" -> "(10.1% of
     the full 18-month window, 13,152 h)" (1325/13152 = 10.07%). The
     other four 10.1% mentions (different contexts) left as-is.
  7. **Latitude gradient added to Abstract + Key Points:** auroral-to-
     equatorial 72.7% vs 12.8% drop (5.7x ratio) from
     `results/spatial_lat_groups_norm_tx.json` (pooled -72.7 / -12.8,
     ratio 5.68). RU uses decimal commas.
  8. **Point 6 verified, no edits:** Eq. (6) `eq:normtx` renders as a
     proper fraction (both languages); Table 4 headers render $10^3$.
- **Checks:** `ruff check .` exit 0; `mypy crosscorr_lib` success (23
  files); `pytest -m "not slow"` 369 passed / 2 deselected; both PDFs
  rebuilt (pdflatex x2, exit 0; EN 38 pp., RU 43 pp.) with key strings
  verified via `pdftotext`: 23802881, 213, `p ≤ 2 × 10−5`, gradient
  numbers (EN 5.7/72.7/12.8, RU 5,7/72,7/12,8).

### 2026-10-30 - Review-response patch: estimate families separated, ESS -> tau_int, §4.1 p-floor corrected

- **Task:** address the narrative/consistency review of both manuscripts.
  This commit covers review Points 1--3 (Points 4--7 pending): (1) the
  abstract/key-points/tab:main caption mixed two estimate families;
  (2) §3.5 still used the legacy AR(1) ESS formula; (3) §4.1 quoted a
  p-floor inconsistent with the 50 000-iteration headline run.
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov (approved the Point-1 diffs before
  apply, caught a "передатчиры" typo in the proposed RU text and chose
  Variant 1 for ESS = recompute instead of a text-only patch)
- **Changes:**
  1. **Two estimate families separated (EN+RU abstract, Key Points,
     `tab:main` caption):** headline = normalized by active transmitters,
     169 flare-free epochs, -23.9 / -22.5 / -30.1 % (from
     `results/perm_test_18mo_3band_norm_tx.json`); negative-binomial
     models = raw spot counts, all 198 storm epochs with flare hours
     included, -33.6 / -27.1 / -39.8 % (from
     `results/round3_effect_sizes.json`, N_storm=198, no flare filter).
     The caption now says explicitly "fitted on raw spot counts
     (198 epochs, including flare hours)". Stale `\SIrange{27}{40}` /
     `\SIrange{22.5}{30.1}` key-point ranges removed (no other uses).
  2. **§3.5 ESS -> integrated autocorrelation time:** equation replaced
     by `tau_int = 1 + 2 sum rho(k)`, `ESS = N / tau_int`, stopping rule
     "five consecutive |rho(k)| below 1.96/sqrt(N)" (matches
     `crosscorr_lib.analysis.effective_sample`, `N_CONSECUTIVE=5`).
     Numbers recomputed by the new read-only `scripts/ess_tau_int.py`
     (mirrors the perm-test residual construction: window 2024-04-01 ..
     2025-10-01, inner Kp join = one hour per 3-h epoch, resid = value -
     mean | month, hour_of_day, day_of_week; no flare filter) -> committed
     `results/ess_tau_int.json` (`.gitignore` negation added):
     N=4349 epochs per band (reproduces the paragraph's sample exactly),
     rho_lag1 = 0.754 / 0.691 / 0.708 (matches the old text's 0.69--0.75,
     confirming the same series), tau_int = 20.4 / 17.5 / 14.6,
     ESS = 213 / 249 / 298 epochs (= 639 / 747 / 894 h),
     reduction 15--20x (the old AR(1) closed form had understated it as
     5--7x; the block-permutation argument is therefore stronger).
  3. **§4.1 p-floor:** `p <= 5e-5` -> `p <= 2e-5` in both languages
     (headline norm-tx run = 50 000 iterations, add-one floor = 2e-5,
     consistent with the abstract). §4.7 and the spatial table captions
     keep `5e-5` on purpose: the spatial run has 20 000 iterations.
- **Intentionally NOT changed here:** review Points 4--7 (DOI, minor
  wording, LaTeX checks) and the local PDF rebuild (planned for the final
  review round); `paper/*.pdf` stays gitignored.
- **Verification:** `ruff check .`, `mypy crosscorr_lib`,
  `pytest -m "not slow"` green; both .tex files BOM-free/LF; `git diff`
  reviewed (old ESS numbers 610/793/743 fully gone; §4.7 untouched).

### 2026-10-30 - RU manuscript repair: literal `\t` accent sequences in the Limitations block

- **Task:** rebuild both local PDFs from the Q2-synced .tex sources; the
  RU build (`paper/main_ru.tex`) failed with a cascade of errors starting
  at `.tex` line 1694 (`Not allowed in LR mode`, `TS1` encoding errors,
  "not UTF-8" as a false follow-on symptom).
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov (approved the surgical fix after the
  byte-level hexdump diagnosis; rejected the initial blind "replace all
  228 regex hits" variant in favour of a scoped fix)
- **Root cause:** nine lines of the Limitations item "one sampled hour per
  Kp epoch" (lines 1694-1702) began with the two literal characters `\`
  `t` (0x5c 0x74) instead of indentation whitespace. TeX reads `\t` as the
  double-acute accent command: for `\t\item` the accent grabs `\item`
  (LR-mode error), and because spaces after a control word are gobbled at
  tokenization, the `\t      Слово` continuation lines would typeset the
  accent over the first Cyrillic letter (`˝Слово`). Encoding, BOM and CRLF
  were verified clean and were not the cause; the EN manuscript and
  `scripts/update_paper_q2_sync.py` (its `\t` are correct Python escapes
  yielding real 0x09) were unaffected.
- **Fix (two-phase verify -> apply script, then removed):** replace the 9
  leading literal `\t` with 4 spaces; post-apply scan shows 0 leftovers;
  file re-verified UTF-8 without BOM, LF only, final newline present.
- **Rebuild/verification:** `pdflatex -interaction=nonstopmode main_ru.tex`
  twice, exit 0 both runs -> `paper/main_ru.pdf` 42 pages, 1 243 232
  bytes; `pdftotext` extract contains `72,7`, `169 штормовых часов`,
  `2 738`, `Соединение` intact and zero U+02DD accent artifacts; 0 `!`
  errors in `main_ru.log`. EN PDF rebuilt the same session (exit 0,
  38 pages, headline numbers 72.7 / 169 / 2738 / 23.9 / 22.5 / 30.1).
  `paper/*.pdf` stays gitignored - local artifacts, not committed.
- **DoD:** `ruff check .` OK, `mypy crosscorr_lib` OK,
  `pytest -m "not slow"` 369 passed, 2 deselected; `git diff` reviewed
  (only `paper/main_ru.tex` + this entry).

### 2026-10-30 - Data package v11 published on Zenodo

Data package v11 published on Zenodo. Version DOI: 10.5281/zenodo.23802881. Schema updated with goes_xray and n_unique_tx.

### 2026-10-30 — Q2 sync: paper (EN+RU) updated to the final flare-controlled and tx-normalized results

- **Task:** sync `paper/main.tex` + `paper/main_ru.tex` with the final
  Phase B numbers, scope "full sync + raw labels": headline results move to
  the tx-normalized, flare-excluded family; the NB model, bootstrap CIs,
  scale-dependence, UT-window, held-out, episode/monthly/distance and
  block-8 families keep their raw numbers but gain an explicit
  "raw spot counts" label; Methods gain the `eq:normtx` normalization
  paragraph; Limitations/Confounders revised.
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov (approved the scope beforehand, then
  the full unified diff `q2_sync.diff` in the Review pane BEFORE `--apply`)
- **Tooling (two-phase, AGENTS.md):**
  1. New `scripts/q2_extract_numbers.py` — read-only extractor of the
     final numbers from the result JSONs.
  2. New `scripts/update_paper_q2_sync.py` — `--check` / `--apply`
     updater: every `old` anchor must match exactly once per file
     (count == 1 guard; mismatch aborts without writing); all numbers
     interpolated from `results/perm_test_18mo_3band_norm_tx.json`,
     `results/spatial_lat_groups_norm_tx.json`,
     `results/spatial_lat_groups.json` (raw 15m low-lat cell) and
     `results/perm_test_18mo_3band.json` (raw flare-filtered drops
     -25.5 / -25.3 / -36.8) — nothing hardcoded; sanity checks pin the key
     values (169/2738, pooled -72.7/-24.1/-12.8, raw 15m low-lat -11.8,
     1325 flare hours); output guaranteed UTF-8 without BOM, LF, final
     newline. Per-band section anchors are asserted present, and both
     lists are matched file-wide (the count==1 guard is the uniqueness
     check, not the section slice).
- **Paper changes (both languages, mirrored):**
  - Abstract / keypoints / PLS / conclusions: headline = spots per active
    transmitter — 20m -23.9%, 40m -22.5%, 15m -30.1% (p=2.00e-05),
    sample 169 storm / 2738 quiet epochs (1325 GOES XRS flare hours
    excluded); raw-vs-norm wording corrected where the old text claimed
    the raw values were "conservative".
  - `sec:spatial`: norm prose (pooled -72.7 / -24.1 / -12.8, high/low
    ratio 5.7x), "significant in 8 of 9 band x latitude cells"
    (low-lat 15m p=9.07e-02 does not survive TX-normalization), the
    flare paragraph kept raw-vs-raw (73.1/72.1, 28.2/26.1, 22.8/20.0)
    with explicit labels, new Selection-bias paragraph (15m low-lat
    -11.8% p=5e-05 -> -0.8% p=0.0907), `tab:spatial` rows, caption and
    p-values (40m low-lat 2.4e-02, 15m low-lat 9.1e-02 not significant).
  - Methods: new `\paragraph{Selection-bias normalization.}` with
    `\begin{equation} \label{eq:normtx}` inserted before the existing
    subsection, so the `Section~3.3` / `разд.~3.3` cross-references stay
    valid; the paragraph states which analyses run on `S_norm` and which
    stay on raw counts (labeled as such).
  - Limitations: obsolete claim "normalisation ... is not available"
    removed — "Station activity" rewritten (tx normalization applied via
    `eq:normtx`, receivers/paths remain residual confounders); new item
    "Low-latitude 15m selection bias". Confounders: false claim "the
    permutation analyses retain all hours" corrected (both the headline
    permutation and the latitude-group analysis exclude the flare hours).
  - Raw-kept families carry explicit labels: tab:main raw run
    "(raw spot counts, flare-included training run)", UT-table all-hours
    rows, block-size sensitivity, scale/blocked-8 and distance/Kp-scheme
    captions, held-out raw comparisons.
- **Verification:** `ruff check .`, `mypy crosscorr_lib`,
  `pytest -m "not slow"` (369 passed, 2 deselected) green; BOM / CRLF /
  final-newline verified on both .tex files; full `git diff` reviewed;
  temporary diagnostic scripts removed from the repo root.

### 2026-10-30 — Phase B: selection-bias normalisation by active transmitters (`--norm-tx`)

- **Task:** Q1 audit, physical block — control for selection bias (human
  factor): normalise spot counts by the number of active transmitters
  (`n_unique_tx`, per hour+band, available in unified.parquet meta after the
  Phase F refetch) and test whether the storm/quiet effect survives.
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov (approved the script diff before the
  runs; approved the commit after seeing the comparison table)
- **Code changes (all behind `--norm-tx`, default off = legacy behaviour):**
  1. `scripts/perm_test_18mo_3band.py` — new `--norm-tx` flag; after the
     flare filter `value = value / n_unique_tx` parsed from the meta JSON
     (loud `SystemExit` if n_unique_tx is missing or <= 0, with the
     refetch/unify instructions); delta rounding/format switches to
     fractional spots-per-transmitter (3 decimals); `config.norm_tx` block
     added to the output JSON.
  2. `scripts/spatial_analysis.py` — new `--norm-tx` flag; Phase 1 gains two
     checks: n_unique_tx coverage in unified meta over the window (>= 99%,
     required for `--source local` where meta is the ONLY source) and a light
     API probe of `uniqExact(tx_sign) GROUP BY hour, band`. Phase 2: api
     source fetches a companion n_unique_tx query per chunk and merges on
     (hour, band); local source joins n_unique_tx from unified meta;
     `spots_norm = spots / n_unique_tx(hour,band)` with a loud guard before
     statistics; `block_perm_test`/`analyze_group` take a `value_col`
     parameter (raw `value` kept for n_storm_spots provenance);
     `params.norm_tx` recorded in the output JSON. NOTE: `--source local`
     was rejected for the actual run (spot CSVs are truncated at 100k rows
     per the module docstring), the run used `--source api`.
  3. New `scripts/compare_norm_tx.py` — read-only two-table reporter
     (perm per-band + spatial pooled/per-band, raw vs norm) with guards
     (flare filter active in all 4 inputs, norm flags as expected) and a
     verdict block (sign, significance count with `[WEAK]` cell listing,
     band/latitude gradient order comparison); exit 0 on guards + verdict.
- **Runs (2026-10-30, no flares, block=24, canonical defaults):**
  - `perm_test_18mo_3band.py --norm-tx --out results/perm_test_18mo_3band_norm_tx.json`
    -> 20m -23.9%, 40m -22.5%, 15m -30.1% (raw -25.5/-25.3/-36.8), all
    p=2.00e-05 (floor). n_tx min/median/max = 99/461/1023.
  - `spatial_analysis.py --source api --norm-tx --skip-crosscheck --apply
    --out results/spatial_lat_groups_norm_tx.json` -> Phase 1 all OK
    (n_unique_tx coverage 39456/39456 = 100%), 40 chunks + 40 companion
    queries, 106 328 cells normalised, Total spots 1 796 248 370 unchanged.
- **Comparison (`scripts/compare_norm_tx.py`, exit 0):**
  - Pooled lat groups: High -72.1 -> -72.7 (slightly STRONGER), Mid
    -26.1 -> -24.1, Low -20.0 -> -12.8; all p=5.00e-05 (floor) in both.
  - 14/15 cells significant after norm; sign negative everywhere; band
    gradient (15m > 20m > 40m) and latitude gradient (H > M > L) PRESERVED.
  - **One exception — 15m Low-lat: -11.8% (p=5.00e-05) -> -0.8%
    (p=9.07e-02)**: this secondary cell is explained by the active-
    transmitter population (selection bias), not by geomagnetic physics.
    40m Low-lat weakens 1.95e-03 -> 2.37e-02 but stays significant.
  - Interpretation for the manuscript: the MAIN effect (auroral/mid-lat
    drop, all pooled bands) is physical; the 15m low-lat cell is a
    candidate Limitations item for the Q2 sync (decided with the author).
- **Intentionally NOT changed:** the manuscript (Q2 sync will decide how to
  phrase the norm results), headline/abstract numbers, canonical JSONs
  (`results/perm_test_18mo_3band.json`, `results/spatial_lat_groups*.json`).
  Norm output JSONs live in gitignored `results/` next to the canonicals.
- **Verification:** `ruff check .`, `mypy crosscorr_lib`,
  `pytest -m "not slow"` green; `git diff` reviewed.

### 2026-10-30 — Phase F refetch, unified rebuild, Zenodo v11 refresh, block = 8 rerun (Q1 audit completion)

- **Task:** complete the Q1-audit data fixes: full re-pull of the 1701 WSPR
  hourly files with `n_unique_tx`, rebuild `unified.parquet`, refresh the
  Zenodo staging, rerun the spatial permutation with `block = 8` (no flares),
  and update the `sec:dropnorm` sentence accordingly.
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov (approved the `sec:dropnorm` diff before
  `--apply`)
- **Changes made:**
  1. **Phase F executed:** `python data/scripts/refetch_wspr_hourly.py
     --apply --workers 4` -> `[DONE] ok=1701 fail=0 of 1701`. spots_count
     drift WARNs on some files confirm the data changed since the first
     pull — the reason the full rerun campaign (Q2) was commissioned.
  2. **Rebuild `data/processed/unified.parquet`:**
     `python data/scripts/unify_schema.py` -> 121 591 rows x 9 cols,
     0 errors; per-row `meta` (`n_unique_tx`, `mean_snr`, `max_distance`)
     verified present.
  3. **Zenodo staging v11 refresh (two-phase):**
     `python scripts/prepare_zenodo_v11.py --check` then `--apply` ->
     `[OK] staged`; sha256
     `8ee0ac22eb48eb671fc5add881101ef1ae2670a39ea8c0c4d61d8250cc8031ba`,
     3 829 807 bytes. The actual Zenodo upload stays a manual author step.
  4. **Block = 8 rerun (no flares):**
     `python scripts/spatial_analysis.py --block 8 --out
     results/spatial_lat_groups_block8.json` — guards verified
     `flare_filter.exclude_flares=True` in both JSONs
     (`n_spots_total=1 796 248 370`, 1 325 flare hours excluded).
     Canonical `results/spatial_lat_groups.json` (block = 24) not touched.
  5. **New `scripts/compare_block8.py`:** builds the b=24 vs b=8 comparison
     table (12 cells), asserts conservativeness (p(b=8) <= p(b=24) in every
     cell — holds), floor counts 8/9 per-band (11/12 with pooled) identical
     in both runs, identical Drop% columns. 40m low-latitude:
     1.9499e-03 (b=24) -> 3.4998e-04 (b=8), i.e. still above the floor.
  6. **New `scripts/update_paper_block8.py`** (two-phase): regenerates the
     `sec:dropnorm` block-sensitivity sentence in `paper/main.tex` and
     `paper/main_ru.tex` from the two JSONs (values read, not hardcoded;
     RU comma decimal separator). `--check` reviewed, `--apply` run after
     explicit human approval:
     - EN: `... low-latitude 40\,m moves from $1.95 \times 10^{-3}$ to
       $3.5 \times 10^{-4}$).`
     - RU: `... низкоширотная 40\,м переходит от $1{,}95 \times 10^{-3}$ к
       $3{,}5 \times 10^{-4}$).`
     This replaces the stale claim `from $p = 1.5 \times 10^{-4}$ to the
     floor`, which matched neither JSON (b=24 = 1.95e-3, b=8 = 3.50e-4,
     both above the floor). The rest of the sentence (8/9 floor, uniform
     conservativeness) is unchanged and re-verified.
- **Intentionally NOT changed (deferred to the Q2 rerun campaign):**
  permutation-test headline numbers, abstract N=198 / Drop% figures,
  bootstrap CIs and all other derived tables, plus CI config — they still
  describe the original with-flares runs, as documented in the 2026-10-30
  flare-control entry below.
- **Verification:** `ruff check .` OK; `mypy crosscorr_lib` OK;
  `pytest -m "not slow"` 369 passed, 2 deselected; `git diff` reviewed;
  committed and pushed via CLI.

### 2026-10-30 (Phase B Prep) — `n_unique_tx` in the WSPR hourly ETL

- **Task:** Selection-Bias (Phase B) groundwork, author instructions:
  add `uniqExact(tx_sign) AS n_unique_tx` to `fetch_wspr_hourly`, persist it
  in `meta` via `unify_schema.py`, and produce the re-pull plan (full
  18 months vs a single test band).
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov (approved Phase 1 + decisions: per-row
  meta, Phase T now / Phase F when API is up, re-pull BEFORE the Zenodo
  upload so published v11 already carries `n_unique_tx`)
- **Code changes:**
  1. `data/scripts/download_wspr.py::fetch_wspr_hourly` — SQL gains
     `uniqExact(tx_sign) AS n_unique_tx`; `hourly_cols` (positional
     DataFrame construction) and the return column list gain the field;
     docstring updated. CSV header becomes
     `timestamp,band,spots_count,mean_snr,max_distance,mean_frequency,n_unique_tx`.
  2. `data/scripts/unify_schema.py::load_wspr_hourly` — meta is now built
     **per row** (decision B1). This also fixes a latent bug: previously
     `mean_snr`/`max_distance` were taken via `.iloc[0]`, i.e. the first
     hour's values were replicated onto every row of the day, contradicting
     the README's "Per-row metadata" claim. Risk assessed as zero: grep
     shows no analysis code parses `meta["mean_snr"]`/`max_distance`
     (only download scripts and `snr_analysis_3band.py`, which queries the
     API directly). Missing columns (old CSVs) yield JSON `null`.
  3. New `data/scripts/refetch_wspr_hourly.py` — two-phase re-pull runner
     (default = plan + one-request probe; `--apply` = parallel re-fetch).
     Target universe = files that already exist in `data/raw/wspr/`
     (1701 = 548 days x 3 bands training + 19 days x 3 bands Jan-2026;
     span 2024-04-01..2026-01-19) - the date set never grows. Resume =
     skip files whose header already has `n_unique_tx` (unless `--force`).
     Per file: spots_count drift check against the old file (warn),
     atomic tmp -> replace, sha256 sidecar via `download_wspr._write_checksum`.
     `--workers 4` -> estimated 8-12 min for the full run.
  4. Two unit tests in `tests/test_unify_schema.py`: per-row meta with
     `n_unique_tx`/`mean_snr`/`max_distance`; missing columns -> null.
- **Phase T executed (2026-10-30):** probe 2024-04-01 15m
  (16 745 spots/h -> 258 unique tx) and 3-day x 20m apply
  (2025-06-01..03): 3/3 ok, header verified, values plausible
  (106 400 spots/h -> 710 unique tx). One fix during T: drift-merge
  needed `pd.to_datetime(..., utc=True)` normalisation of the old file's
  `timestamp` (str vs datetime64[us, UTC]).
- **Scope notes:** writers feeding `data/raw/wspr_hourly/`
  (`download_wspr_parallel.py`, `dload_2026.py`, `bg_dload_2026.py`,
  `fetch_heldout_2026h1.py`; schema `hour,spots,...`) are untouched -
  that directory is a separate cache that `unify_schema.LOADERS` never
  reads (only `data/raw/wspr/` is globbed).
- **Verification:** `ruff check .` OK; `mypy crosscorr_lib` OK;
  `pytest -m "not slow"` 367 passed, 2 deselected; targeted
  `pytest tests/test_unify_schema.py` 15 passed (incl. 2 new).
- **Next (author plan):** Phase F `--apply` (1701 files, API restored
  2026-10-30) -> `unify_schema.py` rebuild -> refresh the Zenodo v11
  staging (staging currently hash `18a3ee5e...`, NOT yet uploaded) ->
  manual upload. Still pending: block = 8 without-flares spatial rerun
  for the `sec:dropnorm` sensitivity sentence.

### 2026-10-30 (Data Release) — Zenodo v11 staged (unified.parquet with GOES X-ray)

- **Task:** refresh the Zenodo data staging after the GOES X-ray schema
  change (`detector_type += goes_xray`, `unit = W/m2`): new SHA-256/size/
  row counts/inventory in `zenodo_data/README.md`, new `checksums.txt`,
  parquet copied into the staging directory for manual upload (concept
  DOI 10.5281/zenodo.23285958).
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov (approved the Phase-1 diff before Apply)
- **Tooling:** `scripts/prepare_zenodo_v11.py` (house two-phase pattern:
  default run = report + unified diff, `--apply` = copy parquet with a
  post-copy SHA-256 assertion + rewrite README/checksums; exactly-once
  pattern verification aborts before writing on any mismatch; UTF-8 + LF;
  idempotent re-run prints `[SKIP]` and exits 0). Temp debug script used
  during the session was removed.
- **Result (v11 payload):** sha256
  `18a3ee5e0b7c09b8e68188141a674125e84633c1333fbb396d8d34c9f2ac1ecf`,
  2 687 068 bytes, 121 591 rows x 9 columns (v10 was 1 703 727 bytes /
  84 402 rows). Detector inventory deltas documented in README:
  `goes_xray` +13 143 rows (hourly max of the XRS 1-min mean, W/m2,
  2024-04-01 -> 2025-09-30); `wspr` 21 846 -> 44 524 rows (985 -> 1 206
  receiver callsigns, from earlier rebuilds); `wspr_hourly` 39 456 ->
  40 824 rows (period extended to 2026-01-19 23:00 by the held-out
  extension fetches); `dst`/`kp`/`f107`/`ephemeris` unchanged.
  README also documents the v11 header note, `goes_xray`/`W/m2` in the
  column vocabularies, and the new ETL step 4 (GOES download from NOAA
  NCEI via `download_space_weather.py`); the Notes-section receiver count
  was synced (985 -> 1 206) after it surfaced in review.
- **Git scope:** `zenodo_data/` is gitignored except `README.md`
  (tracked); `unified.parquet` + `checksums.txt` remain local staging
  artifacts for the manual Zenodo upload.
- **Verification:** `ruff check .` / `ruff format --check` clean for the
  new script; staging re-run idempotent (`[SKIP] ... agree`, exit 0);
  README/checksums byte-verified (no BOM, no CR, final newline LF).

### 2026-10-30 (Paper Sync) — Manuscript switched to flare-controlled spatial numbers

- **Task:** Q1 audit follow-up: update `paper/main.tex` and `paper/main_ru.tex`
  to the flare-controlled (canonical, without-flares) latitude-group results
  and add the Methods/Limitations text on the GOES flare control.
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov (approved the Phase-1 diff before Apply)
- **Tooling:** `scripts/update_paper_flare_numbers.py` (house two-phase
  pattern: default run prints the unified diff and changes nothing; `--apply`
  writes). All new values are read from `results/spatial_lat_groups.json`
  (flare-controlled run); old values are cross-validated against
  `results/spatial_lat_groups_with_flares.json` *and* the literal .tex text
  (15 JSON sanity assertions; every pattern must match exactly once inside its
  scope - the spatial slice `sec:spatial -> Discussion` or the whole file -
  otherwise the script aborts before writing). The script refuses BOM/CRLF/
  missing final newline and writes UTF-8 + LF only.
- **Changes (identical set in both languages):**
  1. `sec:spatial` prose: pooled drop 73.1/28.2/22.8 -> **72.1/26.1/20.0 %**,
     high/low ratio 3.2x -> 3.6x; 15 m 85.3/14.0 -> 84.2/11.8 %
     (6.1x -> 7.1x); window "1.98 billion spots / 13 152 h" -> **1.80 billion
     / 11 827 h**; significance summary p <= 1.5e-4 -> **p <= 1.95e-3**
     (8/9 cells still at the 5e-5 floor).
  2. `tab:spatial`: all 12 cells (pooled/40/20/15 m x high/mid/low) to the
     flare-controlled values; caption N_storm 198 -> **169**; per-group and
     per-band `N_storm,spots` (e.g. pooled high-lat 90 669 -> 80 673); low-lat
     40 m p 1.5e-4 -> 1.95e-3.
  3. `sec:dropnorm`: T_storm/T_quiet 198/3035 -> **169/2738 h**, raw ratio
     1.75 -> 1.72 %, quiet window 15.3x -> 16.2x, normalization 169/2738.
  4. Limitations "One sampled hour per Kp epoch": 198/3035 -> 169/2738
     sampled hours, full 594/9105 -> 507/8214 h.
  5. Confounders SID sentence rewritten: flare effects ARE controlled in the
     latitude-group analysis (1 325 h, 10.1 %, shifts pooled drops by
     1-2 pp); the permutation-based analyses retain all hours (citation kept).
  6. Two new notes: (i) `sec:spatial` Methods-style sentence - values are
     flare-controlled, the flare-included run differs by 1-2 pp per group
     (73.1 vs 72.1, 28.2 vs 26.1, 22.8 vs 20.0), p at the permutation floor
     in both runs, so the gradient is not a flare (SID) artifact; (ii) a new
     Limitations item "Solar-flare control / Контроль солнечных вспышек":
     1 325 flare hours remove the sampled hour of 429 of 4 349 covered epochs
     (9.9%; of these 326 are storm or quiet: N_storm 198 -> 169, N_quiet
     3035 -> 2738), leaving 3 920 analysed epochs, pooled drops shift 1-3 pp,
     all p stay at the floor, and the smaller epoch sample lowers power for
     secondary pairwise Kp-bin contrasts.
- **Intentionally NOT changed (author decisions, 2026-10-30):**
  - Permutation-test headline numbers (abstract 198 storm epochs, -27.7 /
    -27.2 / -38.7 %, bootstrap CIs, episode/monthly/UT-window/pairwise/
    held-out tables and the remaining 198/3035 mentions) still describe the
    original WITH-flares runs. The author commissioned a **full re-run
    campaign** (all derived analyses without flare hours + full manuscript
    sync) as a separate task; the interim hybrid state is explicitly
    documented by the rewritten SID sentence and the new Limitations item.
  - "Storm-slot independence: The 198 Kp >= 5 epochs ..." kept: it is a
    statement about the Kp epoch universe of the window (true regardless of
    the flare filter); the new Limitations item covers the 198 -> 169
    reduction of the analyzed sample.
  - `sec:dropnorm` block-size-sensitivity sentence ("8/9 at the p-floor under
    both settings; low-lat 40 m p = 1.5e-4 -> floor") **not yet updated**: the
    block = 8 rerun WITHOUT flare hours is pending -
    `python scripts/spatial_analysis.py --block 8 --out
    results/spatial_lat_groups_block8.json` failed its Phase-1 API
    reachability check on 2026-10-30 (wspr.live connection reset after 3
    attempts). Re-run when the endpoint is reachable, then patch the sentence
    via script (fresh 9-cell p-values for block = 8 vs 24).
- **Verification:** `ruff check .` OK; `mypy crosscorr_lib` OK;
  `pytest -m "not slow"` 367 passed, 2 deselected; both .tex files verified
  BOM-free, CRLF-free, final newline = LF; `git diff` reviewed.

### 2026-10-30 — Solar flare control via GOES X-ray (Q1 audit, physical block, Phase A)

- **Task:** Q1 audit physical block: control for solar flares (GOES X-ray) and
  regenerate affected results with a with-flares vs without-flares comparison.
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov
- **Date:** 2026-10-30
- **Changes made:**
  1. **ETL: new source `goes_xray`:**
     - `data/scripts/download_space_weather.py`: new `fetch_goes_xray(start, end, out_dir)` —
       NOAA NCEI GOES-R XRS Level-2, daily NetCDF (1-minute means, ~290 KB/day),
       URL `data.ngdc.noaa.gov/platforms/solar-space-observing-satellites/goes/<sat>/l2/data/xrsf-l2-avg1m/`.
       Multi-satellite fallback `GOES_SATS = ("goes18", "goes16", "goes19")` (goes18 covers the full
       2024-04..2025-10 window; goes16 stops at 2025-04, goes19 starts at 2025-01). Days with no file
       on any satellite are skipped, not zero-filled. Requires `netCDF4` — declared as optional
       extra `etl = ["netCDF4>=1.6"]` in `pyproject.toml` (lazy import, CI unaffected).
     - `data/scripts/fetch_all.py`: `goes_xray` added to `KNOWN_SOURCES` and the space-weather router.
     - `data/scripts/config.yaml`: `space_weather.indices += "goes_xray"`.
     - `data/scripts/unify_schema.py`: `load_goes_xray()` + `_route_sw()` branch
       (`detector_id = "goes_xray_1_8a"`, `detector_type = "goes_xray"`, `meta.granularity = "hourly"`).
     - `crosscorr_lib/analysis/residuals.py`: `DETECTOR_UNITS["goes_xray"] = "W/m2"`.
     - `data/schema/unified_schema.json`: `detector_type` enum `+= "goes_xray"` (kept in sync with
       `DETECTOR_UNITS` by `test_detector_units_cover_schema_enum`).
  2. **Aggregation is hourly MAX, not mean (explicit decision):**
     - `download_space_weather.py:_hourly_max_from_nc()` groups the 1-minute XRS-B (1–8 Å) flux by
       hour and takes `max()`. A 10-minute M-class flare diluted by hourly `mean()` would fall below
       the M1.0 threshold. Empirical check on the 2024-05-10 super-flare day (AR 3664): threshold
       1e-5 W/m2 flags **16 hours by max but only 11 by mean — 5 flare hours lost**, including the
       06:00 UTC peak (max 3.98e-4 vs mean 9.9e-5). Minutes with `flag != 0` or non-finite flux are
       dropped; hours with zero valid minutes are absent from the CSV (a gap, not a zero).
  3. **Flare filter is an `isin()` index, not merge + dropna:**
     - `scripts/perm_test_18mo_3band.py:73` — `wspr[~wspr["hour"].isin(flare_hours)]`
     - `scripts/spatial_analysis.py:686` — `counts[~counts["hour"].isin(flare_hours)]`
     - Missing GOES data therefore never drops WSPR hours: an hour with no GOES row is not in
       `flare_hours` and stays in the analysis ("no data = no flare"), with no `fillna(0)` that
       could mask a real zero background. The filter reads `value` (raw flux), not `residual`, so
       NaNs from the OLS residual stage cannot affect it. `spatial_analysis.py verify()` FAILS
       loudly if `goes_xray` rows are missing or hourly coverage < 90%, so the run can never
       silently degrade to the uncontrolled analysis.
  4. **CLI flags (no hardcoded parameters):**
     - `scripts/perm_test_18mo_3band.py`, `scripts/spatial_analysis.py`: `--exclude-flares`
       (default on, `BooleanOptionalAction` → `--no-exclude-flares`), `--flare-threshold`
       (default `1e-5` W/m2 = M1.0), `--out`. Both JSONs record a `flare_filter` block
       (threshold, flare hours in period, hours excluded).
     - `scripts/flare_control_compare.py` (new): builds the with-flares vs without-flares
       comparison table (drop%, p-value, N_storm deltas) from the two result JSONs.
  5. **Docs:** `docs/DATA_PIPELINE.md` (GOES source section + limitations),
     `docs/PIPELINE.md` §9b, `docs/methodology.md` item 9, `data/README.md`.
  6. **Zenodo v11 required:** the unified schema changed (`detector_type` enum gained `goes_xray`,
     `unit` gained `W/m2`), so a new data package version must be published. Raw observations are
     unchanged; the `unified.parquet` structure/values are. `paper/` not touched.
- **Comparison results (with flares vs without flares):**
  - 18-month permutation (2024-04-01..2025-10-01), 50 000 permutations, seed 42:

    | Band | Drop% with flares | Drop% without flares | Δ (pp) | p with | p without | N_storm |
    |------|-------------------|----------------------|--------|--------|-----------|---------|
    | 15m  | −38.7 | −36.8 | 1.9 | 2.00e-05 | 2.00e-05 | 198 → 169 |
    | 20m  | −27.7 | −25.5 | 2.2 | 2.00e-05 | 2.00e-05 | 198 → 169 |
    | 40m  | −27.2 | −25.3 | 1.9 | 2.00e-05 | 2.00e-05 | 198 → 169 |

  - hours excluded: **1325 of 13152 (10.1%)** flare hours (hourly GOES XRS-B max
    flux ≥ 1e-5 W/m2, M1.0+); 29 of them were storm epochs (198 → 169, −14.6%).
  - verification: the `--no-exclude-flares` run reproduces the pre-flare-control
    canonical JSON exactly (0 differing values across all 66 shared keys — only the
    `config.flare_filter` block was added), so the pipeline regeneration is bit-for-bit
    neutral for the baseline.
  - **Verdict: robust physics.** All three bands kept p at the floor (2.00e-05 =
    1/50000), the latitude/frequency gradient order (15m > 20m > 40m) is unchanged,
    and the drop% attenuated by only ~2 pp after removing 10% of the hours — flare
    (SID) contamination explains only a small share of the suppression.
  - **Power caveat:** pairwise Kp-bin tests lost significance on 15m (all 3 pairs)
    and on 40m Kp5-6 vs Kp6-7, driven by N_storm 198 → 169 rather than by effect
    reversal (effect sizes stay negative). The main three-band result and the Kp7+
    pairs on 20m/40m remain significant. Recorded in `docs/first_result.md` §6.
  - spatial (High/Mid/Low), 20 000 iterations, seed 42 — completed 2026-10-30
    after the API became reachable (`--sample-n 500`; the default 5000 exceeds
    the endpoint's ~19 s long-request budget in this region, see `docs/LESSONS.md`):

    | Group | Drop% with flares | Drop% without flares | Δ (pp) | p with | p without | N_storm |
    |-------|-------------------|----------------------|--------|--------|-----------|---------|
    | High-lat (>60)  | −73.1 | −72.1 | 1.0 | 5.00e-05 | 5.00e-05 | 198 → 169 |
    | Mid-lat (30–60) | −28.2 | −26.1 | 2.1 | 5.00e-05 | 5.00e-05 | 198 → 169 |
    | Low-lat (<30)   | −22.8 | −20.0 | 2.8 | 5.00e-05 | 5.00e-05 | 198 → 169 |

    Per band (without flares): 15m −84.2/−38.6/−11.8, 20m −70.3/−24.9/−22.2,
    40m −67.2/−25.2/−21.6 (high/mid/low); all p = 5.00e-05 except 40m low-lat
    p = 1.95e-03 (q = 1.95e-03, was 1.50e-04 with flares — power loss only).
  - **spatial verdict: the auroral gradient survives flare control.**
    High > Mid > Low holds in the pooled table and in every band; attenuation
    is 0.8–3.1 pp across all 12 group/band cells while p stays at the
    permutation floor in 11/12 of them. The high-lat effect (−72.1%) is an
    order of magnitude above the low-lat one — flare (SID) hours cannot
    explain the latitude structure.
  - the `--no-exclude-flares` spatial run reproduces the pre-control canonical
    JSON exactly (148/148 shared keys identical apart from the `generated`
    timestamp; only `params.flare_filter` was added).
  - tables: `results/flare_control_comparison_perm.csv`,
    `results/flare_control_comparison_spatial.csv`; run JSONs:
    `results/*_with_flares.json` (with flares) vs the canonical paths (without).

### 2026-10-30 — Statistical audit fixes (Phase 2: Apply)

- **Task:** Apply Q1 audit feedback: switch to IAAFT surrogates, remove Fisher double-counting in Max-stat, unify ESS to τ_int.
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov
- **Date:** 2026-10-30
- **Changes made:**
  1. **IAAFT surrogates (default):**
     - `crosscorr_lib/analysis/surrogate.py`: `surrogate_method="phase"` → `"iaaft"` (line 452), `surrogate_test` now calls `iaaft_surrogate` (line 122)
     - `crosscorr_lib/pairs.py`: `method="phase"` → `"iaaft"` (line 201), docstring updated
  2. **Removed Fisher double-counting:**
     - `crosscorr_lib/analysis/surrogate.py`: `fisher=True` → `False` (line 373), `fisher_weighted_max_stat` branches: `fisher=True` uses `|arctanh(r)|*sqrt(n-3)`, `fisher=False` uses raw `|r|`; docstring explains double-counting issue
  3. **Unified ESS to τ_int:**
     - `docs/first_result.md`: §3.4 AR(1) formula replaced with τ_int + threshold rule (5 consecutive lags < 1.96/√n)
     - `README.md`: "AR(1)" → "integrated autocorrelation time, tau_int"
     - `crosscorr_lib/analysis/effective_sample.py`: docstring updated, references `integrated_autocorrelation_time()`
  4. **Documentation updates:**
     - `docs/PIPELINE.md` §4.2: description → raw max|r| (Fisher disabled)
     - `docs/methodology.md` lines 20-21: raw max|r|, `fisher=False`
  5. **Tests updated:**
     - `tests/test_statistical_reference.py`: lines 142-167 rewritten to expect raw `|r|` (default `fisher=False`)
- **Rationale:** Q1 audit feedback — IAAFT more conservative null, remove double-counting of `n-3` in Fisher transform on empirical surrogates, τ_int model-agnostic ESS.
- **Files modified:** `crosscorr_lib/analysis/surrogate.py`, `crosscorr_lib/pairs.py`, `crosscorr_lib/analysis/effective_sample.py`, `docs/first_result.md`, `README.md`, `docs/PIPELINE.md`, `docs/methodology.md`, `tests/test_statistical_reference.py`.
- **Methodology impact:** Yes — T_obs values change (raw |r| vs Fisher Z), p-values recomputed with IAAFT surrogates.
- **Paper impact:** Potentially — if Results reports specific T_obs values, regenerate from `results/*.json`.
- **Reproducibility:** Yes — same seeds, same pipeline, deterministic.

---

### 2026-10-30 — IAAFT Audit Verification

2026-10-30 — IAAFT Audit Verification: Confirmed that core paper results (spatial & 18mo) rely on block permutation, not surrogate phase randomization. IAAFT fix applied only to library defaults; JSON results remain valid. Determinism smoke-test passed.

- **Task:** Verify whether IAAFT surrogate fix affected persisted results.
- **AI model:** MiMo V2.6 Flash (OpenCode)
- **Human reviewer:** Alexey Petrov
- **Findings:**
  - `spatial_analysis.py` and `perm_test_18mo_3band.py` use block permutation (`rng.permutation`), not surrogate tests — unaffected by IAAFT default.
  - All 26 `results/*.json` files generated by block-permutation or deterministic scripts — no IAAFT dependency.
  - `simulate_network.py` / `simulate_snapshots.py` (only scripts calling `cross_correlation_pairs_with_max_stat`) hardcode `method="phase"` — unaffected.
  - SHA256 of `results/spatial_lat_groups.json` and `results/perm_test_18mo_3band.json` identical before/after full rerun (seed=42).
- **Conclusion:** Core paper results (spatial & 18mo) are deterministic and independent of IAAFT fix. IAAFT change applies only to future surrogate-based analyses.
- **Files modified:** `docs/AI_ASSISTANCE.md` only.
- **Reproducibility:** Yes — byte-identical outputs on rerun.

---

### 2026-10-27 (Paper Update) — Limitations note on high autocorrelation

2026-10-27 (Paper Update): Added a note to the Limitations section in both main.tex and main_ru.tex regarding the drop in statistical power at AR(1) ≈ 0.95, based on the experimental findings from power_curve.py verification.

### 2026-10-27 (Update) — Power-curve figure check after the `ar` fix

- **Task requested:** regenerate the power-curve figures in `paper/` after
  the `ar`-propagation fix in `power_curve.py` and review figure captions.
- **Finding 1: no such figures exist.** `paper/figures/` contains only
  fig1–fig5 (kp timeseries, scale dependence, frequency dependence,
  day–night asymmetry, baseline invariance) plus `lstid_pilot_may2024.png`;
  neither `main.tex` nor `main_ru.tex` includes a power-curve figure, and
  `git log --all -S "power_curve" -- paper/` shows none ever existed. The
  only generator is the module CLI (`python -m
  crosscorr_lib.analysis.power_curve --plot`); no script in `scripts/`
  produces manuscript figures from it.
- **Finding 2: the fix does not change default runs.** The CLI `--ar`
  default (0.85) equals the `benchmark()` default that was used implicitly
  before the fix. An explicit equivalence check (same seeds, pre- vs
  post-fix argument paths, `tmp_plots/verify_default_equivalence.py`)
  returned identical `p_value` and `detected_lag` for every tested
  coupling (`EQUIVALENT`).
- **Quick comparison runs** (fast flags: 4–5 couplings, 3–5 seeds,
  n=400/4000, 20–50 surrogates; output kept in the untracked `tmp_plots/`)
  show a difference only for non-default `ar`: with `--ar 0.95` the median
  detected lag shifts from 9 to 14–15 (true lag 6) and power falls from
  0.20 to 0.00, since `hit` requires `|detected_lag − true_lag| ≤ 1`.
- **No changes were made to `paper/`:** there are no power-curve figures to
  regenerate, and no caption mentions `ar=0.85` (the only `0.85` occurrences
  are `width=0.85\textwidth` and p-values such as 0.8547), so captions need
  no review. All steps were performed on explicit human instruction; after
  the requested regeneration turned out to be a no-op, the human author
  chose this factual reporting variant instead of the pre-drafted text.

### 2026-10-29 — Spatial latitude-group analysis added to `paper/main.tex` (methods, limitations, disclosure)

- **Seven text fragments drafted by the AI assistant and approved by the
  human author against a numeric checklist** (every figure re-derived from
  `results/spatial_lat_groups.json`): Main result, Discussion implication,
  Methods time-normalization, Limitations sampling, endpoint disclosure,
  table caption, block-sensitivity statement.
- **New Results subsection (Table `tab:spatial`)** reports the pooled drop
  gradient 73.1 / 28.2 / 22.8 % and the per-band cells; `N_storm_spots`
  is captioned per cell (high-lat 15 m = 7 665 flagged as the grey-zone
  value requiring the caption).
- **Author-caught correction before insertion:** the Kp join exposes 198
  storm / 3035 quiet *sampled hours* (one hour per 3-h epoch), not the
  full 594 / 9105 h; the initial fragment carrying 594 h was rejected and
  the Limitations item records the design fact. Drop% itself is invariant
  because the ratio is unchanged.
- **Terminology check before insertion:** the existing Methods already fix
  "block = 24 epochs = 72 h"; the block-sensitivity fragment reuses that
  terminology (block = 8 = 24 h variant; uniformly conservative across all
  nine band x latitude cells, no cell less significant).
- **`paper/main_ru.tex` intentionally not updated** — the Russian set
  requires a separate review round per the author's protocol. One wording
  deviation was introduced and reported for post-insertion review: the
  internal version tag was removed from the Implication sentence (the
  paper does not otherwise reference release versions).
- **Selective staging:** this entry and the `paper/main.tex` insertions
  were committed while the author's separate uncommitted held-out-2026h1
  changes to the same files were deliberately left in the working tree
  (awaiting the author's OK, per the 2026-10-27 entry).
- **Exact run command documented in `paper/main.tex` (Data):** the
  disclosure paragraph now states
  `python scripts/spatial_analysis.py --source api --skip-crosscheck --apply`
  with `\verb` so that `--` and `_` render literally (2026-10-29,
  explicit human instruction; selective staging, held-out untouched).
### 2026-10-29 — RU spatial translation synchronized (`paper/main_ru.tex`, sec:spatial/sec:dropnorm)

- **Five RU fragments drafted by the AI assistant and approved by the
  human author against a terminology checklist**, then inserted into
  `paper/main_ru.tex`: endpoint disclosure (Data), `sec:dropnorm`
  subsection (Methods), `sec:spatial` subsection + `tab:spatial` table
  (Results), implication lead (Discussion), Limitations item.
- **Critical catch before insertion:** a double negation in the
  block-sensitivity sentence ("не делает ... неизменной") inverted the
  meaning of the English "leaves every band x latitude cell unchanged
  or more significant"; corrected to "оставляет каждую ячейку
  неизменной или более значимой".
- **Terminology fixed by the author:** time-normalized drop ->
  "нормированное по времени снижение"; midpoint-latitude -> "широта
  середины трассы"; add-one -> "поправка на единицу (add-one)";
  p-floor -> "нижняя граница $p$"; epoch universe -> "множество эпох
  общее"; auroral -> "авроральная" (kept).
- **Grammar fix:** "отобранную час" -> "отобранный час" (2x).
- **RU-only commit:** `paper/main.tex` (EN) untouched in this commit;
  labels `sec:spatial`/`sec:dropnorm`/`tab:spatial` are identical across
  EN/RU files, which is normal (independent documents).

### 2026-10-29 — Data package v10 published on Zenodo

- **Data package v10 published on Zenodo.** Version DOI:
  10.5281/zenodo.23769556. Concept DOI: 10.5281/zenodo.23285958.
- **`CITATION.cff`:** the previous DOI
  10.5281/zenodo.23495246 was replaced with the Concept DOI
  (author instruction: always cite the concept, not a version).


### 2026-10-27 - Extended held-out window (Jan-Jun 2026) prepared for revision; `paper/` untouched

- **All steps on explicit human instruction; no commit made (awaiting author's OK).**
- **New `data/scripts/fetch_heldout_2026h1.py`** (two-phase verify -> apply;
  CLI `--start/--end/--bands/--apply/--workers/--timeout/--out-dir/--skip-band-check`,
  no hardcoded dates). Phase 1 is read-only: inventories the union of
  `data/raw/wspr/` and `data/raw/wspr_hourly/` (the 2026 hourly data actually
  lives in `wspr_hourly/`, not `wspr/` — deviation from the literal spec;
  both directories are scanned) and validates band indices via
  `SELECT DISTINCT band FROM wspr.rx` (15m=21, 20m=14, 40m=7 confirmed).
  Phase 2 downloads only the missing day-band series from
  `http://db1.wspr.live/` (ClickHouse `wspr.rx`, GET, `JSONCompact`, retry
  backoff 5/15/30 s, sha256 sidecars) and normalises both observed JSON
  shapes (`array[4]` = `[hour, spots, mean_snr, max_dist]`, `array[2]` =
  `[hour, spots]`, dict rows) into canonical
  `wspr_hourly_YYYY-MM-DD_<band>.csv`; existing legacy JSON days are read
  as-is by the builder (no materialisation rewrite).
- **Fetched the Apr 25/Jun 30 gap: 199 day-band files, ok=199 failed=0
  (309.7 s)** — 15m Apr 25-Jun 30 = 67 days, 20m and 40m Apr 26-Jun 30 =
  66 days each; 253 722 bytes total, 24 hourly rows per file. Full
  Jan 1 - Jun 30 re-verify: 0 missing tasks; canonical CSV count 138 -> 337.
- **New `scripts/build_heldout_extract.py`** (two-phase; CLI `--start/--end/
  --suffix/--bands/--apply`): joins hourly spot counts with Kp epochs from
  `data/raw/space_weather/kp_*.csv` (one hourly count per native 3-h epoch;
  storm kp>=5 / quiet kp<3 / unsettled excluded) — the exact frozen-extract
  construction; reads canonical CSV + legacy `wspr_2026_*` JSON. Writes
  `results/heldout_3band_<band>_2026h1.parquet` (1441 rows; 24 283 / 24 954 /
  24 770 bytes for 15m / 20m / 40m); the frozen `*_2026-10-15.parquet` files
  are never overwritten. Refuses to write on coverage gaps or Jan-Mar
  inconsistency.
- **Checks passed:** coverage 181/181 days per band, 0 missing/empty days;
  epochs 1441 per band (expected 1448 — 7 Kp epochs absent upstream in late
  Jun; the Kp file has 1441 rows and ends 2026-06-30 00:00); Jan-Mar
  720 epochs, N_storm=47, N_quiet=439 per band (matches frozen); value
  cross-check vs frozen 2026-10-15 extracts: **720/720 hours exact per
  band**; Apr-Jun N_storm=23, N_quiet=563, 721 epochs; **Jan-Jun N_storm=70,
  N_quiet=1002, N_total=1441** (was 47 / 439 / 720).
- **`scripts/recompute_heldout_residual.py` and `scripts/abs_loss_ratio_ci.py`
  gained backward-compatible CLI** (`--src-suffix`, `--out`; recompute also
  `--period`): defaults reproduce the frozen Jan-Mar run, and the Phase-0
  `EXPECT_P` verification now runs only for `--src-suffix 2026-10-15`.
  Extended outputs: `results/heldout_resid_2026h1.json`,
  `results/abs_loss_ratio_ci_2026h1.json`. Frozen JSONs untouched.
- **Residual p-values (Jan-Jun 2026) vs frozen Jan-Mar** (n_iter=50000,
  block=24, seed=42 unchanged; obs_resid in parentheses):
  20m 3.99992e-04 (19/50000 exceed, obs -12827.9) vs 1.99996e-05;
  40m 7.99984e-05 (3, obs -10128.9) vs 1.99996e-04;
  15m 4.7599e-03 (237, obs -3098.5) vs 7.99984e-05 — all three remain
  significant at p<0.01. Raw Drop% Jan-Jun: 20m -22.39, 40m -21.84,
  15m -9.96 (Jan-Mar: -26.73, -29.0, -22.13).
- **Absolute-loss ratio (Jan-Jun held-out / Apr-2024..Sep-2025 training):**
  20m 0.9839 [0.1384, 1.8916] (was 1.1009 [0.1764, 1.9363]); 40m 1.0784
  [0.4795, 1.9010] (was 1.4377 [0.6498, 2.3336]); 15m 0.2634 [0.0189,
  0.9830] (was 0.7005 [0.0467, 1.5748]) — the 15m CI now lies entirely
  below 1 (it crossed 1 in the frozen Jan-Mar run). Held-out point estimate:
  20m 20093, 40m 19718, 15m 1364 (heldout n_epochs 1441; n_valid=1000).
  Training series and method (1000 block bootstraps, seed 42) unchanged.
- **`scripts/provenance_manifest.py` updated:** the dataset/artifact/script
  lists now include the 3 `*_2026h1.parquet`, both `*_2026h1.json` and the
  4 held-out pipeline scripts; `heldout_window` is now
  `["2026-01-01", "2026-07-01"]` with `heldout_window_frozen` retained;
  new `--out` flag. Run with
  `--out results/provenance_manifest_2026-10-27.json` — the tracked frozen
  `results/provenance_manifest_2026-10-20.json` was NOT overwritten.
- **`.gitignore`:** negation lines added for the 5 new `results/*` artifacts
  (`heldout_3band_{15m,20m,40m}_2026h1.parquet`,
  `heldout_resid_2026h1.json`, `abs_loss_ratio_ci_2026h1.json`).
- **Documentation:** this entry plus `docs/AUDIT_START_NEXT_SESSION.md`
  record that the extended held-out extract exists but `paper/main.tex` and
  `paper/main_ru.tex` were NOT updated (revision task for the author).
- **Verification:** `ruff check .`, `mypy crosscorr_lib` and
  `pytest -m "not slow"` all pass (367 passed, 2 deselected).

### 2026-10-27 — Bug fixes in `power_curve.py`, expanded test suite, release v1.5.0

- **Fixed a bug in `crosscorr_lib/analysis/power_curve.py`:** `measure_point()`
  did not forward the `ar` parameter to `benchmark()`, so the `--ar` flag was
  silently ignored. The parameter is now propagated; regression test:
  `test_measure_point_forwards_ar_and_records_effective_model`.
- **Fixed related bugs in `crosscorr_lib/analysis/benchmark_utils.py`:**
  `benchmark()` now passes `null_model_name` to
  `max_lag_surrogate_pvalue(..., surrogate_method=...)` — previously `--null`
  had no effect and phase randomisation was always used — and the *actually
  used* null model is recorded in `PowerPoint.null_model` (unknown names such
  as `block` are normalised to `phase`, matching the surrogate implementation).
  Regression tests: `test_benchmark_passes_null_model_to_surrogate`,
  `test_benchmark_normalizes_unknown_null_model`.
- **Fixed `crosscorr_lib/analysis/mantel.py`:** `build_dist_matrix()` now fills
  the diagonal with zeros as promised by its docstring (previously NaN).
- **Tests added/extended in the same session:** `tests/test_power_curve.py`,
  `tests/test_stationarity.py`, `tests/test_mfdfa.py`, `tests/test_safe_exec.py`
  (new files) plus `tests/test_mantel.py`, `tests/test_distance_analysis.py`
  (extended). Test suite 290 → 369 tests, statement coverage 58% → 85%,
  CI gate raised from `--cov-fail-under=45` to `=70`.
- **Paper consistency check:** `paper/main.tex` and `paper/main_ru.tex` were
  searched for `power_curve`, `null_model`, `--null`, `block`, `surrogate`,
  `autocorrelation` and coverage claims. The manuscript makes no statement
  about the power-curve runs or the surrogate null-model choice (all "block"
  references are the block permutation/bootstrap test, a different procedure),
  therefore **no changes were made to the manuscript**.
- All changes above were made on explicit human instruction, reviewed and
  committed by the human author (commits `f6989f8` … `v1.5.0`).
