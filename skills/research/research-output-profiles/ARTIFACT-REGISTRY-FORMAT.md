# Artifact Registry Format

A persistent table the user keeps at `docs/research_profiles/artifact_registry.md`. One row per artifact that matters for cross-profile reuse. Amend in place; do not rewrite when re-auditing.

## Columns

| Artifact | Producer profile | Consumer profiles | Source partition | Claim support level | Paper-evidence eligible | Course-paper eligible | Publishable eligible | Last audit | Requires promotion audit |
|---|---|---|---|---|---|---|---|---|---|

- **Artifact** — path to the artifact (a directory, a file, or a named dataset).
- **Producer profile** — the output profile that wrote it. An artifact belongs to exactly one producer.
- **Consumer profiles** — which profiles may read it. A subset of the project's profiles.
- **Source partition** — reuses the existing term. `canonical` / `metadata-only` / `bridge-lookup` / `provenance-only` / `mixed` / `n/a`.
- **Claim support level** — what the artifact can currently back: `none` / `preliminary` / `evidence_linked` / `strong` / `runtime_only` / `background_only`. Mirrors the claim matrix's Evidence level, so registry and matrix speak one vocabulary.
- **Paper-evidence eligible** — reuses the existing term. `yes` / `no` / `audit-gated`.
- **Course-paper eligible** — may the `course_paper` profile cite it? `yes` / `no` / `preliminary-only`.
- **Publishable eligible** — may the `publishable_paper` profile cite it? `yes` / `no` / `audit-gated`.
- **Last audit** — path to the most recent verdict (a `/data-protocol-audit`, `/result-claim-audit`, or `/artifact-promotion-audit` output) or `—`.
- **Requires promotion audit** — `yes` / `no` (renamed from "Requires audit before reuse"). `yes` means `/artifact-promotion-audit` must run before any cross-profile reuse as evidence.

## Example row

| Artifact | Producer profile | Consumer profiles | Source partition | Claim support level | Paper-evidence eligible | Course-paper eligible | Publishable eligible | Last audit | Requires promotion audit |
|---|---|---|---|---|---|---|---|---|---|
| `data/processed/retrieval_smoke/retrieval/` | demo_or_tool | course_paper, demo_or_tool | mixed | preliminary | no | preliminary-only | no | `—` | yes |

## Rules

- **Not every artifact needs a row.** Register only artifacts a stricter profile might reach for, or whose eligibility is non-obvious. A routine intermediate that one profile writes and reads is not worth a row.
- **Producer is singular.** If two profiles write the same path, one of them is wrong; the path belongs to one profile.
- **Eligibility columns compose with Source partition.** A `metadata-only` artifact is `no` across every paper column regardless of what the row says — `/data-protocol-audit` will flag the contradiction.
- **Retiring an artifact does not delete the row.** Mark its eligibility columns `no` and note "withdrawn"; downstream claims that cited it must be re-audited.
- **The registry is an index, not a substitute for `/data-protocol-audit`.** The audit reads sources and lineage; the registry records the verdict for cross-profile routing.
