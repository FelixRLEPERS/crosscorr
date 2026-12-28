<p align="center">
  <img src="images/logo.svg" alt="CrossCorr — global data stream logo" width="400"/>
</p>

<h1 align="center">CrossCorr</h1>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.10%2B-blue" alt="Python"></a>
  <a href="https://github.com/FelixRLEPERS/crosscorr/actions">
    <img src="https://github.com/FelixRLEPERS/crosscorr/actions/workflows/ci.yml/badge.svg" alt="CI">
  </a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/mypy-checked-blue" alt="mypy: strict">
  <img src="https://img.shields.io/badge/tests-369-green" alt="Tests">
</p>

<p align="center"><i>A family science project studying ionospheric response to geomagnetic storms using WSPR amateur radio data.</i></p>

---

## Main result

> **WSPR radio propagation drops during geomagnetic storms, with a
> scale-dependent effect; absolute-loss stability under network
> growth is not established for the live wspr.live database.**

| Kp bin | 20m (14 MHz) | 40m (7 MHz) | 15m (21 MHz) |
|--------|-------------|-------------|--------------|
| Kp 5–6 | −18%        | −17%        | −29%         |
| Kp 6–7 | −34%        | −34%        | −51%         |
| Kp ≥ 7 | −52%        | −53%        | −59%         |
| **All Kp ≥ 5** | **−27.7%** | **−27.2%** | **−38.7%** |

Primary flare-free set (169 storm epochs): spots **per active transmitter**
drop by **−23.9%** (20m), **−22.5%** (40m), **−30.1%** (15m) —
block permutation, *p* = 2×10⁻⁵. Bin rows above are the flare-included
sensitivity set (198 epochs).

Based on 18 months (Apr 2024 – Sep 2025) of hourly WSPR data
from [wspr.live](https://wspr.live), 198 storm epochs.
Confirmed independently by Kp and Dst indices, all 4 seasons,
and replicated on a held-out period (Jan–Mar 2026).

Preprint: [DOI: 10.5281/zenodo.23285958](https://doi.org/10.5281/zenodo.23285958)

Code archive (v1.6.4): [concept DOI: 10.5281/zenodo.23285958](https://doi.org/10.5281/zenodo.23285958) (resolves to latest release)
Dataset snapshot (v12): [DOI: 10.5281/zenodo.25724437](https://doi.org/10.5281/zenodo.25724437)

**Version mapping:** Manuscript (resubmission, ms. 2026SW005535) corresponds to code tag `v1.6.5` (Zenodo version DOI `10.5281/zenodo.25723170`, incl. the Dst parser correction) and dataset snapshot v12 (DOI `10.5281/zenodo.25724437`, corrected Dst re-deposit superseding v11 `10.5281/zenodo.23802881`). Concept DOI: `10.5281/zenodo.23285958` (resolves to latest release).

**Key findings (5 layers):**

1. **Scale-dependence (novel):** Effect grows non-linearly with Kp —
   not previously characterised for WSPR.
2. **Frequency dependence:** 15m (−39%) > 20m (−28%) ≈ 40m (−27%) —
   two competing mechanisms (MUF drop + D-layer absorption).
3. **Database mutability (cautionary):** an initial training-vs-held-out
   match on 40m (~18 300 spots/h in both) did not survive a fresh
   wspr.live download: ratio 1.44, outside the training CI. Absolute
   loss is reported as a descriptive quantity; frozen snapshots are
   required for metric-stability claims.
4. **UT-window asymmetry:** competing mechanisms across the diurnal
   cycle — 20m drops more in UT-day (12–18 UTC: −29% vs −21% on 40m),
   40m drops more in UT-night (0–6 UTC: −30% vs −25% on 20m),
   consistent with MUF suppression by day and auroral/PCA absorption at
   night. UT sectors, not local day/night.
5. **Independent replication:** Primary hypothesis replicates on held-out
   data (all p ≤ 0.014). Scale-dependence replicates at matched Kp bins.

### Figures

Final manuscript figures ([`paper/figures/`](paper/figures/)):

**Figure 1 — Data example.** Kp index and WSPR spot density over a two-month window:

<img src="paper/figures/fig1_kp_timeseries.png" alt="Kp index and WSPR spot density, two-month example" width="720"/>

**Figure 2 — Main result: scale-dependent spot reduction by Kp bin** (flare-included, 198 epochs):

<img src="paper/figures/fig2_scale_dependence.png" alt="Scale-dependent WSPR spot reduction by Kp bin, three bands" width="720"/>

**Figure 3 — Frequency dependence of the WSPR storm response** (three bands):

<img src="paper/figures/fig3_frequency_dependence.png" alt="Frequency dependence of the WSPR storm response" width="600"/>

**Figure 4 — UT-window asymmetry** (UT-day 12–18 UTC vs UT-night 0–6 UTC; UT-sector composites, not local day/night):

<img src="paper/figures/fig4_day_night_asymmetry.png" alt="UT-window asymmetry of the WSPR storm response" width="720"/>

**Figure 5 — Absolute spot loss across periods** (training vs held-out; database-mutability caution):

<img src="paper/figures/fig5_baseline_invariance.png" alt="Absolute spot loss across training and held-out periods" width="600"/>

📄 Full report: [`docs/first_result.md`](docs/first_result.md)
🛰 Data pipeline: [`docs/DATA_PIPELINE.md`](docs/DATA_PIPELINE.md)

---

## Status

| Component | Status |
|-----------|--------|
| Data pipeline | ✅ Operational (fetch → unify → analysis) |
| Real-data analysis | ✅ 18 months × 3 bands, p<0.0001 |
| Statistical core | ✅ Reference-validated (max-stat, FDR, IAAFT) |
| Dst parser correction | ✅ Parser fixed, statistics rerun (commit `74ed959`, v1.6.5); correction note: [`docs/CORRECTION_NOTE_2026-11-17.md`](docs/CORRECTION_NOTE_2026-11-17.md) |
| CI | ✅ Blocking (ruff, mypy, pytest) |
| Tests | ✅ 369 passed |
| AI-assisted internal review | ✅ Qwen 3.8 27B + external LLM review (not a substitute for independent scientific peer review) |
| Independent replication | ✅ Primary hypothesis + scale-dependence confirmed (Jan–Mar 2026) |
| Q1 narrative audit | ✅ 7-point consistency review closed (commits `cba17ab`, `1bac504`) |
| HamSCI community review | ✅ G. Griffiths (G3ZIL) critique addressed — 15 comments triaged, 8 sub-rows fixed (`3f68d55`) |
| Data package | ✅ Zenodo v11 ([version DOI: 10.5281/zenodo.23802881](https://doi.org/10.5281/zenodo.23802881): `unified.parquet` + checksums; data-only version) |
| Code archive | ✅ Zenodo v1.6.4 ([version DOI: 10.5281/zenodo.23895056](https://doi.org/10.5281/zenodo.23895056)); data and code versions belong to one Zenodo record — [concept DOI: 10.5281/zenodo.23285958](https://doi.org/10.5281/zenodo.23285958) resolves to the latest version |
| Journal submission | 🟡 Resubmission to *Space Weather* (ms. 2026SW005535, editor Dr. Jiaojiao Zhang) via AGU GEMS, 2026-11-20; cover letter: [`docs/RESPONSE_TO_EDITOR.md`](docs/RESPONSE_TO_EDITOR.md) |

---

## What this project does

CrossCorr is a Python library + research pipeline for studying
correlations in heterogeneous sensor time series, with a focus
on space-weather-driven effects on HF radio propagation.

**Three layers:**

1. **Data pipeline** (`data/scripts/`, `scripts/`) — fetches
   WSPR, Kp, Dst, F10.7 (monthly only),
   ephemerides from public APIs, unifies
   into a single parquet.
2. **Statistical core** (`crosscorr_lib/analysis/`) — lagged
   correlation, surrogate tests, max-stat, FDR, block bootstrap,
   multifractal analysis, transfer entropy, mutual information.
3. **Scientific analysis** (`scripts/eda_*.py`,
   `scripts/perm_test_*.py`) — reproducible analysis of the
   scientific hypothesis.

---

## Origins

This is a father-son research project. Makar (13) built
the data pipeline and ran the analysis; Alexey designed
the methodology. The project started as a learning exercise
in scientific computing and grew into a full research effort
with a publishable result.

Some early exploration code (an educational game interface
in `crosscorr_lib/quest.py`) remains in the repository but
is not part of the scientific pipeline.

---

## Quick start — reproduce the main result

```bash
git clone https://github.com/FelixRLEPERS/crosscorr
cd crosscorr
pip install -e ".[dev]"

# 1. Download 18 months of WSPR data (3 bands) + Kp/Dst
python data/scripts/fetch_all.py --start 2024-04-01 --end 2025-09-30

# 2. Unify all sources into a single parquet
python data/scripts/unify_schema.py

# 3. Run EDA (6 months and 18 months)
python scripts/eda_6mo_3band.py
python scripts/eda_18mo_3band.py

# 4. Statistical test - headline metric: spots per active transmitter
#    (--norm-tx; 50000 block permutations). Without the flag the script
#    reports raw-count drops (a sensitivity variant), not the manuscript
#    headline.
python scripts/perm_test_18mo_3band.py --norm-tx --out results/perm_test_18mo_3band_norm_tx.json
```

Outputs land in `results/eda/` (plots) and `results/*.json` (numbers).

⚠️ WSPR download requires access to [wspr.live](http://db1.wspr.live/)
(public, no API key). From some regions you may need a VPN.

---

## Data sources

| Source | What | Resolution | Access |
|---|---|---|---|
| wspr.live | WSPR radio spots (3 bands) | 1 hour | Public ClickHouse API |
| GFZ Potsdam | Kp index | 3 hours | Public JSON |
| WDC Kyoto | Dst index (provisional) | 1 hour | Public |
| NOAA SWPC | F10.7 solar flux | monthly | Public |
| JPL Horizons | Ephemerides (Moon) | 1 hour | Public API |

More: [`data/README.md`](data/README.md)

---

## Methods

- Lagged cross-correlation with Spearman ρ
- Max-statistic surrogate test (phase randomized)
- Block permutation test (block = 24h) to control autocorrelation
- Effective sample size correction (integrated autocorrelation time, tau_int)
- Benjamini–Hochberg / BY FDR control
- Seasonal residuals (month × hour-of-day baseline removal)
- Robustness: per-month replication, Kp vs Dst agreement, seasonal analysis

All methods are reference-validated on synthetic data with known
answers.

Why max-statistic and not Bonferroni? See
[docs/PIPELINE.md](docs/PIPELINE.md), section 4.

---

## Repository layout

```text
crosscorr/
├── crosscorr_lib/         # library (statistical core + pipeline)
│   └── analysis/          # 19 modules: correlation, surrogate,
│                          # MFDFA, TE, KSG, MSE, distance, ...
├── data/
│   ├── scripts/           # data pipeline (fetch, unify, schema)
│   ├── raw/               # downloaded data (gitignored)
│   ├── interim/           # intermediate (gitignored)
│   └── processed/         # unified.parquet (gitignored)
├── scripts/               # analysis scripts (EDA, permutation)
├── tests/                 # pytest suite (369 tests)
├── docs/                  # methodology, hypothesis, results, pipeline
├── audit/                 # versioned audit reports
└── results/               # outputs (plots, JSON)
```

---

## Two pipelines (analysis)

CrossCorr provides two implementations of pair-level analysis.
Choose based on network size and reproducibility requirements.

| | Standard | Shared-memory |
|---|---|---|
| Module | `crosscorr_lib.analysis.cross_correlation` | `crosscorr_lib.pairs` |
| Surrogates | per-pair, from scratch | pre-generated once per detector |
| Parallelization | joblib + pickle | `multiprocessing.shared_memory` |
| Complexity | O(N² · B · T log T) | O(N · B · T log T + N² · T log T) |
| Verdicts | — | INVARIANT / CANDIDATE / NOISE |
| FDR | BY or BH | BH with monotonicity |

**N ≤ 20, exploratory** → standard.
**N > 20, publication-quality** → shared-memory.

Full details: [`docs/PIPELINE.md`](docs/PIPELINE.md)

---

## Scientific context

**Motivation:** WSPR is a global network of low-power HF beacons.
Ionospheric disturbances caused by geomagnetic storms change its
propagation. Quantifying this on open data is a citizen-science
problem.

**Novel contribution:** Scale-dependent WSPR response to Kp, frequency-dependent
signature (two regimes) across 18 months, confirmed by two independent
geomagnetic indices and replicated on held-out data (20m/40m; 15m
marginal). A cautionary result on citizen-science database mutability
is reported as methodological contribution.

**Scientific rigor:**
- Max-statistic null — p-value accounts for lag scanning
- Negative controls — ≤1 false positive on 45 noise pairs (α=0.05)
- FDR — Benjamini–Yekutieli by default
- Distance-based analysis (Mantel test)
- Block bootstrap, effective sample size, ADF stationarity

---

## Reproducibility

- All code public: this repository.
- All data public: wspr.live + GFZ + Kyoto + NOAA + JPL.
- All scripts deterministic (fixed RNG seeds).
- Every result in `docs/first_result.md` is reproducible with
  the 4 commands in Quick Start; the manuscript headline (spots per
  active transmitter) additionally requires `--norm-tx` in step 4.
- CI validates every commit (ruff, mypy, pytest — 369 tests).

---

## 📈 Results

- [x] Synthetic benchmark: max-stat recovers injected lag
- [x] Negative controls: ≤1 false positive (45 noise pairs)
- [x] Distance-based analysis: Mantel r = −0.19, p = 0.12 — negative sign, not significant (n.s.)
- [x] **Real data: WSPR spots drop during geomagnetic storms** (scale-dependent, −18% to −59%)
- [x] Confirmed by Kp AND Dst, all 4 seasons
- [x] Independent replication on held-out period (Jan–Mar 2026)
- [x] Absolute-loss stability not confirmed under live wspr.live re-download (40m ratio 1.44, outside training CI)
- [x] MFDFA spectra across all detectors
- [x] AI-assisted internal review completed (external LLM + local model)

---

## 🎮 Educational component

Interactive quest for children 11–13 years. "Ghost hunt" storyline:
the child searches for ultra-small correlations in scientific data.

```bash
streamlit run crosscorr_lib/quest.py          # interactive quest
python crosscorr_lib/narrator.py              # voice mentor (edge-tts)
python crosscorr_lib/ai_narrator.py           # AI mentor
```

Code safety: children's code runs in isolated subprocess with timeout
(5 s). Dangerous names (`open`, `exec`, `import os`) blocked via AST
parser. See [`crosscorr_lib/safe_exec.py`](crosscorr_lib/safe_exec.py).

---

## AI assistance

This project uses LLMs as programming and analysis assistants
(DeepSeek V4 Pro via Polza.ai, Bonsai 27B locally, Qwen 3.8 27B
for independent audit). All scientific decisions, hypotheses, and
conclusions are made by the human authors.

---

## Authors

| Role | Name |
|------|------|
| Research design, methodology, code review | Alexey (father) |
| Data pipeline, statistical analysis, reproducibility | Makar (13 y.o.) |

Father and son are the sole scientific authors of this work.

> GitHub account: [@FelixRLEPERS](https://github.com/FelixRLEPERS)
> (project repository; scientific authorship uses the family name).

## Acknowledgments

We thank Mama for communications support and outreach.

## Development

Git hygiene, review process, and academy tasks:
[CONTRIBUTING.md](CONTRIBUTING.md),
[docs/academy/git_checklist.md](docs/academy/git_checklist.md),
[docs/academy/README.md](docs/academy/README.md).

---

## Citation

If you use this work, please cite:

```bibtex
@misc{crosscorr2026,
  author       = {Petrov, Alexey and Petrov, Makar},
  title        = {Scale-dependent WSPR response to geomagnetic storms:
                  frequency dependence and exploratory period-to-period
                  scaling of absolute loss},
  year         = {2026},
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.23285958},
  url          = {https://doi.org/10.5281/zenodo.23285958},
  note         = {Preprint, version 1.0.1}
}
```

---

## License

MIT. See [LICENSE](LICENSE).

## Contacts

- GitHub: [FelixRLEPERS/crosscorr](https://github.com/FelixRLEPERS/crosscorr)
- Issues: [github.com/FelixRLEPERS/crosscorr/issues](https://github.com/FelixRLEPERS/crosscorr/issues)

---

> If you found a bug or have an idea — open an Issue or Pull Request.
> We are open to collaboration.
