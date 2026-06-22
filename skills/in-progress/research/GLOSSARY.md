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

## Relationships

- A **Research question** is resolved by producing **Evidence** and/or a **Data artifact**.
- A **Data artifact** carries a **Paper-evidence eligibility** flag and a **Source partition** per source it reads.
- A **Claim** cites the **Data artifact** and named test that back it; its **Claim impact** is gated by the artifact's eligibility.
- A **Notebook** is the comprehension surface for a **Data artifact**; an **Audit** issues the verdict on whether the notebook or the artifact earns its place.
