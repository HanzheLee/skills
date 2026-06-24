# Static skill tests

Markdown/YAML invariants for the `HanzheLee-skills` plugin. The deterministic
suite (everything except the opt-in replay module) executes no skill and calls no
LLM — it reads text only.

The suite is layered:

- **Layer 1** — repo invariants: frontmatter, the invocation axis, plugin registration.
- **Layer 2** — research Contract blocks + format/structural fixture suites.
- **Layer 3** — behavior fixtures: scenario specs that pin a skill's behavior to a
  sentence in its own `## Contract`, validated deterministically; plus an opt-in
  LLM replay harness (`REPLAY=1`).

## Run

```bash
uv run pytest        # from the repo root (uv syncs the dev group into .venv)
npm test             # same thing, via package.json
```

CI runs the suite on every pull request and push to `main`
(`.github/workflows/test.yml`).

## What each file checks

| File | Checks |
|---|---|
| `test_frontmatter.py` | Every `SKILL.md` has `name` + `description`; `name` == folder name (repo-wide). |
| `test_invocation_axis.py` | user-invoked ⇒ `disable-model-invocation: true` and **no** trigger phrasing; model-invoked ⇒ `"Use when/if"` phrasing; a user-invoked skill must not **invoke** another user-invoked skill. Scoped to shipped buckets + research, plus a repo-wide pinned-anomaly test. |
| `test_research_contract_sections.py` | Each research skill has a `## Contract` block, all 8 fields, as the first section. |
| `test_research_readme_routes.py` | `research/README.md` "Start here" table resolves to real files and its `Entry` column matches frontmatter flags; "Skill index" links all 7. |
| `test_no_unregistered_shipped_skill.py` | Every `plugin.json` entry exists on disk; engineering+productivity README lists match `plugin.json`; unregistered shipped skills are pinned. |
| `test_research_formats.py` | Each research `*-FORMAT.md` is internally consistent (defined fields == example row; every field bullet appears in its template) and the shared vocabularies (profiles, evidence levels, severity, granularity, citation roles, task types) agree across files. Fixture suites under `fixtures/skills/` encode the load-bearing rules: single-profile Active Profile Block, forbidden claims need paper-safe wording, and M0/M1 granularity cannot carry `method`/`dataset` citation roles. |
| `test_research_behaviors.py` | **Layer 3.** Each `fixtures/behaviors/<skill>/*.yaml` is a well-formed scenario whose `expected` is traceable to a sentence in the named skill's `## Contract` (a `Forbidden:` bullet, a `Stop conditions:` line, an `Outputs:`/`Postconditions:` rule, or — for promotion-audit — a PROMOTION-RULES row). Pins a red line to a Contract sentence so a reworded line breaks its fixtures. Also enforces: every (non-exempt) `Forbidden:` bullet has ≥1 covering fixture (drift protection), enum membership, and unique skill-prefixed `case_id`s. |
| `test_research_behaviors_replay.py` | **Layer 3b (opt-in).** Feeds each behavior fixture to its skill as a prompt and calls a fixed model to loosely check the reply against `expected`. Skipped unless `REPLAY=1` *and* `ANTHROPIC_API_KEY` is set; never runs in CI. |

Shared helpers (`REPO_ROOT`, `parse_frontmatter`, `is_user_invoked`, …) live in
`conftest.py`; it also holds the format parsers (`parse_md_table`,
`parse_key_block`, `section`), the canonical research-vocabulary enums
(`PROFILES`, `SOURCE_PARTITIONS`, `SEVERITY`, … — the single source of truth
imported by both research test files), and the Contract-field extractors
(`contract_field`, `contract_bullets`, `normalize_phrase`) used by the Layer-3
traceability checks.

## Layer 3 — behavior fixtures

A behavior fixture under `tests/fixtures/behaviors/<skill>/<case>.yaml` is a
scenario that says "given this input, this skill's Contract forces this verdict /
stop / route". It is **not** run through the skill — it is checked against the
Contract text. Each negative expectation (`verdict: block`, `severity:
forbidden`, `verdict: do_not_promote`, `verdict: fail`, `action: stop_and_ask`)
must pin one trace key whose phrase (normalized — lowercased, punctuation
stripped) is a contiguous substring of a Contract sentence:

- `forbidden_line` → a `Forbidden:` bullet (promotion-audit may also cite a
  PROMOTION-RULES hard refusal),
- `stop_condition` → a `Stop conditions:` line,
- `transition_rule` → a PROMOTION-RULES row (promotion-audit only).

Positive expectations (`proceed`, `supported`, `promote_as_*`, `pass`, a route)
pin `output_rule` (an `Outputs:`/`Postconditions:` line) or `references` (a
`/skill` token that must appear in the skill's body).

```yaml
case_id: data_protocol_audit_metadata_only_to_training   # <skill-slug>_<intent>
skill: data-protocol-audit
title: one line
input: { … }                # freeform, but enum fields are validated
expected:
  verdict: block
  forbidden_line: "metadata-only source flows into a training partition"
```

Coverage is enforced: every testable `Forbidden:` bullet must have ≥1 fixture
pinned to it (one documented exemption: promotion-audit's "a hard refusal cannot
be repaired" meta-rule). Adding a new red line to a Contract without a fixture,
or dropping a fixture, fails `test_every_forbidden_bullet_is_covered`.

To replay a fixture against a real model (opt-in, costs tokens):

```bash
REPLAY=1 ANTHROPIC_API_KEY=sk-… REPLAY_MODEL=claude-sonnet-4-5 \
  uv run pytest tests/test_research_behaviors_replay.py
```

`anthropic` is not a required dependency — `uv pip install anthropic` only when
replaying.

## Pinned pre-existing gaps (known state, not silent drift)

A few real invariant violations already existed in the repo when this suite was
added. Rather than fail, each is pinned by a `KNOWN_*` constant so it cannot
drift unnoticed: fixing one (or a new one appearing) fails the test until the
constant is updated. The recommended fix for each:

- **`KNOWN_UNREGISTERED`** (`test_no_unregistered_shipped_skill.py`) —
  `engineering/implement`, `engineering/resolving-merge-conflicts`, and the four
  `misc/*` skills are on disk but not in `plugin.json`. Fix: decide whether each
  ships; if yes, add it to `plugin.json` + the top-level README + its bucket
  README, then drop it from the constant.
- **`KNOWN_PHRASING_ANOMALIES`** (`test_invocation_axis.py`) —
  `deprecated/ubiquitous-language` and `personal/edit-article` are user-invoked
  yet keep `"Use when"` phrasing. Fix: strip the trigger phrasing from the
  description (they're a draft and a retired skill), then drop from the constant.

## Cross-invocation rule — intentional exemptions

`test_user_invoked_does_not_invoke_another_user_invoked` gates on an invocation
**verb** near the `/name` token (static text can't perfectly tell *invoke* from
*mention*) and exempts two documented cases:

- **source `ask-router`** — a router that names every user-invoked skill by
  design (the human picks one).
- **target `setup-skills`** — ADR 0001 has `to-issues`/`to-prd`/`triage`
  (user-invoked) point users at `/setup-skills` when config is missing; that's
  an intentional hard-dependency pointer, not an invocation the model fires.
