## Active Profile Block

Active profile: publishable_paper
Profile source: docs/research_profiles/PROFILES.md
Artifact registry: docs/research_profiles/artifact_registry.md
Task type: writing
Allowed input roots:
  - runs/publishable_paper/
Allowed output roots:
  - paper/sections/
Forbidden output roots:
  - runs/course_paper/
Allowed claims:
  - evidence-linked, leakage-audited results
Forbidden claims:
  - cross-profile promotion without audit
Target claim IDs:
  - C02
Required audits:
  - /result-claim-audit
  - /artifact-promotion-audit
Human understanding gate: not_required
Completion artifact:
  - paper/sections/results.md
