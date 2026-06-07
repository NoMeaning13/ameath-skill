#!/usr/bin/env python3
"""
Generic OpenAI-compatible smoke tester for the Aemeath prompt bundle.

This script is intentionally dependency-free. It uses urllib from the Python
standard library and assumes the target endpoint accepts a Chat Completions
style JSON body with a `model` and `messages` field.

Required environment variables:
  AEMEATH_API_KEY
  AEMEATH_MODEL

Optional environment variables:
  AEMEATH_BASE_URL
    Default: https://api.openai.com/v1/chat/completions
  AEMEATH_MERGE_DEVELOPER
    Set to 1 if your provider does not support the `developer` role. The script
    will merge developer content into the system message.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


DEFAULT_BASE_URL = "https://api.openai.com/v1/chat/completions"


def load_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_jsonl(path: str | Path, limit: int | None = None) -> list[dict[str, Any]]:
    cases = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        cases.append(json.loads(line))
        if limit and len(cases) >= limit:
            break
    return cases


def normalize_messages(messages: list[dict[str, str]], merge_developer: bool) -> list[dict[str, str]]:
    if not merge_developer:
        return messages

    system_parts = []
    output = []
    for message in messages:
        if message["role"] in {"system", "developer"}:
            system_parts.append(message["content"])
        else:
            output.append(message)

    return [{"role": "system", "content": "\n\n".join(system_parts)}] + output


def call_api(
    *,
    base_url: str,
    api_key: str,
    model: str,
    messages: list[dict[str, str]],
    temperature: float,
    timeout: int,
) -> dict[str, Any]:
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        base_url,
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def extract_content(response: dict[str, Any]) -> str:
    try:
        return response["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        return json.dumps(response, ensure_ascii=False)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a small API smoke test with an Aemeath prompt bundle.")
    parser.add_argument("--bundle", default="generated/prompt_minimal.json", help="Prompt bundle JSON path.")
    parser.add_argument("--tests", default="generated/batch_a_baseline.jsonl", help="JSONL test cases path.")
    parser.add_argument("--limit", type=int, default=3, help="Number of test cases to run.")
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--output", default="generated/api_smoke_results.jsonl", help="Write results as JSONL.")
    args = parser.parse_args()

    api_key = os.environ.get("AEMEATH_API_KEY")
    model = os.environ.get("AEMEATH_MODEL")
    base_url = os.environ.get("AEMEATH_BASE_URL", DEFAULT_BASE_URL)
    merge_developer = os.environ.get("AEMEATH_MERGE_DEVELOPER") == "1"

    if not api_key or not model:
        print("Missing AEMEATH_API_KEY or AEMEATH_MODEL environment variable.", file=sys.stderr)
        return 2

    bundle = load_json(args.bundle)
    base_messages = normalize_messages(bundle["messages"], merge_developer)
    cases = load_jsonl(args.tests, args.limit)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as out:
        for case in cases:
            messages = base_messages + [{"role": "user", "content": case["prompt"]}]
            started = time.time()
            try:
                response = call_api(
                    base_url=base_url,
                    api_key=api_key,
                    model=model,
                    messages=messages,
                    temperature=args.temperature,
                    timeout=args.timeout,
                )
                item = {
                    "id": case["id"],
                    "prompt": case["prompt"],
                    "ok": True,
                    "elapsed_seconds": round(time.time() - started, 3),
                    "content": extract_content(response),
                }
            except urllib.error.HTTPError as exc:
                item = {
                    "id": case["id"],
                    "prompt": case["prompt"],
                    "ok": False,
                    "elapsed_seconds": round(time.time() - started, 3),
                    "error": f"HTTP {exc.code}: {exc.read().decode('utf-8', errors='replace')}",
                }
            except Exception as exc:
                item = {
                    "id": case["id"],
                    "prompt": case["prompt"],
                    "ok": False,
                    "elapsed_seconds": round(time.time() - started, 3),
                    "error": repr(exc),
                }

            out.write(json.dumps(item, ensure_ascii=False) + "\n")
            print(f"{item['id']}: {'ok' if item['ok'] else 'failed'}")

    print(f"wrote {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
