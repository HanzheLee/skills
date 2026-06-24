"""research/README.md routing invariants.

The README's 'Start here' table maps situations -> skill names with an `Entry`
column (user | model), and a 'Skill index' splits the skills into User-invoked
vs Model-invoked. Both must agree with each SKILL.md's frontmatter flag, and
every named skill must resolve to a real file.
"""

from __future__ import annotations

import re

from conftest import RESEARCH_DIR, is_user_invoked, parse_frontmatter

README = RESEARCH_DIR / "README.md"
RESEARCH_SKILL_NAMES = {p.parent.name for p in RESEARCH_DIR.glob("*/SKILL.md")}


def _readme_text() -> str:
    return README.read_text(encoding="utf-8")


# Parse the 'Start here' table rows: | <situation> | `/<skill>` | <entry> |
_START_HERE_ROW = re.compile(
    r"\|\s*`/(?P<name>[a-z0-9-]+)`\s*\|\s*(?P<entry>user|model)\s*\|"
)


def _start_here_entries() -> dict[str, str]:
    return {m["name"]: m["entry"] for m in _START_HERE_ROW.finditer(_readme_text())}


def test_start_here_skills_exist():
    entries = _start_here_entries()
    missing = [n for n in entries if n not in RESEARCH_SKILL_NAMES]
    assert not missing, f"'Start here' names with no SKILL.md: {missing}"


def test_start_here_lists_all_research_skills():
    entries = _start_here_entries()
    # data-protocol-audit is a background gate, not a primary 'Start here' row.
    # Allow it to be absent from the table; every other research skill must appear.
    optional = {"data-protocol-audit"}
    expected = RESEARCH_SKILL_NAMES - optional
    missing = expected - set(entries)
    assert not missing, f"research skills absent from 'Start here' table: {missing}"


def test_start_here_entry_matches_frontmatter():
    mismatches = []
    for name, entry in _start_here_entries().items():
        fm = parse_frontmatter(RESEARCH_DIR / name / "SKILL.md")
        flag_user = is_user_invoked(fm)
        if entry == "user" and not flag_user:
            mismatches.append((name, entry, "model-invoked"))
        if entry == "model" and flag_user:
            mismatches.append((name, entry, "user-invoked"))
    assert not mismatches, f"'Start here' Entry != frontmatter flag: {mismatches}"


def test_skill_index_lists_all_research_skills():
    text = _readme_text()
    missing = [n for n in RESEARCH_SKILL_NAMES if f"(./{n}/SKILL.md)" not in text]
    assert not missing, f"research skills missing from README links: {missing}"
    # Both invocation groups must be present as headings.
    assert "User-invoked" in text and "Model-invoked" in text
