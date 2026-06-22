# Claim Matrix Format

A persistent file the user keeps in their repo. One row per claim. Amend in place; do not rewrite from scratch when re-auditing.

## Columns

| Claim ID | Claim text | Severity | Backing artifact | Backing test | Split | Paper-safe wording |
|----------|------------|----------|------------------|--------------|-------|--------------------|

- **Claim ID** — stable handle (`C01`, `C02`, …) so tickets and prose can reference it.
- **Claim text** — the claim the write-up wants to make, in its strongest form.
- **Severity** — `supported` / `weak` / `forbidden`.
- **Backing artifact** — path to the data artifact the claim rests on (or `—` if none).
- **Backing test** — the named test that produced the evidence (or `—` if none).
- **Split** — the partition the test ran on (`train` / `eval` / `smoke` / `—`).
- **Paper-safe wording** — the line the write-up may use. Empty for supported claims that need no softening; mandatory for forbidden claims.

## Example row

| Claim ID | Claim text | Severity | Backing artifact | Backing test | Split | Paper-safe wording |
|----------|------------|----------|------------------|--------------|-------|--------------------|
| C01 | The system outperforms the baseline on the full benchmark. | forbidden | `—` | `—` | smoke | On the smoke split, the system scored higher than the baseline; full-benchmark comparison is not yet run. |

## Rules

- **One claim per row.** Split a compound claim ("X is faster and more accurate") into two rows.
- **Severity is evidence-bound, not aspiration-bound.** A claim is `supported` only if the named test on the stated split directly backs it — otherwise it is `weak` or `forbidden`.
- **`forbidden` requires a paper-safe replacement.** Never leave the wording column empty for a forbidden claim.
- **Re-audit on protocol change.** If `/data-protocol-audit` revises the verdict on a backing artifact, every claim whose `Backing artifact` column points at it must be re-classified.
- **Keep IDs stable.** Retiring a claim marks it `forbidden` with a paper-safe wording of "withdrawn"; it does not reuse the ID.
