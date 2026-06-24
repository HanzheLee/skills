---
name: result-claim-audit
description: Convert experimental results into a claim matrix that separates supported, weak, and forbidden claims, with paper-safe wording for each. Use when results exist and the user wants to write them up, or when a draft paper/report makes claims that need to be checked against what the evidence actually shows.
---

# Result Claim Audit

This audit sits between "results exist" and "claims get written." Its job is to stop a metric from quietly becoming a claim. Every claim that will appear in the write-up must first be decomposed into the data artifact and the named test that produced it, classified as supported, weak, or forbidden, and — if forbidden — rewritten in paper-safe wording. The output is a claim matrix: the single source of truth for what the evidence permits the write-up to say.

## Contract

Purpose:
  Convert results into profile-aware claim status and paper-safe wording.

Inputs:
  - Active Profile Block
  - metrics table / figures / audit summary
  - existing claim matrix
  - data-protocol verdict

Outputs:
  - updated claim matrix (CLAIM-MATRIX-FORMAT.md)
  - supported / weak / forbidden claims
  - paper-safe wording
  - required repair tickets (registry + decision-map updates)

Preconditions:
  - active_profile is known
  - backing artifacts are named
  - data-protocol verdict is available or explicitly unknown

Postconditions:
  - every claim has Profile, Severity, Backing artifact, Backing test, Evidence level
  - every forbidden claim has safe wording

Stop conditions:
  - active_profile missing
  - backing artifact missing for a factual claim

Forbidden:
  - metric becomes claim without named test
  - blocked data artifact supports claim

Composition:
  - consumes /data-protocol-audit verdict, /artifact-promotion-audit verdict
  - feeds /research-decision-map (weak → Analysis tickets; supported → Writing tickets)

## Process

1. **Enumerate observed results verbatim.** List each metric, figure, and table exactly as produced — no interpretation, no rounding, no extrapolation. Note the data artifact and the named test behind each.
2. **For each result, ask "what can we claim?"** Write the strongest claim the result alone supports, then write the claim the write-up actually wants to make. The gap between the two is the audit's working material.
3. **Classify each claim** as `supported` (the named test on the stated split directly backs it), `weak` (the test backs a narrower version, or a confound is unaddressed), or `forbidden` (no test backs it, the wrong split was used, or the backing artifact failed the data protocol).
4. **For each forbidden claim, write a one-line paper-safe replacement.** This is the wording the write-up may use instead.
5. **List alternative explanations** for each weak claim — rival accounts the evidence does not rule out.
6. **List additional experiments** that would upgrade a weak claim to supported, each phrased as a concrete test.
7. **Assemble the claim matrix** per [CLAIM-MATRIX-FORMAT.md](./CLAIM-MATRIX-FORMAT.md), persisting it as a file if the user wants to keep it. For each claim whose backing artifact's status changed, add the `artifact_registry` row update and the decision-map ticket (Experiment for a missing test, `/artifact-promotion-audit` for a promotion-blocked claim), so the audit's result lands in the registry and the map rather than staying in the chat.
