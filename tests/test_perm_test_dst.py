"""R5 (audit 2026-12-28 BLOCKER-2): smoke/unit tests for scripts/perm_test_dst.py.

Полный 50k-прогон — отдельный артефакт (results/perm_test_dst_50k.json),
не в CI. Здесь: юнит-тесты block_perm на синтетике (быстро, без IO) и
e2e smoke --n-perm 100 (skipif unified.parquet отсутствует — в CI его нет).
"""

import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scripts.perm_test_dst import ROOT, block_perm, prepare_band


def test_block_perm_known_effect_small_p():
    # Сильный эффект: storm-эпохи смещены на -10 => |obs| велик, exceedances ~ 0.
    rng = np.random.default_rng(0)
    n, block = 480, 24
    values = rng.standard_normal(n)
    values[:120] -= 10.0  # первые 5 эпох-блоков — "storm"
    storm = np.zeros(n, bool)
    storm[:120] = True
    quiet = np.zeros(n, bool)
    quiet[240:] = True
    obs, p, cnt = block_perm(values, storm, quiet, n_iter=200, block=block, seed=42)
    assert obs < -8
    assert p <= 2 / 201  # floor add-one при 0 exceedances


def test_block_perm_null_large_p():
    # Чистый шум: p не должен быть малым.
    rng = np.random.default_rng(1)
    n, block = 480, 24
    values = rng.standard_normal(n)
    storm = np.zeros(n, bool)
    storm[:96] = True
    quiet = np.zeros(n, bool)
    quiet[240:] = True
    _, p, _ = block_perm(values, storm, quiet, n_iter=500, block=block, seed=42)
    assert p > 0.01


def test_block_perm_obs_on_trimmed_series():
    # Q0-audit фикс: obs считается на trimmed-префиксе (nb*block),
    # а не на полной серии. Хвост короче блока не вляет на obs.
    rng = np.random.default_rng(2)
    values = rng.standard_normal(500)  # 500 = 20*24 + 20 (хвост 20 отбрасывается)
    storm = np.zeros(500, bool)
    storm[:100] = True
    quiet = np.zeros(500, bool)
    quiet[200:300] = True
    obs_full, _, _ = block_perm(values, storm, quiet, n_iter=5, block=24, seed=1)
    trimmed = values[: 20 * 24]
    sm = storm[: 20 * 24]
    qm = quiet[: 20 * 24]
    obs_manual = trimmed[sm].mean() - trimmed[qm].mean()
    assert abs(obs_full - obs_manual) < 1e-12


def _make_full():
    """Синтетический unified-фрейм: 2 диапазона... один band, 3 суток часовых."""
    rng = np.random.default_rng(3)
    hours = pd.date_range("2024-04-01", periods=72, freq="h", tz="UTC")
    rows = []
    for h in hours:
        rows.append(
            {
                "timestamp_utc": h,
                "detector_id": "wspr_hourly_20m",
                "detector_type": "wspr_hourly",
                "value": float(rng.standard_normal()),
            }
        )
        dst_v = -60.0 if h.hour < 6 else -10.0
        rows.append(
            {
                "timestamp_utc": h,
                "detector_id": "dst",
                "detector_type": "dst",
                "value": dst_v,
            }
        )
    return pd.DataFrame(rows)


def test_prepare_band_masks_and_residual():
    full = _make_full()
    x = prepare_band(full, "20m")
    assert len(x) == 72  # inner merge без потерь
    assert (x["dst"] < -50).sum() == 18  # 6 storm-часов * 3 суток
    assert (x["dst"] > -20).sum() == 54
    # residual: month×hod cell mean; при 3 одинаковых сутках cell = (month,hod)
    # среднее по 3 значениям — проверим, что resid центрирован в cell
    resid_by_cell = x.groupby([x["month"], x["hod"]])["resid"].mean()
    assert np.allclose(resid_by_cell, 0.0)


@pytest.mark.skipif(
    not (ROOT / "data" / "processed" / "unified.parquet").exists(),
    reason="unified.parquet is gitignored (absent in CI)",
)
def test_e2e_smoke_100_perms(tmp_path: Path):
    out = tmp_path / "perm_smoke.json"
    proc = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "perm_test_dst.py"),
            "--n-perm",
            "100",
            "--out",
            str(out),
        ],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert proc.returncode == 0, proc.stderr
    assert out.exists()
    import json

    data = json.loads(out.read_text(encoding="ascii"))
    assert data["config"]["n_iter"] == 100
    assert [t["band"] for t in data["tests"]] == ["20m", "40m", "15m"]
    for t in data["tests"]:
        assert t["N_total"] == 13152
        assert t["n_epochs_analysed"] + t["n_epochs_excluded"] == t["N_total"]
