# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

This is **not an application** — it is the `HanzheLee-skills` Claude Code plugin: a collection of agent skills (slash commands + behaviors) authored as Markdown. The "source" is `SKILL.md` files plus their supporting Markdown docs. There is no `src/`, no test suite, no build step. Edits are Markdown edits; "shipping" is a changeset + version bump.

`CONTEXT.md` is the domain glossary for this repo. Canonical terms: **Issue tracker**, **Issue**, **Triage role**. Avoid "backlog" and "ticket" (except when quoting an external system that uses the word).

## Commands

- `npm run changeset` — create a changeset interactively. **Any change to a shipped skill must include a changeset** describing what changed (see `.changeset/` for the format). Changesets are written against the `HanzheLee-skills` package.
- `npm run version` — `changeset version`; applies pending changesets and rewrites `CHANGELOG.md`. You normally don't run this by hand — see release flow below.
- `scripts/link-skills.sh` — symlinks every shipped skill (excluding `deprecated/`) into `~/.claude/skills` so the local Claude CLI can use them. It guards against `~/.claude/skills` itself being a symlink into this repo.
- `scripts/list-skills.sh` — prints every `SKILL.md` path under `skills/`.

Release is automated: pushing to `main` runs `.github/workflows/release.yml`, which uses `changesets/action` to open a "Version skills" PR that applies `changeset version`. There is no `npm publish` — the plugin is distributed via `npx skills@latest add HanzheLee/skills`, not the npm registry.

## Skill organization & invariants

Skills are organized into bucket folders under `skills/`:

- `engineering/` — daily code work
- `productivity/` — daily non-code workflow tools
- `misc/` — kept around but rarely used
- `personal/` — tied to my own setup, not promoted
- `in-progress/` — drafts not yet ready to ship
- `deprecated/` — no longer used

**Shipped** (`engineering/`, `productivity/`, `misc/`): every skill MUST have (a) a reference in the top-level `README.md` linking its name to its `SKILL.md`, (b) an entry in `.claude-plugin/plugin.json`, and (c) a one-line entry in its bucket `README.md`.

**Not shipped** (`personal/`, `in-progress/`, `deprecated/`): must NOT appear in the top-level `README.md` or `.claude-plugin/plugin.json`.

When you add, remove, move, or rename a skill, update all of these in lockstep: the top-level `README.md`, the relevant bucket `README.md`, and `.claude-plugin/plugin.json`. Both READMEs group entries under **User-invoked** and **Model-invoked** headings.

## The invocation axis (load-bearing)

Every `SKILL.md` is either user-invoked or model-invoked. Full definitions and rationale live in [docs/invocation.md](./docs/invocation.md); the short version:

- **User-invoked** — frontmatter has `disable-model-invocation: true`. Reachable only by a human typing the name. The `description` is human-facing: a one-line summary, **no trigger phrasing** ("Use when…").
- **Model-invoked** — default (omit the flag). Reachable by model or user. The `description` is model-facing and **keeps rich trigger phrasing** so auto-invocation fires.

**Hard rule:** a user-invoked skill may invoke model-invoked skills, but a user-invoked skill must NEVER invoke another user-invoked skill (nothing but the human can reach one). The `ask-router` skill is a router over the user-invoked skills, so respect this when editing flows.

**Dependencies are expressed as `/skill`-style prose invocation** ("run the `/grilling` skill"), never deep cross-file links like `../other-skill/FILE.md`. Shared reference docs live inside the skill that owns them; other skills reach that material by invoking the owning skill, not by linking across folders.

## Hard- vs soft-dependency skills

Per [ADR 0001](./docs/adr/0001-explicit-setup-pointer-only-for-hard-dependencies.md), skills that depend on per-repo config from `/setup-skills` (issue tracker, triage labels, domain doc layout) split into two:

- **Hard dependency** (`to-issues`, `to-prd`, `triage`) — cannot work correctly without the setup config. Include an explicit one-liner telling the agent to run `/setup-skills` if the config is missing.
- **Soft dependency** (`diagnosing-bugs`, `tdd`, `improve-codebase-architecture`, etc.) — reference "the project's domain glossary" / "ADRs in the area you're touching" in vague prose only and degrade gracefully when absent. Do **not** cargo-cult the setup pointer into these.

## Skill internal layout

Most skills are a single `SKILL.md`. A skill may own additional files in its own folder (e.g. `tdd` references `tests.md` / `mocking.md`; `triage` has `AGENT-BRIEF.md` and `OUT-OF-SCOPE.md`; `teach` ships reusable components under `./assets/`). These belong to the skill that owns them — don't reach into another skill's folder; invoke the skill instead.

## Out-of-scope decisions

Durable "won't do" decisions are captured as Markdown so they don't get re-litigated:

- `.out-of-scope/` — repo-wide scope decisions (e.g. issue-tracker integrations are limited to mainstream tools).
- Per-skill `OUT-OF-SCOPE.md` — decisions scoped to one skill.

When a request is declined on scope grounds, record the why here rather than just refusing.
