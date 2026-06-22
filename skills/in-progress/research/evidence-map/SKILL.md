---
name: evidence-map
description: Map papers, reports, and abstracts onto a research evidence table that separates directness, support, and citation role. Use when the user is doing a literature review, deciding which sources to cite for a claim, or wondering whether a candidate source is actually direct evidence or just background.
---

# Evidence Map

The map classifies each Source by how directly it bears on the research question, so that "I have N papers" becomes "I have D sources of direct Evidence, and they support Claims X but not Y". Directness is the load-bearing column: it stops background reading from masquerading as support for a Claim.

## When to run

- The user is doing a literature review and wants to know what they actually have.
- The user is deciding which Sources to cite for a specific Claim.
- The user wonders whether a candidate Source is direct Evidence or just background.
- Before `/result-claim-audit` marks any Claim "supported" — a Claim needs at least one D3 or D4 Source, or an internal Data artifact that plays that role.

## Directness levels

- **D0 — Irrelevant**: does not bear on the research question. Drop.
- **D1 — Background**: provides context or motivation only. Cite in introduction.
- **D2 — Adjacent method**: uses a related method or dataset, but on a different problem. Cite in related work.
- **D3 — Direct support**: directly supports a method, dataset, or evaluation choice in this work. Cite in method or experiment.
- **D4 — Core evidence**: the Claim would not stand without this Source. Cite at the claim site.

## Process

1. **Enumerate Sources.** List every paper, report, and abstract in scope.
2. **Assign directness.** For each Source, pick D0–D4. When uncertain between two levels, pick the lower one — directness is conservative.
3. **State support.** Write the Claim this Source supports, and the Claim it does NOT support.
4. **Assign citation role.** One of: `motivation` / `related_work` / `method` / `dataset` / `limitation`.
5. **Note the handles.** If present, record dataset, method, metric, and limitation — these are what a downstream Claim will hang off.
6. **Assemble the table.** One row per Source, using the Output schema below.

## Output

| Source | Evidence type | Directness (D0–D4) | Supports | Does not support | Dataset | Method | Metric | Limitation | Citation role |
|---|---|---|---|---|---|---|---|---|---|
| <Source A> | <type> | D3 | <claim> | <claim> | <dataset or -> | <method or -> | <metric or -> | <limitation or -> | method |

Below the table, a short paragraph stating the **implication**: how many D3/D4 Sources there are, which Claims they collectively support, and which Claims still lack direct Evidence.

## Anti-pattern

Counting papers without classifying directness inflates confidence. Ten D1 background Sources do not add up to one D3 direct-support Source. A literature review that reports "N papers were examined" without a directness breakdown has said nothing about whether the work is supported.

## Composition

Feeds `/research-decision-map`'s Literature ticket type: a populated evidence map is the deliverable for that ticket. It is read by `/result-claim-audit` before any Claim is marked "supported" — Paper-evidence eligibility requires at least one D3 or D4 Source, or an internal Data artifact that plays that role.
