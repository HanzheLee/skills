# Research

Skills for research-shape work the engineering buckets do not cover — literature evidence, data-protocol red lines, claim matrices, notebook comprehension, research-question planning, and the output-profile discipline that keeps several deliverable shapes in one project from contaminating each other. They force the agent back to concrete artifacts and bounded claims whenever it would otherwise drift into abstract architecture questions the user cannot evaluate.

Not shipped yet. These skills live outside `.claude-plugin/plugin.json` and the top-level README until they stabilize.

## What this bucket solves

1. Make grilling human-readable: open decisions become Decision Cards and tickets a researcher can actually judge.
2. Keep multiple output profiles — course paper, publishable paper, shared foundation, demo, exploration — from contaminating each other.
3. Turn data, literature, results, and notebooks into auditable research artifacts with explicit claim boundaries.

## Start here

Pick the row that matches your situation. The `Entry` column says whether a human types the name (`user`) or the model reaches for it automatically (`model`).

| If you... | Use | Entry |
|---|---|---|
| are unsure how many deliverable shapes the project serves | `/research-output-profiles` | user |
| know the target but not the next step | `/research-decision-map` | user |
| fear a data artifact or experiment design may cross a red line before you build on it | `/data-protocol-audit` | model |
| have results and do not know what you can claim | `/result-claim-audit` | model |
| want to reuse a course/demo result in the formal write-up | `/artifact-promotion-audit` | model |
| have literature and do not know what it supports | `/evidence-map` | model |
| have a notebook and wonder whether a human can actually understand it | `/notebook-audit` | model |

`data-protocol-audit` is a background red-line gate: it is usually invoked by `/artifact-driven-tdd`, `/result-claim-audit`, and `/artifact-promotion-audit`, not run as a primary planning entry. You can still call it directly when a source/split/key question is the whole point.

## Do not add more skills unless

- the new task cannot be expressed as a decision-map ticket type, **and**
- it cannot be a mode of an existing audit, **and**
- the user would otherwise face more, not less, complexity.

When in doubt, widen an existing skill or add a field — a new skill is the last resort.

## Conventions

Every research skill carries a `## Contract` block as the first section of its `SKILL.md`, right after the intro: **Purpose / Inputs / Outputs / Preconditions / Postconditions / Stop conditions / Forbidden / Composition**. It is the scannable summary of the skill; the body (`## Process`, conceptual sections, and the `*-FORMAT.md` / `*-CHECKLIST.md` files) is the detail. Apply the same block to any new skill added here.

## Skill index

**User-invoked** (reachable only when typed; `disable-model-invocation: true`):

- [research-decision-map](./research-decision-map/SKILL.md)
- [research-output-profiles](./research-output-profiles/SKILL.md)

**Model-invoked** (model- or user-reachable):

- [data-protocol-audit](./data-protocol-audit/SKILL.md)
- [result-claim-audit](./result-claim-audit/SKILL.md)
- [notebook-audit](./notebook-audit/SKILL.md)
- [evidence-map](./evidence-map/SKILL.md)
- [artifact-promotion-audit](./artifact-promotion-audit/SKILL.md)
