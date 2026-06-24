# Promotion Verdict Format

A persistent record the user may keep alongside the artifact or in the project's research-profiles directory. One verdict per promotion attempt. Amend in place if the artifact is re-audited after a repair; do not stack duplicate rows.

## Structure

```md
## Promotion Verdict: <artifact path>

Source profile: <producer profile>
Target profile: <intended consumer profile>
Date: <yyyy-mm-dd>

### Verdict

do_not_promote | promote_after_reaudit | promote_as_background_only | promote_as_evidence

### Reasons

- <which process step drove the verdict — name the check, the artifact, the split, or the source>
- ...

### Required repairs (for promote_after_reaudit / promote_as_background_only)

- <concrete, ordered repair phrased as a gate>
- ...

### Hard refusals invoked (if any)

- <which forbidden transition or Source partition red line applied>
```

## Fields

- **Source profile** — the output profile that produced the artifact. Copied from the artifact registry, or from `/research-output-profiles` if no row exists.
- **Target profile** — the output profile the reuse would cite it under.
- **Verdict** — one of the four values. The single load-bearing field; everything else explains or repairs it.
- **Reasons** — the process steps that drove the verdict. Each reason names the check, not the conclusion. "Split is smoke; publishable requires held-out eval" is a reason; "not good enough" is not.
- **Required repairs** — present only for `promote_after_reaudit` and `promote_as_background_only`. Each repair is a gate: "re-run on the held-out eval split keyed by `sample_key`", not "improve the split".
- **Hard refusals invoked** — present only when a forbidden transition or Source partition red line applied. Names the specific refusal from `/research-output-profiles`'s PROMOTION-RULES.md or `/data-protocol-audit`'s built-in blockers.

## Rules

- **One verdict per promotion attempt.** If the same artifact is promoted to two different target profiles, write two verdict records.
- **`promote_as_evidence` is not the common case.** Most audits return `do_not_promote` or `promote_as_background_only`; a `promote_as_evidence` verdict should name every check that passed, not just the verdict.
- **Repairs are ordered.** A repair that depends on another is listed after it; the artifact is re-audited only after all repairs are complete.
- **Re-audit amends, does not append.** After a repair, update the existing verdict record in place; do not keep a history of failed attempts. The git log is the history.
- **A hard refusal cannot be repaired.** If a hard refusal was invoked, `Required repairs` is empty and the verdict is `do_not_promote` — the only path forward is regenerating the artifact under the target profile from eligible sources.
