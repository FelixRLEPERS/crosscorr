# Changelog

Значимые изменения проекта документируются в этом файле.
Формат основан на [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/).

## [Unreleased]

## [1.6.5] - Unreleased
### Added
- Zenodo deposits (2026-12-28, under concept DOI 23285958): code archive **v1.6.5** (version DOI 10.5281/zenodo.25723170; `git archive` of Commit A `ab4ac15`; zip 19,388,574 B, md5 cdbd4daf...) and dataset **v12** (version DOI 10.5281/zenodo.25724437: corrected post-fix `unified.parquet` md5 fb234b6c..., 3,830,053 B + README + checksums; supersedes v11 10.5281/zenodo.23802881 = pre-parser-fix parquet). Pre-deploy gate before Publish: Table 5 anchors (13,152 / 886 / 8,962 / 3,304 / Dst min −406 nT) recomputed from the staged bytes; report `PRE_DEPLOY_VERIFICATION.txt` in the staging dir. Paper EN+RU: Data/Code Availability pinned to the new version DOIs; Table 2 Dst row notes the 2026-11-17 re-parse (parser v1.6.5); CITATION.cff identifiers updated; README version mapping updated; `checksums_v1.6.5.txt` regenerated after the PDF rebuild.
- Paper numbers-map traceability (R7, audit 2026-12-28 MAJOR-1): `scripts/update_paper_numbers.py` generates `paper/numbers.tex` + `results/numbers_map.json` (value, JSON key path, artifact sha256 + commit, script sha256, forbid patterns) from committed artifacts; `scripts/check_paper_numbers.py` validates 3 layers (numbers.tex ↔ JSON, macro set ↔ map, no hard-coded literals in the main.tex body outside tables); wired into pre-commit and CI. Macro names spell bands out (TeX control words are letters only). Fixed en route: trend slope p 20m 4.0e-3 -> 3.9e-3 (artifact value 0.0039498).
- R8 tier 1 (audit 2026-12-28 MAJOR-3 closure): raw held-out block-permutation p now cited in the manuscript next to the episode-level residual p (6.8e-4 / 6.8e-4 / 0.258) with the residualisation narrative (raw 0.258 vs in-sample 8e-5 -> null calibration + episode-level switch); new side-by-side table `tab:heldout_versions` (archived 8 Oct snapshot vs live 15 Oct re-download, drops + p per band, design-difference caveat); audit artifact `audit/R8_heldout_archive_2026-12-28.json` (archive rows exist only in git history @ `f7814f9^`; snapshot not recoverable from live wspr.live). Numbers-map extended 41 -> 52 entries.
- R9 (audit 2026-12-28 MINOR-7 closure): NB GLM mixed clustering documented in §3.2 (episode for storm rows / month for quiet rows; dependence-structure justification) + new appendix subsection `app:glm_clusters` with Table `tab:glm_clusters` — wild cluster bootstrap (one-step CGM, Rademacher, 2000 draws, seed 42) on the same clusters and ISO-week re-clustering leave every cited significance zone unchanged (declared stop-rule NOT triggered; artifact `audit/R9_nb_sensitivity_2026-12-28.json`, script `scripts/r9_nb_sensitivity.py`; replication of the headline GLM within 0.005 pp, sandwich-bse cross-check vs statsmodels ratio 1.023). Dst dow-sensitivity: identical R2b-ii construction with/without the dow term shifts each band's Δ by at most 0.66%, permutation p at the floor in both variants (artifact `audit/R9_dst_dow_2026-12-28.json`, script `scripts/r9_dst_dow_sensitivity.py`; sentence added to the Dst verification paragraph). Long-path bin shares corrected «3--13%» -> «0.5--13%» in §5.1 (per-bin shares 0.53–13.25% in `results/path_distance_analysis.json`; the appendix sentence about the 5000--10000 km bin alone stays 3--13). New numbers are table cells / one derived body value — hard-coded per the session policy (CIs and derived quantities are out of numbers-map scope); `check_paper_numbers.py` still clean (52 entries).
### Fixed
- 15m ratio-CI sign (R1, audit 2026-12-28 BLOCKER-1): ratio formed per iteration index from SIGNED bootstrap draws — no `abs()`, no positive-only filtering; sign-consistency guard added. `results/abs_loss_ratio_ci*.json` regenerated on frozen inputs; 15m ratio CI lower bound now < 0 in both windows ([−0.72, 1.56] Jan–Mar, [−0.64, 0.96] Jan–Jun). Tables `tab:baseline` / `tab:heldout_sensitivity` synced EN+RU. Component CIs (Table 10) unchanged within ±0.1 rounding.
- max-stat lag attenuation (R1b, audit 2026-12-28 MAJOR): `crosscorr_lib/pairs.py` max-statistic now overlap-normalized (`T−|lag|`) inside a lag window `|lag| ≤ 0.2·T` (`DEFAULT_MAX_LAG_FRACTION`); lags outside the window are excluded. Deviation from the literal audit payload (full-range overlap normalization) — measured 2026-12-28: full-range null-stat is dominated by overlap≈1 lags (shared-signal p 0.0005→0.68, existing `test_pairs.py` regression); cap 0.5T leaves a fat null tail (pure-noise p=0.014); cap 0.2T measured shared p=0.0005 / noise p=0.464 / injected lag-200@T=2000 C=1.006. 8 regression tests (`tests/test_pairs_overlap.py`).
- Dst post-fix verification (R5, audit 2026-12-28 BLOCKER-2): tracked `scripts/perm_test_dst.py` (reproduction of `tmp_audit5_stats.py` §3) re-ran the 50k Dst block-permutation on v1.6.5-parser data — all per-band p and Δ bit-identical to the 2026-10-19 snapshot (Δ=0); pre-fix snapshot archived at `audit/perm_test_dst_50k_pre_2026-10-19.json`, comparison at `results/dst_delta_vs_prefix.json`; verification paragraph added to paper EN+RU; new manifest `results/provenance_manifest_2026-12-28.json`.
- Schema/version/DOI (R8 tier 3, audit 2026-12-28 MINOR-5): `data/schema/unified_schema.json` detector_type enum was missing `kp`/`dst`/`f107` although `unify_schema.py` writes those rows and `perm_test_18mo_3band.py` filters on them — enum completed; `DETECTOR_UNITS` (residuals.py) gained the same three types (`index`/`nT`/`sfu`), so index rows no longer get unit `unknown` (`test_detector_units_cover_schema_enum` set-equality holds); schema `residual` description now notes that index rows are the OLS confounders themselves (degenerate residual, not used by the headline analysis — pointer to docs/methodology.md §2, where the two "residual" meanings were already separated, MAJOR-5). Version sync (D5): `crosscorr_lib.__version__` 1.5.0 -> 1.6.5, `pyproject.toml` 1.6.4 -> 1.6.5. README Zenodo rows disambiguated: data package (v11, version DOI 23802881) and code archive (v1.6.4, version DOI 23895056) are two versions of ONE record (concept DOI 23285958 — verified via the Zenodo API, `conceptrecid` of 23802881 is 23285958); the "Preprint" label removed (record type is Software). Paper Data/Code Availability already cited the DOIs correctly — unchanged; CITATION.cff unchanged (describes the v1.6.4 deposit).
- R2b-ii paper-number re-run (crossfit + episode permutation): `scripts/r2b_ii_paper_numbers.py` recomputes primary/pairwise/trend/Dst/held-out on the leave-one-month-out cross-fitted quiet-only cell baseline with episode-level permutation (gap+episode units; 50000 iters, seed 42, add-one p); artifact `audit/R2b_ii_paper_numbers_2026-12-28.json` + report `audit/R2B_II_REPORT.md`; basis anchor N=3920/storm=169/quiet=2738 verified against `results/perm_test_18mo_3band_norm_tx.json`.
- R4: trend moved to the primary basis (norm_tx, flare-free, 76 episode units, crossfit+episode; `scripts/r4_trend_primary.py`, artifact `audit/R4_trend_primary_2026-12-28.json`). On primary: 20m/40m sig (0.014, 0.024), 15m not sig (0.055); slope and Spearman agree on all three bands. Round3 basis (58 ep, raw flare-included) superseded — the 40m "not significant" (0.168) was power-limited; the 15m "significant" (0.025) was Spearman-only (slope 0.108 disagreed). Primary is the headline; round3 retained as a superseded sentence in the trend paragraph (no parallel table). Physical consistency: 15m sporadic-E noise dominates, 20m/40m consistent.
### Changed
- R8 tier 3 (audit 2026-12-28 MINOR-3/4): the held-out/training loss ratio 1.44 is now presented as a decomposition — quiet-baseline growth factor (~1.35 from the +35% growth) times the held-out/training drop ratio (29.0/27.2 ~ 1.07) — at all 7 sites (intro contribution, fig:baseline and tab:baseline captions, §4.6, §5.3 item 2, Limitations archive item, Conclusions); the "point estimate exceeds the expected scaling" framing is gone (the excess is fully explained by the slightly larger held-out percentage drop, not by super-proportional network growth; §4.6 adds that two periods with different storm mixes cannot identify a network-size scaling law). §4.7 latitude basis corrected: "11 827 hours; 4 349 Kp epochs" -> "11 827 flare-free hours per band; 3 920 analysed Kp epochs of 4 349 covered" (matches the tab:spatial caption and the flare-control paragraph).
- R8 tier 2 (audit 2026-12-28 MINOR-1/2/6): "103.2x" removed from the latitude section (false precision: significant numerator / not-significant near-zero denominator); "percentage drops remain the more stable metric" qualified to 20/40m at 9 sites (15m seasonally variable: -38.7 -> -22.1 -> -10.0); README Quick Start now runs the headline metric (`--norm-tx`, 50000 iterations, was raw-count default and "5000 iter"), Mantel claim corrected to r = -0.19, p = 0.12 (n.s.), "Independent audit" -> "AI-assisted internal review" (not a peer-review substitute).
- Policy (R7/R8): `paper/main_ru.tex` is an internal translation synced manually at release time; it is NOT macro-ised and NOT auto-checked by `check_paper_numbers.py` (EN `paper/main.tex` is the traced source). Pre-release step: `git diff` review of `main_ru.tex` for sync.
- Paper update per R2b-ii (session GO 2026-12-28; raw drop = headline, cf-adjusted = sensitivity only): §3.3 rewritten as episode-level permutation test (conservative — type-I 3.1–3.6% vs nominal 5%, KS uniformity fail from tile-padding documented as limitation); §3.1 in-sample shrinkage → crossfit calibration (injection attenuation 0.70–0.80 does not materialize on real data); trend paragraph initially updated on the round3 basis, then superseded by the R4 primary-basis update below (final: 20m/40m sig, 15m not sig on primary); pairwise paragraph adds primary 3/9 p-values (15m 5-6v7+ lost nominal sig 0.038→0.123); held-out Table p → 9.8e-4/6.0e-5/1.2e-3 (disputed 15m 8e-5 superseded); Dst Table deltas → crossfit re-run (−26772/−19120/−6274, p at floor); abstract/Conclusions/Limitations synced EN+RU (`paper/main.tex`, `paper/main_ru.tex`). Raw-drop headlines unchanged (−23.9/−22.5/−30.1%); cf-adjusted drops (−27.4/−24.2/−29.2%) reported as calibrated sensitivity. PDFs rebuilt (main.pdf 39 pp, main_ru.pdf 44 pp; 0 errors/0 undefined refs); marked copies deferred to the release sequence.

## [1.6.4] - 2026-11-02
### Fixed
- Flare-exclusion count corrected (326→429 + N=3920) in Limitations "Solar-flare control" and `tab:spatial` caption, EN+RU (`paper/main.tex`, `paper/main_ru.tex`).
- FDR-README line 6: main permutation test 5000 → 50000 iterations (`results/perm_test_18mo_3band_fdr_README.md`).
### Changed
- Code Availability → tag `v1.6.4` + concept DOI `10.5281/zenodo.23285958` (resolves to latest release), EN+RU.
- `pyproject.toml` → `1.6.4`; `CITATION.cff` → `1.6.4` + concept DOI + `date-released: 2026-11-02`; README → `v1.6.4` + concept DOI.
- Provenance manifest regenerated: `results/provenance_manifest_2026-11-02.json` (cited in Data Availability, EN+RU).
- `checksums_v1.6.4.txt` (8 файлов: 5 tracked + 3 локальных gitignored — `paper/main.pdf`, `paper/main_ru.pdf`, `data/processed/unified.parquet`).

## [1.6.3] - 2026-11-01
### Fixed
- obs/null mismatch fix in 10 sites (9 files) — sweep after audit finding #9 (`audit/math_science_audit_2026-11-01.md`).
- BH 5/9 → 6/9 in §4.2 (recomputed after obs/null fix).
### Added
- AI disclosure update (MiMo V2.6 Flash + DeepSeek V4.1 Flash in `docs/AI_ASSISTANCE.md`).
- Fig 4 caption refinement (day/night asymmetry).

## [1.6.2] - 2026-11-01
### Changed
- SNR point-estimate vs CI wording in Abstract (clarify point estimate vs confidence interval).

## [1.6.1] - 2026-10-31
### Added
- Примечание о воспроизводимости живых API: абзац в Data Availability
  (для анализа удерживаемого периода использовать заархивированный
  снимок Zenodo, а не живые-запросы `wspr.live`) и пункт Limitations
  «API dependence» — EN+RU (`paper/main.tex`, `paper/main_ru.tex`).
- Version mapping в README: манускрипт (submission v1.0) ↔ тег кода
  `v1.6.1` ↔ dataset snapshot v11.
- `checksums_v1.6.1.txt` (8 файлов: 5 tracked + 3 локальных gitignored — `paper/main.pdf`, `paper/main_ru.pdf`, `data/processed/unified.parquet`).
### Changed
- Cover letter (`docs/submission/Cover_Letter_SpaceWeather.tex`): дата
  зафиксирована явно (October 31, 2026 вместо `\today`), DOI кода
  обновлён до 10.5281/zenodo.23838116; README и CITATION.cff
  синхронизированы с этим DOI (version 1.6.1).

## [1.6.0] - 2026-10-31
### Added
- Major statistical audit (Q1): IAAFT-суррогаты вместо phase-рандомизации, ESS через τ_int (интегральное время автокорреляции) вместо AR(1), снятие двойного Fisher Z в max-stat (сырой max|r|).
- Physical controls: исключение GOES X-ray вспышек M1.0+ (`--exclude-flares`), нормировка на активные передатчики (TX normalization, `scripts/spatial_analysis.py`), обсуждение Doppler spread (decode-channel loss) в Discussion.
- Расширенный удерживаемый период Jan–Jun 2026 (sensitivity check):
  Limitations + Appendix `tab:heldout_sensitivity` (EN+RU); primary
  held-out остаётся Jan–Mar 2026.
- HamSCI review addressed (Gwyn Griffiths, G3ZIL): 15 комментариев → point-by-point `docs/submission/Response_to_HamSCI.md`; 8 sub-rows закрыты в манускрипте (commit `3f68d55`); cover letter `docs/submission/Cover_Letter_SpaceWeather.tex` (Space Weather, Dr. Steven K. Morley).
### Changed
- Zenodo v11 опубликован (Version DOI: 10.5281/zenodo.23802881); манускрипт EN/RU готов к подаче, статус: HOLD (awaiting HamSCI feedback).

## [1.5.0] - 2026-10-27
### Added
- 102 новых теста: 43 для `safe_exec.py`, 24 для `power_curve.py`, 11 для `distance_analysis.py`, 11 для `mantel.py`, 8 для `stationarity.py`, 5 для `mfdfa.py` (всего в наборе 369 тестов, покрытие 58% -> 85%).
- Жесткий порог покрытия 70% в CI (`--cov-fail-under=70`).
### Fixed
- Баг в `benchmark_utils.py`: флаг `--null` теперь корректно передается в `max_lag_surrogate_pvalue`.
- Баг в `power_curve.py`: параметр `ar` теперь передается в `benchmark()`.
- Баг в `mantel.py`: `build_dist_matrix()` теперь корректно заполняет диагональ нулями.
- `PowerPoint.null_model` записывает фактически использованную модель (неизвестные имена, например `block`, нормализуются в `phase`).
### Removed
- Мертвый код (`mse.py`, `cross_mfdfa.py`) перенесен в ветку `experimental`.
