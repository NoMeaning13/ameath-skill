#!/usr/bin/env python3
"""
Parse Python scripts with ast without creating __pycache__ files.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path


def main() -> int:
    paths = [Path(arg) for arg in sys.argv[1:]]
    if not paths:
        paths = sorted((Path(__file__).resolve().parent).glob("*.py"))

    for path in paths:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        print(f"ok: {path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
