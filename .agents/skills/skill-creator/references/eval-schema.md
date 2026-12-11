# Eval Schema (Harness-Agnostic & Model-Matrix)

Use these JSON schemas when testing skill trigger accuracy and task execution across OpenCode, Pi, and DeepSeek Harness with open-source models.

## 1. Trigger Eval Set (`evals/trigger_evals.json`)

Tests whether a skill's `description` activates on intended queries and stays silent on near-miss queries. Include at least 5 positive (`should_trigger: true`) and 5 near-miss negative (`should_trigger: false`) prompts.

```json
{
  "skill_name": "my-skill",
  "models": [
    { "harness": "pi", "provider": "deepseek", "model": "deepseek-chat" },
    { "harness": "opencode", "provider": "openrouter", "model": "qwen/qwen3-coder" }
  ],
  "cases": [
    {
      "id": "pos-01",
      "query": "Concrete realistic user prompt that SHOULD load this skill",
      "should_trigger": true,
      "notes": "Core use case"
    },
    {
      "id": "neg-01",
      "query": "Near-miss prompt sharing keywords that should NOT load this skill",
      "should_trigger": false,
      "notes": "Tests Do NOT use when boundary"
    }
  ]
}
```

### Trigger Detection by Harness
- **Pi (`--mode json`)**: Inspect the JSONL event stream for a `read` tool call targeting `.../<skill_name>/SKILL.md`.
- **OpenCode (`opencode run`)**: Inspect tool-call logs / output for a `skill` tool invocation with `name == <skill_name>`.
- **DeepSeek Harness**: Inspect session trace for `tool-skill` load event matching `<skill_name>`.

## 2. Task Eval Set (`evals/task_evals.json`)

Tests end-to-end execution quality once the skill is loaded, using deterministic checks first and an OpenAI-compatible LLM grader only for subjective criteria.

```json
{
  "skill_name": "my-skill",
  "grader": {
    "base_url_env": "OPENAI_BASE_URL",
    "api_key_env": "OPENAI_API_KEY",
    "model": "deepseek-chat"
  },
  "cases": [
    {
      "id": "task-01",
      "prompt": "Realistic multi-step request exercising the skill",
      "setup_files": [],
      "deterministic_checks": [
        { "type": "file_exists", "path": "output.md" },
        { "type": "regex_match", "path": "output.md", "pattern": "^## " },
        { "type": "command_exit_zero", "cmd": "python3 scripts/validate.py output.md" }
      ],
      "rubric_checks": [
        "Does not fabricate metrics when external tools are unavailable",
        "Follows the output schema declared in SKILL.md"
      ]
    }
  ]
}
```

## 3. Target Thresholds Before Shipping

| Metric | Target | Action if Below |
| :--- | :--- | :--- |
| Trigger Precision (negatives ignored) | ≥ 90% | Add explicit near-miss exclusions to `Do NOT use when ...` |
| Trigger Recall (positives loaded) | ≥ 90% | Add concrete verbs, file types, or CLI names to `Use when ...` |
| Deterministic Task Pass Rate | 100% | Move fragile prose instructions into `scripts/` or tighten `STOP` gates |
| Cross-Model Consistency | Pass on ≥ 2 OS model families | Remove model-specific phrasing; shorten `SKILL.md` under 250 lines |
