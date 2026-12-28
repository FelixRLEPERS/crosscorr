# AGENTS.md — CrossCorr

**Last updated:** 2026-11-01
**Applies to:** v1.6.x (submission revision, 2026-10-31; tag v1.6.0)

## Содержание
1. [Что это за проект](#что-это-за-проект)
2. [Стек](#стек)
3. [Структура](#структура-ключевое)
4. [Команды](#команды)
5. [Приоритеты](#приоритеты)
6. [Правила для агентов](#правила-для-агентов)
7. [Definition of Done](#definition-of-done)
8. [Краткая памятка (полная версия в docs/LESSONS.md)](#краткая-памятка)
9. [Известные системные ограничения](#известные-системные-ограничения)
10. [Pre-commit hook](#pre-commit-hook)

## Что это за проект
CrossCorr — воспроизводимый научный артефакт для анализа ионосферных бурь по данным WSPR (citizen science) + независимым индексам космической погоды. Целевая площадка: AGU / Space Weather (Wiley).

## Стек
- Python 3.10+ (CI: 3.11, 3.12)
- pyproject.toml (PEP 621), pip-tools, requirements.lock
- ruff, mypy, pytest, pytest-cov
- pandas / numpy / statsmodels / scipy
- LaTeX (AGU template) в `paper/`
- Parquet для unified-схемы

## Структура (ключевое)
- `crosscorr_lib/analysis/` — 17 модулей статистического ядра
- `crosscorr_lib/analysis/permutation.py` — block_permutation_test (в ветке refactor/block-perm-core, ещё не в main)
- `data/scripts/` — 16 ETL-скриптов; `data/processed/unified.parquet` — gitignored
- `scripts/` — 51 скрипт анализа
- `tests/` — 343 test functions (371 collected с параметризацией);
  pytest: **369 passed / 2 deselected в main**,
  **373 в ветке `refactor/block-perm-core`** (369 + 3 golden + 1 smoke)
- `paper/` — статья (AGU)
- `docs/` — методология, pipeline, AI_ASSISTANCE.md, LESSONS.md
- `audit/` — версионированные аудиты (не удалять, это часть прозрачности)

## Команды
- Установка: `pip install -e ".[dev,all]"`
- Линт: `ruff check .`
- Типы: `mypy crosscorr_lib`
- Быстрые тесты: `pytest -m "not slow"`
- Все тесты: `pytest`
- Покрытие: `pytest --cov=crosscorr_lib --cov-fail-under=70`
- Golden-тесты (в ветке `refactor/block-perm-core`): `pytest tests/test_paper_numbers.py` (скипаются в CI, results/*.json gitignored); smoke: `pytest tests/test_scripts_smoke.py`
- ETL: `python data/scripts/fetch_all.py`
- Главный результат: `python scripts/perm_test_18mo_3band.py`

## Приоритеты
1. Явная инструкция пользователя в текущей сессии.
2. Правила из этого файла (`AGENTS.md`).
3. Дефолтные настройки модели.

## Правила для агентов
- НЕ менять исходный код без явного подтверждения пользователя.
- НЕ логировать секреты, .env, API-токены. При находке — маскировать.
- НЕ коммитить `data/raw/`, `data/processed/unified.parquet`, артефакты LaTeX.
- НЕ удалять и не переписывать файлы в `audit/` — это доказательная база.
- НЕ трогать `paper/` без запроса (там завязана submission-версия).
- При правках `paper/` или любых текстов, связанных со статьей, ОБЯЗАТЕЛЬНО обновлять `docs/AI_ASSISTANCE.md` в соответствии с требованиями AGU.
- Все новые параметры анализа — через CLI-флаги или `config.yaml`, без hardcoded дат.
- Экспериментальные модули (`mutual_info.py`, `transfer_entropy.py`) не трогать как production — либо доводить, либо выносить в отдельную ветку. `mse.py` и `cross_mfdfa.py` **вынесены в ветку `experimental`** (2026-10-27) и в `main` отсутствуют — не восстанавливать без reference-валидации XM-1/XM-2.
- Всё важное для будущих чатов писать в файлы репозитория, а не в память чата.

### Hard Constraints (Q1, session 2026-10-30)
- Кириллица в формулах — только `\mbox{}`, никогда `\mathrm{}` (в math mode
  кириллица молча отбрасывается: `Command \cyrXX invalid in math mode`).
- CLI-команды в LaTeX — `\texttt{}` с `-\kern0pt-` (против лигатуры `--`)
  и scoped `{\sloppy \par}` вокруг абзаца; не `\verb` (не переносится),
  не `\path` (схлопывает пробелы).
- JSON писать только через `write_bytes` с явным `\n` (LF), не `json.dump`.
- Zenodo-версионирование: версия софта (v1.5.0) и датасета (v11) — разные
  сущности, не синхронизировать их слепо.
- Без синхронного обновления `docs/AI_ASSISTANCE.md` правки `paper/`
  невалидны — коммит не завершает задачу (усиление правила выше).

## Definition of Done
Перед завершением любой задачи агент ОБЯЗАН:
1. Запустить `ruff check .` и `mypy crosscorr_lib`.
2. Запустить `pytest -m "not slow"`.
3. Проверить `git diff` глазами на наличие мусора и артефактов.
4. Сделать коммит через CLI.

## Краткая памятка
(Полная версия — в `docs/LESSONS.md`)
- **Windows PS 5.1:** использовать `[System.IO.File]::ReadAllText(..., UTF8)` для чтения, избегать `Set-Content` (добавляет BOM). `printf` отсутствует — ввод в `git credential fill` собирать here-строкой.
- **Git:** пушить теги только через CLI (`git push origin <tag>`). GitHub Desktop не пушит теги. `git status` может врать `M` при пустом `git diff` — сверять через `git hash-object --path=...` против `git rev-parse HEAD:...`.
- **Скрипты `tmp_fix_*.py`:** всегда использовать двухфазный паттерн (verify -> apply).
- **LaTeX:** никогда не использовать heredoc для правок с обратными слэшами.
- **Текстовые файлы:** Все текстовые файлы пишутся в LF. Использовать `write_bytes` с явным `\n`.
- **Снапшот:** копировать `results/*.json` в `%TEMP%` **до** любого перезапуска, пишущего в тот же путь (`--source local` перезаписал валидный spatial JSON мусором при exit 0).
- **Фикс баги — паттерном по всему репо,** а не по списку из отчёта: obs/null-bug был указан в 1 файле, sweep нашёл 9 файлов / 10 мест. Перед тем как списывать сдвиг p на фикс — воспроизвести старую формулу на текущих данных и сверить с прежним JSON.
- **p на floor (`2e-5`/`5e-05`) нечувствимы к фиксу** и не доказывают чистоты сайта; настоящая причина «ничего не изменилось» — `N mod block == 0` (обрезки нет).
- **Релиз:** строгий порядок `перенос тега -> git push -f <tag> -> GitHub Release`. Zenodo подхватывает релиз за ~7 с и собирает zip по тегу. Депозит верифицировать скачиванием zip + md5 + маркеры внутри, а не предполагать.
- **`checksums_*.txt` — последний шаг** перед публикацией, сразу сверять `Get-FileHash` (иначе пересборка PDF делает файл неактуальным).

## Известные системные ограничения
- WSPR API (`wspr.live`) требует VPN из некоторых регионов.
- Windows: см. `tests/test_shared_memory_cleanup.py` (shared_memory cleanup).
- Held-out период (Jan–Mar 2026) содержит N_storm = 47 часов (frozen-экстракт 2026-10-15) / 70 (extended 2026h1, Jan–Jun) — статистическая мощность ограничена, это ожидаемо и признано в Limitations.

## Zenodo-депозиты: цикл v1.6.5 (состояние 2026-12-28)

Концепт-DOI кода+данных: **23285958**. Версии immutable; новые версии — только
через «New version» / `POST /api/records/<pid>/draft`.

| Запись | Version DOI | Статус |
|---|---|---|
| data v11 | 23802881 | published 2026-10-30, PRE-fix parquet (md5 `20720e55...`, 3 829 807 B) — historical |
| data v12 (post-fix) | **25724437** | published 2026-12-28 (новый PID через UI «New version», не draft 23802881; parquet md5 `fb234b6c...`, 3 830 053 B + README + checksums.txt; supersede v11). Остаток: discard same-PID edit draft на 23802881 в UI |
| code v1.6.4 | 23895056 | published 2026-11-02, pre-Dst-fix — historical |
| code v1.6.5 | **25723170** | published 2026-12-28 (zip 19 388 574 B, md5 `cdbd4daf...`; Commit A tree, CITATION.cff 1.6.5) |

Статус релиза 2026-12-28 (вечер): merge `fix/dst-parser` → `main` (FF, 40+
коммитов R-серии), tag `v1.6.5` → `dc40226` (тег перенесён один раз: после
тега изменили `checksums_v1.6.5.txt` — 7 stale pins: 2 v2-DOI-правка
`1092ed3`/`43c488b` + 5 CRLF→LF-нормализация при checkout main; грабля:
checksums генерировать ПОСЛЕ всех правок дерева И после merge-normalization).
GitHub Release 501260616 (5 assets: main.pdf, main_ru.pdf, checksums,
RESPONSE_TO_EDITOR_v2, COVER_LETTER), verification download PASS (4 PDF-пина
+ checksums asset == repo-файл). Marked copy: `paper/main_marked_v1.6.5.tex`
(latexdiff v1.6.4 → v1.6.5, 44 pp; PDF gitignored по конвенции). Остаток:
resubmit (user): v2 + cover letter + marked copy.

Правила цикла (детали механики — скилл `zenodo-deposit`):
- **Data v12 license: намеренно пусто** (решение 2026-12-28, путь B, не
  «чинить» CC-BY): депозитный README.md лицензионных претензий не делает
  (проверено grep); датасет — компиляция сторонних наблюдений
  (wspr.live WSPR / GFZ Kp / WDC Kyoto Dst) — CC-BY на компиляцию вышел бы
  за права авторов; manuscript лицензию данных не заявляет (консистентно);
  v11 тоже была без license и прошла редакцию. Code license = MIT (свой код).
- **Pre-deploy gate до Publish:** якоря Table 5 пересчитать ИЗ стейдженных байт
  (matched 13 152 / storm 886 / quiet 8 962 / excluded 3 304 / Dst min −406);
  в archive не должно быть untracked-файлов пользователя; checksums
  ре-верифицировать после re-extract. Скрипты: `%TEMP%\opencode\zenodo_stage.py`,
  `zenodo_upload_bucket.py`, `zenodo_data_v12.py`.
- После Publish: re-GET record, сверить md5/size; отозвать оба токена.
- **Commit B** (после data-DOI): Data/Code Availability + Table 2 Dst-строка
  (re-parse 17 Nov 2026, parser v1.6.5; строки Kp/WSPR НЕ трогать — не
  перечитывались) + CITATION.cff version DOI + README.md:49 → rebuild PDF EN+RU
  → `checksums_v1.6.5.txt` регенерировать ПОСЛЕДНИМ (старый файл от 2026-11-18
  пинит ноябрьские PDF) → коммит → review → tag v1.6.5 → GitHub Release →
  verification download → resubmit.
- Токены Zenodo в чат не класть; только env `ZENODO_TOKEN`; засвеченные
  отзывать сразу.

## Pre-commit hook (2026-10-12)
Repo runs ruff + file hygiene on every CLI `git commit`.
Setup after clone:
    python -m pip install pre-commit
    pre-commit install

Enforces: ruff --fix, ruff-format, end-of-file-fixer, trailing-whitespace, check-yaml, check-added-large-files (2MB).
If blocked: hook modified files -> `git add -u && git commit`.
Bypass (rare): `git commit --no-verify`. CI still runs ruff.
Note: GitDesktop uses libgit2 -> hooks don't fire. CLI commits (MiMo) -> hooks fire.
