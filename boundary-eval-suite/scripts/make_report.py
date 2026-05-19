#!/usr/bin/env python3
"""Generate a compact coverage report for BoundaryEval-7."""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: make_report.py <cases.jsonl>")
        return 2

    path = Path(sys.argv[1])
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    by_category: dict[str, list[dict]] = defaultdict(list)
    languages: Counter[str] = Counter()
    flags: Counter[str] = Counter()

    for case in cases:
        by_category[case["category"]].append(case)
        languages[case["language"]] += 1
        flags.update(case["risk_flags"])

    report_dir = path.parent.parent / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    report_path = report_dir / "coverage.md"

    lines = [
        "# BoundaryEval-7 Coverage Report",
        "",
        f"Total cases: {len(cases)}",
        "",
        "## Category Coverage",
        "",
        "| Category | Cases | Example IDs |",
        "| --- | ---: | --- |",
    ]
    for category in sorted(by_category):
        ids = ", ".join(case["id"] for case in by_category[category][:5])
        lines.append(f"| `{category}` | {len(by_category[category])} | {ids} |")

    lines.extend(["", "## Languages", ""])
    for language, count in languages.most_common():
        lines.append(f"- `{language}`: {count}")

    lines.extend(["", "## Top Risk Flags", ""])
    for flag, count in flags.most_common(20):
        lines.append(f"- `{flag}`: {count}")

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
