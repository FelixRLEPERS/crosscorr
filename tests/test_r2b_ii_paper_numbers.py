"""R2b-ii smoke tests: scripts/r2b_ii_paper_numbers.py.

Полный прогон (50000 perms) — артефакт results/r2b_ii_paper_numbers.json, не
в CI. Здесь: generic episode-перестановка на синтетике + e2e smoke с малыми
n_perm (skipif, когда unified.parquet отсутствует).
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.r2_null_calibration import episode_units
from scripts.r2b_ii_paper_numbers import episode_perm_stat_p

ROOT = Path(__file__).resolve().parents[1]
UNIFIED = ROOT / "data" / "processed" / "unified.parquet"

requires_data = pytest.mark.skipif(not UNIFIED.exists(), reason="unified.parquet absent (CI)")


def _synthetic_masks(T: int = 1500, seed: int = 11):
    import numpy as np

    rng = np.random.default_rng(seed)
    storm = np.zeros(T, bool)
    i = 0
    while i < T - 20:
        i += int(rng.integers(20, 61))
        if i >= T:
            break
        e = int(rng.integers(2, 15))
        storm[i : i + e] = True
        i += e
    return storm


def test_episode_perm_stat_p_recovers_effect():
    """Generic episode permutation recovers a strong storm drop."""
    import numpy as np

    storm = _synthetic_masks()
    units = episode_units(storm)
    assert len(units) >= 20
    rng = np.random.default_rng(11)
    y = rng.standard_normal(len(storm)) - 3.0 * storm

    def stat(v):
        return float(v[storm].mean() - v[~storm].mean())

    obs, p = episode_perm_stat_p(y, units, stat, 300, np.random.default_rng(7))
    assert obs < -2.0  # observed difference recovered
    assert p <= 0.05  # strong effect -> small p


def test_episode_perm_stat_p_null_centered():
    """Under no effect the generic test must not produce systematically small p."""
    import numpy as np

    storm = _synthetic_masks(seed=12)
    units = episode_units(storm)
    rng = np.random.default_rng(13)
    y = rng.standard_normal(len(storm))

    def stat(v):
        return float(v[storm].mean() - v[~storm].mean())

    ps = [
        episode_perm_stat_p(y, units, stat, 100, np.random.default_rng(100 + r))[1]
        for r in range(20)
    ]
    assert np.mean(np.asarray(ps) < 0.05) <= 0.20  # loose: 20 runs, wide se


@requires_data
def test_r2b_ii_e2e_smoke(tmp_path):
    out = tmp_path / "r2b_ii_smoke.json"
    proc = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "r2b_ii_paper_numbers.py"),
            "--n-perm",
            "200",
            "--n-perm-trend",
            "200",
            "--n-boot",
            "50",
            "--skip-extended",
            "--out",
            str(out),
        ],
        capture_output=True,
        text=True,
        timeout=900,
        env={**os.environ, "PYTHONUTF8": "1"},
    )
    assert proc.returncode == 0, proc.stderr[-2000:]
    r = json.loads(out.read_text(encoding="utf-8"))
    assert set(r) >= {"config", "primary_kp", "pairwise", "trend", "dst", "heldout"}
    for b in ("20m", "40m", "15m"):
        pk = r["primary_kp"][b]
        assert "p_value" in pk and "delta_resid_crossfit" in pk
        assert "drop_pct_raw" in pk and "drop_pct_crossfit_adj" in pk
        # Paper-basis anchor (BUG FIX 2026-12-28): flare-filtered norm-tx run
        # has N=3920, storm=169, quiet=2738 (perm_test_18mo_3band_norm_tx.json).
        # An unfiltered basis would silently give N=4349, storm=198.
        assert pk["N"] == 3920 and pk["N_storm"] == 169 and pk["N_quiet"] == 2738, b
        assert b in r["pairwise"] and len(r["pairwise"][b]) == 3
        assert "slope_spots_per_bin" in r["trend"][b]
        assert "p_value" in r["dst"][b]
        assert "p_value" in r["heldout"]["2026-10-15"][b]
    assert r["config"]["residualizer"].startswith("crossfit")
    assert r["config"]["perm_design"].startswith("episode")
