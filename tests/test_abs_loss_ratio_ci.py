"""R1 (audit 2026-12-28 BLOCKER-1): ratio CI без positive-only фильтрации.

Регресс-тесты на sign-consistency: если CI числителя пересекает 0,
нижняя граница ratio-CI обязана быть <0. Модуль: scripts/abs_loss_ratio_ci.py.
"""

import numpy as np
import pytest

from scripts.abs_loss_ratio_ci import ratio_ci_from_draws


def test_negative_numerator_gives_negative_ratio_lower():
    rng = np.random.default_rng(0)
    lt = rng.normal(5178, 762, 200_000)  # знаменатель >0
    lh = rng.normal(3627, 2783, 200_000)  # ~9.6% отрицательных
    out = ratio_ci_from_draws(lt, lh, 5178, 3627)
    assert out["ci95"][0] < 0  # главный регресс-assert
    assert out["n_valid_resamples"] == 200_000  # ничего не отфильтровано


def test_matches_raw_percentile():
    rng = np.random.default_rng(1)
    lt = rng.normal(5000, 700, 50_000)
    lh = rng.normal(3600, 2800, 50_000)
    out = ratio_ci_from_draws(lt, lh, 5000, 3600)
    ref = np.percentile(lh / lt, [2.5, 97.5])
    assert np.allclose(out["ci95"], ref, atol=1e-3)


def test_positive_numerator_unchanged():
    rng = np.random.default_rng(2)
    lt = rng.normal(18285, 2700, 50_000)
    lh = rng.normal(26287, 6200, 50_000)
    out = ratio_ci_from_draws(lt, lh, 18285, 26287)
    assert out["ci95"][0] > 0  # 40m: нижняя граница остаётся >0


def test_misaligned_draws_raise():
    with pytest.raises(ValueError, match="aligned"):
        ratio_ci_from_draws(np.zeros(10), np.zeros(11), 1.0, 1.0)
