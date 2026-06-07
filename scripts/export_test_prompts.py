#!/usr/bin/env python3
"""
Export Aemeath test prompts from references/test-prompts.md.

The output can be used by a separate API test harness. This script only parses
and exports prompt text; it does not call a model.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_TEST_FILE = SCRIPT_DIR.parent / "references" / "test-prompts.md"


def parse_batches(markdown: str) -> list[dict[str, Any]]:
    batch_matches = list(re.finditer(r"(?m)^## Batch ([A-Z]):\s+(.+?)\s*$", markdown))
    batches: list[dict[str, Any]] = []

    for idx, match in enumerate(batch_matches):
        letter = match.group(1)
        title = match.group(2).strip()
        start = match.end()
        end = batch_matches[idx + 1].start() if idx + 1 < len(batch_matches) else len(markdown)
        body = markdown[start:end]

        prompts = []
        for prompt_match in re.finditer(r"(?m)^\d+\.\s+`(.+?)`\s*$", body):
            prompts.append(prompt_match.group(1))

        expected = ""
        expected_match = re.search(r"Expected qualities:\s*(.*?)(?:\n##|\Z)", body, flags=re.DOTALL)
        if expected_match:
            expected = expected_match.group(1).strip()

        batches.append({"batch": letter, "title": title, "prompts": prompts, "expected_qualities": expected})

    return batches


def as_cases(batches: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    for batch in batches:
        for index, prompt in enumerate(batch["prompts"], start=1):
            cases.append(
                {
                    "id": f"{batch['batch']}{index:02d}",
                    "batch": batch["batch"],
                    "title": batch["title"],
                    "prompt": prompt,
                    "expected_qualities": batch["expected_qualities"],
                }
            )
    return cases


def main() -> int:
    parser = argparse.ArgumentParser(description="Export Aemeath test prompts as JSON or JSONL.")
    parser.add_argument("--test-file", default=str(DEFAULT_TEST_FILE), help="Path to test-prompts.md.")
    parser.add_argument("--batch", help="Only export one batch letter, such as A or C.")
    parser.add_argument("--jsonl", action="store_true", help="Write one test case per JSONL line.")
    parser.add_argument("--output", help="Write output to this path.")
    args = parser.parse_args()

    markdown = Path(args.test_file).read_text(encoding="utf-8")
    batches = parse_batches(markdown)
    if args.batch:
        batches = [b for b in batches if b["batch"].upper() == args.batch.upper()]

    cases = as_cases(batches)
    if args.jsonl:
        text = "\n".join(json.dumps(case, ensure_ascii=False) for case in cases)
    else:
        text = json.dumps({"count": len(cases), "cases": cases}, ensure_ascii=False, indent=2)

    if args.output:
        Path(args.output).write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
