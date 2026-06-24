# Skills For Real Engineers

My agent skills that I use every day to do real engineering - not vibe coding.

Developing real applications is hard. Approaches like GSD, BMAD, and Spec-Kit try to help by owning the process. But while doing so, they take away your control and make bugs in the process hard to resolve.

These skills are designed to be small, easy to adapt, and composable. They work with any model. They're based on decades of engineering experience. Hack around with them. Make them your own. Enjoy.

This is a fork of [mattpocock/skills](https://github.com/mattpocock/skills) that adds an **artifact-driven understanding** layer for data-shaped work (pipelines, parsers, indexers). See [What this fork adds](#what-this-fork-adds) below.

## Quickstart (30-second setup)

1. Run the skills.sh installer:

```bash
npx skills@latest add HanzheLee/skills
```

2. Pick the skills you want, and which coding agents you want to install them on. **Make sure you select `/setup-skills`**.

3. Run `/setup-skills` in your agent. It will:
   - Ask you which issue tracker you want to use (GitHub, Linear, or local files)
   - Ask you what labels you apply to tickets when you triage them (`/triage` uses labels)
   - Ask you where you want to save any docs we create

4. Bam - you're ready to go.

## What this fork adds

The original repo optimizes for **architecture** — its four pillars (grilling for alignment, a shared `CONTEXT.md` language, red-green-refactor loops, deep-module design) assume the unit of understanding is *code structure*. This fork adds a complementary layer for **data-shaped work**, where the failure mode is different: the agent doesn't understand the *contract of an artifact* (a parsed file, an indexed dataset, a transformed table). When the contract is wrong, code quality is moot — you get a clean implementation of the wrong shape.

### Modifications

- **New skill: [`/artifact-driven-tdd`](./skills/engineering/artifact-driven-tdd/SKILL.md)** — test-first development where the first goal is human understanding of an artifact's input/output contract. For pipelines, parsers, indexers, and schema-shaped systems.
- **[`/grilling`](./skills/productivity/grilling/SKILL.md) — Decision Card mode** — for artifact/contract-shaped decisions, each question becomes a card: the affected artifact, options A/B/C with concrete output differences, a ≤5-line sample, the recommended default, and the test that would catch a wrong choice. You answer only `A` / `B` / `C` / `defer`.
- **[`/domain-modeling`](./skills/engineering/domain-modeling/SKILL.md) — artifact contracts** — capture an artifact's contract in `CONTEXT.md` (input sources/formats, output schema, red lines/invariants, primary keys and relationships, eligibility/quarantine rules), alongside but separate from the terminology glossary.
- **[`/grill-with-docs`](./skills/engineering/grill-with-docs/SKILL.md) — closed-loop mode** — validate one artifact/step's contract at a time before moving on; use Decision Cards for ambiguous choices; defer whole-architecture questions to a later pass.
- **Three-Piece Delivery** (in `artifact-driven-tdd`) — every data-artifact stage ships **tests + an explanatory notebook + an audit summary**.
- **Renames (fork housekeeping)** — `setup-matt-pocock-skills` → `setup-skills`; `ask-matt` → `ask-router`. Install target: `HanzheLee/skills`.

### Design philosophy: artifact-driven understanding

Three ideas, layered on top of the original:

1. **Understanding before code.** The first deliverable is a human-readable statement of the artifact's contract — tiny fixtures, readable tables, short JSON. The formal parser/indexer is written *from* that contract, not before it. (The original's "small deliberate steps" applied to data: one small fixture → one understood row → repeat.)
2. **Decisions grounded in artifacts, not abstractions.** Decision Cards replace open-ended architectural grilling for contract-shaped choices. Every question is pinned to a concrete artifact, shows the concrete output difference per option, and names the test that would catch a wrong choice. Abstract questions ("should this be a class?") are forbidden; every question produces a sample you can eyeball.
3. **The audit is the control surface.** A stage too complex to hold in your head gets a three-piece delivery — tests, an explanatory notebook, and an audit summary — so a human can govern it without reading the implementation.

This **composes with, not replaces**, the original skills: `grilling` gains Decision Cards, `domain-modeling` gains artifact contracts, `grill-with-docs` gains closed-loop mode, and `tdd` gains a sibling (`artifact-driven-tdd`) for contract-shaped work.

### 中文摘要

本仓库是 [mattpocock/skills](https://github.com/mattpocock/skills) 的 fork，在原有「架构对齐 + 共享语言 + TDD 反馈环 + 深模块设计」之上，新增一层面向**数据型工作**（管道、解析器、索引器、schema）的设计哲学——**以产物为中心的理解（artifact-driven understanding）**。

核心改动：
- **新增 `/artifact-driven-tdd`**：先让人看懂产物的输入/输出契约，再写实现。测试同时承担「验证」与「产出可读样本（表格/JSON）」两重职责。
- **`/grilling` 决策卡模式**：把抽象提问换成绑定到具体产物的 A/B/C 选项，每项给出输出样例与「能抓住错误选择的测试」，用户只回答 A/B/C/defer。
- **`/domain-modeling` 产物契约**：在 `CONTEXT.md` 记录产物的输入源、输出 schema、红线/不变量、主键与关系、准入/隔离规则，与术语表并列但分开。
- **`/grill-with-docs` 闭环模式**：一次只验证一个产物/步骤的契约，再进入下一步；整体架构问题延后。
- **三件套交付**：每个产物阶段同时交付「测试 + 说明 notebook + 审计摘要」，审计摘要就是人对复杂阶段的控制面。

设计立场：代码型工作失败在「不懂架构」，数据型工作失败在「不懂产物契约」——契约错了，代码再干净也是错的形状。所以第一目标是让人看懂契约，而非追求代码质量。本层与原技能**组合而非替换**。

命名上：`setup-matt-pocock-skills` → `setup-skills`，`ask-matt` → `ask-router`；仓库已重命名为 `HanzheLee/skills`。

## Why These Skills Exist

I built these skills as a way to fix common failure modes I see with Claude Code, Codex, and other coding agents.

### #1: The Agent Didn't Do What I Want

> "No-one knows exactly what they want"
>
> David Thomas & Andrew Hunt, [The Pragmatic Programmer](https://www.amazon.co.uk/Pragmatic-Programmer-Anniversary-Journey-Mastery/dp/B0833F1T3V)

**The Problem**. The most common failure mode in software development is misalignment. You think the dev knows what you want. Then you see what they've built - and you realize it didn't understand you at all.

This is just the same in the AI age. There is a communication gap between you and the agent. The fix for this is a **grilling session** - getting the agent to ask you detailed questions about what you're building.

**The Fix** is to use:

- [`/grill-me`](./skills/productivity/grill-me/SKILL.md) - for non-code uses
- [`/grill-with-docs`](./skills/engineering/grill-with-docs/SKILL.md) - same as [`/grill-me`](./skills/productivity/grill-me/SKILL.md), but adds more goodies (see below)

These are my most popular skills. They help you align with the agent before you get started, and think deeply about the change you're making. Use them _every_ time you want to make a change.

### #2: The Agent Is Way Too Verbose

> With a ubiquitous language, conversations among developers and expressions of the code are all derived from the same domain model.
>
> Eric Evans, [Domain-Driven-Design](https://www.amazon.co.uk/Domain-Driven-Design-Tackling-Complexity-Software/dp/0321125215)

**The Problem**: At the start of a project, devs and the people they're building the software for (the domain experts) are usually speaking different languages.

I felt the same tension with my agents. Agents are usually dropped into a project and asked to figure out the jargon as they go. So they use 20 words where 1 will do.

**The Fix** for this is a shared language. It's a document that helps agents decode the jargon used in the project.

<details>
<summary>
Example
</summary>

Here's an example `CONTEXT.md`. Which one is easier to read?

- **BEFORE**: "There's a problem when a lesson inside a section of a course is made 'real' (i.e. given a spot in the file system)"
- **AFTER**: "There's a problem with the materialization cascade"

This concision pays off session after session.

</details>

This is built into [`/grill-with-docs`](./skills/engineering/grill-with-docs/SKILL.md). It's a grilling session, but that helps you build a shared language with the AI, and document hard-to-explain decisions in ADR's.

It's hard to explain how powerful this is. It might be the single coolest technique in this repo. Try it, and see.

> [!TIP]
> A shared language has many other benefits than reducing verbosity:
>
> - **Variables, functions and files are named consistently**, using the shared language
> - As a result, the **codebase is easier to navigate** for the agent
> - The agent also **spends fewer tokens on thinking**, because it has access to a more concise language

### #3: The Code Doesn't Work

> "Always take small, deliberate steps. The rate of feedback is your speed limit. Never take on a task that’s too big."
>
> David Thomas & Andrew Hunt, [The Pragmatic Programmer](https://www.amazon.co.uk/Pragmatic-Programmer-Anniversary-Journey-Mastery/dp/B0833F1T3V)

**The Problem**: Let's say that you and the agent are aligned on what to build. What happens when the agent _still_ produces crap?

It's time to look at your feedback loops. Without feedback on how the code it produces actually runs, the agent will be flying blind.

**The Fix**: You need the usual tranche of feedback loops: static types, browser access, and automated tests.

For automated tests, a red-green-refactor loop is critical. This is where the agent writes a failing test first, then fixes the test. This helps give the agent a consistent level of feedback that results in far better code.

I've built a **[`/tdd`](./skills/engineering/tdd/SKILL.md) skill** you can slot into any project. It encourages red-green-refactor and gives the agent plenty of guidance on what makes good and bad tests.

For debugging, I've also built a **[`/diagnosing-bugs`](./skills/engineering/diagnosing-bugs/SKILL.md)** skill that wraps best debugging practices into a simple loop.

### #4: We Built A Ball Of Mud

> "Invest in the design of the system _every day_."
>
> Kent Beck, [Extreme Programming Explained](https://www.amazon.co.uk/Extreme-Programming-Explained-Embrace-Change/dp/0321278658)

> "The best modules are deep. They allow a lot of functionality to be accessed through a simple interface."
>
> John Ousterhout, [A Philosophy Of Software Design](https://www.amazon.co.uk/Philosophy-Software-Design-2nd/dp/173210221X)

**The Problem**: Most apps built with agents are complex and hard to change. Because agents can radically speed up coding, they also accelerate software entropy. Codebases get more complex at an unprecedented rate.

**The Fix** for this is a radical new approach to AI-powered development: caring about the design of the code.

This is built in to every layer of these skills:

- [`/to-prd`](./skills/engineering/to-prd/SKILL.md) quizzes you about which modules you're touching before creating a PRD

And crucially, [`/improve-codebase-architecture`](./skills/engineering/improve-codebase-architecture/SKILL.md) helps you rescue a codebase that has become a ball of mud. I recommend running it on your codebase once every few days.

### Summary

Software engineering fundamentals matter more than ever. These skills are my best effort at condensing these fundamentals into repeatable practices, to help you ship the best apps of your career. Enjoy.

## Reference

These split on one axis — who can invoke them. **User-invoked** skills are reachable only when you type them (e.g. `/grill-me`); their job is to orchestrate. **Model-invoked** skills can be invoked by you _or_ reached for automatically by the agent when the task fits; they hold the reusable discipline. A user-invoked skill may invoke model-invoked skills, but never another user-invoked one.

### Engineering

Skills I use daily for code work.

**User-invoked**

- **[ask-router](./skills/engineering/ask-router/SKILL.md)** — Ask which skill or flow fits your situation. A router over the user-invoked skills in this repo.
- **[grill-with-docs](./skills/engineering/grill-with-docs/SKILL.md)** — Grilling session that also builds your project's domain model, sharpening terminology and updating `CONTEXT.md` and ADRs inline.
- **[triage](./skills/engineering/triage/SKILL.md)** — Move issues through a state machine of triage roles.
- **[improve-codebase-architecture](./skills/engineering/improve-codebase-architecture/SKILL.md)** — Scan a codebase for deepening opportunities, present them as a visual HTML report, then grill through whichever one you pick.
- **[setup-skills](./skills/engineering/setup-skills/SKILL.md)** — Configure this repo for the engineering skills (issue tracker, triage labels, domain doc layout). Run once per repo before using the other engineering skills.
- **[to-issues](./skills/engineering/to-issues/SKILL.md)** — Break any plan, spec, or PRD into independently-grabbable issues using vertical slices.
- **[to-prd](./skills/engineering/to-prd/SKILL.md)** — Turn the current conversation into a PRD and publish it to the issue tracker. No interview — just synthesizes what you've already discussed.
- **[prototype](./skills/engineering/prototype/SKILL.md)** — Build a throwaway prototype to flesh out a design — either a runnable terminal app for state/business-logic questions, or several radically different UI variations toggleable from one route.

**Model-invoked**

- **[diagnosing-bugs](./skills/engineering/diagnosing-bugs/SKILL.md)** — Disciplined diagnosis loop for hard bugs and performance regressions: reproduce → minimise → hypothesise → instrument → fix → regression-test.
- **[tdd](./skills/engineering/tdd/SKILL.md)** — Test-driven development with a red-green-refactor loop. Builds features or fixes bugs one vertical slice at a time.
- **[artifact-driven-tdd](./skills/engineering/artifact-driven-tdd/SKILL.md)** — Test-first development where understanding the artifact's input/output contract comes first; for pipelines, parsers, and schema-shaped work.
- **[domain-modeling](./skills/engineering/domain-modeling/SKILL.md)** — Actively build and sharpen a project's domain model — challenge terms against the glossary, stress-test with edge-case scenarios, and update `CONTEXT.md` and ADRs inline.
- **[codebase-design](./skills/engineering/codebase-design/SKILL.md)** — Shared discipline and vocabulary for designing deep modules: a lot of behaviour behind a small interface, placed at a clean seam, testable through that interface.

### Productivity

General workflow tools, not code-specific.

**User-invoked**

- **[grill-me](./skills/productivity/grill-me/SKILL.md)** — Get relentlessly interviewed about a plan or design until every branch of the decision tree is resolved.
- **[handoff](./skills/productivity/handoff/SKILL.md)** — Compact the current conversation into a handoff document so another agent can continue the work.
- **[teach](./skills/productivity/teach/SKILL.md)** — Teach the user a new skill or concept over multiple sessions, using the current directory as a stateful teaching workspace.
- **[writing-great-skills](./skills/productivity/writing-great-skills/SKILL.md)** — Reference for writing and editing skills well: the vocabulary and principles that make a skill predictable.

**Model-invoked**

- **[grilling](./skills/productivity/grilling/SKILL.md)** — Interview the user relentlessly about a plan or design until every branch of the decision tree is resolved. The reusable loop behind `grill-me` and `grill-with-docs`.

### Research

Skills for research-shape work the engineering buckets do not cover — literature evidence, data-protocol red lines, claim matrices, notebook comprehension, research-question planning, and the output-profile discipline that keeps several deliverable shapes in one project from contaminating each other.

**User-invoked**

- **[research-decision-map](./skills/research/research-decision-map/SKILL.md)** — Plan a multi-session research effort as a decision map of investigation tickets, then drive each to a paper-claim-eligible resolution.
- **[research-output-profiles](./skills/research/research-output-profiles/SKILL.md)** — Define the output profiles a research project serves (course paper, publishable paper, shared foundation, demo, exploration) and the artifact roots, claim policies, and promotion rules each permits.

**Model-invoked**

- **[data-protocol-audit](./skills/research/data-protocol-audit/SKILL.md)** — Audit research data usage against source policy, identity keys, split/leakage, and paper-evidence eligibility. Use when a data pipeline, corpus, split, or retrieval index might violate the protocol, or an artifact is about to be cited as evidence.
- **[result-claim-audit](./skills/research/result-claim-audit/SKILL.md)** — Convert results into a claim matrix separating supported, weak, and forbidden claims with paper-safe wording. Use when results exist and you're writing up, or a draft makes claims that need checking against the evidence.
- **[artifact-promotion-audit](./skills/research/artifact-promotion-audit/SKILL.md)** — Judge whether a data artifact may move from a weaker output profile to a stricter one. Use when a course-paper or runtime artifact is about to be reused as paper evidence.
- **[evidence-map](./skills/research/evidence-map/SKILL.md)** — Map papers and reports onto an evidence table separating directness, support, and citation role. Use when doing a literature review or deciding what a source actually supports.
- **[notebook-audit](./skills/research/notebook-audit/SKILL.md)** — Review whether an explanatory notebook lets a human understand and govern a data-processing stage. Use when a pipeline stage ships a notebook as part of Three-Piece Delivery.

### Misc

Tools I keep around but rarely use.

- **[git-guardrails-claude-code](./skills/misc/git-guardrails-claude-code/SKILL.md)** — Set up Claude Code hooks to block dangerous git commands (push, reset --hard, clean, etc.) before they execute.
- **[migrate-to-shoehorn](./skills/misc/migrate-to-shoehorn/SKILL.md)** — Migrate test files from `as` type assertions to @total-typescript/shoehorn.
- **[scaffold-exercises](./skills/misc/scaffold-exercises/SKILL.md)** — Create exercise directory structures with sections, problems, solutions, and explainers.
- **[setup-pre-commit](./skills/misc/setup-pre-commit/SKILL.md)** — Set up Husky pre-commit hooks with lint-staged, Prettier, type checking, and tests.
