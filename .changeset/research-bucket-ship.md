---
"HanzheLee-skills": patch
---

Graduate the research bucket from in-progress to shipped. The seven skills
(research-decision-map, research-output-profiles, data-protocol-audit,
result-claim-audit, notebook-audit, evidence-map, artifact-promotion-audit) move
to `skills/research/` and are now registered in `plugin.json`, the top-level
README, and `SHIPPED_BUCKETS`. The "Not shipped yet" guard in `research/README.md`
is removed, and the `research-decision-map` entry is dropped from the in-progress
README. Two user-invoked skills (`research-decision-map`, `research-output-profiles`)
keep `disable-model-invocation: true`; the five model-invoked audits stay reachable
by description.
