# Doddle Core (kernel)

Domain-neutral execution substrate for DoddleOS graph blueprints. No marketing concepts live here.

## Layers

```
doddle-core/            Layer 0 — kernel (this pack)
├── spec/               Blueprint schema, skill template, tool namespace, harness specs
├── .claude/skills/     Kernel-level meta skills (skill-creator: build/validate/evaluate skills)
├── registry/           Integrations + CLI registry + harness registry + pack index
│                       (23 peer packs; harnesses.json = every host's skill/command
│                        paths + MCP transports, verified against vendor docs)
└── scripts/            Discovery-based validator (no hardcoded packs)

<pack>/                 23 independent OS packs, incl. doddle-marketing-skills/
                        (71 skills, doddle.marketing.*) + doddle-ux-skills/
                        (1 skill, doddle.ux.*) + doddle-gtm-skills/
                        (32 skills, doddle.gtm.*) + doddle-devops-skills
                        (10 skills, doddle.devops.*) + wordpress-agent-skills/
                        (20 skills, doddle.wordpress.*) + doddle-revops-skills/
                        (12 skills, doddle.revops.*) + doddle-seo-geo-skills/
                        (32 skills, doddle.seo.*) + 17 other domain/vertical packs.
                        Each pack ships own skills + bundled agents. No
                        cross-pack install deps; binding via blueprint `call`.
```

## Rules

1. Kernel never imports domain packs. Packs bind kernel tool IDs.
2. New pack = new top-level `<pack>/` dir containing `.claude/skills/`. No validator/spec edit needed (discovery).
3. Shared mechanics graduate to kernel `spec/` only if ≥2 domains use them.
4. All 22 packs are peers. Agents resolve pack-local first (`<pack>/.claude/agents/`).
   Cross-pack skill binding only via blueprint `call` nodes (`type: call`,
   `ref: doddle.<domain>.<skill>`); `call` refs must be known skill ids.

## Validate

```bash
python3 doddle-core/scripts/validate.py   # 0 errors target
```
