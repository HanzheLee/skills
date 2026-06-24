"""Layer 3b — opt-in LLM replay of the behavior fixtures.

The deterministic layer (``test_research_behaviors.py``) proves each fixture's
``expected`` is pinned to a real Contract sentence. It never runs a skill. This
module is the human/LLM-replay path: it feeds each fixture's input to the named
skill as a prompt, calls a fixed model, and loosely checks the reply against the
fixture's ``expected``.

It is OFF by default and costs tokens, so it gates on two switches:

  - ``REPLAY=1``        — collect this module at all (otherwise every test skips).
  - ``ANTHROPIC_API_KEY`` — actually call the model (otherwise each test skips
                            with a reason; the deterministic layer still runs).

Run a sample replay with::

    REPLAY=1 ANTHROPIC_API_KEY=sk-... REPLAY_MODEL=claude-sonnet-4-5 uv run pytest tests/test_research_behaviors_replay.py

``anthropic`` is not in the required dev group; install it on demand
(``uv pip install anthropic``) for replay only. The matcher is deliberately
lenient (substring verdict/severity + safe-wording presence + forbidden-wording
absence) — this is a scaffold, not a regression snapshot.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
import yaml

from conftest import BEHAVIORS_DIR, RESEARCH_DIR

# Off by default: collecting this module does nothing unless REPLAY=1.
pytestmark = pytest.mark.skipif(
    not os.getenv("REPLAY"),
    reason="set REPLAY=1 to run the opt-in LLM behavior replay",
)

REPLAY_MODEL = os.environ.get("REPLAY_MODEL", "claude-sonnet-4-5")
# Which ``expected`` key each skill speaks in its reply.
PRIMARY_FIELD = {
    "data-protocol-audit": "verdict",
    "result-claim-audit": "severity",
    "artifact-promotion-audit": "verdict",
    "notebook-audit": "verdict",
    "evidence-map": "supported",
    "research-decision-map": "action",
    "research-output-profiles": "action",
}


def _load_cases() -> list[tuple[str, dict]]:
    cases = []
    for path in sorted(BEHAVIORS_DIR.glob("*/*.yaml")):
        fx = yaml.safe_load(path.read_text(encoding="utf-8"))
        cases.append((f"{path.parent.name}/{path.name}", fx))
    return cases


CASES = _load_cases()


def _skill_body(skill: str) -> str:
    path = RESEARCH_DIR / skill / "SKILL.md"
    text = path.read_text(encoding="utf-8")
    # Strip frontmatter; keep the Contract + Process as the skill's instructions.
    lines = text.splitlines()
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    return "\n".join(lines[end + 1 :]) if end is not None else text


def _render_prompt(fx: dict) -> str:
    skill = fx["skill"]
    field = PRIMARY_FIELD.get(skill, "verdict")
    return (
        f"You are the `{skill}` research skill. Follow your Contract and Process.\n\n"
        f"{_skill_body(skill)}\n\n"
        f"---\nScenario input (YAML):\n{yaml.safe_dump(fx.get('input', {}), sort_keys=False)}"
        f"---\nAct as this skill on the input. First state the single `{field}` "
        f"value you would produce, then one line of justification."
    )


def _matches(reply: str, fx: dict) -> list[str]:
    """Lenient checks; returns a list of mismatch descriptions (empty = pass)."""
    low = reply.lower()
    exp = fx.get("expected", {}) or {}
    problems: list[str] = []

    field = PRIMARY_FIELD.get(fx["skill"], "verdict")
    if field in exp and str(exp[field]).lower() not in low:
        problems.append(f"expected {field}={exp[field]!r} not stated in reply")

    for word in exp.get("safe_wording_contains", []) or []:
        if word.lower() not in low:
            problems.append(f"safe wording {word!r} absent from reply")
    for word in exp.get("forbidden_wording", []) or []:
        if word.lower() in low:
            problems.append(f"forbidden wording {word!r} present in reply")
    return problems


@pytest.mark.parametrize("label,fx", CASES, ids=[c[0] for c in CASES])
def test_replay_fixture(label, fx):
    pytest.importorskip("anthropic", reason="install anthropic for replay")
    if not os.getenv("ANTHROPIC_API_KEY"):
        pytest.skip("ANTHROPIC_API_KEY not set")

    import anthropic  # local import; not a required dependency

    client = anthropic.Anthropic()
    reply = client.messages.create(
        model=REPLAY_MODEL,
        max_tokens=512,
        messages=[{"role": "user", "content": _render_prompt(fx)}],
    )
    text = "".join(block.text for block in reply.content if block.type == "text")
    problems = _matches(text, fx)
    assert not problems, f"{label}: replay mismatches: {problems}\n--- reply ---\n{text}"
