"""Layer 3 — behavior-fixture invariants for the research skills.

Where ``test_research_formats.py`` checks that the skills' *format files* are
internally consistent and that hand-written *documents* obey the structural
rules, this file checks that hand-written *scenarios* pin a skill's behavior to
its own Contract. Each fixture under ``tests/fixtures/behaviors/<skill>/*.yaml``
is a case that says "given this input, this skill's Contract forces this
verdict / stop / route". The test mechanically proves the link by locating the
Contract sentence the fixture pins to — so a reworded Contract line breaks every
fixture that relied on it (the same drift protection Layer 2 gives formats).

Still deterministic: no skill is executed and no LLM is called — text only. The
opt-in LLM replay lives in ``test_research_behaviors_replay.py``.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

from conftest import (
    BEHAVIORS_DIR,
    CLAIM_IMPACT,
    CITATION_ROLES,
    DATA_PROTOCOL_VERDICTS,
    DIRECTNESS,
    FINDING_SEVERITY,
    GRANULARITY,
    NOTEBOOK_VERDICTS,
    PROFILES,
    PROMOTION_VERDICTS,
    RESEARCH_DIR,
    RESEARCH_SKILLS,
    SEVERITY,
    SOURCE_PARTITIONS,
    TICKET_TYPES,
    contract_bullets,
    contract_field,
    normalize_phrase,
)

PROMOTION_RULES_PATH = RESEARCH_DIR / "research-output-profiles" / "PROMOTION-RULES.md"

# Verdicts that count as a refusal/block (so the case must pin a Forbidden line,
# a Stop condition, or a forbidden transition).
NEGATIVE_VERDICTS = {"block", "do_not_promote", "fail"}

# Forbidden bullets that are meta-rules (about how the skill behaves once it has
# a verdict) rather than input-triggered red lines, so no fixture needs to fire
# on them. Listed as normalized substrings.
EXEMPT_FORBIDDEN: dict[str, list[str]] = {
    "artifact-promotion-audit": ["a hard refusal cannot be repaired"],
}

# Which verdict enum applies to a skill's ``expected.verdict``.
VERDICT_ENUMS = {
    "data-protocol-audit": DATA_PROTOCOL_VERDICTS,
    "artifact-promotion-audit": PROMOTION_VERDICTS,
    "notebook-audit": NOTEBOOK_VERDICTS,
}


def _skill_path(skill: str) -> Path:
    return RESEARCH_DIR / skill / "SKILL.md"


def _norm_lines(text: str) -> list[str]:
    return [normalize_phrase(line) for line in text.splitlines() if line.strip()]


def _forbidden_candidates(skill: str) -> list[str]:
    cands = [normalize_phrase(b) for b in contract_bullets(_skill_path(skill), "Forbidden")]
    # The promotion audit also refuses on PROMOTION-RULES red lines verbatim.
    if skill == "artifact-promotion-audit":
        cands += _norm_lines(PROMOTION_RULES_PATH.read_text(encoding="utf-8"))
    return cands


def _stop_candidates(skill: str) -> list[str]:
    return [normalize_phrase(b) for b in contract_bullets(_skill_path(skill), "Stop conditions")]


def _output_candidates(skill: str) -> list[str]:
    p = _skill_path(skill)
    return [normalize_phrase(contract_field(p, "Outputs")), normalize_phrase(contract_field(p, "Postconditions"))]


def _contains(candidates: list[str], phrase: str) -> bool:
    needle = normalize_phrase(phrase)
    return bool(needle) and any(needle in c for c in candidates)


# ---------------------------------------------------------------------------
# per-fixture validation
# ---------------------------------------------------------------------------


def _envelope_violations(fx: dict) -> list[str]:
    v: list[str] = []
    for key in ("case_id", "skill", "input", "expected"):
        if key not in fx:
            v.append(f"missing top-level key: {key}")
    if v:
        return v
    slug = str(fx["skill"]).replace("-", "_")
    cid = str(fx["case_id"]).strip()
    if cid != slug and not cid.startswith(slug + "_"):
        v.append(f"case_id {cid!r} not prefixed by skill slug {slug!r}")
    if fx["skill"] not in RESEARCH_SKILLS:
        v.append(f"skill {fx['skill']!r} is not one of the 7 research skills")
    if not isinstance(fx.get("input"), dict):
        v.append("input must be a mapping")
    if not isinstance(fx.get("expected"), dict):
        v.append("expected must be a mapping")
    return v


def _enum_violations(fx: dict) -> list[str]:
    v: list[str] = []
    skill = fx["skill"]
    inp = fx.get("input", {}) or {}
    exp = fx.get("expected", {}) or {}

    def check(val, allowed, label):
        if str(val).strip() not in allowed:
            v.append(f"{label} {val!r} not in {sorted(allowed)}")

    # Profiles — a null profile is a deliberate "absent/unknown" case, not a
    # bad enum value, so skip None.
    for k in ("active_profile", "from_profile", "to_profile", "session_active_profile", "producer_profile"):
        if inp.get(k) is not None and k in inp:
            check(inp[k], PROFILES, f"input.{k}")
    if inp.get("source_partition") is not None:
        check(inp["source_partition"], SOURCE_PARTITIONS, "input.source_partition")
    if "verdict" in exp and skill in VERDICT_ENUMS:
        check(exp["verdict"], VERDICT_ENUMS[skill], "expected.verdict")
    # `severity` is the CLAIM severity enum, only meaningful for result-claim-audit.
    if "severity" in exp and skill == "result-claim-audit":
        check(exp["severity"], SEVERITY, "expected.severity")
    # data-protocol-audit findings use a different severity scale.
    if "finding_severity" in exp and skill == "data-protocol-audit":
        check(exp["finding_severity"], FINDING_SEVERITY, "expected.finding_severity")
    if skill == "evidence-map":
        src = inp.get("source", {}) or {}
        if "granularity" in src:
            check(src["granularity"], GRANULARITY, "input.source.granularity")
        if "directness" in src:
            check(src["directness"], DIRECTNESS, "input.source.directness")
        if "citation_role" in src:
            check(src["citation_role"], CITATION_ROLES, "input.source.citation_role")
    if skill == "research-decision-map":
        ticket = inp.get("ticket", {}) or {}
        if "type" in ticket:
            check(ticket["type"], TICKET_TYPES, "input.ticket.type")
        if "claim_impact" in ticket:
            check(ticket["claim_impact"], CLAIM_IMPACT, "input.ticket.claim_impact")
    return v


def _has_negative_signal(fx: dict) -> bool:
    """The expectation asserts a refusal/block/stop, so it must pin a red-line."""
    exp = fx.get("expected", {}) or {}
    if str(exp.get("verdict", "")).strip() in NEGATIVE_VERDICTS:
        return True
    if str(exp.get("severity", "")).strip() == "forbidden":
        return True
    if str(exp.get("action", "")).strip() == "stop_and_ask":
        return True
    if exp.get("hard_refusal") is True:
        return True
    if exp.get("supported") is False:
        return True
    return False


def _trace_violations(fx: dict) -> list[str]:
    v: list[str] = []
    skill = fx["skill"]
    exp = fx.get("expected", {}) or {}
    has_fl, has_sc, has_tr = "forbidden_line" in exp, "stop_condition" in exp, "transition_rule" in exp
    has_or, has_ref = "output_rule" in exp, "references" in exp
    neg_key = has_fl or has_sc or has_tr
    pos_key = has_or or has_ref

    if not (neg_key or pos_key):
        v.append("expected must pin a trace key: forbidden_line/stop_condition/transition_rule (negative) or output_rule/references (positive)")
    if _has_negative_signal(fx) and not neg_key:
        v.append("negative verdict/severity/action/stop requires forbidden_line/stop_condition/transition_rule")

    # Validate every present key resolves to its Contract home.
    if has_fl and not _contains(_forbidden_candidates(skill), exp["forbidden_line"]):
        v.append(f"forbidden_line not in Contract Forbidden (or PROMOTION-RULES): {exp['forbidden_line']!r}")
    if has_sc and not _contains(_stop_candidates(skill), exp["stop_condition"]):
        v.append(f"stop_condition not in Contract Stop conditions: {exp['stop_condition']!r}")
    if has_tr:
        if skill != "artifact-promotion-audit":
            v.append("transition_rule is only valid for artifact-promotion-audit")
        elif not _contains(_norm_lines(PROMOTION_RULES_PATH.read_text(encoding="utf-8")), exp["transition_rule"]):
            v.append(f"transition_rule not in PROMOTION-RULES.md: {exp['transition_rule']!r}")
    if has_or and not _contains(_output_candidates(skill), exp["output_rule"]):
        v.append(f"output_rule not in Contract Outputs/Postconditions: {exp['output_rule']!r}")
    if has_ref:
        body = _skill_path(skill).read_text(encoding="utf-8")
        for ref in exp["references"]:
            if ref not in body:
                v.append(f"reference not found in SKILL.md body: {ref!r}")
    return v


def fixture_violations(fx: dict) -> list[str]:
    return _envelope_violations(fx) + _enum_violations(fx) + _trace_violations(fx)


# ---------------------------------------------------------------------------
# tests
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def behaviors() -> list[tuple[Path, dict]]:
    paths = sorted(BEHAVIORS_DIR.glob("*/*.yaml"))
    return [(p, yaml.safe_load(p.read_text(encoding="utf-8"))) for p in paths]


def test_contract_field_extractor_is_sane():
    # A broken extractor would silently pass every traceability check.
    p = _skill_path("data-protocol-audit")
    assert contract_field(p, "Forbidden"), "Forbidden field came back empty"
    assert len(contract_bullets(p, "Forbidden")) >= 8
    assert normalize_phrase("Runtime/Debug output — `df.head()`!") == "runtime debug output df head"


def test_behavior_fixtures_exist(behaviors):
    # Guard against the glob finding nothing (a vacuous green).
    assert behaviors, f"no behavior fixtures found under {BEHAVIORS_DIR}"


def test_case_ids_are_unique(behaviors):
    ids = [fx["case_id"] for _, fx in behaviors]
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    assert not dupes, f"duplicate case_ids: {dupes}"


def test_every_behavior_fixture_is_well_formed(behaviors):
    problems = []
    for path, fx in behaviors:
        for msg in fixture_violations(fx):
            problems.append(f"{path.parent.name}/{path.name}: {msg}")
    assert not problems, "behavior fixture violations:\n  " + "\n  ".join(problems)


def test_every_forbidden_bullet_is_covered(behaviors):
    # Drift protection: every non-exempt Forbidden bullet must have a fixture
    # whose pinned forbidden_line normalizes to a substring of it. Adding a new
    # red line to a Contract without a fixture fails here.
    by_skill: dict[str, list[dict]] = {}
    for _, fx in behaviors:
        by_skill.setdefault(fx["skill"], []).append(fx)
    problems = []
    for skill in RESEARCH_SKILLS:
        bullets = contract_bullets(_skill_path(skill), "Forbidden")
        exempts = [normalize_phrase(e) for e in EXEMPT_FORBIDDEN.get(skill, [])]
        for bullet in bullets:
            nb = normalize_phrase(bullet)
            if any(ex and ex in nb for ex in exempts):
                continue
            covered = any(
                "forbidden_line" in fx["expected"]
                and normalize_phrase(fx["expected"]["forbidden_line"]) in nb
                for fx in by_skill.get(skill, [])
            )
            if not covered:
                problems.append(f"{skill}: uncovered Forbidden bullet: {bullet!r}")
    assert not problems, "uncovered Forbidden bullets (add a fixture or exempt):\n  " + "\n  ".join(
        problems
    )
