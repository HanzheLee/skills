"""Shared helpers and fixtures for the static skill tests.

These tests never execute a skill and never call an LLM. They read Markdown and
YAML text only, and assert structural invariants of the repo.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"

# Buckets that count as "shipped": they must follow the full registration
# invariants (README + plugin.json). personal/ in-progress/ deprecated/ are
# drafts or retired and are excluded from the strict checks.
SHIPPED_BUCKETS = ("engineering", "productivity", "misc")

# The research bucket lives under in-progress/ but we guard it strictly anyway,
# because it carries the Contract block and invocation-axis rules.
RESEARCH_DIR = SKILLS_DIR / "in-progress" / "research"

PLUGIN_JSON = REPO_ROOT / ".claude-plugin" / "plugin.json"

# Hand-written format instances consumed by the research-format rule suites.
FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"

# Layer 3: behavior-fixture scenarios (one YAML per case), grouped by skill.
BEHAVIORS_DIR = FIXTURES_DIR / "behaviors"

# ---------------------------------------------------------------------------
# Canonical research vocabulary — single source of truth for every enum the
# research skills and their tests speak. test_research_formats.py imports these
# rather than redefining them, so a value can drift in exactly one place.
# ---------------------------------------------------------------------------

PROFILES = {
    "shared_foundation",
    "course_paper",
    "publishable_paper",
    "demo_or_tool",
    "exploration",
}
SOURCE_PARTITIONS = {"canonical", "metadata-only", "bridge-lookup", "provenance-only"}
SEVERITY = {"supported", "weak", "forbidden"}
# data-protocol-audit finding severity (its Outputs) — distinct from claim SEVERITY.
FINDING_SEVERITY = {"blocker", "major", "minor"}
DATA_PROTOCOL_VERDICTS = {"proceed", "revise", "block"}
PROMOTION_VERDICTS = {
    "do_not_promote",
    "promote_after_reaudit",
    "promote_as_background_only",
    "promote_as_evidence",
}
NOTEBOOK_VERDICTS = {"pass", "revise", "fail"}
GRANULARITY = {"M0", "M1", "M2", "M3"}
DIRECTNESS = {"D0", "D1", "D2", "D3", "D4"}
CITATION_ROLES = {"motivation", "related_work", "method", "dataset", "limitation"}
CLAIM_IMPACT = {"allowed", "forbidden", "deferred"}
TICKET_TYPES = {
    "Literature",
    "Data audit",
    "Method design",
    "Experiment",
    "Analysis",
    "Writing",
    "Review",
    "Learning",
}
APB_TASK_TYPES = {
    "data_processing",
    "experiment",
    "writing",
    "review",
    "implementation",
    "audit",
}
EVIDENCE_LEVELS = {
    "none",
    "preliminary",
    "evidence_linked",
    "strong",
    "runtime_only",
    "background_only",
}

# The seven research skills (folder names under RESEARCH_DIR).
RESEARCH_SKILLS = (
    "research-output-profiles",
    "research-decision-map",
    "data-protocol-audit",
    "result-claim-audit",
    "artifact-promotion-audit",
    "evidence-map",
    "notebook-audit",
)


def all_skill_files() -> list[Path]:
    """Every SKILL.md under skills/, across all buckets."""
    return sorted(SKILLS_DIR.glob("*/*/SKILL.md"))


def research_skill_files() -> list[Path]:
    """The 7 research SKILL.md files."""
    return sorted(RESEARCH_DIR.glob("*/SKILL.md"))


def parse_frontmatter(path: Path) -> dict:
    """Parse the YAML frontmatter (between the --- fences) of a SKILL.md."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{path}: no opening frontmatter fence")
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        raise ValueError(f"{path}: no closing frontmatter fence")
    block = "\n".join(lines[1:end])
    data = yaml.safe_load(block)
    return data or {}


def read_body(path: Path) -> str:
    """The Markdown body after the closing frontmatter fence."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    return "\n".join(lines[end + 1 :]) if end is not None else text


def is_user_invoked(fm: dict) -> bool:
    return fm.get("disable-model-invocation") is True


def bucket_of(path: Path) -> str:
    # skills/<bucket>/<skill>/SKILL.md -> <bucket>
    return path.relative_to(SKILLS_DIR).parts[0]


def skill_id(path: Path) -> str:
    """'engineering/tdd' / 'in-progress/research/evidence-map' style id."""
    rel = path.parent.relative_to(SKILLS_DIR)  # (bucket, skill) or (bucket, "research", skill)
    return "/".join(rel.parts)


# ---- format/fixture text parsers (used by test_research_formats.py) ----


def section(body: str, heading: str) -> str:
    """Slice a markdown section: text after the ``# <heading>`` line up to (not
    including) the next heading at the same or shallower level.

    Heading-like lines inside a ``` code fence are ignored, so fenced mock
    documents (which carry ``## Example``-style lines as *content*) do not
    truncate the section. Returns ``''`` if the heading is absent.
    """
    lines = body.splitlines()
    start = None
    level = 0
    in_fence = False
    for idx, line in enumerate(lines):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if not m:
            continue
        lvl = len(m.group(1))
        if start is None:
            if m.group(2) == heading:
                start = idx
                level = lvl
        elif lvl <= level:
            return "\n".join(lines[start + 1 : idx])
    if start is not None:
        return "\n".join(lines[start + 1 :])
    return ""


def _split_cells(row: str) -> list[str]:
    inner = row.strip().strip("|")
    return [c.strip() for c in inner.split("|")]


def _is_separator(cells: list[str]) -> bool:
    return bool(cells) and any(cells) and all(
        re.fullmatch(r":?-{1,}:?", c) for c in cells if c != ""
    )


def parse_md_table(text: str) -> tuple[list[str], list[dict]]:
    """Parse the first markdown pipe-table in *text*.

    Returns ``(header_cells, rows)``; each row is a dict keyed by header cell.
    The ``|---|`` separator row is skipped. Returns ``([], [])`` when no table
    (or only a header with no separator) is present.
    """
    table: list[str] = []
    started = False
    for line in text.splitlines():
        s = line.strip()
        is_row = s.startswith("|") and s.endswith("|") and s.count("|") >= 2
        if not started:
            if is_row:
                started = True
                table.append(s)
            continue
        if is_row:
            table.append(s)
        else:
            break
    if len(table) < 2:  # a header plus at least a separator
        return [], []
    cells = [_split_cells(r) for r in table]
    header = cells[0]
    rows = [c for c in cells[1:] if not _is_separator(c)]
    return header, [dict(zip(header, r)) for r in rows]


def parse_key_block(text: str) -> dict:
    """Parse ``Key: value`` lines and ``Key:`` + indented ``- item`` lists.

    - ``Key: value``            -> ``{Key: value}``
    - ``Key:`` then ``  - item``-> ``{Key: [item, ...]}``
    - ``Key:`` with nothing     -> ``{Key: ''}``

    A blank line or the next ``Key:`` line ends a list. Stdlib only.
    """
    out: dict = {}
    lines = text.splitlines()
    key_re = re.compile(r"^([A-Za-z][\w /-]*?):\s*(.*)$")
    item_re = re.compile(r"^\s+[-*]\s+(.+)$")
    i = 0
    while i < len(lines):
        m = key_re.match(lines[i])
        if not m:
            i += 1
            continue
        key, val = m.group(1).strip(), m.group(2).strip()
        items: list[str] = []
        j = i + 1
        while j < len(lines):
            nxt = lines[j]
            im = item_re.match(nxt)
            if im:
                items.append(im.group(1).strip())
                j += 1
                continue
            break
        out[key] = items if items else val
        i = j
    return out


# ---- Contract-field extractors (Layer 3 behavior-fixture traceability) ----


def _contract_section(skill_path: Path) -> str:
    """Body of the ``## Contract`` section of a skill SKILL.md (fence-aware)."""
    return section(read_body(skill_path), "Contract")


# A Contract field key sits alone on a column-0 line ending in ``:``.
_CONTRACT_FIELD_KEY = re.compile(r"^[A-Z][A-Za-z ]+:\s*$")


def contract_field(skill_path: Path, field: str) -> str:
    """Text under a Contract field (``Forbidden:``, ``Stop conditions:``, ...).

    A field block runs from the ``Field:`` line to the next column-0 key (or the
    end of the Contract section). Bullet lines are indented, so they never look
    like a key. Returns ``''`` if the field is absent.
    """
    sec = _contract_section(skill_path)
    if not sec:
        return ""
    lines = sec.splitlines()
    start = None
    needle = f"{field}:"
    for i, line in enumerate(lines):
        if line.rstrip() == needle:
            start = i + 1
            break
    if start is None:
        return ""
    out: list[str] = []
    for line in lines[start:]:
        if _CONTRACT_FIELD_KEY.match(line):
            break
        out.append(line)
    return "\n".join(out).strip()


def contract_bullets(skill_path: Path, field: str = "Forbidden") -> list[str]:
    """The stripped text of each ``- `` bullet under a Contract field.

    The leading ``\\s*`` (not ``\\s+``) matters: ``contract_field`` strips the
    joined block, so the first bullet loses its indentation and sits at column 0.
    """
    block = contract_field(skill_path, field)
    bullets: list[str] = []
    for line in block.splitlines():
        m = re.match(r"^\s*-\s+(.+)$", line)
        if m:
            bullets.append(m.group(1).strip())
    return bullets


def normalize_phrase(text: str) -> str:
    """Lowercase, collapse every non-alphanumeric run to one space.

    Used by the Layer-3 traceability matcher so a fixture's pinned phrase can be
    matched against a Contract bullet regardless of backticks, hyphens, slashes,
    arrows, or parenthesisation. Backticks/``/``-separated tokens therefore do
    not have to be reproduced character-for-character in a fixture.
    """
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


# ---- a small regex helper used by the cross-invocation test ----
INVOCATION_VERBS = (
    "run",
    "running",
    "invoke",
    "invoking",
    "execute",
    "executing",
    "call",
    "calling",
    "launch",
    "launching",
    "fire",
    "fires",
)


@pytest.fixture(scope="session")
def all_skills() -> list[Path]:
    return all_skill_files()


@pytest.fixture(scope="session")
def research_skills() -> list[Path]:
    return research_skill_files()
