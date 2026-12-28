# THESIS — Position/Perspective paper: CrossCorr как physical testbed для representation hypotheses (DRAFT-структура)

**Статус:** зафиксирована структура 2026-12-28 (сессия R-sprint). Это НЕ бумага —
не начинать писать до финальных чисел paper 1 (R2b-ii) и решения о площадке.
**Рабочее название:** *CrossCorr: A Physical Testbed for Platonic vs. Aristotelian
Representation Hypotheses*
**Формат:** Perspective / Methods paper, ~6–10 страниц. Не Space Weather (off-topic).
**Площадка:** PENDING решения пользователя. Рекомендация сессии: arXiv + HamSCI
(первый проход, community feedback), затем *Patterns* (Cell Press) или PNAS
Perspective после R2b-ii. NeurIPS D&B — только если подавать как dataset+baseline
(философию там не любят); PNAS Perspective — invited-only, долго.

## Правки, внесённые при фиксации (сессия 2026-12-28)

1. **Вердикт crossfit+episode — точная формулировка:** по prereg-критериям
   (`docs/R2B_PREREG.md`) — **PASS по type-I + attenuation + coverage;
   FAIL по KS-равномерности (консервативно)**; решение сессии 2026-12-28
   (записано в `audit/R2B_B_EPISODE_2026-12-28.md`, раздел 2x2
   attribution): принять консервативность как документированное
   ограничение, НЕ эскалировать в R2b-i-c (NB GLM). В тексте ниже
   вердикты помечены корректно.
2. **Все цитаты UNVERIFIED** (websearch в этом окружении сломан — HTTP 403;
   проверка по первоисточникам через скилл `research` ДО любого внешнего
   использования; по памяти выходные данные не цитировать).
3. **Числа привязаны к закоммиченным артефактам** (пути инлайн); числа R2b-ii
   доступны с 2026-12-28 (`audit/R2b_ii_paper_numbers_2026-12-28.json`,
   отчёт `audit/R2B_II_REPORT.md`) — см. раздел 5.3.
4. Position paper обязан цитировать **финальные** числа paper 1 (R2b-ii),
   не in-sample.

## 1. Тезис (abstract-level)

> Универсальная геометрия представлений — гипотеза, которую обычно проверяют на
> эмбеддингах нейросетей и данных МРТ (Huh et al. 2024; Marcos-Manchón et al.
> 2026). Мы предлагаем **физический testbed**: гетерогенная сеть геофизических
> сенсоров (WSPR-трассы, магнитометры, GNSS/TEC, ионосферные зонды), где
> «модальности» — это разные физические приборы с разными единицами и масштабами,
> а «ground truth» — солнечный ветер и геомагнитные индексы. Мы показываем, что
> те же методологические вопросы, которые ставят Platonic/Aristotelian
> дискуссии (что такое «сходство» без парных данных; как калибровать
> similarity-метрики против конфаундеров), **эмпирически решаются** в CrossCorr
> через permutation-based null-calibration. Наши результаты R2/R2b
> (**консервативно-калиброванная** оценка: type-I 0.031–0.036 при номинале 5%,
> attenuation 0.92–1.01, CI coverage 0.89–0.91 — на против наивной
> in-sample+block: type-I 0.073–0.092, attenuation 0.70–0.80) поддерживают
> **Aristotelian view**: глобальные similarity-оценки конфаундированы, а
> локально-сохраняющая калибровка (episode-level permutation + cross-fitted
> baseline) даёт честную, консервативную оценку. Это конвергентное свидетельство
> к предсказанию Gröger et al. (2026, UNVERIFIED): сходство устойчиво **локально**,
> а не глобально; без нуль-калибровки «платоновское» сходство может быть
> артефактом конфаундера.

**Ключевой поворот:** мы не опровергаем Platonic Hypothesis — мы показываем, что
она **нуждается в локальной калибровке**, и CrossCorr даёт эмпирическую
демонстрацию этого тезиса на физических данных (не на нейросетевых эмбеддингах).

## 2. Три кластера (разделы Background)

### Кластер A: Кросс-модальный перенос (Molyneux → Locke → Held → Kim)

**Тезис:** кросс-модальное сопоставление не врождённое, но обучаемое; структура
может выводиться из отношений, а не из общего сенсорного языка.

- **Molyneux's problem** (1688): сможет ли слепой от рождения, прозрев, узнать
  шар и куб, которые раньше знал только на ощупь? Locke (1694): «нет» — идеи
  разных чувств не переносятся автоматически.
- **Held et al. (2011, UNVERIFIED):** немедленного переноса нет, но
  кросс-модальное сопоставление **быстро развивается** после получения зрения.
- **Kim, Elli & Bedny (2019, UNVERIFIED):** слепые обладают структурированным
  знанием внешнего вида животных — выводят его из **таксономии и среды
  обитания**, а не из прямого сенсорного опыта.

**Позиция в paper:** CrossCorr — «Molyneux problem для физических сенсоров».
Нет парных наблюдений «WSPR-трасса ↔ магнитометр»; ищется структурное
соответствие между модальностями. Held: перенос развивается после нового
опыта — аналогия с «буревой тренировкой»: во время бури сеть «учится»
соответствию. Kim: структура выводится из таксономии (у нас — path-class
topology / H2 graph). **Вклад CrossCorr:** эмпирический тест *обучаемого*
кросс-модального переноса на физических данных с известным механизмом
(солнечный ветер).

### Кластер B: Универсальная геометрия / Platonic vs Aristotelian

**Тезис:** глобальное similarity-сходство представлений конфаундируется масштабом
(у нас — cluster-structure residualization); после permutation-based
null-калибровки локальные соседства сохраняют значимое согласие, глобальное —
частично исчезает (Gröger et al. 2026, UNVERIFIED).

- **Platonic Representation Hypothesis** (Huh et al., ICML 2024, UNVERIFIED):
  репрезентации в разных моделях и модальностях сходятся к общей статистической
  модели реальности.
- **vec2vec** (NeurIPS 2025, UNVERIFIED): первый unsupervised перевод между
  embedding-пространствами **без парных данных**.
- **mini-vec2vec** (2025, UNVERIFIED): линейная альтернатива, на порядки
  эффективнее (tentative matching → linear fit → iterative refinement);
  кандидат для CPU-only ограничений.
- **Marcos-Manchón et al. (2026, UNVERIFIED):** независимо выученные пространства
  переводятся между субъектами через unsupervised ортогональные вращения — без
  парных кросс-субъектных примеров.
- **Gröger et al. (2026, Aristotelian View, UNVERIFIED):** метрики сходства
  конфаундируются масштабом сети; permutation-based null-calibration превращает
  метрику в калиброванную оценку. После калибровки глобальное сходство частично
  исчезает, **локальные соседства** сохраняют значимое согласие.

**Позиция в paper:** центральный раздел. R2/R2b — готовый результат:

| Конфигурация | Type-I (α=0.05) | Attenuation | Coverage | Вердикт |
|---|---|---|---|---|
| In-sample + block (наивная, R2) | 0.092/0.081/0.073 | 0.70–0.80 | 0.63–0.79 | **FAIL** — конфаундировано |
| Crossfit + block (R2b-i) | 0.095/0.092/0.092 | 0.92–1.02 | 0.91/0.91/0.94 | **FAIL** (type-I) |
| In-sample + episode | 0.032/0.030/0.033 | 0.73–0.79 | 0.70/0.60/0.56 | FAIL (KS, консервативно) |
| **Crossfit + episode (принят)** | **0.031/0.031/0.036** | **0.92–1.01** | **0.89–0.91** | **PASS по prereg (type-I + attenuation + coverage); FAIL по KS-равномерности (консервативно); accept как limitation решением сессии 2026-12-28** |

Источник: `audit/R2B_B_EPISODE_2026-12-28.md` (2×2 attribution), type-I
15m/20m/40m, N2 realistic. KS-FAIL в обеих episode-руках — КОНСЕРВАТИВНЫЙ
(null слишком широк через tile-pad дисперсию; reported p-values завышены,
significance claims сильнее; anti-conservative leakage невозможен —
квантильная сигнатура в том же артефакте).

**Интерпретация (Aristotelian view на физических данных):**
- **Глобальный shuffle (block)** не калибрует → similarity-метрика конфаундирована
  AR(1)×clustered-mask взаимодействием → глобальное сходство не надёжно.
  Block size не помогает: 24/48/112 — все FAIL (`audit/R2B_A_BLOCK48_2026-12-28.md`,
  `audit/R2B_A_BLOCK112_2026-12-28.md`); проблема не в размере блока, а в том,
  что shuffle режет эпизоды.
- **Локально-сохраняющий shuffle (episode)** калибрует type-I (0.092–0.095 →
  0.030–0.036 в обеих episode-руках, residualizer-independent).
- **Crossfit residualization** нужен для attenuation ~1.0 (0.92–1.01 vs
  0.70–0.80 in-sample): in-sample cell means поглощают часть сигнала, потому
  что storm-эпохи концентрируются в cells; crossfit quiet-only baseline для
  каждой эпохи считается без неё.

**Связь с Gröger et al.:** они делают permutation null-calibration для
similarity-метрик нейросетевых представлений; мы — ту же процедуру для
геофизических сенсоров. Конвергентное эмпирическое свидетельство (ICH
предсказание: глобальная similarity после калибровки «исчезает»/становится
консервативной, локальная — выживает).

**Связь с vec2vec / mini-vec2vec:** unsupervised перевод между пространствами
(эмбеддингами) без парных данных — методологическая аналогия. CrossCorr работает
с сырыми рядами; при переходе к эмбеддингам сенсоров (спектральные фичи,
wavelet-признаки, MFDFA) mini-vec2vec — готовый инструмент кросс-модального
alignment. Не для R2b-ii — будущая ветвь.

**Связь с Marcos-Manchón et al.:** ортогональные вращения между субъектами без
парных данных — структурный аналог лаговых/фазовых сдвигов между станциями;
episode-design — способ не дать «вращению» подогнаться под артефакт.

### Кластер C: Структура раньше значения (Kober → Ventris → Anthropic)

**Тезис:** сначала структурные паттерны (без значения), потом интерпретация.
Kober искала чередования и окончания в Linear B, не зная чтения знаков;
Ventris/Chadwick дешифровали, используя структурную сеть. Anthropic
«On the Biology of a LLM» (2025, UNVERIFIED): features, circuits, attribution
graphs — модель как «биология».

**Позиция в paper:** CrossCorr ищет «призраков» **до** того, как знает физический
механизм. Структурный поиск (корреляции, лаги, топология), не гипотезный.
Паттерн фиксируется, потом интерпретируется через causal DAG (CAUSAL в
`topology_data.py`: D4→D3→D5→R4→R1 — attribution graph для геофизики).
Ghost protocol G1–G6 = формализация Kober-подхода: significance (G1) →
effect size (G2) → null geometry (G3) → robustness (G4) → confounders (G5) →
negative controls (G6). R2b подтверждает: паттерн нужно калибровать (G3),
иначе он может быть артефактом.

## 3. Как CrossCorr эмпирически проверяет каждый кластер

### 3.1. Кластер A (Molyneux)

**Метод:** cross-correlation analysis между модальностями (WSPR → магнитометр →
TEC → ионосфера) с лагом; null-calibration (R2). **Результат R2b:** кросс-модальный
сигнал есть, но только при episode-design + crossfit: in-sample+block даёт
9.2% type-I (false discoveries); episode+crossfit — 3.1% консервативно.
**Вывод:** Molyneux-проблема решается в CrossCorr не мгновенно (Locke), но
обучаемо (Held) — при правильной конструкции нуля.

### 3.2. Кластер B (Platonic/Aristotelian)

**Метод:** permutation-based null-calibration of similarity (Gröger-style);
сравнение block vs episode design; in-sample vs crossfit residualization.
**Результат:** 2×2 матрица (таблица в кластере B) — эмпирическая демонстрация
Aristotelian view. **Важная поправка:** мы не утверждаем, что «Platonic
Hypothesis неверна» — она **недоказуема без локальной калибровки**; глобальное
сходство может быть артефактом. Gröger et al. — тот же вывод на нейросетевых
данных; мы — на геофизических.

### 3.3. Кластер C (Kober)

**Метод:** structural pattern search (G1–G6) без физической интерпретации,
потом causal DAG. **Результат:** ghost protocol — формализованный пайплайн;
R2b показывает, что без нуль-калибровки паттерн может быть артефактом.

## 4. Результаты R2/R2b как empirical support

### 4.1. Type-I калибровка

- Наивный (block + in-sample): type-I = 0.092/0.081/0.073 (α=0.05) — инфляция
  1.6–1.8×.
- Калиброванный (episode + crossfit): type-I = 0.031/0.031/0.036 —
  **консервативно**. KS-FAIL в консервативную сторону: p-распределение
  стохастически доминирует uniform (нижний полусдвиг вправо, верхний хвост
  почти равномерный) — reported p-values **завышены**, significance claims
  сильнее. Для paper — более сильный claim, но с документированным
  ограничением.

### 4.2. Attenuation и coverage

- In-sample: attenuation 0.70–0.80 (effect sizes занижены на 20–30%),
  coverage 0.63–0.79.
- Crossfit: attenuation 0.92–1.01, coverage 0.89–0.91 (bar 0.85 — PASS).

### 4.3. Диагностика A/B/C/D (isolated, R2 in-sample+block, band 15m, 300×300)

| Вариант | Y generator | Masks | type-I α=.05 | KS p |
|---|---|---|---|---|
| A | iid normal | random | 0.043 | 0.140 |
| B | AR(1) | random | 0.050 | 0.322 |
| C | iid normal | real | 0.027 | 0.438 |
| D | AR(1) | real | 0.080 | 0.037 |

Источник: `audit/R2_NULL_CALIBRATION_2026-12-28.md` (Diagnosis). Проблема — не
AR(1) alone, не real mask alone, а **взаимодействие** AR(1) × clustered storm
mask. В episode-руках C_iid_real: type-I 0.000, KS 0.000 (300 ранов) —
сигнатура перекоррекции (length-matching truncate/tile-pad раздувает дисперсию
null), идентична в обеих episode-руках → свойство shuffle, не residualization
(`audit/R2B_B_EPISODE_2026-12-28.md`). Acceptable limitation.

### 4.4. Блок-сайз не помогает

R2b-i-a: block 24/48/112 — все FAIL (0.077–0.097). Эпизод ~13h короче даже
336h-блока → кластеризация выживает. Проблема не в размере блока, а в том,
что shuffle режет эпизоды; локальная структура (эпизод) должна сохраняться в
нуле, а не «размазываться».

## 5. Что это значит для теории

### 5.1. Aristotelian view — конвергентное эмпирическое подтверждение

| Platonic claim | Aristotelian claim | CrossCorr R2b |
|---|---|---|
| Universal geometry exists globally | Local neighborhoods survive; global is confounded | In-sample+block FAIL (type-I 0.092); episode+crossfit type-I 0.031 (консервативно) |
| Similarity metric is informative | Similarity needs null calibration | Attenuation 0.70–0.80 (naive) vs 0.92–1.01 (calibrated) |
| Any modality can be compared | Local structure must be preserved in null | Block FAIL at all sizes; episode OK type-I |

### 5.2. Методологический урок

> Глобальные similarity-метрики в гетерогенных системах (нейросети, мозг,
> физические сенсоры) **должны** проходить permutation-based
> null-calibration с сохранением локальной структуры (эпизоды, кластеры,
> соседства). Без этого «платоновская» similarity может быть артефактом
> конфаундера.

### 5.3. Числа paper 1 (R2b-ii, 2026-12-28) — для цитирования в Position paper

После фиксации этого draft завершился R2b-ii (`audit/R2B_II_REPORT.md`):
primary drop_cf_adj = −27.4/−24.2/−29.2% (20m/40m/15m), все p на честном
полу 2e-5; held-out frozen — все 3 значимы с честными p (15m p=1.2e-3);
trend на primary-базисе (R4, `audit/R4_trend_primary_2026-12-28.json`):
20m/40m значимы (p=0.014/0.024), 15m не значим (p=0.055), slope и
Спирмен согласны на всех трёх. **Синтетическая
инъекционная attenuation (0.70–0.80, in-sample) на реальных данных НЕ
материлизовалась: cf-adjusted ≈ raw** (−27.4/−24.2/−29.2 vs
−23.9/−22.5/−30.1). Интерпретация: cell-mean absorption в реальных бурях
меньше, чем моделирует инъекционный эксперимент. Ожидания сессии до
прогона (включая диапазон −28–32% для effect sizes) **не цитировать** —
в Position paper только финальные числа из `audit/R2B_II_REPORT.md`.

## 6. Ограничения и open questions

**Aristotelian-наблюдение из R4 (тренд):** temporal trend был
basis-dependent round3 vs primary — но не из-за реального расхождения:
round3 был underpowered (58 эпизодов) и внутренне несогласован
(Spearman vs slope расходились на 40m/15m); primary (76 эпизодных
юнитов) разрешает оба, давая чистый частотный порядок (20m/40m sig,
15m not sig, slope согласен). Урок: «глобальные» (small-N, mixed-basis)
«фичи» могут быть power-limited артефактами; локальная структура
(slope=Spearman на proper-power базе) — надёжный сигнал.

**Ограничения:**
- Один физический домен (геомагнитные бури); обобщение — open.
- KS-FAIL episode-дизайна (консервативно) — limitation, не сломанная
  методология.
- CrossCorr работает с сырыми рядами, не с эмбеддингами → vec2vec/mini-vec2vec
  пока не применён.

**Open questions:**
- mini-vec2vec для перевода между эмбеддингами сенсоров (WSPR features ↔ TEC
  features) без парных данных? Next step.
- Platonic vs Aristotelian на уровне path-class topology (H2): устойчивы ли
  локальные рёбра графа после калибровки?
- Generalization: работает ли episode-level permutation для GNSS/TEC?
  Гипотеза: да, если структура (эпизоды) сохраняется.

## 7. Связь с существующими paper / планами

- **Paper 1 (Space Weather):** методология (episode+crossfit) → числа R2b-ii.
  Философский framing НЕ тащить.
- **Paper 2A (Russell–McPherron):** сезонная модуляция — новый срез.
- **Paper 3 (null-geometries):** три нуль-модели → empirical test
  Aristotelian view (temporal / spatial / joint nulls).
- **Position paper (этот):** теоретическая рамка + R2/R2b как empirical support.
- **quest/narrator:** «дешифровка Linear B» — педагогический нарратив;
  Position paper — для взрослых, в quest не тащить.

## 8. План (порядок сессии 2026-12-28)

1. ~~Зафиксировать структуру~~ — выполнено этим коммитом.
2. ~~R2b-ii~~ — выполнено 2026-12-28 (`audit/R2b_ii_paper_numbers_2026-12-28.json`).
3. ~~Paper 1 update (числа + Methods + figures + `docs/AI_ASSISTANCE.md`)~~ —
   выполнено 2026-12-28 по GO пользователя на числа R2b-ii: `main.tex` +
   `main_ru.tex` синхронно, PDF пересобраны (39/44 стр., 0 ошибок),
   `AI_ASSISTANCE.md` + CHANGELOG обновлены; marked-копии — на release.
4. Position paper draft (6–10 стр.) — после paper 1; citations проверить через
   `research`-скилл (сейчас UNVERIFIED); empirical section = 2×2 матрица +
   crossfit→attenuation; площадка — по решению пользователя.
5. Не смешивать с paper 1 (Space Weather-ревьюер не оценит Molyneux/Plato).

## 9. Библиография (ВСЕ UNVERIFIED — проверить до внешнего использования)

- Molyneux W. (1688): An Essay to convince us that a blind Man...
- Locke J. (1694): An Essay Concerning Human Understanding.
- Held R. et al. (2011): новый эмпирический ответ по Molyneux's problem.
- Kim, Elli & Bedny (2019): структурированное знание слепых о внешнем виде.
- Huh et al. (ICML 2024): Platonic Representation Hypothesis.
- vec2vec (NeurIPS 2025): unsupervised translation без парных данных.
- mini-vec2vec (2025): линейная альтернатива.
- Marcos-Manchón et al. (2026): ортогональные вращения между субъектами.
- Gröger et al. (2026): Aristotelian View; permutation-based null-calibration.
- Kober A. / Ventris M. / Chadwick J. (1950-е): дешифровка Linear B.
- Anthropic (2025): On the Biology of a LLM.

**Проверка:** websearch сломан (HTTP 403, инцидент 2026-12-15 в глобальных
правилах); использовать прямой fetch по известным URL / arxiv / ACM Digital
Library через скилл `research`; по памяти выходные данные НЕ цитировать.
