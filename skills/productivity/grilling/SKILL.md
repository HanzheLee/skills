---
name: grilling
description: Interview the user relentlessly about a plan or design. Use when the user wants to stress-test a plan before building, or uses any 'grill' trigger phrases.
---

Interview me relentlessly about every aspect of this plan until we reach a shared understanding. Walk down each branch of the design tree, resolving dependencies between decisions one-by-one. For each question, provide your recommended answer.

Ask the questions one at a time, waiting for feedback on each question before continuing. Asking multiple questions at once is bewildering.

If a question can be answered by exploring the codebase, explore the codebase instead.

## Decision Card Mode

When the user says `decision-card`, or when the work is artifact- or contract-shaped (parsers, pipelines, schema migrations, ETL — anything where the *shape of the output* is the real question), switch from open-ended interview to **Decision Cards**.

Format every question as a card with:

1. **Affected artifact/file** — the concrete output this choice changes.
2. **Options A/B/C** — each with a *concrete output difference*, not a vague stance.
3. **A sample** (≤5 lines) — a tiny table or JSON snippet showing what each option produces.
4. **Recommended default** + one line of reasoning.
5. **The test that would catch a wrong choice.**

The user answers only `A`, `B`, `C`, or `defer`.

Rules in this mode:

- Never ask an abstract architectural question directly. Every question is grounded in a concrete artifact and its output.
- Still ask one card at a time and wait — the one-question-at-a-time discipline above still holds.
- If a choice can be settled by reading existing output or code, do that instead of asking.
