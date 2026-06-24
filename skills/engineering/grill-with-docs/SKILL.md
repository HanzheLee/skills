---
name: grill-with-docs
description: A relentless interview to sharpen a plan or design, which also creates docs (ADR's and glossary) as we go.
disable-model-invocation: true
---

# Grill With Docs

Run a `/grilling` session, using the `/domain-modeling` skill.

## Closed-loop mode

When the user says `closed-loop`, constrain the session to **one artifact or processing step at a time**:

- **Emit an Active Profile Block first** (see `/research-output-profiles`) before the loop starts, naming the profile this effort serves, its source-file path, and the target claim IDs. The closed loop runs inside that profile's discipline.
- Validate that step's input/output contract before moving on to the next.
- For any ambiguous choice, use a **Decision Card** (see Decision Card Mode in `/grilling`).
- Require a notebook-style visualization of the step's output before considering the step done.
- **Stop rule:** if the user cannot explain the artifact after seeing the notebook — its profile, its allowed/forbidden claims, and which test catches the worst error — do not proceed to the next step. Re-run closed-loop on the same step with a smaller fixture or a sharper Decision Card.
- Defer whole-architecture questions to a later pass — this mode is about nailing one leg of the journey, not mapping the whole route.

Closed-loop composes with `/domain-modeling`: capture each step's contract in `CONTEXT.md` as you close it (see "Capture artifact contracts" in `/domain-modeling`).
