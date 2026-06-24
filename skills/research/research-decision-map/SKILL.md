---
name: research-decision-map
description: Plan a multi-session research effort as a decision map of investigation tickets, then drive each to a paper-claim-eligible resolution.
disable-model-invocation: true
---

This skill is invoked when a research effort requires more than one agent session to turn into a finished, claim-safe write-up. It creates a stateful decision map in a markdown file, and drives the user through a sequence of tickets to resolve the open questions — each ticket ending in either a Data artifact, an Evidence map, a Claim matrix, or a piece of prose that the write-up can safely use.

## Contract

Purpose:
  Plan a multi-session research effort as a decision map of investigation tickets, then drive each to a paper-claim-eligible resolution.

Inputs:
  - a research effort needing more than one session (bootstrap), or a path to an existing decision map + ticket number (resume)
  - Active Profile Block context

Outputs:
  - a decision-map file of tickets (DECISION-MAP-FORMAT.md); each ticket routed to its resolver and resolved to a claim-safe artifact

Preconditions:
  - research question identified (bootstrap grilling surfaces it)
  - profiles established, or resolvable during bootstrap

Postconditions:
  - every ticket has Type, Status, Profile, and a resolution path
  - the closed loop maintained (data-protocol → artifact → notebook → claim-audit → evidence)

Stop conditions:
  - research question too vague to ticket
  - no active profile and profiles cannot be established
  - a ticket's Profile field mismatches the resolver session's Active Profile Block (stop and ask which is wrong)
  - user declines the map (offer skip → /result-claim-audit gate or /to-prd)

Forbidden:
  - create claims directly (that is /result-claim-audit's job)
  - run experiments inline (route to Experiment tickets → /artifact-driven-tdd)
  - leave a forbidden-claim red line unmarked on the map

Composition:
  - Literature → /evidence-map; Data audit → /data-protocol-audit; Method design → /grilling + /domain-modelling; Experiment → /artifact-driven-tdd; Analysis → /result-claim-audit; Review → /notebook-audit; Learning → /teach
  - reads profiles from /research-output-profiles

## The Decision Map

The decision map is a single compact Markdown file, one per research effort, git-tracked alongside the project. It is the canonical artifact — the **whole map is loaded as context into every session**, so it must stay compact.

Assets created during tickets (evidence maps, claim matrices, audit summaries, draft sections) should be linked to from the map, not duplicated within it.

### Structure

Numbered entries ("tickets"), each its own section keyed by its number:

```markdown
## #1: <Question title>

Blocked by: #<ticket-number>, #<ticket-number>
Type: Literature | Data audit | Method design | Experiment | Analysis | Writing | Review | Learning

### Question

<the open question>

### Required evidence

<what proof is needed to answer — e.g. "two independent D3/D4 sources", "metric on the held-out split, named test, no protocol blocker">

### Answer

<filled post-resolution — empty until then>

### Artifacts

- ./path/to/asset.md

### Claim impact

allowed | forbidden | deferred
<if forbidden: one line on what this ticket must NOT be cited to support>

### Profile

<output-profile-name> | unspecified
<the output profile this ticket's results will serve; a resolver session's Active Profile Block should match it — see `/research-output-profiles`>

### Target claims

<Claim IDs from the claim matrix this ticket feeds, or `none`>

### Profile source

<path to the PROFILES.md defining this profile, or `unspecified`>

### Promotion risk

none | audit_required | forbidden

### Human understanding gate

required | not_required

### Status

open | in-progress | resolved | blocked
```

Each ticket must be sized to one 100K-token agent session. See [DECISION-MAP-FORMAT.md](./DECISION-MAP-FORMAT.md) for the schema verbatim.

The closed loop this bucket exists to enforce:

> decision map locates the open question → `/data-protocol-audit` locks the red lines → `/artifact-driven-tdd` produces the data artifact → `/notebook-audit` confirms the user understands it → `/result-claim-audit` bounds what can be written → `/evidence-map` feeds the write-up.

## Ticket Types

There are eight types of tickets. Each names the skill or artifact that resolves it.

- **Literature** — read papers, reports, and abstracts to map prior work. Asset: an evidence map (run `/evidence-map`).
- **Data audit** — verify source policy, identity keys, splits, and paper-evidence eligibility before an artifact is cited. Asset: `/data-protocol-audit` findings and verdict.
- **Method design** — pick metrics, protocol, identity keys, and baselines. Asset: a method note plus any Decision Cards produced by `/grilling`.
- **Experiment** — run code to produce a data artifact that backs a Claim. Asset: the artifacts and audit summary from `/artifact-driven-tdd` (Research Data Mode).
- **Analysis** — turn results into Claims. Asset: a claim matrix from `/result-claim-audit`.
- **Writing** — draft a section, paragraph, or abstract. Asset: prose that uses paper-safe wording from the claim matrix.
- **Review** — critique a draft, an artifact, or a notebook for a human. Asset: a review note, or a `/notebook-audit` verdict.
- **Learning** — close a knowledge gap blocking other tickets. Asset: a short note, or a `/teach` Research Understanding Check.

## Fog of war

The map is _deliberately_ incomplete beyond the frontier. Your job is to investigate the frontier, and to resolve tickets in order to push the frontier forward. Push back the fog of war, one node at a time.

At some point, the fog of war should have been pushed back far enough that the path to a finished, claim-safe write-up is clear. At that point, no more tickets will be required and the decision map can be considered 'done'.

## Invocation

There are two ways this skill can be invoked: **bootstrap** and **resume**.

### Bootstrap

User invokes with a loose research idea.

1. Run a `/grilling` and `/domain-modelling` session to surface the open decisions. As decisions crystallise, **mark paper-claim-critical tickets with `Claim impact: forbidden` red lines early** — these are the lines the write-up must not cross no matter what later tickets resolve.
2. Write a new decision map — mostly fog, frontier identified, trivially-decidable entries resolved inline.
3. Stop. Map-building is one session's work; do not also resolve tickets.

### Resume

User invokes with a path to an existing map and a ticket number.

1. Load the **whole map** as context.
2. Run a session to resolve the ticket, invoking the resolver skill for its type (see Composition above). If in doubt about direction, use `/grilling` and `/domain-modelling`.
3. Record what the session resolved in the ticket's body (the Answer field).
4. Add newly-discovered tickets (with correct `Blocked by` edges).
5. Stop.

If the decisions made invalidate other parts of the map, update or delete those nodes. If a ticket's resolution changes the `Claim impact` of a downstream ticket (e.g. a forbidden Claim becomes allowed because a missing test was added), update that field in every affected ticket.

## Parallelism

The user may choose to run tickets in parallel, so expect other agents to make changes to the map. Before editing a ticket in resume mode, re-read the whole map to pick up parallel changes.

## Skipping The Decision Map

Many times, the initial grilling will result in no fog of war — the research question is sharp enough, the evidence is in hand, and the write-up is the only remaining work.

In those situations, offer the user the chance to skip the decision map. If they skip it, recommend either writing directly (with `/result-claim-audit` as the claim gate) or using `/to-prd` to schedule a multi-session writing effort.
