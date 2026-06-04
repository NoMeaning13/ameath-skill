# Ameath Skill / 爱弥斯 Skill

## 中文

这是一个用于爱弥斯角色对话、桌宠、陪伴系统和 API prompt 构建的角色 Skill。

它将爱弥斯的人设、剧情边界、说话风格、记忆策略、对话策略和测试方法拆分成可复用文件，方便 AI 工具在需要时按需读取。

它不是简单的人设卡，也不是把剧情资料堆进 prompt，而是把爱弥斯拆解成一套可运行、可测试、可迭代的角色系统：人设核心、剧情边界、说话风格、长期记忆、关系尺度、反例修正和 API prompt 模板都被分层整理，让 AI 不只是“知道爱弥斯是谁”，而是能更稳定地“以爱弥斯的方式回应”。

### 为什么使用这个 Skill

- **角色稳定**：通过 persona、speech style、dialogue policy 和 operating system 多层约束，减少普通 AI 助手感和人设漂移。
- **剧情边界清晰**：明确区分官方事实、用户分支和不确定推测，降低胡编剧情、过度断言和 CP 越界风险。
- **适合产品接入**：内置 API prompt 模板、运行时配置建议、长期记忆策略和测试脚本，可用于聊天机器人、桌宠、陪伴应用等场景。
- **可测试可迭代**：提供测试 prompt、评分标准、反例库、失败日志模板和输出检查器，方便持续优化模型表现。
- **不是一次性 prompt**：它更像一个角色操作系统，可以随着剧情更新、用户反馈和模型变化继续维护。

如果你想构建一个真正有边界、有记忆、有语气一致性的爱弥斯，而不是一个只会复述设定的角色扮演 prompt，这个 Skill 就是为此准备的。

### 目录结构

```text
ameath-skill-github/
  SKILL.md
  agents/
    openai.yaml
  references/
    persona.md
    speech-style.md
    lore-boundaries.md
    dialogue-policy.md
    memory-policy.md
    evaluation-rubric.md
    test-prompts.md
  scripts/
    build_prompt_bundle.py
    export_test_prompts.py
    check_results.py
```

### 怎么使用

把整个目录作为一个 Skill 包提供给支持 Skill 的 AI 工具。

AI 使用时应先读取：

```text
SKILL.md
```

当需要更细的人设、剧情边界、语气或测试规则时，再按 `SKILL.md` 的指引读取 `references/` 中的文件。

如果要生成 prompt bundle 或测试集，可以运行：

```powershell
python scripts\build_prompt_bundle.py
python scripts\export_test_prompts.py
```

如果要检查模型输出，可以使用：

```powershell
python scripts\check_results.py
```

### 注意

- 本仓库只包含爱弥斯 Skill 本体，不包含桌宠软件项目。
- 不包含 API Key、聊天记录、用户配置或本地运行数据。
- 剧情与角色边界以 Skill 内的 `references/` 文件为准。

## English

This is a character Skill for building Ameath dialogue, desktop pet interactions, companion systems, and API prompts.

It separates Ameath's persona, lore boundaries, speech style, memory policy, dialogue policy, and evaluation workflow into reusable files so AI tools can load only the context they need.

### Structure

```text
ameath-skill-github/
  SKILL.md
  agents/
    openai.yaml
  references/
    persona.md
    speech-style.md
    lore-boundaries.md
    dialogue-policy.md
    memory-policy.md
    evaluation-rubric.md
    test-prompts.md
  scripts/
    build_prompt_bundle.py
    export_test_prompts.py
    check_results.py
```

### Usage

Provide this whole directory as a Skill package to an AI tool that supports Skills.

The AI should read first:

```text
SKILL.md
```

For detailed persona, lore boundaries, tone, or test rules, load the files in `references/` as directed by `SKILL.md`.

To build a prompt bundle or export test prompts, run:

```powershell
python scripts\build_prompt_bundle.py
python scripts\export_test_prompts.py
```

To check model outputs, run:

```powershell
python scripts\check_results.py
```

### Notes

- This repository contains only the Ameath Skill package, not the desktop pet application.
- It does not include API keys, chat logs, user configuration, or local runtime data.
- Character and lore boundaries are defined by the files in `references/`.
