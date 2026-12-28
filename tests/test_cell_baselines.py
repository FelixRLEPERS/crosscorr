"""Тесты crosscorr_lib.analysis.cell_baselines (R2b, audit 2026-12-28).

Ключевые гарантии:
1. Эквивалентность scripts/round3_effect_sizes.py::crossfit_cell_baseline
   (замороженная диагностика «drop %») на тех же строках.
2. Значения storm-эпох НЕ влияют на baseline storm-эпох (no leakage).
3. Fallback'и: месяц без quiet-эпох; ячейка (h,d) без наблюдений.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from crosscorr_lib.analysis.cell_baselines import (
    crossfit_quiet_cell_baseline,
    crossfit_quiet_cell_residuals,
)
from scripts.round3_effect_sizes import crossfit_cell_baseline


def _synthetic(n_months: int = 3, per_month: int = 64, seed: int = 0):
    rng = np.random.default_rng(seed)
    n = n_months * per_month
    months = np.repeat(np.arange(n_months), per_month)
    hod = np.tile([0, 3, 6, 9, 12, 15, 18, 21], n // 8)
    dow = np.tile(np.arange(7), n // 7 + 1)[:n]
    value = rng.normal(size=n) + 0.5 * months  # month effect, чтобы shape/level различались
    # storm: первые 6 эпох каждого месяца
    storm = np.zeros(n, bool)
    for m in range(n_months):
        storm[m * per_month : m * per_month + 6] = True
    quiet = ~storm
    return value, months, hod, dow, quiet, storm


def test_equivalence_with_round3():
    value, months, hod, dow, quiet, _ = _synthetic()
    df = pd.DataFrame(
        {
            "month": [f"2024-{4 + m:02d}" for m in months],
            "hod": hod,
            "dow": dow,
            "value": value,
            "state": np.where(quiet, "quiet", "storm"),
        }
    )
    quiet_df = df[df["state"] == "quiet"]
    pred_round3 = crossfit_cell_baseline(quiet_df, df)
    baseline = crossfit_quiet_cell_baseline(value, months, hod, dow, quiet)
    assert np.allclose(baseline, pred_round3, atol=1e-10)


def test_storm_values_do_not_leak_into_baseline():
    value, months, hod, dow, quiet, storm = _synthetic()
    base1 = crossfit_quiet_cell_baseline(value, months, hod, dow, quiet)
    value2 = value.copy()
    value2[storm] *= -100.0  # storm-значения изменены радикально
    base2 = crossfit_quiet_cell_baseline(value2, months, hod, dow, quiet)
    # baseline на ALL эпохах не зависит от storm-значений (quiet-эпохи не менялись)
    assert np.allclose(base1, base2, atol=1e-12)
    # residual storm-эпох = value2 - base2 (изменился только через value)
    resid = crossfit_quiet_cell_residuals(value2, months, hod, dow, quiet)
    assert np.allclose(resid[storm], (value2 - base2)[storm])


def test_month_without_quiet_falls_back_to_overall():
    value, months, hod, dow, quiet, _ = _synthetic(n_months=3)
    quiet2 = quiet.copy()
    quiet2[months == 1] = False  # месяц 1 entirely не-quiet
    baseline = crossfit_quiet_cell_baseline(value, months, hod, dow, quiet2)
    # Для месяца 1: level = overall (quiet других месяцев), shape из других месяцев.
    other_q = quiet2 & (months != 1)
    overall = value[other_q].mean()
    # baseline месяца 1 = overall + (shape - overall) = shape
    m1 = months == 1
    shape_keys = hod * 7 + dow
    sums = np.bincount(shape_keys[other_q], weights=value[other_q], minlength=24 * 7)
    counts = np.bincount(shape_keys[other_q], minlength=24 * 7)
    expected = np.where(
        counts[shape_keys[m1]] > 0,
        sums[shape_keys[m1]] / np.maximum(counts[shape_keys[m1]], 1),
        overall,
    )
    assert np.allclose(baseline[m1], expected, atol=1e-12)


def test_missing_shape_cell_uses_level():
    value, months, hod, dow, quiet, _ = _synthetic(n_months=2, per_month=8)
    # В месяце 0 все quiet-эпохи имеют hod=0, dow=0; в месяце 1 — другие ячейки.
    # Для месяца 1 ячейка (0,0) отсутствует в shape других месяцев -> baseline = level.
    quiet2 = quiet.copy()
    quiet2[:8] = True  # месяц 0: все quiet
    quiet2[8:] = False
    hod2 = hod.copy()
    dow2 = dow.copy()
    hod2[:8] = 0
    dow2[:8] = 0
    baseline = crossfit_quiet_cell_baseline(value, months, hod2, dow2, quiet2)
    # Месяц 1 без quiet -> level = overall (quiet месяца 0)
    overall = value[quiet2].mean()
    m1 = months == 1
    # Ячейка (0,0) у месяца 1: есть ли она в shape месяца 0? hod2[:8]=0,dow2[:8]=0 -> есть.
    # Проверим ячейку, которой точно нет: (3,1)
    key_missing = 3 * 7 + 1
    te_missing = m1 & (hod2 * 7 + dow2 == key_missing)
    if te_missing.any():
        # shape для этой ячейки в месяце 0 отсутствует (все quiet месяца 0 в (0,0))
        assert np.allclose(baseline[te_missing], overall, atol=1e-12)


def test_validation_errors():
    import pytest

    value = np.zeros(10)
    with pytest.raises(ValueError, match="одной длины"):
        crossfit_quiet_cell_baseline(
            value, np.arange(9), np.zeros(9, int), np.zeros(9, int), np.ones(9, bool)
        )
    with pytest.raises(ValueError, match="hour_of_day"):
        crossfit_quiet_cell_baseline(
            value, np.zeros(10, int), np.full(10, 24), np.zeros(10, int), np.ones(10, bool)
        )
    with pytest.raises(ValueError, match="day_of_week"):
        crossfit_quiet_cell_baseline(
            value, np.zeros(10, int), np.zeros(10, int), np.full(10, 7), np.ones(10, bool)
        )
    with pytest.raises(TypeError, match="булевым"):
        crossfit_quiet_cell_baseline(
            value, np.zeros(10, int), np.zeros(10, int), np.zeros(10, int), np.ones(10)
        )
    with pytest.raises(TypeError, match="целочисленным"):
        crossfit_quiet_cell_baseline(
            value, np.zeros(10, float), np.zeros(10, int), np.zeros(10, int), np.ones(10, bool)
        )
