# Evidence Map Format

The schema for a persistent evidence-map file kept in the repo. One row per Source.

## Table columns

| Column | Meaning |
|---|---|
| Source | The paper, report, or abstract (cite key or short title). |
| Evidence type | What kind of Evidence it is (empirical, theoretical, dataset, survey, etc.). |
| Directness (D0–D4) | How directly it bears on the research question. |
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

## Citation roles

- **motivation** — establishes why the work matters.
- **related_work** — positions this work against prior approaches.
- **method** — source of a method this work uses.
- **dataset** — source of a dataset this work uses.
- **limitation** — source of a limitation this work inherits or must address.

## Example row

| Source | Evidence type | Directness (D0–D4) | Supports | Does not support | Dataset | Method | Metric | Limitation | Citation role |
|---|---|---|---|---|---|---|---|---|---|
| <Smith2024> | empirical | D3 | <Claim: our metric choice is standard> | <Claim: our metric choice is optimal> | <BenchmarkX> | <EvalMethod> | <ScoreY> | <single-domain only> | method |
