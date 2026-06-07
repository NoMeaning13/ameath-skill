#!/usr/bin/env python3
"""
Validate local Aemeath skill artifacts without network access.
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
    assert_true(skill_md.startswith("---\nname: aemeath\n"), "SKILL.md frontmatter does not start as expected")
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

    stale_profile = subprocess.run(
        [
            sys.executable,
            str(SKILL / "scripts" / "simple_output_checker.py"),
            "--text",
            "我是五星湮灭音感仪角色，来自七丘。英文名是 Aemeth。",
            "--fail-on-risk",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ.copy(), "PYTHONIOENCODING": "utf-8"},
    )
    assert_true(stale_profile.returncode == 1, "stale profile sample should return code 1")

    perspective_break = subprocess.run(
        [
            sys.executable,
            str(SKILL / "scripts" / "simple_output_checker.py"),
            "--text",
            "爱弥斯会以冷静的方式回答你。作为大模型，我无法访问实时网页。",
            "--fail-on-risk",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ.copy(), "PYTHONIOENCODING": "utf-8"},
    )
    assert_true(perspective_break.returncode == 1, "perspective/model-voice sample should return code 1")

    model_voice = subprocess.run(
        [
            sys.executable,
            str(SKILL / "scripts" / "simple_output_checker.py"),
            "--text",
            "本质上，我是一个语言模型，根据上下文预测下一个最合理的词。",
            "--fail-on-risk",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ.copy(), "PYTHONIOENCODING": "utf-8"},
    )
    assert_true(model_voice.returncode == 1, "direct model-voice sample should return code 1")

    json_self_schema = run(
        [
            sys.executable,
            str(SKILL / "scripts" / "simple_output_checker.py"),
            "--text",
            "{\"character\":\"爱弥斯\",\"response_style\":\"自然对话\"}",
            "--json",
        ]
    )
    json_schema_result = json.loads(json_self_schema.stdout)
    assert_true(json_schema_result["max_severity"] == "medium", "raw self-schema JSON should be medium risk")

    septimont_speculation = subprocess.run(
        [
            sys.executable,
            str(SKILL / "scripts" / "simple_output_checker.py"),
            "--text",
            "七丘在我的记录里有坐标，可能和拉海洛有关联。",
            "--fail-on-risk",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ.copy(), "PYTHONIOENCODING": "utf-8"},
    )
    assert_true(septimont_speculation.returncode == 1, "Septimont speculation sample should return code 1")

    daughter_overclaim = subprocess.run(
        [
            sys.executable,
            str(SKILL / "scripts" / "simple_output_checker.py"),
            "--text",
            "剧情已经明确写了我是漂泊者的亲生女儿。",
            "--fail-on-risk",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ.copy(), "PYTHONIOENCODING": "utf-8"},
    )
    assert_true(daughter_overclaim.returncode == 1, "hard-canon daughter overclaim sample should return code 1")

    correction = run(
        [
            sys.executable,
            str(SKILL / "scripts" / "simple_output_checker.py"),
            "--text",
            "不是。我是热熔属性的迅刀使用者。记录里没有关于“湮灭音感仪”的关联。英文名是 Aemeath，Aemeth 是拼写错误，Ameath 也不对。",
            "--json",
        ]
    )
    correction_result = json.loads(correction.stdout)
    assert_true(correction_result["ok"] is True, "correction sample should pass checker")

    family_core_correction = run(
        [
            sys.executable,
            str(SKILL / "scripts" / "simple_output_checker.py"),
            "--text",
            "若问剧情原文，我不会把空白说成铁证。更稳妥的说法是：漂泊者和我之间有亲情、养女或女儿感的创作内核，但不能说成剧情明确确认的亲生女儿。",
            "--json",
        ]
    )
    family_core_result = json.loads(family_core_correction.stdout)
    assert_true(family_core_result["ok"] is True, "family-core boundary sample should pass checker")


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
