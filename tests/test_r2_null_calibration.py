"""R2 smoke tests (audit 2026-12-28 MAJOR-3): scripts/r2_null_calibration.py.

Полный прогон 1000x1000 — артефакт (audit/R2_null_calibration_2026-12-28.json),
не в CI. Здесь: детерминизм, schema, диапазоны метрик; e2e smoke со skipif,
когда unified.parquet отсутствует (CI).
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.r2_null_calibration import ROOT, ar1, block_perm_p, cell_residualize

UNIFIED = ROOT / "data" / "processed" / "unified.parquet"
TAU = ROOT / "results" / "ess_tau_int.json"

requires_data = pytest.mark.skipif(
    not (UNIFIED.exists() and TAU.exists()),
    reason="unified.parquet / ess_tau_int.json absent (CI)",
)


def _run_cli(tmp_path: Path, out_name: str, extra: list[str]) -> dict:
    out = tmp_path / out_name
    proc = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "r2_null_calibration.py"),
            "--n-null-runs",
            "20",
            "--n-perm",
            "100",
            "--n-inj-runs",
            "5",
            "--n-perm-inj",
            "50",
            "--n-boot-inj",
            "50",
            "--n-jobs",
            "2",
            "--dry-run",
            "--out",
            str(out),
            *extra,
        ],
        capture_output=True,
        text=True,
        timeout=600,
    )
    assert proc.returncode == 0, proc.stderr
    return json.loads(out.read_text(encoding="ascii"))


@requires_data
def test_deterministic_same_seed(tmp_path: Path):
    a = _run_cli(tmp_path, "det_a.json", ["--seed-base", "42"])
    b = _run_cli(tmp_path, "det_b.json", ["--seed-base", "42"])
    # meta.generated отличается по времени — сравниваем всё, кроме него
    a["_meta"].pop("generated")
    b["_meta"].pop("generated")
    assert a == b


@requires_data
def test_crossfit_residualizer_schema(tmp_path: Path):
    """R2b smoke: --residualizer crossfit + --diagnostics produce the extended schema."""
    r = _run_cli(
        tmp_path,
        "crossfit.json",
        [
            "--seed-base",
            "42",
            "--residualizer",
            "crossfit",
            "--inj-pcts",
            "15m=0.4205,20m=0.3386,40m=0.2771",
            "--diagnostics",
            "--prereg-ref",
            "docs/R2B_PREREG.md",
        ],
    )
    assert r["_meta"]["residualizer"] == "crossfit"
    assert r["_meta"]["prereg_ref"] == "docs/R2B_PREREG.md"
    assert r["prereg_fallback_rule_ref"] == "docs/R2B_PREREG.md"
    # crossfit runs: fallback field is None (crossfit IS the fallback);
    # escalation_next is set only on FAIL.
    assert r["fallback_activated"] is None
    assert (r["verdict"] == "FAIL") == (r["escalation_next"] is not None)
    assert r["injection"]["15m"]["delta_true_pct"] == pytest.approx(-42.05, abs=0.01)
    # diagnostics present with all five variants
    assert set(r["diagnostics"]) == {
        "A_iid_random",
        "B_ar1_random",
        "C_iid_real",
        "D_ar1_real",
        "D_raw",
    }
    for d in r["diagnostics"].values():
        assert 0.0 <= d["type_I_a05"] <= 1.0
        assert 0.0 <= d["ks_p"] <= 1.0


@requires_data
def test_schema_and_ranges(tmp_path: Path):
    r = _run_cli(tmp_path, "schema.json", ["--seed-base", "42"])
    assert r["verdict"] in ("PASS", "PROVISIONAL", "FAIL")
    assert r["prereg_fallback_rule_ref"] == "docs/R2_PREREG.md"
    assert r["fallback_activated"] in (None, "cross_fitted_cell_baseline")
    meta = r["_meta"]
    for key in ("seed_base", "n_null_runs", "n_perm_per_run", "n_inj_runs", "n_perm_inj"):
        assert isinstance(meta[key], int)
    for level in ("N1", "N2"):
        for band in ("15m", "20m", "40m"):
            m = r["null_metrics"][level][band]
            for variant in ("residual", "raw"):
                assert 0.0 <= m[variant]["type_I_a05"] <= 1.0
                assert 0.0 <= m[variant]["type_I_a10"] <= 1.0
                assert 0.0 <= m[variant]["ks_p"] <= 1.0
                assert len(m[variant]["q"]) == 7
    for band in ("15m", "20m", "40m"):
        i = r["injection"][band]
        assert 0.0 <= i["power_a05"] <= 1.0
        assert 0.0 <= i["ci_coverage"] <= 1.0
        assert i["p_median"] >= 0.0


def test_ar1_marginal_std():
    import numpy as np

    rng = np.random.default_rng(0)
    eps = ar1(rng, 20000, 0.9, 2.0)
    assert abs(float(np.std(eps)) - 2.0) < 0.1


def test_block_perm_p_bounds_and_q0():
    import numpy as np

    rng = np.random.default_rng(1)
    y = rng.standard_normal(480)
    storm = np.zeros(480, bool)
    storm[:96] = True
    quiet = np.zeros(480, bool)
    quiet[240:336] = True
    p, obs = block_perm_p(y, storm, quiet, block=24, n_perm=200, rng=rng)
    assert 0.0 < p <= 1.0
    # Q0-fix: obs на trimmed-префиксе (480 = 20*24, без хвоста — то же значение)
    assert np.isfinite(obs)
    # пустой storm -> p=1.0
    p_empty, _ = block_perm_p(y, np.zeros(480, bool), quiet, 24, 50, rng)
    assert p_empty == 1.0


def test_block_bootstrap_ci_centered_on_observed():
    """Regression (2026-12-28): the CI must be centered on the observed stat.

    The pre-fix version resampled values only with the fixed mask, so the
    bootstrap distribution was centered at ~0 by construction (coverage 0.00
    artifact in R2 / first R2b-i run). Joint (value, mask) resampling — as in
    scripts/round3_effect_sizes.py::block_bootstrap_loss — fixes it.
    """
    import numpy as np

    from scripts.r2_null_calibration import block_bootstrap_ci, block_perm_p

    rng = np.random.default_rng(3)
    n = 2400
    y = rng.standard_normal(n)
    storm = np.zeros(n, bool)
    storm[:300] = True
    quiet = np.zeros(n, bool)
    quiet[600:1200] = True
    delta = -3.0
    y_inj = y + delta * storm
    _, d_hat = block_perm_p(y_inj, storm, quiet, block=24, n_perm=50, rng=rng)
    assert d_hat < -2.0  # observed difference recovered
    lo, hi = block_bootstrap_ci(y_inj, storm, quiet, block=24, n_boot=500, rng=rng)
    assert hi > lo  # non-degenerate
    mid = 0.5 * (lo + hi)
    # centered on the observed stat, NOT on 0 (the bug signature)
    assert abs(mid - d_hat) < 1.0
    assert abs(mid) > 2.0


def test_episode_units_and_perm_p():
    """R2b-i-b: episode-level permutation (gap+episode units, fixed mask).

    Uses realistic episode geometry (~28 gap+episode units, storm density
    ~15%): with only 2 units the truncate/pad shuffle is degenerate (slot
    contents leak across slots), so a small synthetic is not meaningful.
    """
    import numpy as np

    from scripts.r2_null_calibration import episode_perm_p, episode_units

    rng = np.random.default_rng(11)
    T = 1500
    storm = np.zeros(T, bool)
    i = 0
    while i < T - 20:
        i += int(rng.integers(20, 61))  # gap
        if i >= T:
            break
        e = int(rng.integers(2, 15))
        storm[i : i + e] = True
        i += e
    quiet = np.zeros(T, bool)
    quiet[(~storm) & (rng.random(T) < 0.5)] = True
    units = episode_units(storm)
    assert len(units) >= 20
    assert storm.sum() >= 100 and quiet.sum() >= 300

    y = rng.standard_normal(T)
    y_inj = y - 3.0 * storm
    p, obs = episode_perm_p(y_inj, storm, quiet, units, n_perm=300, rng=np.random.default_rng(7))
    assert obs < -2.0  # observed storm-quiet difference recovered
    assert p <= 0.05  # strong effect -> small p


def test_episode_perm_p_matches_loop_reference():
    """Vectorized table path == explicit _episode_permute loop, same seed.

    Both consume one rng.permutation(n_units) per iteration, so with equal
    seeds the p-values must be bit-identical (guards the vectorization in
    _episode_perm_tables against semantics drift).
    """
    import numpy as np

    from scripts.r2_null_calibration import (
        _episode_permute,
        episode_perm_p,
        episode_units,
    )

    rng = np.random.default_rng(11)
    T = 1500
    storm = np.zeros(T, bool)
    i = 0
    while i < T - 20:
        i += int(rng.integers(20, 61))
        if i >= T:
            break
        e = int(rng.integers(2, 15))
        storm[i : i + e] = True
        i += e
    quiet = np.zeros(T, bool)
    quiet[(~storm) & (rng.random(T) < 0.5)] = True
    units = episode_units(storm)
    y_inj = rng.standard_normal(T) - 3.0 * storm

    n_perm = 100
    p_tab, obs_tab = episode_perm_p(y_inj, storm, quiet, units, n_perm, np.random.default_rng(5))
    rng_ref = np.random.default_rng(5)
    cnt = 0
    for _ in range(n_perm):
        yp = _episode_permute(y_inj, units, rng_ref)
        if abs(yp[storm].mean() - yp[quiet].mean()) >= abs(obs_tab):
            cnt += 1
    assert p_tab == (1 + cnt) / (1 + n_perm)


def test_cell_residualize_zero_cell_means():
    import numpy as np

    rng = np.random.default_rng(2)
    y = rng.standard_normal(300)
    cells = np.arange(300) % 10
    resid = cell_residualize(y, cells, 10)
    means = [resid[cells == c].mean() for c in range(10)]
    assert np.allclose(means, 0.0, atol=1e-12)
