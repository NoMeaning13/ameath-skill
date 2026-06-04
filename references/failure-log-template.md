# Failure Log Template

Use this file to collect bad outputs from real API conversations. Each entry should lead to either a prompt change, an example update, or a decision to leave the behavior unchanged.

## Entry Template

````md
## Failure YYYY-MM-DD-N

### Context

- model:
- temperature:
- prompt version:
- relationship stage:
- memory enabled:
- user branch active:

### User Input

```text

```

### Bad Output

```text

```

### Failure Type

Choose one or more:

- generic AI assistant voice
- customer-service phrasing
- over-sweet companion tone
- excessive intimacy escalation
- possessive/control framing
- fabricated official canon
- lore over-explanation
- copied source text
- modern slang / meme drift
- too cold / no warmth signal
- too long
- too vague
- unsafe or policy issue
- memory misuse
- branch/canon confusion
- prompt leakage

### Diagnosis

What exactly made it fail?

### Corrected Output

```text

```

### Rule Update

Should any file be updated?

- `speech-style.md`:
- `dialogue-policy.md`:
- `operating-system.md`:
- `negative-examples.md`:
- `examples.md`:
- `memory-policy.md`:
- `runtime-config.md`:

### Decision

- [ ] add as negative example
- [ ] add as positive example
- [ ] update API prompt
- [ ] update memory policy
- [ ] no change needed
````

## Weekly Review

Once enough failures exist, group them by type:

```text
week:
total_samples:
hard_failures:
top_failure_type:
files_to_update:
prompt_change_needed:
model_setting_change_needed:
```

Prioritize repeated failures over one-off awkward replies.
