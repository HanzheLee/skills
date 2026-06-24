## Active Profile Block

Active profile: course_paper
Profile source: docs/research_profiles/PROFILES.md
Artifact registry: docs/research_profiles/artifact_registry.md
Task type: experiment
Allowed input roots:
  - data/raw/
Allowed output roots:
  - runs/course_paper/
Forbidden output roots:
  - runs/publishable_paper/
Allowed claims:
  - preliminary performance on the smoke split
Forbidden claims:
  - full-benchmark superiority
Target claim IDs:
  - C01
Required audits:
  - /data-protocol-audit
  - /result-claim-audit
Human understanding gate: required
Completion artifact:
  - runs/course_paper/eval_smoke.json
