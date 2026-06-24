---
name: data-protocol-audit
description: Audit research data usage against source policy, identity keys, split/leakage constraints, and paper-evidence eligibility. Use when the user asks whether a data pipeline, parser, corpus, split, or retrieval index violates the research data protocol, or when an artifact is about to be cited as paper evidence.
---

# Data Protocol Audit

The data protocol audit runs **before** a data artifact is cited as paper evidence, and **after** any pipeline change that touches sources, splits, or identity keys. Its job is to confirm that every artifact a pipeline produces can trace its lineage back to sources it was allowed to use, on an identity that holds up, across a split that does not leak — and to name exactly what breaks when it cannot. The audit is a gate: a data artifact that fails it is not paper-evidence-eligible, and downstream claims about it are not writable.

## When to run

The audit runs in two gates, and may be invoked for either:

- **Data artifact gate** — run before a parsed corpus, retrieval index, embedding table, or dataset artifact becomes citable. Checks source policy, identity protocol, split/leakage, and paper-evidence eligibility. This is the default; the process steps below assume it.
- **Experiment protocol gate** — run before an experiment design is implemented, to check whether the proposed source/split/key/metric protocol can support the target claim (baseline sufficiency, ablation presence, reproducibility hooks). It reads the same red lines but against a planned protocol, not a produced artifact.

- The user asks whether a pipeline, parser, corpus, split, or retrieval index "is allowed" or "violates the protocol".
- A data artifact is about to be cited as paper evidence in a write-up.
- A pipeline change touches sources, the train/test split, or any identity key.
- A new source is being folded into an existing corpus.
- A retrieval index, embedding table, or evaluation harness is rebuilt and the user wants to know what claims it can still back.

## Process

1. **Identify sources and their partition.** List every source the pipeline reads. Classify each as one of: `canonical` (full use, paper-evidence-eligible by policy), `metadata-only` (labels, tags, or descriptors only — never flows into a training partition), `bridge-lookup` (used only to join two identities through a verified bridge, never as content), or `provenance-only` (recorded for audit lineage, never consumed).
2. **Identify the artifacts the pipeline produces.** Enumerate training partitions, evaluation splits, embedding/index tables, parsed corpora, and any figure or table destined for the write-up. Each artifact is what later steps check.
3. **Check source policy.** For each source, read its `allowed_use`, `forbidden_use`, and `paper_evidence_eligible` fields. Flag any source whose policy forbids the use the pipeline is putting it to.
4. **Check the identity protocol.** Confirm the identity keys in play — `sample_key` (one physical sample), `structure_key` (a structural identifier), `label_key` (the ground-truth label), and any `metadata-only` keys. Flag any place a structural identifier is asserted as a unique identity without a verified bridge, or where a metadata-only key is used as if it were a `sample_key`.
5. **Check the split/leakage protocol.** Confirm the train/test split is keyed by the identity that prevents leakage (typically the physical `sample_key`, not a structural or metadata key that can repeat across partitions). Flag any partition boundary that a single physical sample or its near-duplicates can cross.
6. **Check paper-claim eligibility.** Trace each claim-critical artifact back to its sources. If any forbidden or unresolved-license source flows into it, the artifact is not paper-evidence-eligible and every downstream claim is blocked.
7. **Emit findings with severity.** Produce the verdict, the findings table, and the required-tests list per the Output section below.

## Built-in blockers

These are generic, project-agnostic violations that are always blockers regardless of the research question:

- A **metadata-only** source flows into a training partition.
- A **bridge-lookup** source is consumed as content rather than used only to join identities.
- A **structural identifier** is asserted as a unique identity without a verified bridge.
- A **metadata-only** key is used in place of the `sample_key` for partitioning or deduplication.
- The **train/test split** is keyed by an identity that allows the same physical sample (or a near-duplicate of it) to appear in more than one partition.
- **Runtime or debug output** (logs, scratch files, ad-hoc notebook cells) is cited as paper evidence.
- An **unresolved-license** source is cited as paper evidence.
- A **provenance-only** source is consumed in any artifact that reaches a claim.
- A claim-critical artifact's lineage cannot be traced back to its sources end to end.

## Output

### Verdict

One of:

- **proceed** — no blockers; all claim-critical artifacts are paper-evidence-eligible.
- **revise** — fixable violations exist; list them and the repair before re-running.
- **block** — an unfixable violation exists (e.g., a forbidden source already baked into a published artifact); no downstream claim may proceed until the source of truth is corrected.

### Findings

| Severity | Artifact | Violation | Evidence | Repair |
|----------|----------|-----------|----------|--------|
| blocker  | `<training partition>` | metadata-only source flowed into training | `<source path>` partitioned as `metadata-only` | drop the source from the partition; re-derive |
| major    | `<eval split>` | split keyed by structural identity | split groups on `<structure_key>`, not `<sample_key>` | re-key the split on the physical sample identity |
| minor    | `<parsed corpus>` | unresolved-license source present | `<source path>` has no `paper_evidence_eligible` flag | resolve the license before any cite, or exclude |

Severity scale: **blocker** (stops all downstream claims), **major** (must fix before this artifact is citable), **minor** (fix or document the caveat).

### Required tests

A bullet list of test names that should exist to stop each blocker from regressing. Generic examples, phrased so they read as test names:

- `test_metadata_only_source_absent_from_training_partition`
- `test_bridge_lookup_source_not_consumed_as_content`
- `test_split_keyed_by_physical_sample_identity`
- `test_no_sample_crosses_train_test_boundary`
- `test_cited_artifact_has_paper_evidence_eligible_source`

### Claim impact

The verdict's effect on the claims that depend on this artifact, so the audit connects to the claim matrix rather than stopping at the artifact:

- **Active profile** — copied from the task's Active Profile Block.
- **Target claim IDs** — the claims this artifact's verdict affects (from the claim matrix).
- **Claim impact** — `allowed` / `forbidden` / `deferred`, one line on the boundary this verdict draws. Example: "C-001 allowed under `course_paper` if the artifact stays preliminary; C-002 blocked under `publishable_paper` until the scaffold split and stronger baselines exist."

## Composition

This skill composes with `/artifact-driven-tdd` — whose Research Data Mode produces the `allowed_use` / `forbidden_use` / `paper_evidence_eligible` source-policy fields this audit reads — and with `/result-claim-audit`, which consumes this audit's verdict before allowing any claim to be written. A blocked verdict here blocks every downstream claim there.
