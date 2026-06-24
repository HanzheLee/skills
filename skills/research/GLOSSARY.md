# Research Bucket Glossary

Canonical terms for the research bucket. Local to this bucket — the repo's top-level `CONTEXT.md` stays for stable domain terms only. Skills in this bucket use these terms in preference to the _Avoid_ alternatives.

## Language

**Research question**:
The open question a ticket exists to resolve. Phrased sharply enough that a stranger could tell when it's answered.

**Claim**:
A statement the write-up will make, backed by a data artifact and a named test. Classified as supported, weak, or forbidden.
_Avoid_: result, finding (when used loosely to mean "a thing we can say").

**Evidence**:
A source or artifact that backs a Claim. Evidence is not the same as data — data becomes Evidence only when it is direct enough and eligible.
_Avoid_: data, output (when used to imply support).

**Data artifact**:
A parsed, indexed, or transformed dataset produced by a pipeline stage. Always qualified as "data artifact" in this bucket to avoid collision with `artifact-driven-tdd`'s software sense.
_Avoid_: bare artifact.

**Notebook**:
An explanatory document (Jupyter, Observable, or similar) that shows a human reader what a stage reads, produces, and excludes. A comprehension surface, not a code dump.

**Audit**:
A structured review that emits a verdict and findings. Used for data-protocol, result-claim, and notebook reviews.
_Avoid_: check, review (which collide with `/review`).

**Source partition**:
The policy class a source belongs to: `canonical`, `metadata-only`, `bridge-lookup`, or `provenance-only`. Determines where the source may flow.
_Avoid_: split (which means train/test partitioning), train/test.

**Paper-evidence eligibility**:
Whether a data artifact may be cited as evidence in a paper, report, or thesis. Distinct from whether the source may be used at all — a source can be allowed for pipeline plumbing but not paper-evidence-eligible.

**Claim impact**:
The field on a decision-map ticket stating whether resolving it may be cited as paper evidence: `allowed`, `forbidden`, or `deferred`. The red line the write-up must not cross.

**Output profile**:
The deliverable shape a task serves — `shared_foundation`, `course_paper`, `publishable_paper`, `demo_or_tool`, or `exploration`. One project may have several simultaneously, drawing on the same code and data. Determines which artifact roots may be written, which claims may be made, and what evidence level is acceptable. Established and amended by `/research-output-profiles`.
_Avoid:_ track (informal shorthand only — collides with "work-track" used informally in some ADRs and in `artifact-driven-tdd`), goal, output.

**Active profile**:
The single output profile a specific task is currently serving. Declared in the task's Active Profile Block (see `/research-output-profiles`). A task serves exactly one active profile; the artifacts it produces are scoped to that profile unless promoted.

**Promotion**:
Moving a data artifact from a weaker output profile to a stricter one (e.g. `course_paper` → `publishable_paper`, or `demo_or_tool` → `shared_foundation`). Requires `/artifact-promotion-audit`. Reuse is directional: read-down (a stricter profile consumed by a weaker one) is allowed; write-up (a weaker profile consumed as evidence by a stricter one) requires the audit and may be forbidden outright.

## Relationships

- A **Research question** is resolved by producing **Evidence** and/or a **Data artifact**.
- A **Data artifact** carries a **Paper-evidence eligibility** flag and a **Source partition** per source it reads.
- A **Claim** cites the **Data artifact** and named test that back it; its **Claim impact** is gated by the artifact's eligibility.
- A **Notebook** is the comprehension surface for a **Data artifact**; an **Audit** issues the verdict on whether the notebook or the artifact earns its place.
- An artifact's **Output profile** scopes its reuse; **Promotion** is the audit gate for moving it to a stricter profile. A task's **Active profile** declares which profile its outputs belong to. **Claim impact** gates whether a ticket may be cited at all; the **Output profile** carries the audience and evidence-level granularity — the two compose, they do not inflate each other's enums.
