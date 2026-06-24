"""Intermediate-representation (IR) invariants for the research skills.

The research bucket ships persistent *format files* (``*-FORMAT.md``) that
downstream skills, tickets, and audits consume: claim matrices, evidence maps,
the Active Profile Block, the artifact registry, and so on. The hard part of a
research workflow is downstream consumption, so these formats must be stable and
internally consistent. This file locks both:

  - **Tier 1 — schema contracts**: each FORMAT file is internally consistent
    (the fields it *defines* match the row it *exemplifies*; every field bullet
    appears in its template) and the shared vocabularies (profiles, evidence
    levels, severity, granularity, citation roles, task types) agree across the
    files that must speak one language.
  - **Tier 2 — rule suites**: hand-written fixtures under ``fixtures/skills/``
    encode the load-bearing rules and are validated by small parsers in
    ``conftest`` (``parse_md_table``, ``parse_key_block``). Valid fixtures must
    pass clean; each invalid fixture must trip its specific rule.

Still static: no skill is executed and no LLM is called — text only.
"""

from __future__ import annotations

import re

from conftest import (
    APB_TASK_TYPES,
    CITATION_ROLES,
    EVIDENCE_LEVELS,
    FIXTURES_DIR,
    GRANULARITY,
    PROFILES,
    RESEARCH_DIR,
    SEVERITY,
    parse_key_block,
    parse_md_table,
    section,
)

# ---------------------------------------------------------------------------
# Canonical enums — imported from conftest (single source of truth). A drift
# away from these pinned values fails the relevant Tier-1 test.
# ---------------------------------------------------------------------------
# PROFILES, EVIDENCE_LEVELS, SEVERITY, GRANULARITY, CITATION_ROLES,
# APB_TASK_TYPES all come from conftest now.

# The seven FORMAT files (relative to the research bucket).
FORMATS = {
    "active_profile_block": RESEARCH_DIR
    / "research-output-profiles"
    / "ACTIVE-PROFILE-BLOCK.md",
    "profiles": RESEARCH_DIR
    / "research-output-profiles"
    / "PROFILES-FORMAT.md",
    "artifact_registry": RESEARCH_DIR
    / "research-output-profiles"
    / "ARTIFACT-REGISTRY-FORMAT.md",
    "decision_map": RESEARCH_DIR
    / "research-decision-map"
    / "DECISION-MAP-FORMAT.md",
    "claim_matrix": RESEARCH_DIR
    / "result-claim-audit"
    / "CLAIM-MATRIX-FORMAT.md",
    "evidence_map": RESEARCH_DIR
    / "evidence-map"
    / "EVIDENCE-MAP-FORMAT.md",
    "promotion_verdict": RESEARCH_DIR
    / "artifact-promotion-audit"
    / "PROMOTION-VERDICT-FORMAT.md",
}


def _read(name: str) -> str:
    return FORMATS[name].read_text(encoding="utf-8")


def _field_bullets(text: str) -> list[str]:
    """Names extracted from ``- **Name** — desc`` bullet lines."""
    out = []
    for line in text.splitlines():
        m = re.match(r"^\s*-\s+\*\*(.+?)\*\*", line)
        if m:
            out.append(m.group(1).strip())
    return out


def _bullet_for(text: str, field: str) -> str:
    """The full bullet line whose bold lead is *field* (or '')."""
    for line in text.splitlines():
        if re.match(rf"^\s*-\s+\*\*{re.escape(field)}\*\*", line):
            return line
    return ""


def _backtick_words(text: str) -> set[str]:
    return set(re.findall(r"`([A-Za-z0-9_]+)`", text))


def _enum_run(text: str) -> set[str]:
    """Backtick words that form a ``/``- or ``,``-separated enum run.

    Isolated backtick words in surrounding prose (an example ``supported``
    dropped into a sentence) are excluded, so a field's prose can name enum
    values in passing without polluting the extracted set.
    """
    out: set[str] = set()
    run = re.compile(r"`[A-Za-z0-9_]+`(?:(?:\s*[/,]\s*)`[A-Za-z0-9_]+`)+")
    for m in run.finditer(text):
        out |= set(re.findall(r"`([A-Za-z0-9_]+)`", m.group(0)))
    return out


# ===========================================================================
# Tier 0 — parser sanity (a broken parser would silently pass everything)
# ===========================================================================


def test_parse_md_table_roundtrip():
    header, rows = parse_md_table("| A | B |\n|---|---|\n| 1 | 2 |\n| 3 | 4 |")
    assert header == ["A", "B"]
    assert rows == [{"A": "1", "B": "2"}, {"A": "3", "B": "4"}]


def test_parse_md_table_skips_empty_schema_table():
    header, rows = parse_md_table("| Claim ID | Profile |\n|---|---|")
    assert header == ["Claim ID", "Profile"]
    assert rows == []


def test_parse_key_block_roundtrip():
    block = parse_key_block("Name: x\nList:\n  - a\n  - b\nEmpty:\nNext: y")
    assert block["Name"] == "x"
    assert block["List"] == ["a", "b"]
    assert block["Empty"] == ""
    assert block["Next"] == "y"


# ===========================================================================
# Tier 1 — schema-contract tests (no fixtures; test the FORMAT files)
# ===========================================================================

# --- table formats: defined fields == exemplified fields ---


def test_table_formats_are_internally_consistent():
    problems = []

    # claim_matrix + artifact_registry: bullet list == empty schema-table
    # header == example-row header.
    for name in ("claim_matrix", "artifact_registry"):
        body = _read(name)
        cols = section(body, "Columns")
        bullets = set(_field_bullets(cols))
        schema_hdr, _ = parse_md_table(cols)
        ex_hdr, _ = parse_md_table(section(body, "Example row"))
        if bullets != set(schema_hdr):
            problems.append(
                f"{name}: bullet fields {sorted(bullets)} != schema header "
                f"{sorted(set(schema_hdr))}"
            )
        if bullets != set(ex_hdr):
            problems.append(
                f"{name}: bullet fields {sorted(bullets)} != example header "
                f"{sorted(set(ex_hdr))}"
            )

    # evidence_map: Column|Meaning table's left column == example-row header.
    body = _read("evidence_map")
    _, rows = parse_md_table(section(body, "Table columns"))
    defined = {r["Column"].strip() for r in rows}
    ex_hdr, _ = parse_md_table(section(body, "Example row"))
    if defined != set(ex_hdr):
        problems.append(
            f"evidence_map: defined fields {sorted(defined)} != example header "
            f"{sorted(set(ex_hdr))}"
        )

    assert not problems, "table format field drift:\n  " + "\n  ".join(problems)


# --- block formats: every documented field appears in the template ---


def test_block_format_fields_appear_in_template():
    # (name, template_heading, fields_heading)
    blocks = [
        ("active_profile_block", "Format", "Fields"),
        ("profiles", "Structure", "Fields"),
        ("promotion_verdict", "Structure", "Fields"),
        ("decision_map", "Structure", "Ticket fields"),
    ]
    problems = []
    for name, tpl_h, fld_h in blocks:
        body = _read(name)
        tpl = section(body, tpl_h)
        for field in _field_bullets(section(body, fld_h)):
            if field not in tpl:
                problems.append(
                    f"{name}: field {field!r} has no placeholder in the "
                    f"{tpl_h!r} template"
                )
    assert not problems, "block fields missing from template:\n  " + "\n  ".join(
        problems
    )


# --- shared vocabularies agree across files ---


def test_profile_vocabulary_consistent_across_formats():
    cm_profiles = _enum_run(
        _bullet_for(section(_read("claim_matrix"), "Columns"), "Profile")
    )
    dm_profiles = _enum_run(
        _bullet_for(section(_read("decision_map"), "Ticket fields"), "Profile")
    )

    # Profiles the PROFILES-FORMAT doc commits to as section headings.
    pf = _read("profiles")
    headings = {m.group(1) for m in re.finditer(r"^## ([a-z_]+)\s*$", pf, re.M)}
    pf_profiles = headings & PROFILES

    assert cm_profiles == PROFILES, (
        f"claim-matrix Profile enum {sorted(cm_profiles)} != {sorted(PROFILES)}"
    )
    assert dm_profiles == PROFILES, (
        f"decision-map Profile enum {sorted(dm_profiles)} != {sorted(PROFILES)}"
    )
    assert pf_profiles == PROFILES, (
        f"profiles headings {sorted(pf_profiles)} != {sorted(PROFILES)}"
    )


def test_evidence_level_vocabulary_shared_between_matrix_and_registry():
    cm_levels = _enum_run(
        _bullet_for(section(_read("claim_matrix"), "Columns"), "Evidence level")
    )
    ar_levels = _enum_run(
        _bullet_for(section(_read("artifact_registry"), "Columns"), "Claim support level")
    )
    assert cm_levels == EVIDENCE_LEVELS, (
        f"claim-matrix Evidence level {sorted(cm_levels)} != {sorted(EVIDENCE_LEVELS)}"
    )
    assert ar_levels == EVIDENCE_LEVELS, (
        f"registry Claim support level {sorted(ar_levels)} != {sorted(EVIDENCE_LEVELS)}"
    )


def test_singleton_enums_pinned_in_their_docs():
    # Severity is a bullet enum in the claim matrix.
    assert _enum_run(
        _bullet_for(section(_read("claim_matrix"), "Columns"), "Severity")
    ) == SEVERITY

    # Granularity + Citation role live in the evidence map's Column|Meaning table;
    # their Meaning cells carry only the enum in backticks.
    _, em_rows = parse_md_table(section(_read("evidence_map"), "Table columns"))
    meaning = {r["Column"].strip(): r["Meaning"].strip() for r in em_rows}
    assert _backtick_words(meaning["Granularity"]) == GRANULARITY
    assert _backtick_words(meaning["Citation role"]) == CITATION_ROLES

    # Task types are a pipe list on the APB template line, not a bullet enum.
    apb_tpl = section(_read("active_profile_block"), "Format")
    tt = re.search(r"^Task type:\s*(.+)$", apb_tpl, re.M)
    task_words = set(re.findall(r"[a-z_]+", tt.group(1))) if tt else set()
    assert task_words == APB_TASK_TYPES, f"APB task types {sorted(task_words)}"


# ===========================================================================
# Tier 2 — fixture-based rule suites
# ===========================================================================
#
# Each invalid fixture must trip its *specific* rule (asserted by expect_msg);
# each valid fixture must pass clean. This is what stops the tests passing
# vacuously if a parser drifts.

APB_DIR = FIXTURES_DIR / "skills" / "active_profile_blocks"
CM_DIR = FIXTURES_DIR / "skills" / "claim_matrices"
EM_DIR = FIXTURES_DIR / "skills" / "evidence_maps"


def _apb_violations(block: dict) -> list[str]:
    v: list[str] = []
    profile = str(block.get("Active profile", "")).strip()
    if profile not in PROFILES | {"unspecified"} or profile == "":
        v.append(f"Active profile not a known profile: {profile!r}")
    if "," in profile or " and " in profile:
        v.append(f"Active profile names multiple profiles: {profile!r}")
    task_type = str(block.get("Task type", "")).strip()
    if task_type and task_type not in APB_TASK_TYPES:
        v.append(f"Task type not in enum: {task_type!r}")
    # An evidence-producing task must name the claim it serves.
    if task_type in {"experiment", "writing"}:
        tc = block.get("Target claim IDs", "none")
        tc_empty = (isinstance(tc, str) and tc.strip() in ("", "none")) or tc == []
        if tc_empty:
            v.append(f"{task_type} task names no Target claim IDs")
    # A named profile must point at the contract that defines it.
    if profile and profile != "unspecified":
        src = str(block.get("Profile source", "unspecified")).strip()
        if src in ("", "unspecified"):
            v.append(f"named profile {profile!r} lacks a Profile source")
    return v


def _claim_matrix_violations(header: list[str], rows: list[dict]) -> list[str]:
    v: list[str] = []
    required = {
        "Claim ID",
        "Profile",
        "Claim text",
        "Severity",
        "Backing artifact",
        "Backing test",
        "Split",
        "Evidence level",
        "Paper-safe wording",
    }
    missing = required - set(header)
    if missing:
        v.append(f"missing columns: {sorted(missing)}")
        return v
    for r in rows:
        cid = r.get("Claim ID", "")
        prof = r.get("Profile", "").strip()
        if prof and prof not in PROFILES | {"unspecified"}:
            v.append(f"{cid}: unknown Profile {prof!r}")
        ev = r.get("Evidence level", "").strip()
        if ev and ev not in EVIDENCE_LEVELS:
            v.append(f"{cid}: unknown Evidence level {ev!r}")
        if r.get("Severity", "").strip() == "forbidden":
            if not r.get("Paper-safe wording", "").strip():
                v.append(f"{cid}: forbidden claim missing Paper-safe wording")
    return v


def _evidence_map_violations(header: list[str], rows: list[dict]) -> list[str]:
    v: list[str] = []
    required = {
        "Source",
        "Evidence ID",
        "Granularity",
        "Locator",
        "Supports",
        "Citation role",
    }
    missing = required - set(header)
    if missing:
        v.append(f"missing columns: {sorted(missing)}")
        return v
    for r in rows:
        eid = r.get("Evidence ID", "")
        gran = r.get("Granularity", "").strip()
        role = r.get("Citation role", "").strip()
        if gran in {"M0", "M1"} and role in {"method", "dataset"}:
            v.append(f"{eid}: {gran} cannot carry citation role {role!r}")
        sup = r.get("Supports", "").strip()
        loc = r.get("Locator", "").strip()
        if sup and sup != "-" and loc in ("", "-"):
            v.append(f"{eid}: supports a claim but has no Locator")
    return v


# --- Active Profile Block ---


def test_active_profile_block_rules():
    cases = [
        ("valid_course_paper", True, None),
        ("valid_publishable_paper", True, None),
        ("missing_profile_source", False, "Profile source"),
        ("two_active_profiles", False, "multiple profiles"),
        ("experiment_no_target_claims", False, "Target claim IDs"),
    ]
    for name, expect_valid, expect_msg in cases:
        body = (APB_DIR / f"{name}.md").read_text(encoding="utf-8")
        block = parse_key_block(section(body, "Active Profile Block"))
        violations = _apb_violations(block)
        if expect_valid:
            assert not violations, f"{name}: expected clean, got {violations}"
        else:
            assert violations, f"{name}: expected a violation, got none"
            assert any(
                expect_msg in s for s in violations
            ), f"{name}: expected {expect_msg!r} in {violations}"


# --- Claim Matrix ---


def test_claim_matrix_rules():
    cases = [
        ("valid_matrix", True, None),
        ("forbidden_without_wording", False, "Paper-safe wording"),
        ("matrix_missing_profile_column", False, "missing columns"),
    ]
    for name, expect_valid, expect_msg in cases:
        body = (CM_DIR / f"{name}.md").read_text(encoding="utf-8")
        header, rows = parse_md_table(body)
        violations = _claim_matrix_violations(header, rows)
        if expect_valid:
            assert not violations, f"{name}: expected clean, got {violations}"
        else:
            assert violations, f"{name}: expected a violation, got none"
            assert any(
                expect_msg in s for s in violations
            ), f"{name}: expected {expect_msg!r} in {violations}"


# --- Evidence Map ---


def test_evidence_map_rules():
    cases = [
        ("valid_evidence", True, None),
        ("m0_method_role", False, "cannot carry"),
        ("m1_dataset_role", False, "cannot carry"),
        ("support_without_locator", False, "Locator"),
    ]
    for name, expect_valid, expect_msg in cases:
        body = (EM_DIR / f"{name}.md").read_text(encoding="utf-8")
        header, rows = parse_md_table(body)
        violations = _evidence_map_violations(header, rows)
        if expect_valid:
            assert not violations, f"{name}: expected clean, got {violations}"
        else:
            assert violations, f"{name}: expected a violation, got none"
            assert any(
                expect_msg in s for s in violations
            ), f"{name}: expected {expect_msg!r} in {violations}"
