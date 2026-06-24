# Promotion Rules

The directional reuse matrix. Read this before reusing an artifact produced by one output profile inside another. Promotion is gated by `/artifact-promotion-audit`; some transitions are forbidden outright regardless of the audit's verdict.

## Directions

Reuse has a direction: **read-down** (a stricter profile consumed by a weaker one) is generally allowed; **write-up** (a weaker profile consumed as evidence by a stricter one) requires the audit.

| From | To | Allowed? | Gate |
|---|---|---|---|
| shared_foundation | course_paper | yes | read-only; do not mutate |
| shared_foundation | publishable_paper | yes | read-only; `/data-protocol-audit` must be clean |
| shared_foundation | demo_or_tool | yes | read-only |
| course_paper | publishable_paper | audit-gated | `/artifact-promotion-audit`; usually `promote_as_background_only` or `do_not_promote` as evidence |
| course_paper | demo_or_tool | yes | illustrative use permitted |
| demo_or_tool | course_paper | yes | mark as preliminary |
| demo_or_tool | publishable_paper | forbidden | runtime output is not paper evidence; regenerate under `publishable_paper` or `shared_foundation` |
| exploration | any named profile | audit-gated | `/artifact-promotion-audit`; default verdict is `do_not_promote` |
| any profile | shared_foundation | audit-gated | only the designated shared-foundation producer may write; others promote via audit |

## Hard refusals (no audit can override)

These are consistent with the Source partition red lines `/data-protocol-audit` enforces:

- A `metadata-only` source flows into any paper-evidence artifact. No promotion fixes this.
- A `bridge-lookup` source is consumed as content rather than used only to join identities.
- Runtime or debug output (logs, scratch files, ad-hoc notebook cells) is cited as `publishable_paper` evidence.
- A `demo_or_tool` artifact whose Source partition is not `canonical` is promoted to any paper profile.

## Rules

- **Direction is load-bearing.** "course_paper may reuse shared_foundation" is not the same statement as "shared_foundation may reuse course_paper." Read the row both ways before deciding.
- **Audit-gated means the audit runs, not that promotion is likely.** Most `course_paper` → `publishable_paper` audits return `do_not_promote` or `promote_as_background_only`; the audit exists to name why.
- **Forbidden transitions are forbidden regardless of verdict.** `/artifact-promotion-audit` will refuse to override a hard refusal; do not ask it to.
- **Promotion is not inheritance.** Promoting a `course_paper` artifact to `publishable_paper` as background does not make every artifact derived from it publishable. Each derivative is audited on its own.
