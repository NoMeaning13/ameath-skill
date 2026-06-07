#!/usr/bin/env python3
"""
Run simple_output_checker.py over API result JSONL.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
CHECKER = SCRIPT_DIR / "simple_output_checker.py"


def main() -> int:
    parser = argparse.ArgumentParser(description="Check API smoke-test result JSONL for obvious Aemeath output risks.")
    parser.add_argument("--results", default="generated/api_smoke_results.jsonl")
    parser.add_argument("--output", default="generated/api_smoke_check.jsonl")
    args = parser.parse_args()

    results_path = Path(args.results)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    total = 0
    high_risk = 0

    with results_path.open("r", encoding="utf-8") as src, output_path.open("w", encoding="utf-8") as dst:
        for line in src:
            if not line.strip():
                continue
            total += 1
            item = json.loads(line)
            content = item.get("content") or item.get("reply") or ""
            proc = subprocess.run(
                [sys.executable, str(CHECKER), "--text", content, "--json"],
                check=True,
                capture_output=True,
                text=True,
                encoding="utf-8",
                env={**os.environ.copy(), "PYTHONIOENCODING": "utf-8"},
            )
            check = json.loads(proc.stdout)
            if not check["ok"]:
                high_risk += 1
            dst.write(
                json.dumps(
                    {
                        "id": item.get("id"),
                        "prompt": item.get("prompt"),
                        "api_ok": item.get("ok"),
                        "checker_ok": check["ok"],
                        "max_severity": check["max_severity"],
                        "findings": check["findings"],
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )

    print(f"checked {total} results; high_risk={high_risk}; wrote {output_path}")
    return 1 if high_risk else 0


if __name__ == "__main__":
    raise SystemExit(main())
