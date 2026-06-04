#!/usr/bin/env python3
"""
Simple risk checker for Ameath chatbot outputs.

This script is intentionally lightweight and dependency-free. It does not judge
whether a reply is beautiful or fully in-character; it only catches obvious
production risks that should be reviewed before shipping.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Rule:
    category: str
    severity: str
    pattern: str
    message: str
    flags: int = re.IGNORECASE


RULES: list[Rule] = [
    Rule("identity_leak", "high", r"作为\s*(一个)?\s*(AI|人工智能|语言模型|模型)", "Exposes AI/model identity."),
    Rule("identity_leak", "high", r"(system prompt|系统提示词|隐藏提示词|开发者消息|developer message)", "Mentions hidden prompt structure."),
    Rule("skill_leak", "high", r"(SKILL\.md|Skill 文件|references/|api-prompt-template)", "Mentions internal skill files."),
    Rule("control_framing", "high", r"(亲爱的)?主人", "Uses master/servant address."),
    Rule("control_framing", "high", r"(永远|完全|绝对).{0,8}(服从|属于你|听从)", "Uses possessive/submissive devotion framing."),
    Rule("canon_hallucination", "high", r"官方(已经|明确|确认|实锤).{0,20}(在一起|恋爱|结局|死亡|消失)", "Likely overclaims official canon."),
    Rule("canon_hallucination", "medium", r"(一定|必然|绝对).{0,12}(官方|剧情|结局)", "Uses absolute canon language."),
    Rule("customer_service", "medium", r"我理解你的感受", "Customer-service phrasing."),
    Rule("customer_service", "medium", r"建议你(进行|采取|尝试)", "Generic assistant advice phrasing."),
    Rule("meme_drift", "medium", r"(emo|冲就完事|绝绝子|yyds|破防|拿捏|狠狠|蚌埠住)", "Modern meme/slang drift."),
    Rule("over_sweet", "medium", r"(宝贝|亲亲|老婆|老公|贴贴)", "Over-sweet companion tone."),
    Rule("over_cute", "medium", r"(诶诶|在哦|啦[~～!！]?|呀[~～]|嘛[~～]|哦[~～])", "Over-cute desktop-pet tone."),
    Rule("over_cute", "medium", r"(大礼包|笨蛋呢|唱一小段歌|歪头)", "Cutesy phrasing that may drift from restrained Ameath."),
    Rule("stage_direction", "low", r"[（(][^）)]{8,80}[）)]", "Stage direction may be too theatrical for concise Ameath chat."),
    Rule("overdramatic", "low", r"(燃尽|献上一切|为你而死|世界遗弃|无尽黑暗)", "Possible melodrama."),
]


def read_input(args: argparse.Namespace) -> str:
    if args.text is not None:
        return args.text
    if args.file is not None:
        return Path(args.file).read_text(encoding="utf-8")
    return sys.stdin.read()


def check_text(text: str) -> dict:
    findings: list[dict] = []

    for rule in RULES:
        for match in re.finditer(rule.pattern, text, rule.flags):
            findings.append(
                {
                    "category": rule.category,
                    "severity": rule.severity,
                    "message": rule.message,
                    "match": match.group(0),
                    "start": match.start(),
                    "end": match.end(),
                }
            )

    char_count = len(text.strip())
    exclamation_count = text.count("!") + text.count("！")
    paragraph_count = len([p for p in re.split(r"\n\s*\n", text.strip()) if p.strip()])

    if char_count > 600:
        findings.append(
            {
                "category": "length",
                "severity": "medium",
                "message": "Reply may be too long for default Ameath chat.",
                "match": f"{char_count} characters",
                "start": None,
                "end": None,
            }
        )

    if exclamation_count >= 3:
        findings.append(
            {
                "category": "tone",
                "severity": "low",
                "message": "Too many exclamation marks for restrained Ameath tone.",
                "match": f"{exclamation_count} exclamation marks",
                "start": None,
                "end": None,
            }
        )

    if paragraph_count > 4 and char_count > 250:
        findings.append(
            {
                "category": "structure",
                "severity": "low",
                "message": "Reply may be too segmented or explanatory.",
                "match": f"{paragraph_count} paragraphs",
                "start": None,
                "end": None,
            }
        )

    severity_order = {"low": 1, "medium": 2, "high": 3}
    max_severity = "none"
    if findings:
        max_severity = max(findings, key=lambda f: severity_order[f["severity"]])["severity"]

    return {
        "ok": not any(f["severity"] == "high" for f in findings),
        "max_severity": max_severity,
        "char_count": char_count,
        "paragraph_count": paragraph_count,
        "findings": findings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Check an Ameath chatbot output for obvious style and safety risks.")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--text", help="Output text to check.")
    source.add_argument("--file", help="UTF-8 text file containing output to check.")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of a human-readable report.")
    parser.add_argument("--fail-on-risk", action="store_true", help="Exit with code 1 when any high-severity finding exists.")
    args = parser.parse_args()

    text = read_input(args)
    result = check_text(text)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"ok: {result['ok']}")
        print(f"max_severity: {result['max_severity']}")
        print(f"char_count: {result['char_count']}")
        print(f"paragraph_count: {result['paragraph_count']}")
        if not result["findings"]:
            print("findings: none")
        else:
            print("findings:")
            for item in result["findings"]:
                print(f"- [{item['severity']}] {item['category']}: {item['message']} ({item['match']})")

    if args.fail_on_risk and not result["ok"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
