---
name: notebook-audit
description: Review an explanatory notebook for whether it actually lets a human understand and govern a data-processing stage. Use when a parser, indexer, or pipeline stage ships a notebook as part of Three-Piece Delivery, or when the user suspects a notebook has become code-shaped rather than comprehension-shaped.
---

# Notebook Audit

This audit checks whether a notebook is a comprehension surface or just a code dump. It exists because `/artifact-driven-tdd`'s Three-Piece Delivery requires an explanatory notebook that a human can reconstruct the stage from — this skill is the quality gate for that requirement. A notebook that passes this audit lets a reviewer govern the stage (decide what it should do, catch when it drifts) without reading the implementation.

## Contract

Purpose:
  Review an explanatory notebook for whether it actually lets a human understand and govern a data-processing stage — a comprehension surface, not a code dump.

Inputs:
  - the notebook (a Three-Piece Delivery artifact from `/artifact-driven-tdd`)
  - Active Profile Block (human understanding gate: `required` | `not_required`)
  - the artifact's "what it can/cannot support" cell

Outputs:
  - verdict: `pass` | `revise` | `fail` (pass only if every checklist item is yes and all five comprehension questions are answerable)
  - missing cells; confusing tables; required additions (concrete cells to add)
  - comprehension-test results (answers to the five questions, or "unable to answer" per question with a one-line note)
  - checklist in NOTEBOOK-AUDIT-CHECKLIST.md

Preconditions:
  - notebook exists
  - human understanding gate is `required` for the profile
  - backing artifact's "can/cannot support" cell available

Postconditions:
  - every required addition named
  - a `fail` or `revise` verdict blocks downstream data and experiment stages until the notebook passes

Stop conditions:
  - human understanding gate is `not_required` (the audit may be skipped)
  - notebook missing

Forbidden:
  - pass a notebook that fails the human comprehension test
  - treat it as a code-style/lint review — `df.head()` plus a metrics cell is a code dump, not a comprehension surface

Composition:
  - composes with /artifact-driven-tdd (reads its "can/cannot support" cell)
  - feeds /research-decision-map Review tickets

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

## Profile rule

The notebook must show, for its artifact: `active_profile`, `producer_profile`, the intended consumer profiles, and `claim_support_level` — copied verbatim from the task's Active Profile Block and the artifact registry row. A notebook that omits which profile the artifact serves cannot be audited for the right claim discipline.
