---
name: data-protocol-audit
description: Audit research data usage against source policy, identity keys, split/leakage constraints, and paper-evidence eligibility. Use when the user asks whether a data pipeline, parser, corpus, split, or retrieval index violates the research data protocol, or when an artifact is about to be cited as paper evidence.
---

# Data Protocol Audit

The data protocol audit runs **before** a data artifact is cited as paper evidence, and **after** any pipeline change that touches sources, splits, or identity keys. Its job is to confirm that every artifact a pipeline produces can trace its lineage back to sources it was allowed to use, on an identity that holds up, across a split that does not leak — and to name exactly what breaks when it cannot. The audit is a gate: a data artifact that fails it is not paper-evidence-eligible, and downstream claims about it are not writable.

## Contract

Purpose:
  Audit research data usage against source policy, identity keys, split/leakage, and paper-evidence eligibility.

Inputs:
  - Active Profile Block (target claim IDs)
  - a produced data artifact (data-artifact gate) OR a planned experiment protocol (experiment-protocol gate)
  - source policy — `allowed_use` / `forbidden_use` / `paper_evidence_eligible` (Research Data Mode from /artifact-driven-tdd)

Outputs:
  - verdict: `proceed` | `revise` | `block` (block stops all downstream claims)
  - findings table — Severity (`blocker` | `major` | `minor`) | Artifact | Violation | Evidence | Repair
  - required tests (named, to stop each blocker regressing)
  - claim impact — Active profile, Target claim IDs, `allowed` | `forbidden` | `deferred`
  - input checks live in DATA-PROTOCOL-CHECKLIST.md

Preconditions:
  - active_profile is known
  - the gate is chosen: data-artifact gate (before an artifact is cited) or experiment-protocol gate (before a planned protocol is implemented)
  - source policy available, or explicitly unknown

Postconditions:
  - every violation has severity, evidence, and repair
  - verdict propagated to downstream claim and promotion audits

Stop conditions:
  - active_profile missing
  - source policy missing for a claimed eligibility

Forbidden:
  - metadata-only source flows into a training partition
  - bridge-lookup source consumed as content rather than to join identities
  - structural identifier asserted as unique identity without a verified bridge
  - metadata-only key used as the `sample_key` for partitioning or deduplication
  - train/test split keyed so one physical sample (or a near-duplicate) appears in more than one partition
  - runtime or debug output cited as paper evidence
  - unresolved-license source cited as paper evidence
  - provenance-only source consumed into any artifact that reaches a claim
  - claim-critical artifact whose lineage cannot be traced end to end
  - mark a claim allowed when its backing data is blocked or leaking; never proceed past a block verdict

Composition:
  - consumes source policy via /artifact-driven-tdd (Research Data Mode)
  - feeds /result-claim-audit and /artifact-promotion-audit (block = hard refusal)

## Process

1. **Identify sources and their partition.** List every source the pipeline reads. Classify each as one of: `canonical` (full use, paper-evidence-eligible by policy), `metadata-only` (labels, tags, or descriptors only — never flows into a training partition), `bridge-lookup` (used only to join two identities through a verified bridge, never as content), or `provenance-only` (recorded for audit lineage, never consumed).
2. **Identify the artifacts the pipeline produces.** Enumerate training partitions, evaluation splits, embedding/index tables, parsed corpora, and any figure or table destined for the write-up. Each artifact is what later steps check.
3. **Check source policy.** For each source, read its `allowed_use`, `forbidden_use`, and `paper_evidence_eligible` fields. Flag any source whose policy forbids the use the pipeline is putting it to.
4. **Check the identity protocol.** Confirm the identity keys in play — `sample_key` (one physical sample), `structure_key` (a structural identifier), `label_key` (the ground-truth label), and any `metadata-only` keys. Flag any place a structural identifier is asserted as a unique identity without a verified bridge, or where a metadata-only key is used as if it were a `sample_key`.
5. **Check the split/leakage protocol.** Confirm the train/test split is keyed by the identity that prevents leakage (typically the physical `sample_key`, not a structural or metadata key that can repeat across partitions). Flag any partition boundary that a single physical sample or its near-duplicates can cross.
6. **Check paper-claim eligibility.** Trace each claim-critical artifact back to its sources. If any forbidden or unresolved-license source flows into it, the artifact is not paper-evidence-eligible and every downstream claim is blocked.
7. **Emit findings with severity.** Produce the verdict, the findings table, the required-tests list, and the claim impact per the Contract's Outputs.
