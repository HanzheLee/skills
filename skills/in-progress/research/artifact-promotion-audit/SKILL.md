---
name: artifact-promotion-audit
description: Judge whether a data artifact may move from a weaker output profile (course_paper, demo_or_tool, exploration) to a stricter one (publishable_paper, shared_foundation). Use when an agent is about to reuse a course-paper or runtime artifact as paper evidence, or when a user asks whether a result can go into the formal write-up.
---

# Artifact Promotion Audit

This audit sits between "an artifact exists in one output profile" and "it gets cited inside another." Its job is to stop a course-paper result from quietly becoming a publishable-paper claim, or a runtime demo output from becoming paper evidence. Every cross-profile reuse as evidence must first be decomposed into the artifact, its source profile, its target profile, and the gap between what the artifact actually shows and what the stricter profile requires. The output is a verdict — the single source of truth for whether the promotion may proceed, and if not, what would have to change.

## Contract

Purpose:
  Judge whether a data artifact may move from a weaker output profile (`course_paper`, `demo_or_tool`, `exploration`) to a stricter one (`publishable_paper`, `shared_foundation`).

Inputs:
  - Active Profile Block
  - the artifact + its producer profile (registry row, or `/research-output-profiles`)
  - source and target profiles — `Claim discipline`, `Forbidden claims`, `Required outputs`
  - data-protocol verdict (block = hard refusal)
  - existing claim matrix
  - artifact registry row (eligibility columns, `Requires promotion audit`)

Outputs:
  - verdict: `do_not_promote` | `promote_after_reaudit` | `promote_as_background_only` | `promote_as_evidence` (PROMOTION-VERDICT-FORMAT.md)
  - reasons (which check drove the verdict), required repairs (ordered gates)
  - registry row update (`Claim support level`, `Last audit`, `Requires promotion audit`)

Preconditions:
  - active_profile known; source and target profiles confirmed
  - the transition is not a forbidden one in `/research-output-profiles`'s PROMOTION-RULES.md
  - data-protocol verdict available (run `/data-protocol-audit` first if not)

Postconditions:
  - every promotion gated; `do_not_promote` retires the dependent claim
  - registry row updated for `promote_as_evidence` / `promote_as_background_only`

Stop conditions:
  - registry row missing and no producer profile identifiable
  - data-protocol verdict missing
  - profile change unconfirmed

Forbidden:
  - metadata-only source in the artifact when the target is a paper profile
  - bridge-lookup source consumed as content
  - runtime/debug output as the artifact under `publishable_paper`
  - data-protocol verdict of `block` on the artifact
  - `exploration` artifact with no eligible stricter-profile re-run
  - a hard refusal cannot be repaired — only regenerating the artifact under the target profile from eligible sources recovers it

Composition:
  - reads PROMOTION-RULES from /research-output-profiles
  - consumes /data-protocol-audit verdict
  - feeds /research-decision-map (`promote_after_reaudit` → new Experiment ticket; `do_not_promote` → retire claim) and /result-claim-audit

## Process

1. **Read the direction.** Confirm source and target profiles, and that the transition is not on the forbidden list in `/research-output-profiles`'s PROMOTION-RULES.md. If it is a hard refusal, emit the `do_not_promote` verdict with the refusal reason and stop.
2. **Check the data protocol.** If `/data-protocol-audit` has not run on the artifact, run it. A `block` verdict is a hard refusal; a `revise` verdict must be resolved before promotion.
3. **Check the dataset split.** Confirm the split the artifact was produced on is acceptable for the target profile. A smoke split is acceptable for `course_paper`; it is not acceptable for `publishable_paper`. Flag any split-key weakness the data-protocol audit named.
4. **Check baseline sufficiency.** The target profile's `Claim discipline` names what baselines are required. If the artifact was produced without them, the promotion is `promote_as_background_only` at best.
5. **Check source policy cleanliness.** Re-confirm the artifact's **Source partition**. A `metadata-only` or `bridge-lookup` source that the weaker profile tolerated may be forbidden in the stricter one — this is a hard refusal.
6. **Check test reproducibility.** Confirm the tests that back the artifact exist, are named, and would catch a regression. Unnamed or missing tests cap the verdict at `promote_as_background_only`.
7. **Check claim boundary clarity.** Read the artifact's existing claim matrix. A claim that was `weak` or `forbidden` under the source profile does not become `supported` under the target; the target profile is stricter, not more permissive.
8. **Emit the verdict, reasons, and required repairs** per the Contract's Outputs, persisting it with [PROMOTION-VERDICT-FORMAT.md](./PROMOTION-VERDICT-FORMAT.md) if the user wants to keep it. Update the artifact registry row for `promote_as_evidence` / `promote_as_background_only`.
