---
name: result-claim-audit
description: Convert experimental results into a claim matrix that separates supported, weak, and forbidden claims, with paper-safe wording for each. Use when results exist and the user wants to write them up, or when a draft paper/report makes claims that need to be checked against what the evidence actually shows.
---

# Result Claim Audit

This audit sits between "results exist" and "claims get written." Its job is to stop a metric from quietly becoming a claim. Every claim that will appear in the write-up must first be decomposed into the data artifact and the named test that produced it, classified as supported, weak, or forbidden, and — if forbidden — rewritten in paper-safe wording. The output is a claim matrix: the single source of truth for what the evidence permits the write-up to say.

## When to run

- Results exist and the user is about to write them up.
- A draft paper, report, or README already makes claims that need checking against what the evidence shows.
- A reviewer or collaborator asked "can we actually claim this?"
- A metric moved and the user wants to know what the new number licenses them to say.

## Inputs

- **Metrics table** — the raw numbers, verbatim, with the split and test named per row.
- **Figures and plots** — the visual evidence, each tied to the data artifact and test behind it.
- **Audit summary** — from `/artifact-driven-tdd`, naming what was read, generated, excluded, and quarantined.
- **Experiment spec** — what was run, on what split, against what baseline.
- **Existing claim matrix** — if one already lives in the repo, read it first and amend rather than rewrite.
- **Data-protocol verdict** — from `/data-protocol-audit`; a blocked protocol blocks every claim downstream.
- **Active Profile Block** — the task's declared profile, source path, and target claim IDs. A claim is audited against its profile's claim discipline; the same result may be `supported` under one profile and `forbidden` under another, so the `Profile` column is graded per row.
- **Artifact registry** — the row for each backing artifact, for its Source partition, Claim support level, and eligibility columns.
- **Promotion audit verdict** — from `/artifact-promotion-audit`, if the backing artifact crosses profiles. A `do_not_promote` verdict forbids any claim that depends on the promotion.

## Process

1. **Enumerate observed results verbatim.** List each metric, figure, and table exactly as produced — no interpretation, no rounding, no extrapolation. Note the data artifact and the named test behind each.
2. **For each result, ask "what can we claim?"** Write the strongest claim the result alone supports, then write the claim the write-up actually wants to make. The gap between the two is the audit's working material.
3. **Classify each claim** as `supported` (the named test on the stated split directly backs it), `weak` (the test backs a narrower version, or a confound is unaddressed), or `forbidden` (no test backs it, the wrong split was used, or the backing artifact failed the data protocol).
4. **For each forbidden claim, write a one-line paper-safe replacement.** This is the wording the write-up may use instead.
5. **List alternative explanations** for each weak claim — rival accounts the evidence does not rule out.
6. **List additional experiments** that would upgrade a weak claim to supported, each phrased as a concrete test.
7. **Assemble the claim matrix** in the output format below, persisting it as a file using [CLAIM-MATRIX-FORMAT.md](./CLAIM-MATRIX-FORMAT.md) if the user wants to keep it.

## Output

### Observed results

Each row: the metric/figure, its value, the backing data artifact path, and the named test that produced it (or a note that one is missing).

### Supported claims

Each claim cites its backing data artifact path and the named test that backs it.

### Weak claims

Each claim cites its backing artifact and test, plus the confound or narrow scope that keeps it from being supported.

### Forbidden claims

Each claim notes which test or split is missing, or which protocol violation blocks it, plus the paper-safe replacement.

### Alternative explanations

For each weak claim: the rival accounts the current evidence cannot rule out.

### Required additional experiments

For each weak claim: the concrete test that, if run and passed, would upgrade it to supported.

### Paper-safe wording

For each forbidden (and optionally weak) claim: the one-line replacement the write-up may use.

### Registry updates

For each claim whose backing artifact's status changed: the artifact_registry row to add or update (Claim support level, Last audit, Requires promotion audit) and the Claim IDs affected. The audit's result does not stay in the chat — it lands in the registry so other skills read it.

### Decision-map updates

For each `weak` or `forbidden` claim: the ticket to add or re-open — an Experiment ticket for the missing test, or a `/artifact-promotion-audit` ticket for a promotion-blocked claim — with its Target claims and Profile filled.

## Anti-pattern

Do not let a metric become a claim without naming the test that produced it and the split it ran on. A retrieval metric computed on a smoke split is not a system-quality claim; an accuracy number from an evaluation partition whose source policy failed the data protocol is not a claim at all. If the named test or the backing data artifact is absent, the claim is forbidden by default, not weak.

## Composition

This skill consumes `/data-protocol-audit`'s verdict — a blocked data protocol blocks every claim downstream, and a revised protocol forces a re-audit of every claim whose backing artifact it touched. It feeds `/research-decision-map`'s Analysis and Writing ticket types: weak claims become Analysis tickets (the additional experiments that would upgrade them), and supported claims become the Writing tickets that turn the matrix into prose.
