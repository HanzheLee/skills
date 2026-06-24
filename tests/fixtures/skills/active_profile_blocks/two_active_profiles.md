## Active Profile Block

Active profile: course_paper, publishable_paper
Profile source: docs/research_profiles/PROFILES.md
Artifact registry: docs/research_profiles/artifact_registry.md
Task type: experiment
Allowed input roots:
  - data/raw/
Allowed output roots:
  - runs/course_paper/
Forbidden output roots:
  - runs/exploration/
Allowed claims:
  - preliminary performance
Forbidden claims:
  - full-benchmark superiority
Target claim IDs:
  - C01
Required audits:
  - /result-claim-audit
Human understanding gate: required
Completion artifact:
  - runs/course_paper/eval_smoke.json
