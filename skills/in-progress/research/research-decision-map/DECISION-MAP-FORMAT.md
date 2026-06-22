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
- **Update downstream tickets when upstream resolves.** If a `forbidden` Claim becomes `allowed` because a missing test was added, propagate the change.
