# Doddle UX OS

> UX/UI audit, interaction design, accessibility, usability testing, design QA and developer handoff skills for DoddleOS.

Independent OS pack for [DoddleOS](https://github.com/DoddleHQ/DoddleOS). Installs and runs standalone; cross-pack references are advisory and degrade gracefully when another pack is absent.

## Skills Included

| Skill | Purpose | Command style |
|-------|---------|---------------|
| `ux-design` | UX/UI audits, AI-slop treatment, optional static detector, task flows, IA, wireframes, states, accessibility, responsive/touch, usability tests, design QA and handoff specs | `/ux:design` or natural language |

## What `ux-design` Covers

- Evidence-based UX/heuristic review
- AI-generated/template-looking UI tells and treatment workflow
- Optional pinned `unslop-anything` detector adapter with normalized findings
- Project UX chart, waivers, visit history and follow-up comparison
- User flows and information architecture
- Wireframes and interaction/state specifications
- Forms, validation, errors, loading, empty and success states
- WCAG-oriented accessibility review
- Responsive, mobile and touch UX
- Visual hierarchy, tokens and design-system drift
- Usability-test planning and synthesis
- Design QA across viewports and edge cases
- Surface playbooks for marketing web, SaaS, ecommerce, mobile and local-service flows

## Boundaries

`ux-design` is not a replacement for:

- `page-cro` for conversion copy, CTAs and A/B-test strategy;
- `form-cro` for form-completion optimization;
- `signup-flow-cro` and `onboarding-cro` for activation funnels;
- `creative-direction` for campaign art direction;
- `seo-technical` for crawlability, Core Web Vitals diagnostics and technical SEO;
- ecommerce skills for commerce conversion strategy.

It also does not claim browser, screen-reader, contrast, or usability-test results unless those checks were run or supplied as evidence.

## Installation

Manual:

```bash
cp -r doddle-ux-skills/.claude/skills/* your-project/.claude/skills/
cp -r doddle-ux-skills/.claude/agents/* your-project/.claude/agents/
```

For Codex/Gemini/Antigravity-style `.agents/skills/` layouts, copy the skill directory into `.agents/skills/`.

## Validation

From the DoddleOS `Skills/` root:

```bash
python3 .claude/skills/skill-creator/scripts/validate_skill.py \
  doddle-ux-skills/.claude/skills/ux-design --doddle

python3 doddle-core/scripts/validate.py --strict

python3 -m unittest discover \
  -s doddle-ux-skills/.claude/skills/ux-design/scripts/tests -v
```

## License

MIT License. See [LICENSE](LICENSE).
