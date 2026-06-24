---
name: handoff
description: Compact the current conversation into a handoff document for another agent to pick up.
argument-hint: "What will the next session be used for?"
disable-model-invocation: true
---

Write a handoff document summarising the current conversation so a fresh agent can continue the work. Save to the temporary directory of the user's OS - not the current workspace.

Include a "suggested skills" section in the document, which suggests skills that the agent should invoke.

Do not duplicate content already captured in other artifacts (PRDs, plans, ADRs, issues, commits, diffs). Reference them by path or URL instead.

Redact any sensitive information, such as API keys, passwords, or personally identifiable information.

If the user passed arguments, treat them as a description of what the next session will focus on and tailor the doc accordingly.

## Research handoff mode

When the work is research-aware (the conversation touched output profiles, claim matrices, evidence maps, or decision-map tickets), add a research block to the handoff so a fresh session can re-open the exact state without re-litigating:

- **Active profile** and the **Profile source path** the session was working under.
- **Artifact registry path** — where the cross-profile artifact table lives.
- **Current decision-map path** — the map in progress, plus the ticket number to resume.
- **Current claim matrix path** and **current evidence map path** — if they exist.
- **Authoritative files to load first** — the Profiles config, the registry, the matrix; load these before acting.
- **Do not re-litigate** — decisions already settled (named here or in linked ADRs/tickets); resume from them.
- **Next smallest loop** — the one ticket or one comprehension gate to close next.
- **Suggested skills** — which research skill(s) the next session should invoke.
- **Human understanding checkpoint** — the comprehension question the next session must confirm before advancing.
