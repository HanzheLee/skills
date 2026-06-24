---
name: research-output-profiles
description: Define the output profiles a research project serves — course paper, publishable paper, shared data foundation, demo, exploration — and the artifact roots, claim policies, and promotion rules each permits.
disable-model-invocation: true
---

# Research Output Profiles

This skill is invoked when a research project has more than one deliverable shape drawing on the same code and data, and the agent needs to be told — explicitly, in a file it can re-read — which shape the current task is serving. A course paper, a publishable paper, a shared data foundation, an internal demo, and exploratory scratch all have different acceptable evidence levels, different claim discipline, and different artifact roots. Without a contract, the agent defaults to "make everything as rigorous as a publishable paper," which over-weights course work and lets early coarse artifacts contaminate the formal write-up.

The contract this skill produces has three parts: a **Profiles config** (what each output profile is allowed to do), an **artifact registry** (which profile each artifact belongs to), and an **Active Profile Block** format (what every task declares at its head to say which profile it is serving). Promotion between profiles is gated by `/artifact-promotion-audit`.

## Contract

Purpose:
  Define the output profiles a research project serves, their claim policies, artifact roots, and promotion rules.

Inputs:
  - research project intent (bootstrap), or existing PROFILES.md + artifact registry (amend)

Outputs:
  - PROFILES.md, artifact_registry.md, PROMOTION-RULES.md
  - the Active Profile Block format every task emits (PROFILES-FORMAT.md, ACTIVE-PROFILE-BLOCK.md)

Preconditions:
  - a research project exists (more than one deliverable shape on shared code/data)
  - (amend) an existing Profiles config to edit

Postconditions:
  - every profile has Purpose, Audience, Claim discipline, roots, Forbidden claims, Promotion policy
  - artifact registry seeded

Stop conditions:
  - user has not decided which profiles matter
  - conflicting profile definitions cannot be reconciled

Forbidden:
  - serve two profiles in one task (split it into two tasks)
  - let a task touch a profile's forbidden output roots

Composition:
  - profiles it defines are read by /research-decision-map tickets (Profile field)
  - invokes /grilling during bootstrap; invokes /artifact-promotion-audit when a profile change alters citation eligibility
  - read by /data-protocol-audit (Source partition, eligibility), /result-claim-audit (registry), /research-decision-map (ticket Profile field)
  - closed loop: profiles defined → every task declares its Active Profile Block → /data-protocol-audit gates eligibility → /artifact-promotion-audit gates promotion → /result-claim-audit bounds what each profile may write

## Reference docs

- [PROFILES-FORMAT.md](PROFILES-FORMAT.md) — verbatim schema for `docs/research_profiles/PROFILES.md`.
- [ARTIFACT-REGISTRY-FORMAT.md](ARTIFACT-REGISTRY-FORMAT.md) — verbatim schema for `docs/research_profiles/artifact_registry.md`.
- [ACTIVE-PROFILE-BLOCK.md](ACTIVE-PROFILE-BLOCK.md) — the per-task declaration format. Every research-aware task emits one of these at its head.
- [PROMOTION-RULES.md](PROMOTION-RULES.md) — the directional reuse matrix. Which transitions are allowed, which require `/artifact-promotion-audit`, and which are forbidden outright.

## The five default profiles

Bootstrap seeds five profiles. A project may keep all five, drop the ones it does not serve, or add its own — but the names of the five defaults are the canonical vocabulary the rest of the research bucket references.

- **`shared_foundation`** — reusable, auditable data artifacts consumed by other profiles. Read by everyone; written by one designated producer. Cannot make method-performance claims.
- **`course_paper`** — a bounded study for a course deadline. Preliminary and exploratory results are acceptable if labelled honestly. Minimal-but-explicit baselines. Completion over exhaustiveness.
- **`publishable_paper`** — a defensible conference or journal submission. Fair baselines, ablations, robustness, leakage audits, evidence-linked claims. Validity over speed.
- **`demo_or_tool`** — an internal demo or inspiration tool. May use runtime output and sketch artifacts. Cannot support paper claims unless regenerated under a stricter profile.
- **`exploration`** — scratch analysis that supports no formal claim. The default profile for unbounded investigation; artifacts here are not citable until promoted.

See [PROFILES-FORMAT.md](PROFILES-FORMAT.md) for the full schema each profile must fill.

## The Profiles config

The config lives at `docs/research_profiles/PROFILES.md` in the project repo, git-tracked. It is peer to `/setup-skills`'s `docs/agents/` — this skill writes its own config during bootstrap; it does not extend `/setup-skills`. The file is agent-read markdown, not YAML: the bucket convention is compact markdown loaded as context. If tooling that needs a machine-parseable mirror arrives later, add it then.

**Path override.** If the project already governs itself under `docs/00_governance/` (or another established governance directory), write the Profiles config, artifact registry, and audit verdicts there instead of `docs/research_profiles/`. Whichever path is chosen is authoritative for the whole project — do not split profiles across two locations. Record the chosen path in the first Active Profile Block so a later session opens the right files.

Each profile section names: purpose, audience, claim discipline level, artifact roots (allowed input, allowed output, forbidden), required outputs, forbidden claims, and a promotion policy. The file is amended in place; do not rewrite it when adding or revising a profile.

## The artifact registry

The registry lives at `docs/research_profiles/artifact_registry.md`, git-tracked alongside the Profiles config. It is a markdown table, one row per artifact that matters for cross-profile reuse. Not every artifact needs a row — only those a stricter profile might reach for, or those whose eligibility is non-obvious.

Columns reuse the existing terms: producer profile, consumer profiles, **Source partition**, **Claim support level**, **Paper-evidence eligibility**, course-paper eligible, publishable eligible, last audit, requires promotion audit. See [ARTIFACT-REGISTRY-FORMAT.md](ARTIFACT-REGISTRY-FORMAT.md) for the schema.

## The Active Profile Block

Every research-aware task emits an Active Profile Block at its head. This is the routing step: it declares which profile the task serves, which roots it may read and write, which claims it may make, and which audits it must complete. A task serves exactly one active profile. If the task is mixed (it produces artifacts for two profiles), split it. The block also records the source-file path of the profile it declares (`Profile source`) and the artifact registry path, so a fresh session re-opens the exact contract instead of reconstructing it.

The block is what stops a course-paper session from drifting into publishable-paper rigour, and what stops a runtime sketch from being written up as a result. See [ACTIVE-PROFILE-BLOCK.md](ACTIVE-PROFILE-BLOCK.md) for the format. Other skills reference that format by filename rather than invoking this skill.

## Promotion

Reuse across profiles is directional. Read-down — a stricter profile consumed by a weaker one — is allowed (e.g. `shared_foundation` → `course_paper`, read-only). Write-up — a weaker profile consumed as evidence by a stricter one — requires `/artifact-promotion-audit`, and some transitions are forbidden outright regardless of the audit's verdict (e.g. `demo_or_tool` runtime output → `publishable_paper` as evidence; any `metadata-only` source → any paper as evidence — consistent with the Source partition red lines `/data-protocol-audit` enforces).

See [PROMOTION-RULES.md](PROMOTION-RULES.md) for the full matrix.

## Invocation

### Bootstrap

User invokes on a project that has — or is about to have — more than one deliverable shape.

1. Run a `/grilling` session to surface which deliverables the project actually serves. Drop the default profiles it does not need; add any it needs that the defaults do not cover.
2. Write `docs/research_profiles/PROFILES.md` — one section per profile, each filling the schema in [PROFILES-FORMAT.md](PROFILES-FORMAT.md).
3. Seed the artifact registry with only the smallest useful profile contract — the active profile's roots and claim policy, plus the one or two artifacts already in play that a stricter profile might reach for. Do not register every artifact up front; the rest are added in amend mode as they become cross-profile relevant.
4. Stop. Establishing the contract is one session's work; do not also resolve tasks under it.

### Amend

User invokes with a profile to add, revise, or retire.

1. Load the whole Profiles config and the registry.
2. Make the named change. If a profile is retired, mark every artifact in the registry that claimed it as `producer` or `consumer` — do not silently drop the row.
3. If the change alters what an existing artifact may be cited for, re-run `/artifact-promotion-audit` on it before closing.
4. Stop.
