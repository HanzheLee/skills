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

## Evidence granularity (M0–M3)

Directness says *whether* a Source bears on the question; granularity says *how much of it you actually have*. A Source can be D4 core evidence on paper yet still be M0 (metadata only) in your map — and at M0 it cannot support a concrete claim.

- **M0 — metadata only.** Title, abstract, venue. Enough for screening and directness; nothing more.
- **M1 — extracted text.** Section-level summary or copy. Enough for related-work / background claims.
- **M2 — evidence span.** A specific section / paragraph / table / figure located (Locator column). Enough to support a concrete method, dataset, or metric claim.
- **M3 — verified evidence.** A human-checked span, table, or metric. Strong evidence; cite at the claim site.

**Extraction rules.** Do not require full PDF ingestion by default: M0 for screening, M1 extracted text for section review, M2/M3 evidence spans for claim support. If a Claim needs an exact method or metric and no span exists, mark it unsupported until that span is extracted — do not promote an M0/M1 Source to "supporting". A PDF extractor (e.g. MinerU) is a tool option for moving M0 → M1/M2, never a required dependency.

## Process

1. **Enumerate Sources.** List every paper, report, and abstract in scope.
2. **Assign directness and granularity.** For each Source, pick D0–D4 and an Evidence granularity (M0–M3); record a Locator when granularity is M2 or better. When uncertain between two levels on either axis, pick the lower one — both are conservative.
3. **State support.** Write the Claim this Source supports, and the Claim it does NOT support.
4. **Assign citation role.** One of: `motivation` / `related_work` / `method` / `dataset` / `limitation`.
5. **Note the handles.** If present, record dataset, method, metric, and limitation — these are what a downstream Claim will hang off.
6. **Assemble the table.** One row per Source, using the Output schema below.

## Output

| Source | Evidence ID | Evidence type | Directness (D0–D4) | Granularity | Locator | Supports | Does not support | Dataset | Method | Metric | Limitation | Citation role |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| <Source A> | <L-00x> | <type> | D3 | <M0–M3> | <locator or -> | <claim> | <claim> | <dataset or -> | <method or -> | <metric or -> | <limitation or -> | method |

Below the table, a short paragraph stating the **implication**: how many D3/D4 Sources there are, which Claims they collectively support, and which Claims still lack direct Evidence.

## Anti-pattern

Counting papers without classifying directness inflates confidence. Ten D1 background Sources do not add up to one D3 direct-support Source. A literature review that reports "N papers were examined" without a directness breakdown has said nothing about whether the work is supported.

## Composition

Feeds `/research-decision-map`'s Literature ticket type: a populated evidence map is the deliverable for that ticket. It is read by `/result-claim-audit` before any Claim is marked "supported" — Paper-evidence eligibility requires at least one D3 or D4 Source, or an internal Data artifact that plays that role.
