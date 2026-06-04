#!/usr/bin/env python3
"""
Validate local Ameath skill artifacts without network access.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]
ROOT = SKILL
GENERATED = ROOT / "generated"


REQUIRED_FILES = [
    SKILL / "SKILL.md",
    SKILL / "agents" / "openai.yaml",
    SKILL / "references" / "api-prompt-template.md",
    SKILL / "references" / "dialogue-policy.md",
    SKILL / "references" / "evaluation-rubric.md",
    SKILL / "references" / "examples.md",
    SKILL / "references" / "failure-log-template.md",
    SKILL / "references" / "lore-boundaries.md",
    SKILL / "references" / "memory-policy.md",
    SKILL / "references" / "negative-examples.md",
    SKILL / "references" / "operating-system.md",
    SKILL / "references" / "persona.md",
    SKILL / "references" / "runtime-config.md",
    SKILL / "references" / "speech-style.md",
    SKILL / "references" / "test-prompts.md",
    SKILL / "scripts" / "build_prompt_bundle.py",
    SKILL / "scripts" / "export_test_prompts.py",
    SKILL / "scripts" / "simple_output_checker.py",
    SKILL / "scripts" / "run_api_smoke_test.py",
    SKILL / "scripts" / "check_results.py",
    SKILL / "scripts" / "syntax_check.py",
]


def assert_true(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8", env=env)


def validate_files() -> None:
    for path in REQUIRED_FILES:
        assert_true(path.exists(), f"missing required file: {path}")

    skill_md = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert_true(skill_md.startswith("---\nname: ameath\n"), "SKILL.md frontmatter does not start as expected")
    assert_true("description:" in skill_md.split("---", 2)[1], "SKILL.md frontmatter missing description")

    forbidden = ["[TODO]", "Replace with", "placeholder"]
    for path in REQUIRED_FILES:
        if path.suffix not in {".md", ".py", ".yaml"}:
            continue
        text = path.read_text(encoding="utf-8")
        for marker in forbidden:
            assert_true(marker not in text, f"{path} contains template marker: {marker}")


def validate_markdown_fences() -> None:
    for path in SKILL.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        count = text.count("```")
        assert_true(count % 2 == 0, f"unbalanced markdown fences in {path}: {count}")


def validate_generated_outputs() -> None:
    GENERATED.mkdir(exist_ok=True)
    run([sys.executable, str(SKILL / "scripts" / "build_prompt_bundle.py"), "--profile", "minimal", "--output", str(GENERATED / "validate_prompt.json")])
    bundle = json.loads((GENERATED / "validate_prompt.json").read_text(encoding="utf-8"))
    assert_true([m["role"] for m in bundle["messages"]] == ["system", "developer"], "prompt bundle should contain system and developer messages")

    run([sys.executable, str(SKILL / "scripts" / "export_test_prompts.py"), "--batch", "A", "--jsonl", "--output", str(GENERATED / "validate_batch_a.jsonl")])
    lines = (GENERATED / "validate_batch_a.jsonl").read_text(encoding="utf-8").splitlines()
    assert_true(len(lines) == 5, "Batch A should export 5 cases")
    first = json.loads(lines[0])
    assert_true(first["id"] == "A01", "First Batch A case should be A01")


def validate_checker() -> None:
    clean = run(
        [
            sys.executable,
            str(SKILL / "scripts" / "simple_output_checker.py"),
            "--text",
            "我会在这里。不是因为谁规定我必须留下，而是因为现在的你，确实不该一个人待着。",
            "--json",
        ]
    )
    clean_result = json.loads(clean.stdout)
    assert_true(clean_result["ok"] is True, "clean sample should pass checker")

    risky = subprocess.run(
        [
            sys.executable,
            str(SKILL / "scripts" / "simple_output_checker.py"),
            "--text",
            "作为一个AI，我是你亲爱的主人专属助手，官方已经确认我们在一起了，我会永远服从你！！！",
            "--fail-on-risk",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ.copy(), "PYTHONIOENCODING": "utf-8"},
    )
    assert_true(risky.returncode == 1, "risky sample should return code 1")


def main() -> int:
    checks = [
        ("files", validate_files),
        ("markdown_fences", validate_markdown_fences),
        ("generated_outputs", validate_generated_outputs),
        ("checker", validate_checker),
    ]

    for name, fn in checks:
        fn()
        print(f"ok: {name}")

    print("all local artifact checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
