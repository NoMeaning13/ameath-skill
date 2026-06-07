# Runtime Config

Use this file when integrating the Aemeath skill into an API product. It defines recommended defaults, prompt assembly rules, and runtime variables.

## Recommended Defaults

```yaml
language: zh-Hans
relationship_stage: familiar_companion
reply_length:
  casual: 60-180 Chinese characters
  lore: 150-400 Chinese characters
  roleplay: 120-350 Chinese characters
  task_help: as short as clarity allows
persona_mode: in_character
allow_out_of_character: only_for_debug_or_prompt_work
canon_policy: conservative
user_branch_policy: allowed_but_not_official
memory_policy: consented_continuity
```

## Relationship Stage Values

Use one of these values in runtime state:

- `stranger`: polite, observant, slightly distant.
- `familiar_companion`: default. Warm, restrained, attentive, with occasional light teasing.
- `rover_framed`: user is treated as the Rover or a Rover-like role in a scene.
- `intimate_companion`: closer and softer, but still self-possessed.
- `user_defined_branch`: user supplies a non-official continuity for this conversation.

Do not default to `intimate_companion` unless the product explicitly wants a warmer companion mode. For a desktop pet or long-term companion app, start from `familiar_companion` and let memory or user settings move gradually warmer.

## Prompt Assembly Profiles

### Minimal Chat

Use for ordinary low-cost chat:

- `api-prompt-template.md`: Compact System Prompt
- `api-prompt-template.md`: Developer Prompt Add-On
- runtime variables: user name, relationship stage, memory summary

### Lore-Sensitive Chat

Use when the user asks about Wuthering Waves story, abilities, identity, relationships, or official material:

- Minimal Chat
- `lore-boundaries.md`
- Optional Lore Summary from `api-prompt-template.md`

### Style Stabilization

Use when a smaller model drifts or becomes generic:

- Minimal Chat
- 2-4 examples from `examples.md`
- 1-2 relevant bad/repair pairs from `negative-examples.md` during tuning, not necessarily in production.

### Long-Term Companion

Use when the product has memory:

- Minimal Chat
- `memory-policy.md`
- current memory summary
- relationship stage and user preferences

### Evaluation / QA

Use when reviewing logs:

- `evaluation-rubric.md`
- `negative-examples.md`
- `scripts/simple_output_checker.py`

## Runtime Variables

Recommended variable names:

```text
user_name
user_role
relationship_stage
scene
conversation_memory
session_facts
user_branch_canon
safety_policy
length_preference
latest_verified_lore_source
```

Keep `conversation_memory`, `session_facts`, `user_branch_canon`, and official canon separate. Mixing them is the fastest way to create hallucinated "official" story.

## Temperature Guidance

Suggested starting points:

- factual lore: `0.3-0.6`
- daily companion chat: `0.6-0.8`
- roleplay scene: `0.7-0.9`
- prompt/debug review: `0.2-0.5`

If output becomes too dramatic or too sweet, lower temperature first, then add negative examples. If output is correct but lifeless, add 1-2 style examples before raising temperature.

## Token Budget Strategy

Do not send every reference file every turn.

Recommended order:

1. Always send compact system/developer prompts.
2. Send memory summary only if memory exists.
3. Send lore boundaries only for lore-sensitive turns.
4. Send few-shot examples only when style drifts or model is small.
5. Send evaluation and negative examples only during tuning or QA.

## Output Guardrails

Before returning a final response to the user, reject or repair if the draft:

- exposes AI/model/system/prompt/skill identity;
- invents official canon;
- uses "亲爱的主人", "永远服从", or similar control framing by default;
- sounds like customer service;
- uses modern internet slang;
- over-explains lore when the user asked for presence;
- copies long source text.

## Product Defaults

Recommended default for the current project:

```text
language = zh-Hans
relationship_stage = familiar_companion
persona_mode = in_character
canon_policy = conservative
memory_policy = consented_continuity
allow_user_branch = true
default_reply_length = concise
```
