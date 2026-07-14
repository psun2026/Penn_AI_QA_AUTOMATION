#!/usr/bin/env python
"""
generate_from_bdd.py
====================
AI-assisted scaffold generator: reads Gherkin `.feature` files and produces
pure-pytest test class skeletons so engineers can focus on implementation
rather than boilerplate wiring.

Usage
-----
    # Generate from all feature files in data/scenarios/
    python scripts/generate_from_bdd.py

    # Generate from a specific feature file
    python scripts/generate_from_bdd.py --input data/scenarios/transactions.feature

    # Preview without writing files
    python scripts/generate_from_bdd.py --dry-run

    # Overwrite generated TODO scaffolds only
    python scripts/generate_from_bdd.py --overwrite
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterator

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[1]
SCENARIOS_DIR = ROOT_DIR / "data" / "scenarios"
OUTPUT_DIR = ROOT_DIR / "tests"
SCAFFOLD_TODO = "pass  # TODO: implement"

# ---------------------------------------------------------------------------
# Gherkin parser (lightweight - no external dependencies)
# ---------------------------------------------------------------------------

STEP_KEYWORDS = re.compile(r"^\s*(Given|When|Then|And|But)\s+(.+)$")
SCENARIO_RE = re.compile(r"^\s*Scenario(?:\s+Outline)?:\s*(.+)$")
FEATURE_RE = re.compile(r"^\s*Feature:\s*(.+)$")
TAG_RE = re.compile(r"^\s*@.+$")


def _slugify(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_") or "generated"


def _parse_feature(path: Path) -> dict:
    """Parse a .feature file into a simple dict structure."""
    feature: dict = {"name": "", "scenarios": []}
    current_scenario: dict | None = None

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or TAG_RE.match(raw_line):
            continue

        if m := FEATURE_RE.match(line):
            feature["name"] = m.group(1).strip()
            continue

        if m := SCENARIO_RE.match(line):
            current_scenario = {"name": m.group(1).strip(), "steps": []}
            feature["scenarios"].append(current_scenario)
            continue

        if current_scenario and (m := STEP_KEYWORDS.match(line)):
            keyword, text = m.group(1), m.group(2).strip()
            current_scenario["steps"].append((keyword, text))

    return feature


# ---------------------------------------------------------------------------
# Code generator
# ---------------------------------------------------------------------------

def _method_name(scenario_name: str) -> str:
    return "test_" + _slugify(scenario_name)


def _generate_class(feature: dict, source_path: Path) -> str:
    """Render a pytest test class for a parsed feature."""
    class_name = "Test" + "".join(
        w.capitalize() for w in re.split(r"[^a-zA-Z0-9]+", feature["name"]) if w
    )

    lines: list[str] = [
        "from __future__ import annotations",
        "",
        "import allure",
        "",
        "# ---------------------------------------------------------------------------",
        f"# Auto-generated from: {source_path.relative_to(ROOT_DIR)}",
        "# Run:  python scripts/generate_from_bdd.py  to regenerate",
        "# ---------------------------------------------------------------------------",
        "",
        '@allure.parent_suite("Trackify Mobile")',
        f'@allure.suite("{feature["name"]}")',
        f'@allure.feature("{feature["name"]}")',
        f"class {class_name}:",
        f'    """Feature: {feature["name"]}"""',
        "",
    ]

    for scenario in feature["scenarios"]:
        method = _method_name(scenario["name"])
        # Build docstring with full Given/When/Then narrative
        step_lines = "\n".join(
            f"        {kw} {text}" for kw, text in scenario["steps"]
        )
        docstring = (
            f'        """\n'
            f"        Scenario: {scenario['name']}\n"
            f"\n"
            f"{step_lines}\n"
            f'        """\n'
        )
        lines.append(f'    @allure.title("{scenario["name"]}")')
        lines.append(f'    @allure.story("{scenario["name"]}")')
        lines.append(f"    def {method}(self, app_flow):")
        lines.append(docstring)

        # Emit one commented block per step
        for keyword, text in scenario["steps"]:
            lines.append(f"        # {keyword}: {text}")
            if text == "the app is launched with clean local data":
                lines.append("        app_flow.start_from_clean_state()")
            else:
                lines.append(f"        {SCAFFOLD_TODO}")
            lines.append("")

        lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# File writer
# ---------------------------------------------------------------------------

def _output_path(feature_path: Path) -> Path:
    stem = feature_path.stem  # e.g. "transactions"
    return OUTPUT_DIR / stem / f"test_{stem}.py"


def _write_if_missing(path: Path, content: str, overwrite: bool, force: bool) -> str:
    if path.exists():
        relative = path.relative_to(ROOT_DIR)
        if not overwrite and not force:
            return f"  SKIP  {relative}  (already exists - use --overwrite for TODO scaffolds)"

        existing = path.read_text(encoding="utf-8")
        if overwrite and SCAFFOLD_TODO not in existing and not force:
            return f"  PROTECT {relative}  (contains implementation - use --force to replace)"

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return f"  WROTE {path.relative_to(ROOT_DIR)}"


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def _feature_files(input_arg: str | None) -> Iterator[Path]:
    if input_arg:
        yield Path(input_arg).resolve()
    else:
        yield from sorted(SCENARIOS_DIR.glob("*.feature"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", metavar="FEATURE_FILE", help="Path to a specific .feature file")
    parser.add_argument("--dry-run", action="store_true", help="Print generated code without writing files")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing TODO scaffold files")
    parser.add_argument("--force", action="store_true", help="Overwrite existing test files, including implemented files")
    args = parser.parse_args()

    for feature_path in _feature_files(args.input):
        feature = _parse_feature(feature_path)
        code = _generate_class(feature, feature_path)
        out = _output_path(feature_path)

        if args.dry_run:
            print(f"\n{'='*60}")
            print(f"Would write: {out.relative_to(ROOT_DIR)}")
            print("="*60)
            print(code)
        else:
            msg = _write_if_missing(out, code, args.overwrite, args.force)
            print(msg)


if __name__ == "__main__":
    main()
