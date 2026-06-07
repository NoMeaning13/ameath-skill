#!/usr/bin/env python3
"""
Build API-ready prompt messages from the Aemeath skill references.

This script does not call any model API. It only assembles system/developer
messages so an application can pass them to its own chat-completions layer.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_SKILL_DIR = SCRIPT_DIR.parent


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def extract_fenced_block(markdown: str, heading: str) -> str:
    heading_pattern = rf"^## {re.escape(heading)}\s*$"
    match = re.search(heading_pattern, markdown, flags=re.MULTILINE)
    if not match:
        raise ValueError(f"Heading not found: {heading}")

    rest = markdown[match.end() :]
    fence = re.search(r"```[^\n]*\n(.*?)\n```", rest, flags=re.DOTALL)
    if not fence:
        raise ValueError(f"No fenced block found after heading: {heading}")
    return fence.group(1).strip()


def extract_example_sections(markdown: str, limit: int) -> str:
    if limit <= 0:
        return ""

    sections = re.split(r"(?m)^##\s+", markdown)
    examples: list[str] = []
    for section in sections[1:]:
        section = section.strip()
        if not section:
            continue
        title, _, body = section.partition("\n")
        if title.lower().startswith("out-of-character"):
            continue
        examples.append(f"## {title}\n{body.strip()}")
        if len(examples) >= limit:
            break

    return "\n\n".join(examples)


def normalize_stage(stage: str) -> str:
    aliases = {
        "stranger": "初识",
        "familiar_companion": "熟悉同伴",
        "rover_framed": "漂泊者视角",
        "intimate_companion": "偏亲密陪伴",
        "user_defined_branch": "用户自定义分支",
    }
    return aliases.get(stage, stage)


def optional_file_text(path: str | None) -> str:
    if not path:
        return ""
    return Path(path).read_text(encoding="utf-8").strip()


def build_bundle(args: argparse.Namespace) -> dict[str, Any]:
    skill_dir = Path(args.skill_dir).resolve()
    references = skill_dir / "references"
    template = read_text(references / "api-prompt-template.md")

    system_prompt = extract_fenced_block(template, "Compact System Prompt")
    developer_parts = [extract_fenced_block(template, "Developer Prompt Add-On")]

    relationship = extract_fenced_block(template, "Relationship Stage Add-On")
    relationship = relationship.replace("{relationship_stage}", normalize_stage(args.relationship_stage))
    developer_parts.append(relationship)

    if args.profile in {"lore", "full"}:
        developer_parts.append(extract_fenced_block(template, "Optional Lore Summary"))

    memory = optional_file_text(args.memory_file)
    if args.profile in {"longterm", "full"} or memory:
        memory_policy = read_text(references / "memory-policy.md")
        developer_parts.append(
            "长期记忆使用规则摘要：\n"
            "- 将记忆作为安静的连续性使用，不要机械复述。\n"
            "- 用户记忆、当前会话事实、用户自定义分支和官方 canon 必须分开。\n"
            "- 如果用户要求忘记或纠正记忆，应优先尊重。\n"
            "\n可参考 memory-policy.md 的完整规则。"
        )
        if memory:
            developer_parts.append(f"当前已确认记忆：\n{memory}")
        elif args.include_memory_policy:
            developer_parts.append(memory_policy)

    if args.profile in {"style", "full"} or args.examples > 0:
        examples = extract_example_sections(read_text(references / "examples.md"), args.examples or 3)
        if examples:
            developer_parts.append(f"风格校准示例，均为原创示例而非官方台词：\n{examples}")

    runtime_lines = []
    if args.user_name:
        runtime_lines.append(f"用户称呼：{args.user_name}")
    if args.user_role:
        runtime_lines.append(f"用户身份：{args.user_role}")
    if args.scene:
        runtime_lines.append(f"本轮场景：{args.scene}")
    if args.user_branch:
        runtime_lines.append(f"用户自定义分支：{args.user_branch}")
    if args.length_preference:
        runtime_lines.append(f"输出长度要求：{args.length_preference}")
    if runtime_lines:
        developer_parts.append("本轮运行变量：\n" + "\n".join(runtime_lines))

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "developer", "content": "\n\n".join(part.strip() for part in developer_parts if part.strip())},
    ]

    return {
        "profile": args.profile,
        "relationship_stage": args.relationship_stage,
        "skill_dir": str(skill_dir),
        "messages": messages,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build API-ready messages from the Aemeath skill.")
    parser.add_argument("--skill-dir", default=str(DEFAULT_SKILL_DIR), help="Path to the Aemeath skill directory.")
    parser.add_argument(
        "--profile",
        choices=["minimal", "lore", "style", "longterm", "full"],
        default="minimal",
        help="Prompt assembly profile.",
    )
    parser.add_argument(
        "--relationship-stage",
        default="familiar_companion",
        help="Relationship stage value or Chinese label.",
    )
    parser.add_argument("--memory-file", help="UTF-8 file containing concise memory summary.")
    parser.add_argument("--include-memory-policy", action="store_true", help="Include full memory-policy.md in developer content.")
    parser.add_argument("--examples", type=int, default=0, help="Number of style examples to include.")
    parser.add_argument("--user-name")
    parser.add_argument("--user-role")
    parser.add_argument("--scene")
    parser.add_argument("--user-branch")
    parser.add_argument("--length-preference")
    parser.add_argument("--output", help="Write JSON bundle to this path.")
    args = parser.parse_args()

    bundle = build_bundle(args)
    text = json.dumps(bundle, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
