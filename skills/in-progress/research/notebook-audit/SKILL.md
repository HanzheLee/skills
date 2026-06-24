---
name: notebook-audit
description: Review an explanatory notebook for whether it actually lets a human understand and govern a data-processing stage. Use when a parser, indexer, or pipeline stage ships a notebook as part of Three-Piece Delivery, or when the user suspects a notebook has become code-shaped rather than comprehension-shaped.
---

# Notebook Audit

This audit checks whether a notebook is a comprehension surface or just a code dump. It exists because `/artifact-driven-tdd`'s Three-Piece Delivery requires an explanatory notebook that a human can reconstruct the stage from — this skill is the quality gate for that requirement. A notebook that passes this audit lets a reviewer govern the stage (decide what it should do, catch when it drifts) without reading the implementation.

## When to run

- A stage ships a notebook as part of Three-Piece Delivery and you want to confirm it earns its place.
- The user suspects a notebook has drifted into code-shaped form (cells of transformations with no readable samples).
- Before claiming a Data artifact supports a research Claim — the notebook is where Paper-evidence eligibility of the artifact gets stated.

## The checklist

Run each item as a yes/no question against the notebook. A "no" is a gap to report.

- Does it show **raw samples** — the actual input rows, not a description of them?
- Does it show **parsed intermediate tables** — the output of each transform step, not just the final frame?
- Does it show **processed artifact rows** — the final shape of the Data artifact?
- Does it show **policy and flag columns** — quarantine reasons, eligibility flags, partition labels, anything that decides a row's fate?
- Does it show **excluded and quarantine rows**, with the reason each was set aside?
- Does it explain **why each interesting row passes or fails** — a walkthrough, not just a filtered table?
- Does it **link to the tests** that assert the contract (contract, parser, artifact tests)?
- Does it state **what the artifact can and cannot support** as a research Claim?

## Human comprehension test

After reading the notebook — without opening the implementation — the user should be able to answer all five:

1. **What did this stage read?** (input sources and their shape)
2. **What did it produce?** (the Data artifact and its columns)
3. **What rows were excluded, and why?** (quarantine reasons, eligibility failures)
4. **What Claim can this artifact support?** (the legitimate research use)
5. **What Claim is forbidden?** (the over-reach this artifact does not license)

If the user cannot answer all five, the notebook fails. Capture which question broke.

## Blocking rule

If the notebook fails the Human comprehension test — any of the five questions unanswerable — the stage is **not complete**. Do not proceed to the next data-processing or experiment stage, and do not write a claim against this artifact until the notebook passes. A `fail` or `revise` verdict blocks downstream work; it is not a footnote to carry forward.

## Profile rule

The notebook must show, for its artifact: `active_profile`, `producer_profile`, the intended consumer profiles, and `claim_support_level` — copied verbatim from the task's Active Profile Block and the artifact registry row. A notebook that omits which profile the artifact serves cannot be audited for the right claim discipline.

## Output

### Verdict
One of: **pass** / **revise** / **fail**. Pass only if every checklist item is yes and all five comprehension questions are answerable.

### Missing cells
Bulleted list of checklist items that are absent (e.g. "no excluded-rows cell", "no test links").

### Confusing tables
Bulleted, each naming the cell or table that needs sharpening and why (e.g. "the intermediate table after step 2 has no column labels — a reviewer can't tell which column is the flag").

### Required additions
Bulleted, concrete cells to add (e.g. "add a cell showing quarantined rows with their reason column").

### Comprehension-test results
The user's answers to the five questions, or "unable to answer" per question with a one-line note on what was missing.

## Anti-pattern

A notebook that only shows `df.head()` and a metrics cell is a code dump, not a comprehension surface. It answers none of the five questions and gives the reviewer no lever to govern the stage. The fix is not more code — it is to add the policy/flag columns and the excluded-rows walkthrough, and to state the artifact's Claim eligibility explicitly.

## Composition

Composes with `/artifact-driven-tdd`, whose Research Data Mode adds the "What this artifact can and cannot support" notebook cell this audit checks. Findings feed `/research-decision-map`'s Review ticket type: a notebook that fails this audit is a Review item against the stage, not a silent defect.
