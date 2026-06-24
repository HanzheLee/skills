---
name: artifact-promotion-audit
description: Judge whether a data artifact may move from a weaker output profile (course_paper, demo_or_tool, exploration) to a stricter one (publishable_paper, shared_foundation). Use when an agent is about to reuse a course-paper or runtime artifact as paper evidence, or when a user asks whether a result can go into the formal write-up.
---

# Artifact Promotion Audit

This audit sits between "an artifact exists in one output profile" and "it gets cited inside another." Its job is to stop a course-paper result from quietly becoming a publishable-paper claim, or a runtime demo output from becoming paper evidence. Every cross-profile reuse as evidence must first be decomposed into the artifact, its source profile, its target profile, and the gap between what the artifact actually shows and what the stricter profile requires. The output is a verdict — the single source of truth for whether the promotion may proceed, and if not, what would have to change.

## When to run

- An agent is about to reuse an artifact produced under `course_paper`, `demo_or_tool`, or `exploration` as evidence inside `publishable_paper` or `shared_foundation`.
- A user asks "can this result go into the real paper?" or "can we cite the smoke run?"
- A decision-map ticket's `Profile` field differs from the profile its resolver session wants to claim under.
- The artifact registry marks an artifact `audit-gated` for the target profile.
- A write-up draft cites an artifact whose producer profile is weaker than the write-up's profile.

## Inputs

- **The artifact** — path, plus its producer profile (from the artifact registry, or from `/research-output-profiles` if no registry row exists yet).
- **Source profile** — the output profile that produced the artifact. Read its `Claim discipline` and `Forbidden claims` from the Profiles config.
- **Target profile** — the output profile the reuse would cite it under. Read its `Claim discipline`, `Forbidden claims`, and `Required outputs`.
- **Data-protocol verdict** — from `/data-protocol-audit`; a blocked protocol blocks the promotion regardless of any other consideration.
- **Existing claim matrix** — from `/result-claim-audit`, if one exists for the artifact. Claims already classified `forbidden` there do not become `supported` by being promoted.
- **Artifact registry row** — if one exists, read its eligibility columns and `Requires promotion audit` flag.

## Process

1. **Read the direction.** Confirm source and target profiles, and that the transition is not on the forbidden list in `/research-output-profiles`'s PROMOTION-RULES.md. If it is a hard refusal, emit the `do_not_promote` verdict with the refusal reason and stop.
2. **Check the data protocol.** If `/data-protocol-audit` has not run on the artifact, run it. A `block` verdict is a hard refusal; a `revise` verdict must be resolved before promotion.
3. **Check the dataset split.** Confirm the split the artifact was produced on is acceptable for the target profile. A smoke split is acceptable for `course_paper`; it is not acceptable for `publishable_paper`. Flag any split-key weakness the data-protocol audit named.
4. **Check baseline sufficiency.** The target profile's `Claim discipline` names what baselines are required. If the artifact was produced without them, the promotion is `promote_as_background_only` at best.
5. **Check source policy cleanliness.** Re-confirm the artifact's **Source partition**. A `metadata-only` or `bridge-lookup` source that the weaker profile tolerated may be forbidden in the stricter one — this is a hard refusal.
6. **Check test reproducibility.** Confirm the tests that back the artifact exist, are named, and would catch a regression. Unnamed or missing tests cap the verdict at `promote_as_background_only`.
7. **Check claim boundary clarity.** Read the artifact's existing claim matrix. A claim that was `weak` or `forbidden` under the source profile does not become `supported` under the target; the target profile is stricter, not more permissive.
8. **Emit the verdict, reasons, and required repairs** per the Output section below.

## Hard refusals

These block promotion regardless of any other consideration, and `/artifact-promotion-audit` will not override them. They mirror the hard refusals in `/research-output-profiles`'s PROMOTION-RULES.md and the Source partition red lines in `/data-protocol-audit`:

- A `metadata-only` source flows into the artifact, and the target profile is a paper profile.
- A `bridge-lookup` source is consumed as content rather than used only to join identities.
- Runtime or debug output (logs, scratch files, ad-hoc notebook cells) is the artifact, and the target is `publishable_paper`.
- The data-protocol verdict on the artifact is `block`.
- The artifact's producer profile is `exploration` and no eligible re-run under a stricter profile exists or is planned.

A hard refusal sets verdict = `do_not_promote` with required repairs = "regenerate the artifact under the target profile from eligible sources"; do not suggest minor repairs. The only recovery is producing the artifact under the target profile from the start.

## Output

### Verdict

One of:

- **do_not_promote** — the artifact cannot serve the target profile, and no reasonable repair will change that. Cite nothing from it in the target write-up.
- **promote_after_reaudit** — the artifact is eligible in principle, but a concrete repair is required (re-run on the correct split, add a baseline, resolve a data-protocol `revise`). Re-run this audit after the repair.
- **promote_as_background_only** — the artifact may be referenced as motivation, related work, or illustration, but not as evidence for a claim. The write-up must phrase it as such.
- **promote_as_evidence** — the artifact meets the target profile's discipline and may back a claim, subject to `/result-claim-audit` classifying the specific claim.

### Reasons

For each verdict, name the specific checks that drove it — which step of the process produced the blocker or the green light, and which artifact, split, or source was involved.

### Required repairs

For `promote_after_reaudit` and `promote_as_background_only`: the concrete, ordered list of repairs that would move the artifact to a stronger verdict. Each repair is phrased as a gate, not a wish.

### Artifact registry update

If the verdict is `promote_as_evidence` or `promote_as_background_only`, update the artifact registry row: set `Claim support level` (to `evidence_linked` or `background_only`), `Last audit` (path to this verdict), and `Requires promotion audit` (`no`). If the verdict is `do_not_promote`, set `Requires promotion audit` to `no` and note the claim retired. Name the row and the Claim IDs affected so the registry stays the cross-profile index of record.

Persist the verdict using [PROMOTION-VERDICT-FORMAT.md](./PROMOTION-VERDICT-FORMAT.md) if the user wants to keep it.

## Anti-pattern

Do not let a metric computed under one profile become a claim under another without naming what changed. A retrieval metric on a smoke split is a `course_paper` result; it is not a `publishable_paper` system-quality claim just because the write-up wants one. Promotion is not a wording change — it is a check that the artifact earns the stricter profile's discipline. If the data protocol, the split, the baselines, or the tests are not there, the verdict is `do_not_promote` or `promote_as_background_only`, not `promote_as_evidence`.

## Composition

This skill consumes `/data-protocol-audit`'s verdict (a blocked protocol blocks every promotion) and `/research-output-profiles`'s PROMOTION-RULES.md (the forbidden transitions it will not override). It feeds `/research-decision-map`: a `promote_after_reaudit` verdict becomes a new Experiment ticket under the target profile; a `do_not_promote` verdict retires the claim the promotion was serving. It also feeds `/result-claim-audit`, which classifies the specific claim a `promote_as_evidence` artifact may back.
