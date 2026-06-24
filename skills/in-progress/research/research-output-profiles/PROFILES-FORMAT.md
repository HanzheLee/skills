# Profiles Format

A persistent file the user keeps in their repo at `docs/research_profiles/PROFILES.md`. One section per output profile. Amend in place; do not rewrite from scratch when adding or revising a profile.

## Structure

```md
# Research Output Profiles

<one or two sentences: what the project is trying to produce, and why it has more than one deliverable shape.>

## shared_foundation

Purpose: <what this profile builds>
Audience: <who consumes it — other profiles, future experiments, an external release>
Claim discipline: <the strongest claim shape this profile may make>
Artifact roots:
  - allowed input: <paths this profile may read>
  - allowed output: <paths this profile may write>
  - forbidden: <paths this profile must not touch>
Required outputs: <what the profile must eventually deliver>
Forbidden claims: <claims this profile must never make, regardless of results>
Promotion policy: <how artifacts leave this profile — read-only to consumers? audit-gated?>

## course_paper
...

## publishable_paper
...

## demo_or_tool
...

## exploration
...
```

## Fields

- **Purpose** — one sentence on what the profile exists to produce. If you cannot fill this, the profile does not exist yet.
- **Audience** — who consumes the output. A profile whose audience is "the agent itself" is `exploration`, not a named profile.
- **Claim discipline** — the strongest claim shape permitted. Examples: "data-foundation only — no method-performance claims"; "preliminary or exploratory"; "evidence-linked, leakage-audited"; "runtime-demo only"; "no formal claims".
- **Artifact roots** — the paths that scope the profile. `allowed input` is what it may read; `allowed output` is what it may write; `forbidden` is what it must not touch even read-only (e.g. `publishable_paper` forbids reading `runs/course_paper/` unless promoted).
- **Required outputs** — what the profile must eventually deliver for the project to consider it done. Phrased as a gate, not a wish.
- **Forbidden claims** — claim shapes the profile must never make, regardless of what the numbers say. These are the red lines; the existing **Claim impact** field on decision-map tickets enforces them per-ticket.
- **Promotion policy** — how artifacts leave this profile. One of: `read-only to <consumers>`, `audit-gated to <consumers>`, `no promotion`.

## Rules

- **One profile per section.** If two deliverables share every field, they are one profile; if they differ on claim discipline or artifact roots, they are two.
- **Every shipped profile fills every field.** `exploration` is the only one that may leave `Required outputs` empty.
- **Forbidden claims are load-bearing.** A profile with no forbidden claims is probably under-specified, not permissive.
- **Artifact roots are paths, not vibes.** Name the directories; the Active Profile Block copies them verbatim.
- **The five defaults are vocabulary, not a checklist.** Drop the ones the project does not serve; add named profiles it needs. But the five default names are what other skills reference — do not rename them to synonyms.
