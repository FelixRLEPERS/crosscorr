"""R1b (audit 2026-12-28, MAJOR): overlap-нормировка max-stat в окнах лагов.

Баг: нормировка на T вместо (T-|lag|) => C_obs затухает на больших лагах
(inj. lag=200, T=2000: C_obs=0.913 ~ (T-L)/T при истинном overlap r=1.0),
best-lag смещается к малым. Фикс: overlap-нормировка в obs И null, но только
в окне |lag| <= 0.2*T (DEFAULT_MAX_LAG_FRACTION) — полный диапазон ломает
детекцию (null доминируется overlap~1 лагами, probe 2026-12-28), cap 0.5T
даёт fat null tail (noise p=0.014). Решение пользователя 2026-12-28.
"""

import numpy as np
import pandas as pd

from crosscorr_lib.pairs import (
    DEFAULT_MAX_LAG_FRACTION,
    _batch_max_stat_corr,
    _max_stat_corr,
    cross_correlation_pairs_with_max_stat,
)


def test_injected_large_lag_not_attenuated():
    # L=200 при T=2000 — 10% T, внутри окна 0.2T. Было ~0.913, стало ~1.006.
    rng = np.random.default_rng(0)
    T, L = 2000, 200
    x = rng.standard_normal(T)
    y = np.roll(x, L)
    c = _max_stat_corr(x, y)
    assert c > 0.99


def test_lag_zero_unchanged():
    # Headline-случай: overlap = T на лаге 0, нормировка не задета.
    rng = np.random.default_rng(1)
    x = rng.standard_normal(500)
    y = x + rng.standard_normal(500) * 0.1
    c = _max_stat_corr(x, y)
    assert 0.9 < c <= 1.01


def test_batch_matches_scalar_on_diagonal():
    # _batch_max_stat_corr и _max_stat_corr согласованы (obs/null p валиден).
    rng = np.random.default_rng(2)
    T, L = 300, 25
    x = rng.standard_normal(T)
    y = np.roll(x, L) + rng.standard_normal(T) * 0.3
    si = x[None, :]
    sj = y[None, :]
    batch = _batch_max_stat_corr(si, sj)[0]
    scalar = _max_stat_corr(x, y)
    assert abs(batch - scalar) < 1e-9


def test_batch_large_lag_not_attenuated():
    rng = np.random.default_rng(3)
    T, L, B = 400, 60, 8  # L = 15% T < 20% окна
    x = rng.standard_normal(T)
    y = np.roll(x, L)
    si = np.tile(x, (B, 1))
    sj = np.tile(y, (B, 1))
    out = _batch_max_stat_corr(si, sj)
    assert np.all(out > 0.99)


def test_lag_beyond_window_excluded():
    # Инъекция только на лаге 0.5*T (вне окна): C_obs не должен подскочить —
    # such лаг исключён из max-stat, остаётся уровень шума окна.
    rng = np.random.default_rng(4)
    T = 400
    x = rng.standard_normal(T)
    y = np.roll(x, T // 2)
    c = _max_stat_corr(x, y)
    assert c < 0.3  # шумовой уровень окна (probe: ~0.15), не ~1.0


def test_pure_noise_pair_p_gt_05():
    # Чистый шум: p > 0.05 (probe 2026-12-28 при cap 0.2T: p=0.464).
    rng = np.random.default_rng(1234)
    wide = pd.DataFrame(rng.standard_normal((400, 4)), columns=["a", "b", "c", "d"])
    df = cross_correlation_pairs_with_max_stat(wide, B=200, seed=42, n_jobs=1)
    assert (df["p_value"] > 0.05).all(), df


def test_shared_signal_still_detected():
    # Регресс чувствительности (дубль test_pairs.py, зафиксирован здесь
    # намеренно: R1b не должен ронять детекцию).
    rng = np.random.default_rng(1234)
    T = 400
    common = rng.standard_normal(T) * 0.7
    X = rng.standard_normal((T, 4))
    X[:, 0] += common
    X[:, 3] += common
    wide = pd.DataFrame(X, columns=["a", "b", "c", "d"])
    df = cross_correlation_pairs_with_max_stat(wide, B=200, seed=42, n_jobs=1)
    row = df[
        ((df.detector_a == "a") & (df.detector_b == "d"))
        | ((df.detector_a == "d") & (df.detector_b == "a"))
    ].iloc[0]
    assert row["p_value"] < 0.01, row


def test_window_cap_constant():
    assert DEFAULT_MAX_LAG_FRACTION == 0.2
