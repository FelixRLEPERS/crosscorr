"""R7: generate paper/numbers.tex + results/numbers_map.json from JSON artifacts.

Traceability layer for the manuscript (external audit 2026-12-28 MAJOR-1):
every mapped number in paper/main.tex is a \\newcommand macro defined in
paper/numbers.tex; the macro bodies are generated from the committed JSON
artifacts by this script, and results/numbers_map.json records the full
audit trail (value, JSON path, artifact sha256, artifact commit, script
sha256). scripts/check_paper_numbers.py validates the three layers
(numbers.tex <-> JSON, numbers.tex <-> map, main.tex has no hard-coded
copies outside table environments).

Scope: primary / pairwise / trend / Dst / held-out claims cited in the
BODY text (tables are out of scope; their cells stay hard-coded). Ratios,
CIs and derived quantities are NOT mapped (session decision 2026-12-28).

Usage:
    python scripts/update_paper_numbers.py            # write numbers.tex + numbers_map.json
    python scripts/update_paper_numbers.py --check    # verify without writing (exit 1 on drift)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

R2B_JSON = "audit/R2b_ii_paper_numbers_2026-12-28.json"
R4_JSON = "audit/R4_trend_primary_2026-12-28.json"
P1_JSON = "results/perm_test_18mo_3band_norm_tx.json"
HELDOUT_RAW_JSON = "results/heldout_3band_2026-10-15.json"
ARCHIVE_JSON = "audit/R8_heldout_archive_2026-12-28.json"

BANDS = ["20m", "40m", "15m"]

# TeX control words consist of LETTERS only - digits terminate the name
# (\numX20m would parse as \numX + "20m"). Macro names spell bands out.
BAND_WORD = {"20m": "TwentyM", "40m": "FortyM", "15m": "FifteenM"}


def fmt_int(v: float) -> str:
    return str(int(round(v)))


def fmt_pct1(v: float) -> str:
    return f"{v:.1f}"


def fmt_dec3(v: float) -> str:
    return f"{round(v, 3):.3f}"


def fmt_rho3(v: float) -> str:
    return f"{v:.3f}"


def fmt_sci2(v: float) -> str:
    """Two significant digits in compact LaTeX sci notation, e.g. 4.4\times10^{-3}."""
    exp = math.floor(math.log10(abs(v)))
    mant = round(v / 10.0**exp, 1)
    if mant == 10.0:
        mant, exp = 1.0, exp + 1
    return f"{mant:.1f}\\times10^{{{exp}}}"


def fmt_pct0ts(v: float) -> str:
    r"""Integer with TeX thin-space thousands separators, e.g. -26\,772."""
    return f"{int(round(v)):,}".replace(",", r"\,")


FORMATS = {
    "int": fmt_int,
    "pct1": fmt_pct1,
    "dec3": fmt_dec3,
    "rho3": fmt_rho3,
    "sci2": fmt_sci2,
    "pct0ts": fmt_pct0ts,
}

# --- map definition: single source of truth --------------------------------
# key: list of dict keys (JSON path); forbid: regexes that must NOT appear in
# main.tex body text (table environments are stripped before scanning).
_MAP: list[dict] = []


def _add(macro: str, fmt: str, json_rel: str, key: list, forbid: list[str], note: str = "") -> None:
    _MAP.append(
        {
            "macro": macro,
            "fmt": fmt,
            "json": json_rel,
            "key": key,
            "forbid": forbid,
            "note": note,
        }
    )


# primary basis (R2b-ii artifact, primary_kp block)
for b in BANDS:
    _add(
        f"\\numPrimaryDrop{BAND_WORD[b]}",
        "pct1",
        R2B_JSON,
        ["primary_kp", b, "drop_pct_raw"],
        [rf"\\SI\{{-{'23.9' if b == '20m' else ('22.5' if b == '40m' else '30.1')}\}}"],
    )
for b in BANDS:
    # 20m literal collides with the seasonal JJA-excluded value in the
    # appendix (different quantity); the sequence pattern is unique to the
    # cf-adj trio.
    _add(
        f"\\numPrimaryCfAdj{BAND_WORD[b]}",
        "pct1",
        R2B_JSON,
        ["primary_kp", b, "drop_pct_crossfit_adj"],
        {
            "20m": [r"\\SI\{-27\.4\}\{\\percent\}, \\SI\{-24\.2\}"],
            "40m": [r"\\SI\{-24\.2\}"],
            "15m": [r"\\SI\{-29\.2\}"],
        }[b],
    )
_add(
    "\\numNPrimary",
    "int",
    R2B_JSON,
    ["primary_kp", "20m", "N"],
    [],
    "cited only in thin-space form (3\\,920) in the flare-exclusion "
    "limitation; macro not used in body text, traceability only",
)
_add("\\numNStormPrimary", "int", R2B_JSON, ["primary_kp", "20m", "N_storm"], [r"169 storm"])
_add("\\numNQuietPrimary", "int", R2B_JSON, ["primary_kp", "20m", "N_quiet"], [r"2738"])
_add("\\numEpisodesPrimary", "int", R2B_JSON, ["primary_kp", "20m", "N_episodes"], [r"76 episode"])
_add(
    "\\numPermFloorP",
    "sci2",
    R2B_JSON,
    ["primary_kp", "20m", "p_value"],
    [r"2 \\times 10\^\{-5\}", r"2\\times10\^\{-5\}"],
    "add-one floor; inequality (\\le) stays in the surrounding text",
)

# pairwise (R2b-ii artifact; raw p from the paper-1 in-sample run)
_add(
    "\\numPairwisePTwentyFiveSixVsSevenPlus",
    "sci2",
    R2B_JSON,
    ["pairwise", "20m", "Kp 5-6 vs Kp 7+", "p_value"],
    [r"4\.4\\times10\^\{-3\}"],
)
_add(
    "\\numPairwisePFortySixSevenVsSevenPlus",
    "sci2",
    R2B_JSON,
    ["pairwise", "40m", "Kp 6-7 vs Kp 7+", "p_value"],
    [r"3\.6\\times10\^\{-3\}"],
)
_add(
    "\\numPairwisePFortyFiveSixVsSevenPlus",
    "sci2",
    R2B_JSON,
    ["pairwise", "40m", "Kp 5-6 vs Kp 7+", "p_value"],
    [r"3\.6\\times10\^\{-4\}"],
)
_add(
    "\\numPairwiseFifteenFiveSixVsSevenPlusRawP",
    "dec3",
    P1_JSON,
    ["pairwise_bins", "15m", "Kp 5-6 vs Kp 7+", "p_value"],
    [r"0\.038"],
    "paper-1 in-sample block permutation (honest-loss sentence)",
)
_add(
    "\\numPairwiseFifteenFiveSixVsSevenPlusEpisodeP",
    "dec3",
    R2B_JSON,
    ["pairwise", "15m", "Kp 5-6 vs Kp 7+", "p_value"],
    [r"0\.123"],
)

# trend (R4 artifact: primary basis + round3 reference)
for b, rho_lit in zip(BANDS, ["0\\.324", "0\\.294", "0\\.252"], strict=True):
    _add(
        f"\\numTrendRho{BAND_WORD[b]}",
        "rho3",
        R4_JSON,
        ["trend_primary", b, "episode_spearman", "rho"],
        [rf"{rho_lit}"],
    )
for b in BANDS:
    _add(
        f"\\numTrendP{BAND_WORD[b]}",
        "dec3",
        R4_JSON,
        ["trend_primary", b, "episode_spearman", "p_perm"],
        {"20m": [r"0\.014"], "40m": [r"0\.024"], "15m": [r"0\.055"]}[b],
    )
_add(
    "\\numTrendSlopePTwentyM",
    "sci2",
    R4_JSON,
    ["trend_primary", "20m", "p_episode_perm"],
    [r"3\.9\\times10\^\{-3\}"],
)
_add(
    "\\numTrendSlopePFortyM",
    "sci2",
    R4_JSON,
    ["trend_primary", "40m", "p_episode_perm"],
    [r"5\.0\\times10\^\{-4\}"],
)
_add(
    "\\numTrendSlopePFifteenM",
    "dec3",
    R4_JSON,
    ["trend_primary", "15m", "p_episode_perm"],
    [r"0\.103"],
)
for b, p_lit in zip(BANDS, ["0\\.013", "0\\.168", "0\\.025"], strict=True):
    _add(
        f"\\numTrendRoundThreeP{BAND_WORD[b]}",
        "dec3",
        R4_JSON,
        ["round3_basis_reference", b, "episode_spearman", "p_perm"],
        [rf"{p_lit}"],
        "superseded; cited in the superseded-basis sentence only",
    )
_add(
    "\\numTrendRoundThreeSlopePFifteenM",
    "dec3",
    R4_JSON,
    ["round3_basis_reference", "15m", "p_episode_perm"],
    [r"0\.108"],
    "superseded; cited in the superseded-basis sentence only",
)
_add(
    "\\numEpisodesRoundThree",
    "int",
    R4_JSON,
    ["round3_basis_reference", "20m", "episode_spearman", "n_episodes"],
    [r"58 episodes"],
)

# Dst (R2b-ii artifact; deltas cited in Table only -> map for traceability)
for b in BANDS:
    lit = {"20m": r"-26\{,\}772", "40m": r"-19\{,\}120", "15m": r"-6\{,\}274"}[b]
    _add(
        f"\\numDstDelta{BAND_WORD[b]}",
        "pct0ts",
        R2B_JSON,
        ["dst", b, "delta_resid_crossfit"],
        [lit],
        "cited in Table (tab:dst) cells; table cells are out of replacement scope",
    )

# held-out frozen Jan-Mar 2026 (R2b-ii artifact)
for b in BANDS:
    lit = {
        "20m": r"9\.8 \\times 10\^\{-4\}",
        "40m": r"6\.0 \\times 10\^\{-5\}",
        "15m": r"1\.2 \\times 10\^\{-3\}",
    }[b]
    _add(
        f"\\numHeldoutP{BAND_WORD[b]}",
        "sci2",
        R2B_JSON,
        ["heldout", "2026-10-15", b, "p_value"],
        [lit],
    )
_add(
    "\\numHeldoutDropFifteenMFrozen",
    "pct1",
    R2B_JSON,
    ["heldout", "2026-10-15", "15m", "drop_pct_raw"],
    [r"\\SI\{-22\.1\}"],
)

# held-out extended Jan-Jun 2026 (R2b-ii artifact; p's in table, 15m drop in text)
for b in BANDS:
    lit = {
        "20m": r"3\.6 \\times 10\^\{-4\}",
        "40m": r"2\.0 \\times 10\^\{-5\}",
        "15m": r"2\.3 \\times 10\^\{-2\}",
    }[b]
    _add(
        f"\\numHeldoutExtP{BAND_WORD[b]}",
        "sci2",
        R2B_JSON,
        ["heldout", "2026h1", b, "p_value"],
        [lit],
        "cited in Table (tab:heldout_sensitivity) cells; table cells out of scope",
    )
_add(
    "\\numHeldoutDropFifteenMExtended",
    "pct1",
    R2B_JSON,
    ["heldout", "2026h1", "15m", "drop_pct_raw"],
    [r"\\SI\{-10\.0\}"],
)

# held-out live drops for 20m/40m (R8: same quantity as the 15m frozen drop
# mapped above, added for the archive-vs-live table and the ordering-
# inversion sentences; the 15m entry above already covers that band).
# Forbid patterns are context-specific: the bare literals collide with the
# training adjusted-drop CI endpoint (-26.7 in Section 4.1, different
# quantity) and with appendix table cells (out of scan scope anyway).
for b in ("20m", "40m"):
    _add(
        f"\\numHeldoutDrop{BAND_WORD[b]}Frozen",
        "pct1",
        R2B_JSON,
        ["heldout", "2026-10-15", b, "drop_pct_raw"],
        {
            "20m": [
                r"Section~3\.3: \$\\SI\{-26\.7\}",
                r"\\SI\{-26\.7\}\{\\percent\} \(20\\,m\)",
                r"\\SIrange\{-29\.0\}\{-26\.7\}",
            ],
            "40m": [
                r"\\SI\{-29\.0\}\{\\percent\}\$ \(40\\,m",
                r"\\SI\{-29\.0\}\{\\percent\} \(40\\,m\)",
                r"\\SIrange\{-29\.0\}",
                r"largest \(\\SI\{-29\.0\}",
            ],
        }[b],
    )

# held-out raw (unresidualised) block-permutation p, live re-download
# (R8-1 / MAJOR-3: raw-vs-residual side-by-side; the 15m raw p was missing
# from the manuscript and is now cited with the residualisation narrative).
for b, fmt, lits in zip(
    BANDS,
    ["sci2", "sci2", "dec3"],
    [
        [r"6\.8\\times10\^\{-4\}", r"6\.8 \\times 10\^\{-4\}"],
        [r"6\.8\\times10\^\{-4\}", r"6\.8 \\times 10\^\{-4\}"],
        [r"0\.258"],
    ],
    strict=True,
):
    _add(
        f"\\numHeldoutRawP{BAND_WORD[b]}",
        fmt,
        HELDOUT_RAW_JSON,
        [b, "p_value"],
        lits,
        "raw block permutation (24-epoch blocks) on raw spot counts, live re-download 2026-10-15"
        if b == "15m"
        else "",
    )

# archived-snapshot held-out numbers (R8-2 / MAJOR-3: side-by-side table).
# Source artifact records the published rows at f7814f9^; the snapshot
# itself is not recoverable from the live database.
for b in BANDS:
    _add(
        f"\\numHeldoutArchiveDrop{BAND_WORD[b]}",
        "pct1",
        ARCHIVE_JSON,
        ["archive", "bands", b, "drop_pct"],
        {"20m": [r"-12\.0"], "40m": [r"-17\.0"], "15m": [r"-11\.2"]}[b],
        "archived snapshot 2026-10-08; not recoverable from live wspr.live",
    )
for b, lits in zip(
    BANDS,
    [
        [r"2\.0\\times10\^\{-3\}", r"2\.0 \\times 10\^\{-3\}"],
        [r"2\.0\\times10\^\{-4\}", r"2\.0 \\times 10\^\{-4\}"],
        [r"1\.4\\times10\^\{-2\}", r"1\.4 \\times 10\^\{-2\}"],
    ],
    strict=True,
):
    _add(
        f"\\numHeldoutArchiveP{BAND_WORD[b]}",
        "sci2",
        ARCHIVE_JSON,
        ["archive", "bands", b, "p_value"],
        lits,
        "archive p under the then-current in-sample residual block "
        "permutation (24-h blocks); design differs from the live column",
    )


def _get(d, key: list):
    for k in key:
        d = d[k]
    return d


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _commit_sha(rel: str) -> str:
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%H", "--", rel],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        return out.stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def build(check_only: bool = False) -> int:
    cache: dict[str, dict] = {}
    entries = []
    failures = []
    for spec in _MAP:
        rel = spec["json"]
        if rel not in cache:
            p = ROOT / rel
            if not p.exists():
                failures.append(f"missing artifact {rel}")
                cache[rel] = {}
            else:
                cache[rel] = json.loads(p.read_text(encoding="ascii"))
        if not cache[rel]:
            continue
        try:
            value = _get(cache[rel], spec["key"])
        except KeyError:
            failures.append(f"key path not found: {rel} -> {'.'.join(spec['key'])}")
            continue
        display = FORMATS[spec["fmt"]](float(value))
        entries.append({**spec, "value": float(value), "display": display})

    if failures:
        for f_ in failures:
            print(f"[FAIL] {f_}")
        return 1

    # numbers.tex
    lines = [
        "% Generated by scripts/update_paper_numbers.py - DO NOT EDIT BY HAND.",
        "% Source artifacts and audit trail: results/numbers_map.json.",
        "% Validation: python scripts/check_paper_numbers.py",
        "",
    ]
    for e in entries:
        lines.append(f"\\newcommand{{{e['macro']}}}{{{e['display']}}}")
    numbers_tex = "\n".join(lines) + "\n"

    # numbers_map.json (audit trail)
    script_sha = _sha256(Path(__file__).resolve())
    amap = {}
    for e in entries:
        amap[e["macro"].lstrip("\\")] = {
            "value": e["value"],
            "display": e["display"],
            "fmt": e["fmt"],
            "json": e["json"],
            "key": e["key"],
            "json_sha256": _sha256(ROOT / e["json"]),
            "json_commit": _commit_sha(e["json"]),
            "script_sha256": script_sha,
            "forbid": e["forbid"],
            "note": e["note"],
        }
    map_payload = json.dumps(amap, indent=2, ensure_ascii=True, sort_keys=True) + "\n"

    tex_path = ROOT / "paper" / "numbers.tex"
    map_path = ROOT / "results" / "numbers_map.json"
    if check_only:
        cur_tex = tex_path.read_text(encoding="ascii") if tex_path.exists() else ""
        cur_map = map_path.read_text(encoding="ascii") if map_path.exists() else ""
        if cur_tex != numbers_tex:
            print("[FAIL] paper/numbers.tex is stale - run update_paper_numbers.py")
            return 1
        if cur_map != map_payload:
            print("[FAIL] results/numbers_map.json is stale - run update_paper_numbers.py")
            return 1
        print(f"[OK] numbers.tex + numbers_map.json in sync ({len(entries)} entries)")
        return 0

    tex_path.write_bytes(numbers_tex.encode("ascii"))
    map_path.write_bytes(map_payload.encode("ascii"))
    print(f"[OK] wrote {tex_path} ({len(entries)} macros) and {map_path}")
    return 0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="verify sync without writing")
    args = ap.parse_args()
    raise SystemExit(build(check_only=args.check))


if __name__ == "__main__":
    main()
