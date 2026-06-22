# Project Briefing — HanzheLee/skills

A self-contained overview of the **HanzheLee/skills** project: what it is, how it's structured, what this fork changed, and the design philosophy. Written for an external reader (e.g. an LLM) who has only this document.

## 1. What this project is

**HanzheLee/skills** is a Claude Code **plugin** made of agent skills — each skill is a Markdown `SKILL.md` that defines a slash command (e.g. `/tdd`) plus the behavior an agent follows when it runs. It is a **fork of [mattpocock/skills](https://github.com/mattpocock/skills)**. There is **no application code, no build step, no test suite** — the "source" is Markdown. Installing = copying skill folders; shipping = a changeset + version bump.

Install: `npx skills@latest add HanzheLee/skills`. Distributed via the `skills` CLI, **not** the npm registry.

## 2. Repository structure

```
skills/<bucket>/<skill-name>/SKILL.md   (+ optional supporting files in the same folder)
```

Buckets under `skills/`:
- `engineering/` — daily code work (shipped)
- `productivity/` — daily non-code workflow tools (shipped)
- `misc/` — kept but rarely used (shipped)
- `personal/` — author's own setup, not promoted (not shipped)
- `in-progress/` — drafts (not shipped)
- `deprecated/` — retired (not shipped)

Supporting infrastructure:
- `.claude-plugin/plugin.json` — declares the plugin name and the list of shipped skill folders.
- `README.md` (top-level) + each bucket's `README.md` — human-facing skill catalog.
- `CONTEXT.md` — the project's domain glossary (canonical terms).
- `CLAUDE.md` — the in-repo guide for editing this repo correctly.
- `docs/invocation.md`, `docs/adr/` — the user/model-invocation definition and Architecture Decision Records.
- `.out-of-scope/` — durable "won't do" decisions (so they aren't re-litigated).
- `.changeset/` — changesets; `.github/workflows/release.yml` auto-versions on push to `main`.
- `scripts/link-skills.sh`, `scripts/list-skills.sh` — local dev helpers.

## 3. Core architecture & invariants

- **Invocation axis.** Every skill is either **user-invoked** (frontmatter `disable-model-invocation: true`; reachable only by a human typing the name; its `description` is human-facing with no trigger phrasing) or **model-invoked** (default; reachable by model or user; `description` keeps rich "Use when…" trigger phrasing). **Hard rule:** a user-invoked skill may invoke model-invoked skills but never another user-invoked one.
- **Registration lockstep.** A shipped skill must appear in three places at once: the top-level `README.md`, its bucket `README.md`, and `.claude-plugin/plugin.json`. Add/remove/rename → update all three.
- **Dependency convention.** Skills depend on each other via **`/skill`-style prose invocation** ("run the `/grilling` skill"), never deep cross-file links. Shared reference docs live inside the owning skill's folder.
- **Hard vs soft dependencies** (ADR 0001). `to-issues`, `to-prd`, `triage` *hard*-depend on per-repo config from `/setup-skills` (issue tracker, triage labels, doc layout) and must point to it; `tdd`, `diagnosing-bugs`, `improve-codebase-architecture` only *soft*-depend on the domain glossary/ADRs and degrade gracefully.
- **Knowledge capture.** `CONTEXT.md` = glossary; `docs/adr/` = decisions; `.out-of-scope/` = rejected requests. All Markdown; all lazy-created.

## 4. Skill inventory (18 shipped)

**Engineering — user-invoked:** `ask-router` (router over user-invoked skills), `grill-with-docs` (interview + domain-model docs), `triage` (issue/PR state machine), `improve-codebase-architecture` (deepening-opportunity scan + HTML report), `setup-skills` (per-repo config), `to-issues` (plan → vertical-slice issues), `to-prd` (conversation → PRD), `prototype` (throwaway terminal app or toggleable UI variations).

**Engineering — model-invoked:** `diagnosing-bugs` (reproduce→minimise→hypothesise→instrument→fix→regression-test), `tdd` (red-green-refactor, one vertical slice at a time), `artifact-driven-tdd` *(fork)* (test-first where understanding the artifact's I/O contract comes first), `domain-modeling` (build/sharpen the domain model; *(fork)* + artifact contracts), `codebase-design` (deep-module vocabulary).

**Productivity — user-invoked:** `grill-me` (interview for non-code plans), `handoff` (compact conversation into a handoff doc), `teach` (multi-session teaching workspace), `writing-great-skills` (skill-writing reference).

**Productivity — model-invoked:** `grilling` (the reusable interview loop; *(fork)* + Decision Card mode).

**Misc:** `git-guardrails-claude-code`, `migrate-to-shoehorn`, `scaffold-exercises`, `setup-pre-commit`.

*Not shipped (drafts/retired):* `implement`, `resolving-merge-conflicts` (engineering drafts), plus folders under `in-progress/`, `personal/`, `deprecated/`.

## 5. What this fork changed

**Skill evolution (the "artifact-driven" layer):**
- New skill `artifact-driven-tdd` — for pipelines, parsers, indexers, schema-shaped work.
- `grilling` — new **Decision Card mode** for artifact/contract-shaped decisions.
- `domain-modeling` — new **"Capture artifact contracts"** discipline.
- `grill-with-docs` — new **closed-loop mode** (validate one step at a time).
- **Three-Piece Delivery** (inside `artifact-driven-tdd`): every data-artifact stage ships tests + explanatory notebook + audit summary.

**Rebrand / housekeeping:**
- Plugin & package name: `mattpocock-skills` → `HanzheLee-skills`; install target → `HanzheLee/skills`.
- Skills renamed: `setup-matt-pocock-skills` → `setup-skills`; `ask-matt` → `ask-router` (all internal references updated).
- `LICENSE`: dual copyright (upstream Matt Pocock + HanzheLee). `CHANGELOG.md`: fresh fork history. README: stripped upstream newsletter/banner; added a "What this fork adds" section.

## 6. Design philosophy

The **original** repo optimizes for *architecture*: four pillars — grilling for alignment, a shared `CONTEXT.md` language, red-green-refactor feedback loops, deep-module design — all assuming the unit of understanding is **code structure**.

This fork adds a complementary layer for **data-shaped work**, where the failure mode differs: the agent doesn't understand the *contract of an artifact* (a parsed file, an indexed dataset, a transformed table). When the contract is wrong, code quality is moot — you get a clean implementation of the wrong shape. Three ideas:

1. **Understanding before code** — the first deliverable is a human-readable statement of the artifact's contract (tiny fixtures, readable tables, short JSON); the formal parser is written *from* it.
2. **Decisions grounded in artifacts, not abstractions** — Decision Cards replace open-ended grilling for contract-shaped choices; every question is pinned to a concrete artifact with a sample output and the test that catches a wrong choice.
3. **The audit is the control surface** — a stage too complex to hold in your head gets three-piece delivery (tests + notebook + audit summary) so a human can govern it without reading the implementation.

This **composes with, not replaces**, the original: `grilling` +Decision Cards, `domain-modeling` +artifact contracts, `grill-with-docs` +closed-loop, `tdd` +sibling `artifact-driven-tdd`.

## 7. Current state

- Commits: `3a32236` (skill evolution + rebrand), `8e94b0f` (README docs). Pushed to `origin` = `https://github.com/HanzheLee/skills`; `upstream` = mattpocock/skills (for future sync).
- `plugin.json` valid, 18 skills, all paths resolve. Release is automated via changesets on push to `main`.

## 中文摘要

**HanzheLee/skills** 是 [mattpocock/skills](https://github.com/mattpocock/skills) 的 fork——一个由 Markdown `SKILL.md` 组成的 Claude Code 技能插件，没有应用代码、没有构建、没有测试套件。安装：`npx skills@latest add HanzheLee/skills`。

**结构**：技能按 `engineering / productivity / misc`（已发布）与 `personal / in-progress / deprecated`（未发布）分桶；每个技能是一个文件夹 + `SKILL.md`。已发布技能必须在「顶层 README、桶 README、`plugin.json`」三处同步登记。

**核心架构**：每个技能分**用户调用**（`disable-model-invocation: true`，只能人手输入）与**模型调用**（默认，带触发短语可被自动调用）；硬规则：用户调用型不能调用另一个用户调用型。技能间依赖用 `/skill` 散文式调用表达，不做跨文件硬链接。`CONTEXT.md` 是术语表，`docs/adr/` 是架构决策，`.out-of-scope/` 是「不做」决策库。

**已发布 18 个技能**（工程/生产力/杂项），覆盖：对齐式访谈（grill 系列）、领域建模、TDD、调试、问题分流、PRD/issue 拆分、原型、架构改进等。

**本 fork 的改动**：新增 `artifact-driven-tdd`；`grilling` 加决策卡模式；`domain-modeling` 加产物契约；`grill-with-docs` 加闭环模式；引入「三件套交付」（测试 + 说明 notebook + 审计摘要）。并完成重命名/品牌化（`setup-skills`、`ask-router`、`HanzheLee-skills`、双版权 LICENSE、新 CHANGELOG）。

**设计哲学**：原项目优化「架构理解」（代码结构），本 fork 针对数据型工作补充「**以产物为中心的理解**」——契约错了，代码再干净也是错的形状。三条主张：先理解再写代码、决策绑定具体产物而非抽象、审计摘要作为人的控制面。与原技能**组合而非替换**。
