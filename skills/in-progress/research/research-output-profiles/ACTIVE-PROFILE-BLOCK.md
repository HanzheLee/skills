# Active Profile Block

A compact block every research-aware task emits at the head of its session or ticket. It declares which output profile the task serves and the constraints that follow. Copy the format verbatim; fill every field.

This is the routing step. It replaces a separate routing skill: every research-aware skill references this format by filename, and a task that cannot fill it must stop and ask which profile it serves.

## Format

```md
## Active Profile Block

Active profile: <one of the project's output profiles>
Profile source: <path to the project's PROFILES.md that defines this profile, or `unspecified`>
Artifact registry: <path to artifact_registry.md, or `unspecified`>
Task type: data_processing | experiment | writing | review | implementation | audit
Allowed input roots:
  - <path>
Allowed output roots:
  - <path>
Forbidden output roots:
  - <path>
Allowed claims:
  - <claim shape this profile permits>
Forbidden claims:
  - <claim shape this profile forbids — copy from the profile's Forbidden claims>
Target claim IDs:
  - <Claim IDs from the claim matrix this task is producing evidence for, or `none`>
Required audits:
  - <audit name, e.g. /data-protocol-audit, /result-claim-audit, /artifact-promotion-audit>
Human understanding gate: required | not_required
Completion artifact:
  - <path to what this task delivers>
```

## Fields

- **Active profile** — exactly one. If the task produces artifacts for two profiles, split it into two tasks.
- **Profile source** — the path to the PROFILES.md that defines the active profile, so a fresh session re-opens the exact contract instead of guessing. `unspecified` only when the project has no Profiles config yet (and then the block is a stop-and-ask).
- **Artifact registry** — the path to artifact_registry.md, so audits and tickets can find the row for any artifact the task produces or consumes.
- **Task type** — the shape of work. Determines which resolver skill the task routes to.
- **Allowed input roots** — paths the task may read. Copied from the active profile's `allowed input`.
- **Allowed output roots** — paths the task may write. Copied from the active profile's `allowed output`.
- **Forbidden output roots** — paths the task must not touch, even read-only. Names the profiles whose artifacts this task must not contaminate.
- **Allowed claims** — the claim shapes the profile permits, in plain prose.
- **Forbidden claims** — copied from the profile's `Forbidden claims` field. These are the red lines the task must not cross even if the results tempt it.
- **Target claim IDs** — the Claim IDs (from the claim matrix) this task is producing evidence for. `none` for pure-infrastructure work; otherwise this is what keeps an Experiment ticket linked to its claim.
- **Required audits** — the audits that must run before the task's completion artifact is citable.
- **Human understanding gate** — `required` for stages that produce or transform a data artifact; the stage is not complete until the user can answer the gate questions (see `/artifact-driven-tdd` Human Understanding Gate). `not_required` for review-only or writing tasks.
- **Completion artifact** — the path to what the task delivers. A task without one is not finished.

## Rules

- **One profile per block.** A block with two active profiles is two tasks.
- **Paths are copied, not invented.** If a path is not in the active profile's roots, the task does not have it; ask before extending.
- **Forbidden claims are not aspirational.** They are copied from the profile verbatim; the task does not get to relax them because the numbers look good.
- **Missing active profile is a stop-and-ask.** If the project has no Profiles config, or the task does not know which profile it serves, stop and ask. Do not default to `publishable_paper`.
- **The block is the routing mechanism.** Other skills reference this format by filename; they do not invoke a separate routing skill.
