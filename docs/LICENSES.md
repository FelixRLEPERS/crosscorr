# Licenses & dependency license guard

Проект CrossCorr — **MIT** (см. `LICENSE`, copyright FelixRLEPERS).
Этот документ фиксирует лицензионный guard для зависимостей: какие пакеты
допустимы в ядре, какие — только в optional-extras, и какие запрещены
без явного решения.

## Ядро (MIT-совместимые, ставятся всегда)

| Пакет | Лицензия | Роль |
|---|---|---|
| numpy / pandas / scipy / statsmodels | BSD-3-Clause | статистическое ядро |
| pyarrow | Apache-2.0 | parquet unified-схемы |
| pytest / ruff / mypy | MIT / Apache-2.0 / MIT | dev-контур |
| networkx | BSD-3-Clause | `[ghost]` extra: графы топологии |
| ripser | MIT | `[ghost]` extra: H1 persistence (опц.) |

Правило: любой новый пакет в core-зависимости (`pyproject.toml`
`dependencies`) проходит проверку «MIT/BSD/Apache-2.0-совместимость».
Пакеты с copyleft-лицензией (GPL/AGPL/LGPL) в ядро не добавляются.

## License-guard: giotto-tda / giotto-ph — AGPL-3.0, ЗАПРЕЩЕНЫ в core

Решение пользователя 2026-12-28 (зафиксировано в
`docs/GHOST_PROTOCOL_PLAN_2026-12-28.md` на ветке `feat/ghost-protocol`):

- **giotto-tda (AGPL-3.0)** не входит ни в один extra и **никогда не
  линкуется в MIT-ядро**. Функциональность TDA (Mapper, persistent
  homology) в ядре реализована на совместимых пакетах: H0 — pure-numpy
  Kruskal/union-find MST barcodes, H1 — опциональный ripser (MIT) с явным
  `PersistenceUnavailable`-skip.
- **giotto-ph / kmapper** — только как будущее отдельное решение (Ф2) с
  явным AGPL-осознанием: либо отдельный репозиторий/процесс под AGPL,
  либо отказ. Тихого включения в зависимости нельзя.
- AGPL-серверная клинформа (network-clause) означает: при линковке
  AGPL-кода в распространяемый продукт весь продукт становится
  AGPL-производным. Для научного артефакта под MIT это неприемлемо.

## Опциональные extras

- `[ghost]` (ветка `feat/ghost-protocol`): `networkx>=3.0`, `ripser>=0.6` —
  только BSD/MIT; giotto-tda исключён намеренно (комментарий-гард в
  `pyproject.toml`).
- Будущие extras (graphconv GPU, sonify) — те же правила: лицензия
  проверяется до добавления; torch (PSF-подобная, BSD-совместимая) допустим
  как optional GPU-branch, но никогда не в core-requirements.

## Проверка

Перед коммитом, добавляющим зависимость: `pip show <pkg> | Select-String
License` или license-файл в wheel; результат — строка в таблицу выше.
