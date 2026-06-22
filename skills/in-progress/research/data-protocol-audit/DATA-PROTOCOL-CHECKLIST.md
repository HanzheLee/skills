# Data Protocol Checklist

A flat review sheet for a single pipeline run or artifact. Answer each yes/no. Any `no` is a finding; take it to the SKILL's `## Process` for the repair.

## Source partition

- [ ] Every source the pipeline reads is classified as `canonical`, `metadata-only`, `bridge-lookup`, or `provenance-only`?
- [ ] No source is left unclassified?
- [ ] Each source's partition matches what the pipeline actually does with it?

## Identity protocol

- [ ] The `sample_key` (physical sample identity) is named and used where uniqueness is required?
- [ ] No `structure_key` is asserted as a unique identity without a verified bridge?
- [ ] No `metadata-only` key is used as a `sample_key` for partitioning or deduplication?
- [ ] The `label_key` is sourced from a permitted source, not derived from a forbidden one?

## Split protocol

- [ ] The train/test split is keyed by the identity that prevents leakage (the physical `sample_key`)?
- [ ] No single physical sample — or a near-duplicate of it — appears in more than one partition?
- [ ] Bridge-joined identities do not create a path from train to test?

## Paper-evidence eligibility

- [ ] Every claim-critical artifact traces back to `canonical` or otherwise paper-evidence-eligible sources only?
- [ ] No `metadata-only`, `bridge-lookup`, or `provenance-only` source flows into a cited artifact?
- [ ] No unresolved-license source is cited?
- [ ] No runtime or debug output is cited as paper evidence?
- [ ] Lineage from each cited artifact back to its sources is complete end to end?
