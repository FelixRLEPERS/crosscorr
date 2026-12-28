"""Кросс-фitted quiet-only cell-baseline (R2b, audit 2026-12-28).

Мотивация
---------
In-sample cell-mean residualization (baseline по ВСЕМ эпохам ячейки
month x hour-of-day x day-of-week) показал инфляцию type-I перестановочного
теста: 7.3-9.2% при alpha=0.05 (прогон R2,
``audit/R2_null_calibration_2026-12-28.json``), attenuation 0.70-0.80 и
CI coverage 0.00. Prereg-fallback (``docs/R2_PREREG.md``, правило 2)
переключает основную метрику на cross-fitted quiet-only baseline.

Конструкция (зеркалит ``scripts/round3_effect_sizes.py::
crossfit_cell_baseline``, который был диагностикой «drop %» только для
storm-эпох; эквивалентность на storm-строках зафиксирована тестами):

* shape (hour-of-day x day-of-week) оценивается по QUIET-эпохам ДРУГИХ
  месяцев (leave-one-month-out);
* level — среднее по QUIET-эпохам ТЕКУЩЕГО месяца (fallback: overall по
  quiet-эпохам других месяцев);
* ``baseline(e) = level(m) + (shape(h(e), d(e)) - overall)``;
* ``residual(e) = value(e) - baseline(e)``.

Baseline storm-эпохи НЕ использует значения storm-эпох — в отличие от
in-sample cell-mean, где storm-значения тянут baseline к себе (отсюда
attenuation и type-I инфляция R2).

Отличия от round3-диагностики: residual здесь считается для ВСЕХ эпох
(нужен permutation-пайплайну), а не только для storm-target; добавлены
fallback'и для месяца без quiet-эпох и для ячейки (h, d) без наблюдений
в других месяцах (baseline = level).
"""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

ArrayF = npt.NDArray[np.float64]
ArrayI = npt.NDArray[np.int64]
ArrayB = npt.NDArray[np.bool_]

#: Число hour-of-day значений (0..23) и day-of-week значений (0..6).
N_HOUR = 24
N_DOW = 7


def _as_int(x: object, name: str) -> ArrayI:
    arr = np.asarray(x)
    if arr.dtype.kind not in "iu":
        msg = f"{name} должен быть целочисленным, получен dtype={arr.dtype}"
        raise TypeError(msg)
    return arr.astype(np.int64)


def crossfit_quiet_cell_baseline(
    values: npt.NDArray[np.floating],
    months: object,
    hour_of_day: object,
    day_of_week: object,
    quiet_mask: object,
) -> ArrayF:
    """По-эпохный baseline: leave-one-month-out shape + own-month quiet level.

    Parameters
    ----------
    values : NDArray[floating]
        Значения рядов (любая float-точность; приводится к float64).
    months : array-like of int
        Целочисленные коды месяцев (уникальные значения = фолды).
    hour_of_day : array-like of int
        Часы UTC 0..23 (shape-компонента).
    day_of_week : array-like of int
        Дни недели 0..6 (shape-компонента).
    quiet_mask : array-like of bool
        Тихие эпохи (baseline оценивается только по ним).

    Returns
    -------
    NDArray[float64]
        Baseline для каждой эпохи. Storm- and unsettled-эпохи получают тот
        же baseline, что и quiet-эпохи их месяца/час/дня (значения storm на
        baseline не влияют по построению).

    Raises
    ------
    ValueError
        Если массивы разной длины, ``hour_of_day`` вне 0..23,
        ``day_of_week`` вне 0..6 или ``quiet_mask`` не булев.
    """
    vals = np.asarray(values, dtype=np.float64)
    months_i = _as_int(months, "months")
    hod = _as_int(hour_of_day, "hour_of_day")
    dow = _as_int(day_of_week, "day_of_week")
    quiet = np.asarray(quiet_mask)

    n = len(vals)
    if not (len(months_i) == len(hod) == len(dow) == len(quiet) == n):
        msg = "Все входные массивы должны быть одной длины"
        raise ValueError(msg)
    if n == 0:
        return np.empty(0, dtype=np.float64)
    if hod.min() < 0 or hod.max() >= N_HOUR:
        msg = "hour_of_day должен быть в 0..23"
        raise ValueError(msg)
    if dow.min() < 0 or dow.max() >= N_DOW:
        msg = "day_of_week должен быть в 0..6"
        raise ValueError(msg)
    if quiet.dtype != np.bool_:
        msg = f"quiet_mask должен быть булевым, получен dtype={quiet.dtype}"
        raise TypeError(msg)

    shape_keys = hod * N_DOW + dow
    n_shape = N_HOUR * N_DOW
    baseline = np.empty(n, dtype=np.float64)

    for month in np.unique(months_i):
        in_month = months_i == month
        other_q = quiet & ~in_month
        own_q = quiet & in_month

        if other_q.any():
            sums = np.bincount(shape_keys[other_q], weights=vals[other_q], minlength=n_shape)
            counts = np.bincount(shape_keys[other_q], minlength=n_shape)
            overall = float(vals[other_q].mean())
        else:
            sums = np.zeros(n_shape)
            counts = np.zeros(n_shape, dtype=np.int64)
            overall = float(vals[quiet].mean()) if quiet.any() else 0.0

        level = float(vals[own_q].mean()) if own_q.any() else overall

        te = in_month
        with np.errstate(invalid="ignore"):
            shape_val = np.where(
                counts[shape_keys[te]] > 0,
                sums[shape_keys[te]] / np.maximum(counts[shape_keys[te]], 1),
                overall,
            )
        baseline[te] = level + (shape_val - overall)

    return baseline


def crossfit_quiet_cell_residuals(
    values: npt.NDArray[np.floating],
    months: object,
    hour_of_day: object,
    day_of_week: object,
    quiet_mask: object,
) -> ArrayF:
    """``values - crossfit_quiet_cell_baseline(...)`` для каждой эпохи.

    Args и Returns — как у :func:`crossfit_quiet_cell_baseline`.
    """
    vals = np.asarray(values, dtype=np.float64)
    baseline = crossfit_quiet_cell_baseline(vals, months, hour_of_day, day_of_week, quiet_mask)
    return vals - baseline
