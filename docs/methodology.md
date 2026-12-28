# Методология

1. **Унификация** — приведение всех данных к формату `timestamp_utc, detector_id, detector_type, value, residual, residual_method, unit, quality_flag, meta`.
   `value` — сырое наблюдение, `residual` — остаток после базовой модели.
2. **Базовая модель** — оценка остатков `residual = value - model(value)` в `crosscorr_lib/analysis/residuals.py`:
   - `detector_type == "ballistic"` — смешанная линейная модель (statsmodels MixedLM)
     по формуле `value ~ charge_temp + mass + (1|range_id)`, т.е. остаток после
     вычета температуры заряда, массы и случайного эффекта полигона;
   - остальные типы детектора — МНК `value ~ kp + dst + f107` (физические
     конфаундеры: Kp, Dst, F10.7);
   - если конфаундеры не переданы, модель не оценивается: `residual_method = "none"`, `residual = value`.
   При ошибке фита `residual = NaN`, `quality_flag = 1`.
   Латинские имена колонок `charge_temp`, `mass`, `range_id` — контракт модуля:
   в `README.md` та же формула записана по-русски как `v0 ~ T_заряда + масса + (1|полигон)`.

   **Два разных «residual» (аудит 2026-12-28, MAJOR-5) — разводить явно:**
   (а) *schema/library residual* — `residual` в unified-схеме и
   `crosscorr_lib/analysis/residuals.py`: остаток после МНК `value ~ kp + dst + f107`
   (вычитает физический сигнал, описанный конфаундерами);
   (б) *permutation residual* — «остаток» headline-перестановочного теста
   (`scripts/perm_test_18mo_3band.py`, `recompute_heldout_residual.py`):
   вычитание cell-mean по ячейкам month×hour×day-of-week (снятие сезонности
   и суточного хода без физических конфаундеров). Бумага (headline p)
   использует (б); §2 этого документа и schema описывают (а).
   Это разные величины; сравнение p между контурами без этой пометки некорректно.

   **Известное ограничение — интерполяция Kp/Dst/F10.7 (`confounders.py`,
   `residuals.py`):** 3-часовые планетарные индексы линейно интерполируются
   на сетку наблюдений (`interpolate(method="linear", limit_direction="both")`).
   Это предполагает плавную динамику внутри 3-часовой эпохи; при внезапных началах бурь
   (SC) и суббурях истинный индекс меняется быстрее — резидуалы контура (а)
   вблизи резких переходов несут ошибку интерполяции. Headline-контур (б)
   интерполяцию индексов не использует.
3. **Пространственная модель** — PyMC с экспоненциальным ядром ковариации (planned).
4. **Кросс-корреляция** — матрица корреляций между детекторами по колонке `residual`.
   Перед расчётом вызывается `preprocess` (снятие линейного дрейфа + стандартизация).
   Для лаговой гипотезы используется **max-statistic null** через суррогаты
   (`max_lag_surrogate_pvalue`): тестируется $T = \max_\tau |r(\tau)|$ против
   того же максимума на суррогатах; по умолчанию `fisher=False` (сырой
   $\max |r|$, без Fisher-преобразования).
5. **MFDFA** — мультифрактальный анализ (`crosscorr_lib/analysis/mfdfa.py`).
6. **Surrogate-тесты** — IAAFT-суррогаты по умолчанию (200 из CLI, 500 в
   `max_lag_surrogate_pvalue`, 1000+ для публикаций). Доступны также `phase`
   (сохраняет распределение) и `time_shift` через параметр `surrogate_method`.
   Альтернатива для нестационарных рядов — **block bootstrap**
   (`crosscorr_lib/analysis/block_bootstrap.py`).
7. **FDR-коррекция** — контроль ложных обнаружений. По умолчанию
   Benjamini-Yekutieli (`method="by"`), Benjamini-Hochberg доступен
   опционально. Реализация: `crosscorr_lib/analysis/surrogate.py:fdr_bh_q`.
8. **Distance-based analysis** — основной метод Mantel test
   (`crosscorr_lib/analysis/mantel.py`), OLS-регрессия как опция
   (`crosscorr_lib/analysis/distance_analysis.py`, `--method ols`).
9. **Контроль солнечных вспышек** — часы с X/M-классовыми флейрами
   исключаются из storm/quiet-разбиения до статистики: порог по
   **максимуму** потока GOES XRS 1–8 Å за час (по умолчанию
   `1e-5` Вт/м² = M1.0). Флейр ионизирует дневную D-область и
   подавляет WSPR независимо от геомагнитной активности; месячные
   F10.7 пик не видят. Данные — `detector_type == "goes_xray"`
   (NOAA NCEI, XRS L2). Флаги: `--exclude-flares` /
   `--no-exclude-flares`, `--flare-threshold`. Подробнее:
   `docs/PIPELINE.md` §9b, `docs/DATA_PIPELINE.md`.
10. **Нормировка на активные передатчики (TX normalization).** Относительное
    снижение считается на активный передатчик часа: $S_{\text{norm}} =
    \text{spots}/n_{\text{tx}}$, где $n_{\text{tx}}$ — уникальные
    передатчики часа и диапазона (`uniqExact(tx_sign)` в ClickHouse);
    устраняет selection bias популяции. Реализация:
    `scripts/spatial_analysis.py` (публикуемый прогон
    `--source api --skip-crosscheck --apply`); числа —
    `results/spatial_lat_groups_norm_tx.json`,
    `results/perm_test_18mo_3band_norm_tx.json`. Подробнее:
    `docs/PIPELINE.md` §9c (уравнение (6) статьи).

## ESS: область применимости

`correlation_pvalue_with_ess` (`crosscorr_lib/analysis/effective_sample.py`)
считает корреляцию на **нулевом лаге** и эффективный размер выборки
`N_eff = N / max(τ_x, τ_y)`, где `τ_x`, `τ_y` — интегрированные времена
автокорреляции каждой серии отдельно.

**Ограничение (P1-11).** Совместная (кросс-)корреляционная структура
`x` и `y` в `N_eff` не входит, поэтому для связанных с лагом пар
`N_eff` завышается, а p-value становится антиконсервативным. Модуль
пригоден только для тестов на нулевом лаге; для лаговой гипотезы —
основной гипотезы проекта — используйте max-statistic null через
суррогаты (`max_lag_surrogate_pvalue`). Флаг CLI `--use-ess`
сохранён как deprecated и требует `--use-naive`; он не рекомендуется
для публикационных результатов.

## Что измеряется в `value`

Единица зависит от типа детектора и задана в `DETECTOR_UNITS`
(`crosscorr_lib/analysis/residuals.py`): WSPR — SNR в дБ, магнитометр —
X-компонента в нТ, эфемериды — гелиоцентрическое расстояние в а.е.
Смешивать эти величины в один ряд нельзя, поэтому корреляции всегда
считаются между детекторами одного типа, а сравнение идёт по `residual`
после вычитания физической модели.

---

## Расширенная формула: оси, статистика, валидация

Текущая формула CrossCorr:

    C_ij(τ, d, f) → Null Model → p → FDR → robustness

Она сжимает весь pipeline в одну строку, но упускает несколько
измерений и параметров, которые критичны для научной публикации.

### Три уровня формулы

**Оси анализа** — что варьируется:

- **τ** — временной лаг (реализовано: `lagged_cc`).
- **d** — расстояние между сенсорами (реализовано:
  `distance_analysis`, Mantel test).
- **f** — частотный диапазон (в roadmap: wavelet coherence).
- **s** — характерный масштаб (в roadmap: MFDFA, wavelet).
- **g** — режим/условие: Kp, Dst, F10.7 (частично:
  `confounders.py`).
- **w** — временное окно — внешний эксперимент (scripts/simulate_snapshots.py).

**Статистика** — что считается:

- **p** — эмпирическая p-value (реализовано: Davison-Hinkley
  +1).
- **q** — FDR-скорректированная значимость (реализовано:
  BH/BY с NaN-safe обработкой).
- **effect** — размер эффекта: |ρ|, Cohen's d, R² (частично:
  `rho_max` есть, но не вынесен как отдельное поле).
- **CI** — доверительный интервал (в roadmap).

**Валидация** — насколько результат устойчив:

- **robustness** — устойчивость к окнам и расстояниям
  (реализовано: `windowed_stability`, `distance_dependence`).
- **sensitivity** — чувствительность к параметрам
  (в roadmap).
- **power** — мощность обнаружения (реализовано:
  `power_curve.py`).
- **controls** — positive/negative (частично: синтетика,
  реальные — в roadmap).

### Расширенная формула

    C_ij(τ, d, f, s | g, w)
      → Null Model
      → (p, effect, CI)
      → FDR
      → (robustness, sensitivity)

Это всё ещё одна строка. Но она отвечает на все вопросы
рецензента:

- Кто с кем коррелирует?
- С каким временным лагом?
- На каком расстоянии?
- На каком масштабе?
- В каком режиме (буря/спокойно)?
- Насколько велик эффект?
- Насколько он устойчив?
- Насколько маловероятно получить его случайно?

### Направленность — отдельная ветка

Формула симметрична: `C_ij = C_ji`. Но в реальных сенсорных
сетях часто есть направление (ионосфера реагирует на Солнце
с задержкой, но не наоборот). Это уже не корреляция, а
**transfer entropy**, **Granger causality**, **PCMCI**.

Эти методы — отдельная ветка анализа. Их не следует смешивать
с симметричной корреляцией в основной формуле.

### Статус реализации

| Элемент | Статус | Модуль / файл |
|---|---|---|
| τ — лаг | реализовано | `analysis/cross_correlation.py` |
| d — расстояние | реализовано | `analysis/distance_analysis.py`, `mantel.py` |
| f — частота | roadmap | wavelet coherence (не начато) |
| s — масштаб | roadmap | MFDFA-модуль есть, в pipeline не подключён |
| g — условие | частично | `analysis/confounders.py` |
| w — окно | внешний эксперимент | `scripts/simulate_snapshots.py` (не в core) |
| MI | реализовано как standalone utility, не интегрировано в основной pipeline | `analysis/mutual_info.py` |
| TE | реализовано как standalone utility, не интегрировано в основной pipeline | `analysis/transfer_entropy.py` |
| MSE | standalone utility, не интегрирован в pipeline; **вынесен в ветку `experimental`** (в `main` отсутствует) | `analysis/mse.py` |
| Cross-MFDFA | standalone utility, не интегрирован в pipeline; **вынесен в ветку `experimental`** (в `main` отсутствует) | `analysis/cross_mfdfa.py` |
| Null Model | реализовано | `phase` / `iaaft` / `time_shift` |
| p-value | реализовано | Davison-Hinkley, +1 в числителе и знаменателе |
| q-value | реализовано | BH / BY, NaN-safe |
| effect size | частично | `rho_max` есть, не вынесен как отдельное поле |
| CI | roadmap | bootstrap-интервалы (не начато) |
| robustness | реализовано | окна + расстояние |
| sensitivity | roadmap | не начато |
| power | реализовано | `analysis/power_curve.py` |
| controls | частично | синтетика реализована, реальные — в roadmap |

*(Note: `block` was previously listed as a surrogate method but is not supported by `max_lag_surrogate_pvalue`; the parameter is now correctly propagated as `surrogate_method`)*

### Что это даёт

Первый уровень (τ, d, f) — это «интересный репозиторий».
Расширенный уровень (s, g, w + effect, CI, sensitivity, power,
controls) — это «peer-reviewed публикация».

Разница — не в коде, а в том, на какие вопросы отвечает система.

### Связанные документы

- [docs/roadmap.md](roadmap.md) — план реализации
- [docs/PIPELINE.md](PIPELINE.md) — детали pipeline
- [docs/academy/README.md](academy/README.md) — учебные задачи

---

## Классические аналоги квантовых информационных мер

CrossCorr работает с классическими временными рядами, а не с
квантовыми состояниями. Тем не менее существует структурная
аналогия между классическими информационными мерами и их
квантовыми аналогами. Ниже — таблица соответствий. Это помогает
выбирать методы, но **не превращает CrossCorr в квантовую
библиотеку**.

| Квантовое понятие | Классический аналог | Статус в CrossCorr |
|---|---|---|
| Entanglement entropy S(A) | Shannon entropy H(X) | не реализовано |
| Quantum mutual info I(A:B) | Shannon mutual info I(X:Y) | experimental standalone |
| Directed quantum info flow | Transfer entropy T(X→Y) | experimental standalone |
| MERA scale axis | Multiscale entropy MSE(s) | experimental standalone |
| Entanglement log-scaling S ∼ log L | Cross-MFDFA h_xy(q) | experimental standalone |
| Ryu–Takayanagi S = Area/4G | нет классического аналога | неприменимо |

### Почему эти методы полезны

1. **Mutual Information** ловит **нелинейные** связи, которые
   коэффициент Спирмена теряет.

2. **Transfer Entropy** ловит **направленные** связи:
   `T(X→Y) ≠ T(Y→X)`. Это то, что симметричная корреляция
   принципиально не может дать.

3. **Multiscale Entropy** реализует **scale axis** `s` —
   дискретный аналог MERA. Позволяет увидеть, на каких
   масштабах связь сильнее.

4. **Cross-MFDFA** обобщает MFDFA на две серии и даёт
   generalized Hurst exponent `h_xy(q)`. Это **фрактальный**
   аналог log-scaling entanglement entropy.

### Чего НЕ следует делать

- **Не называть** CrossCorr «квантовой библиотекой».
- **Не смешивать** классические методы с квантовыми метафорами
  в публикациях.
- **Не использовать** Ryu–Takayanagi в контексте сенсорных
  сетей — нет голографической дуальности.

### Что было бы настоящим квантовым расширением

Это отдельная исследовательская программа:
- квантовые сенсоры (single-photon WSPR, SQUID-магнитометр);
- квантовая томография `ρ_AB`;
- вычисление `S(A)` и `I(A:B)`;
- проверка RT-скейлинга.

Это не часть текущего CrossCorr.
