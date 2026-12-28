"""R7 CI check: validate the paper numbers-map traceability (audit MAJOR-1).

Three layers (session GO 2026-12-28):
1. paper/numbers.tex <-> JSON artifacts: every macro body equals the value
   recomputed from the committed JSON at the recorded key path.
2. paper/numbers.tex <-> results/numbers_map.json: macro sets identical,
   displays consistent.
3. paper/main.tex body text: no hard-coded copy of a mapped literal outside
   table environments (table cells are out of replacement scope).

Usage:
    python scripts/check_paper_numbers.py   # exit 0 = clean, 1 = drift found
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# keep in sync with scripts/update_paper_numbers.py FORMATS
sys.path.insert(0, str(ROOT / "scripts"))
from update_paper_numbers import FORMATS  # noqa: E402

# body may contain braces (e.g. 3.9\times10^{-3}); each macro is on its own
# line, so a greedy match up to the last } is safe
MACRO_RE = re.compile(r"\\newcommand\{\s*(\\num\w+)\s*\}\{(.*)\}")
TABLE_RE = re.compile(r"\\begin\{table\*?\}.*?\\end\{table\*?\}", re.DOTALL)


def _get(d, key: list):
    for k in key:
        d = d[k]
    return d


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.parse_args()

    map_path = ROOT / "results" / "numbers_map.json"
    tex_path = ROOT / "paper" / "numbers.tex"
    main_path = ROOT / "paper" / "main.tex"
    if not map_path.exists() or not tex_path.exists():
        print(
            "[FAIL] results/numbers_map.json or paper/numbers.tex missing; "
            "run scripts/update_paper_numbers.py"
        )
        return 1

    amap = json.loads(map_path.read_text(encoding="ascii"))
    tex = tex_path.read_text(encoding="ascii")
    macros = dict(MACRO_RE.findall(tex))
    failures: list[str] = []

    # Layer 2: macro sets identical
    tex_names = {m.lstrip("\\") for m in macros}
    map_names = set(amap)
    if tex_names - map_names:
        failures.append(f"macros not in map: {sorted(tex_names - map_names)}")
    if map_names - tex_names:
        failures.append(f"map entries without macro: {sorted(map_names - tex_names)}")

    # Layer 1: numbers.tex <-> JSON (recompute from artifacts)
    cache: dict[str, dict] = {}
    for name, entry in amap.items():
        rel = entry["json"]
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
            value = float(_get(cache[rel], entry["key"]))
        except (KeyError, TypeError, ValueError) as exc:
            failures.append(f"{name}: cannot read {rel} -> {'.'.join(entry['key'])} ({exc})")
            continue
        if value != entry["value"]:
            failures.append(
                f"{name}: JSON value changed ({entry['value']} -> {value}); "
                f"run scripts/update_paper_numbers.py and review the paper"
            )
            continue
        expected = FORMATS[entry["fmt"]](value)
        body = macros.get("\\" + name)
        if body is None:
            continue  # already reported in layer 2
        if body != expected:
            failures.append(f"{name}: numbers.tex body '{body}' != recomputed '{expected}'")

    # Layer 3: no hard-coded literals in main.tex body (tables stripped)
    body_text = TABLE_RE.sub("", main_path.read_text(encoding="ascii"))
    body_lines = body_text.splitlines()
    for name, entry in amap.items():
        for pat in entry.get("forbid", []):
            rx = re.compile(pat)
            for i, line in enumerate(body_lines):
                if rx.search(line):
                    # locate the line in the original file for the report
                    failures.append(
                        f"{name}: hard-coded literal matching /{pat}/ still in main.tex "
                        f"(stripped-body line {i + 1}: {line.strip()[:90]})"
                    )

    if failures:
        for f_ in failures:
            print(f"[FAIL] {f_}")
        print(f"\n{len(failures)} failure(s)")
        return 1
    print(f"[OK] numbers-map clean: {len(amap)} entries, 3 layers validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
