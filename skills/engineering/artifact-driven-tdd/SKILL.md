---
name: artifact-driven-tdd
description: Test-first development where the first goal is human understanding of an artifact's input/output contract. Use when building data pipelines, parsers, indexers, or schema-shaped systems, or when the user says "artifact-driven", "contract test", or "understand the data first".
---

# Artifact-Driven TDD

## Philosophy

The first goal is **human understanding**, not code quality. You are building a system whose correctness depends on the shape of an artifact — a parsed file, an indexed dataset, a transformed table. Before any of that is worth writing, the input/output contract has to be legible to a person.

Tests here do double duty: they verify behaviour *and* they emit readable samples (small tables, short JSON) that make the contract concrete. A good test in this mode reads like a worked example of the contract. It runs on tiny fixtures so a human can eyeball every row.

## Workflow

1. **Write a human-readable test on small fixtures.** 5–10 rows, hand-picked to surface the interesting cases. The assertions are secondary; the samples the test produces are primary.
2. **Run it to emit readable tables/JSON.** Read what comes out. This is where understanding happens — the output reveals what the contract actually is.
3. **Write the formal parser/indexer from the now-understood contract.** Now you know exactly what each field means, what's required, what gets rejected.
4. **Run the full dataset only after the contract is agreed.** Scaling up before the contract is settled just produces a large pile of wrong output.

## Test categories

- **Contract tests** — validate invariants and red lines. Generic examples: a primary-key column must be unique and non-null; a required field may not be empty; two columns marked mutually exclusive can't both be set.
- **Parser tests** — validate small-file parsing on hand-picked inputs (a 10-line fixture covering comments, blanks, quoted fields — whatever the format throws at you).
- **Artifact tests** — validate the output schema: every required field is present, types are right, relationships between rows hold.
- **Visual/notebook tests** — render the behaviour as a table or chart so a human can see what the system does, not just assert it.

## Anti-pattern: scaling before the contract is agreed

**Do not point the pipeline at the full dataset before the contract is settled.** This is horizontal slicing under another name — you're committing to a parser shape before you understand the data. The fix is the same as in `/tdd`: one vertical slice (one small fixture → one assertion → one understood row) at a time. Run the full dataset only once the small fixtures all pass and a human has read the samples.

## Three-Piece Delivery

When a stage produces a data artifact, deliver three things together — not just the code:

1. **Tests** — contract, parser, artifact, and visual, per the categories above.
2. **Explanatory notebook** — shows the raw samples, the intermediate tables, and any policy/flag columns. A human reading it should be able to reconstruct what the stage does without reading the implementation.
3. **Audit summary** (a short markdown doc) — answers: what raw files were read, what artifacts were generated, which rows were excluded or quarantined (and why), and which tests exist to prevent the critical errors.

The audit summary is the human's control surface over a stage they can't hold in their head. If a stage isn't worth an audit summary, it probably isn't worth treating as artifact-driven.

## Research Data Mode

When the artifact supports a research claim (a paper, a report, a thesis chapter), the three pieces above are necessary but not sufficient. Add four research-specific outputs:

1. **Claim impact** — `allowed | forbidden | deferred`. State explicitly whether this artifact may be cited as paper evidence, and if `forbidden`, one line on what it must NOT be cited to support.
2. **Source policy** — for every source the stage reads, record `allowed_use`, `forbidden_use`, and `paper_evidence_eligible`. A source that is allowed for pipeline plumbing but not for paper claims must be marked as such.
3. **Forbidden-use checks** — tests that fail loudly if a forbidden source flows into a paper-critical artifact, or if a runtime/debug output is wired into a claim path. These are the regression guards on the claim boundary.
4. **Notebook cell "What this artifact can and cannot support"** — one cell, plain language, naming the strongest claim the artifact allows and the closest-looking claim it forbids. This cell is what `/notebook-audit` reads to issue its verdict.

These do not replace the audit summary — they extend it. The audit summary still answers what was read, what was produced, and what was excluded; the research outputs add the claim boundary on top.
