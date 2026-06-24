# Claim Matrix Format

A persistent file the user keeps in their repo. One row per claim. Amend in place; do not rewrite from scratch when re-auditing.

## Columns

| Claim ID | Profile | Claim text | Severity | Backing artifact | Backing test | Split | Evidence level | Paper-safe wording |
|----------|---------|------------|----------|------------------|--------------|-------|----------------|--------------------|

- **Claim ID** — stable handle (`C01`, `C02`, …) so tickets and prose can reference it.
- **Profile** — the output profile this claim serves (`shared_foundation` / `course_paper` / `publishable_paper` / `demo_or_tool` / `exploration`), or `unspecified`. Copied from the producing task's Active Profile Block; a claim is audited against its profile's claim discipline.
- **Claim text** — the claim the write-up wants to make, in its strongest form.
- **Severity** — `supported` / `weak` / `forbidden`.
- **Backing artifact** — path to the data artifact the claim rests on (or `—` if none).
- **Backing test** — the named test that produced the evidence (or `—` if none).
- **Split** — the partition the test ran on (`train` / `eval` / `smoke` / `—`).
- **Evidence level** — how strong the backing is: `none` / `preliminary` / `evidence_linked` / `strong` / `runtime_only` / `background_only`. Mirrors the artifact registry's Claim support level so matrix and registry share one vocabulary. Composes with Severity: a `supported` claim with `preliminary` evidence under `publishable_paper` still needs `/artifact-promotion-audit` before write-up.
- **Paper-safe wording** — the line the write-up may use. Empty for supported claims that need no softening; mandatory for forbidden claims.

## Example row

| Claim ID | Profile | Claim text | Severity | Backing artifact | Backing test | Split | Evidence level | Paper-safe wording |
|----------|---------|------------|----------|------------------|--------------|-------|----------------|--------------------|
| C01 | course_paper | The system outperforms the baseline on the full benchmark. | forbidden | `—` | `—` | smoke | none | On the smoke split, the system scored higher than the baseline; full-benchmark comparison is not yet run. |

## Rules

- **One claim per row.** Split a compound claim ("X is faster and more accurate") into two rows.
- **Severity is evidence-bound, not aspiration-bound.** A claim is `supported` only if the named test on the stated split directly backs it — otherwise it is `weak` or `forbidden`.
- **Severity is profile-aware.** The same result may be `supported` under `course_paper` and `weak` or `forbidden` under `publishable_paper`; the `Profile` column is what the audit is graded against. Do not copy a `course_paper` verdict into a `publishable_paper` row without re-auditing.
- **`forbidden` requires a paper-safe replacement.** Never leave the wording column empty for a forbidden claim.
- **Re-audit on protocol change.** If `/data-protocol-audit` revises the verdict on a backing artifact, every claim whose `Backing artifact` column points at it must be re-classified.
- **Keep IDs stable.** Retiring a claim marks it `forbidden` with a paper-safe wording of "withdrawn"; it does not reuse the ID.
