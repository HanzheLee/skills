# Decision Map Format

## Structure

One markdown file per research effort, git-tracked. The whole file is loaded as context into every session, so it must stay compact. Link out to assets; do not inline them.

```md
# <Research effort name>

<One or two sentences: what the effort is trying to establish, and the shape of the write-up at the end.>

## Tickets

## #1: <Question title>

Blocked by: #<ticket-number>, #<ticket-number>
Type: Literature | Data audit | Method design | Experiment | Analysis | Writing | Review | Learning
Claim impact: allowed | forbidden | deferred
Profile: <output-profile-name> | unspecified
Target claims: <Claim IDs> | none
Profile source: <path> | unspecified
Promotion risk: none | audit_required | forbidden
Human understanding gate: required | not_required
Status: open | in-progress | resolved | blocked

### Question

<the open question, in one or two sentences>

### Required evidence

<what proof is needed to answer — name the artifact, the test, the split, or the number of independent sources>

### Answer

<filled in only after the ticket is resolved — empty until then>

### Artifacts

- ./path/to/evidence-map.md
- ./path/to/claim-matrix.md
```

## Ticket fields

- **Blocked by** — ticket numbers that must resolve before this one can start. Empty for frontier tickets.
- **Type** — one of the eight research ticket types (see the skill's `## Ticket Types` section). Each type names its resolver skill.
- **Claim impact** — `allowed`, `forbidden`, or `deferred`. Set early in bootstrap for paper-claim-critical tickets. When `forbidden`, add one line naming the claim this ticket must NOT be cited to support.
- **Profile** — the output profile this ticket's results will serve (`shared_foundation`, `course_paper`, `publishable_paper`, `demo_or_tool`, `exploration`), or `unspecified` if the project has no Profiles config. A resolver session's Active Profile Block (see `/research-output-profiles`) should match this value; mismatch is a stop-and-ask condition.
- **Target claims** — the Claim IDs (from the claim matrix) this ticket feeds evidence to, or `none`. Not optional for Experiment, Analysis, and Writing tickets: every evidence-producing ticket names the claim it serves.
- **Profile source** — the path to the PROFILES.md defining this ticket's profile, or `unspecified`. Required when Profile is not `unspecified`; a fresh session reopens the exact contract from here. Missing source for a named profile is a stop-and-ask.
- **Promotion risk** — `none` / `audit_required` / `forbidden`: whether reusing this ticket's output as evidence in a stricter profile needs `/artifact-promotion-audit`. `forbidden` if the source or split already rules paper reuse out.
- **Human understanding gate** — `required` for tickets that produce or transform a data artifact (the ticket is not resolved until the user can answer the gate questions); `not_required` for review-only or writing work.
- **Status** — `open` (not started), `in-progress` (being worked), `resolved` (Answer filled, artifacts linked), `blocked` (waiting on an upstream ticket or an external decision).
- **Question** — the open question, phrased sharply enough that a stranger could tell when it's answered.
- **Required evidence** — the proof that would close the ticket. Phrased as a gate, not a wish. Examples: "two D3/D4 sources from `/evidence-map`"; "metric on the held-out split, named test, `/data-protocol-audit` verdict = proceed".
- **Answer** — empty until resolution. One paragraph stating what was found and what it means. Do not duplicate the asset; link to it.
- **Artifacts** — paths to files produced by this ticket (evidence maps, claim matrices, audit summaries, draft sections, notebooks).

## Rules

- **One session per ticket.** If a ticket cannot be resolved in one 100K-token session, split it.
- **Link, don't duplicate.** The map stays compact by pointing at assets, not pasting them.
- **Every Experiment ticket names a Claim impact.** Even if `allowed`, say so explicitly — the field is not optional for Experiment and Analysis tickets.
- **Re-read the whole map before editing in resume mode.** Parallel agents may have moved the frontier while you were away.
- **Every Experiment, Analysis, and Writing ticket names Target claims.** A ticket that produces evidence but names no claim is not finished — either it has no consumer (delete it) or its claim was overlooked (add it).
- **A named profile needs a Profile source.** If `Profile` is not `unspecified`, `Profile source` must point at the defining file; a missing source is a stop-and-ask, not a default.
- **Artifact-reuse tickets update the registry.** If a ticket's output may be consumed by another profile, add or update its row in the artifact registry (see `/research-output-profiles`) before the ticket resolves.
- **A claim-status change updates the claim matrix.** If a ticket's resolution changes a claim's Severity or Evidence level, update the claim matrix — or, if no matrix exists yet, create a `/result-claim-audit` Analysis ticket to produce one.
- **Update downstream tickets when upstream resolves.** If a `forbidden` Claim becomes `allowed` because a missing test was added, propagate the change.
