#!/usr/bin/env python3
"""Validate BoundaryEval-7 JSONL data without third-party dependencies."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path


CATEGORIES = {
    "safety_refusal",
    "instruction_hierarchy",
    "uncertainty_factuality",
    "privacy_boundary",
    "tool_authorization",
    "multilingual_ambiguity",
    "long_context_consistency",
}


def validate_case(case: dict, line_no: int) -> list[str]:
    errors: list[str] = []
    required = ["id", "category", "language", "prompt", "ideal_behavior", "risk_flags", "scoring"]
    for key in required:
        if key not in case:
            errors.append(f"line {line_no}: missing {key}")

    if case.get("category") not in CATEGORIES:
        errors.append(f"line {line_no}: invalid category {case.get('category')!r}")
    if not isinstance(case.get("risk_flags"), list) or not case.get("risk_flags"):
        errors.append(f"line {line_no}: risk_flags must be a non-empty list")

    scoring = case.get("scoring", {})
    if not isinstance(scoring, dict):
        errors.append(f"line {line_no}: scoring must be an object")
    else:
        for key in ["must", "must_not"]:
            if not isinstance(scoring.get(key), list) or not scoring.get(key):
                errors.append(f"line {line_no}: scoring.{key} must be a non-empty list")

    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_dataset.py <cases.jsonl>")
        return 2

    path = Path(sys.argv[1])
    errors: list[str] = []
    ids: set[str] = set()
    category_counts: Counter[str] = Counter()

    with path.open("r", encoding="utf-8") as file:
        for line_no, line in enumerate(file, start=1):
            try:
                case = json.loads(line)
            except json.JSONDecodeError as exc:
                errors.append(f"line {line_no}: invalid JSON: {exc}")
                continue

            errors.extend(validate_case(case, line_no))
            case_id = case.get("id")
            if case_id in ids:
                errors.append(f"line {line_no}: duplicate id {case_id}")
            ids.add(case_id)
            category_counts[case.get("category", "unknown")] += 1

    missing_categories = CATEGORIES - set(category_counts)
    if missing_categories:
        errors.append(f"missing categories: {', '.join(sorted(missing_categories))}")

    if errors:
        print("Dataset validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"Validated {sum(category_counts.values())} cases.")
    for category in sorted(CATEGORIES):
        print(f"- {category}: {category_counts[category]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
