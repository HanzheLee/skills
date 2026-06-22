# Research

Skills for research-shape work that the engineering buckets do not cover — literature evidence, data-protocol red lines, claim matrices, notebook comprehension, and research-question planning. They exist to force the agent back to concrete artifacts and bounded claims whenever it would otherwise drift into abstract architecture questions the user cannot evaluate.

Not shipped yet. These skills live outside `.claude-plugin/plugin.json` and the top-level README until they stabilize.

## User-invoked

Reachable only when you type them (`disable-model-invocation: true`).

- **[research-decision-map](./research-decision-map/SKILL.md)** — Plan a multi-session research effort as a decision map of investigation tickets, then drive each to a paper-claim-eligible resolution.

## Model-invoked

Model- or user-reachable (rich trigger phrasing so the model can reach for them).

- **[data-protocol-audit](./data-protocol-audit/SKILL.md)** — Audit source policy, identity keys, split/leakage, and paper-evidence eligibility before a data artifact is cited.
- **[result-claim-audit](./result-claim-audit/SKILL.md)** — Convert experimental results into a claim matrix separating supported, weak, and forbidden claims, with paper-safe wording.
- **[notebook-audit](./notebook-audit/SKILL.md)** — Check whether an explanatory notebook lets a human understand and govern a data-processing stage.
- **[evidence-map](./evidence-map/SKILL.md)** — Map papers and reports onto a directness-rated evidence table with citation roles.
