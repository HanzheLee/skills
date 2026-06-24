# Evidence Map Format

The schema for a persistent evidence-map file kept in the repo. One row per Source.

## Table columns

| Column | Meaning |
|---|---|
| Source | The paper, report, or abstract (cite key or short title). |
| Evidence ID | Stable handle for the row: `L-001` for the whole Source; refine to a span with `L-001:S3:P2` (Section 3, paragraph 2) or `L-001:T2` (Table 2). |
| Evidence type | What kind of Evidence it is (empirical, theoretical, dataset, survey, etc.). |
| Directness (D0–D4) | How directly it bears on the research question. |
| Granularity | How much of the Source you have extracted: `M0` metadata only / `M1` extracted text / `M2` evidence span / `M3` verified evidence. |
| Locator | Where the evidence lives: `abstract` / `Section X` / `paragraph Y` / `Table N` / `Figure N` / `Appendix`. `-` for M0. |
| Supports | The Claim this Source supports. |
| Does not support | The Claim a reader might think it supports, but it does not. |
| Dataset | Dataset it introduces or uses, or `-`. |
| Method | Method it introduces or uses, or `-`. |
| Metric | Metric it reports, or `-`. |
| Limitation | Stated limitation, or `-`. |
| Citation role | `motivation` / `related_work` / `method` / `dataset` / `limitation`. |

## Directness levels

- **D0 — Irrelevant**: does not bear on the research question. Drop.
- **D1 — Background**: context or motivation only. Cite in introduction.
- **D2 — Adjacent method**: related method or dataset, different problem. Cite in related work.
- **D3 — Direct support**: supports a method, dataset, or evaluation choice. Cite in method or experiment.
- **D4 — Core evidence**: the Claim would not stand without it. Cite at the claim site.

## Evidence granularity (M0–M3)

Directness says *whether* a Source bears on the question; granularity says *how much of it you actually have*. A Source can be D4 core evidence on paper yet still be M0 (metadata only) in your map — and at M0 it cannot support a concrete claim.

- **M0 — metadata only.** Title, abstract, venue. Enough for screening and directness assignment; nothing more. Default for anything not yet read.
- **M1 — extracted text.** Section-level summary or copy. Enough for related-work / background claims.
- **M2 — evidence span.** A specific section / paragraph / table / figure located (record it in the Locator column). Enough to support a concrete method, dataset, or metric claim.
- **M3 — verified evidence.** A human-checked span, table, or metric. Strong evidence; safe to cite at the claim site.

**Extraction rules.** Do not require full PDF ingestion by default:

- Use **M0** for screening and directness.
- Use **M1** extracted text for section-level review.
- Use **M2 / M3** evidence spans for claim support.
- If a Claim needs an exact method or metric and no span exists, mark the Claim unsupported until that span is extracted — do not promote an M0/M1 Source to "supporting".

A PDF extractor (e.g. MinerU) is a tool option for moving a Source from M0 to M1/M2, never a required dependency. The granularity column records the result, not the tool.

## Citation roles

- **motivation** — establishes why the work matters.
- **related_work** — positions this work against prior approaches.
- **method** — source of a method this work uses.
- **dataset** — source of a dataset this work uses.
- **limitation** — source of a limitation this work inherits or must address.

## Example row

| Source | Evidence ID | Evidence type | Directness (D0–D4) | Granularity | Locator | Supports | Does not support | Dataset | Method | Metric | Limitation | Citation role |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| <Smith2024> | L-001 | empirical | D3 | M2 | Section 3 | <Claim: our metric choice is standard> | <Claim: our metric choice is optimal> | <BenchmarkX> | <EvalMethod> | <ScoreY> | <single-domain only> | method |
