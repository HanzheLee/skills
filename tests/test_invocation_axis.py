"""Invocation-axis invariants.

The repo's load-bearing rule (docs/invocation.md):
  - user-invoked  -> `disable-model-invocation: true`; description is
                     human-facing and must NOT carry trigger phrasing.
  - model-invoked -> flag absent; description keeps "Use when/if" trigger
                     phrasing so auto-invocation fires.
  - a user-invoked skill may invoke model-invoked skills, but NEVER another
                     user-invoked skill.

The strict description checks are scoped to SHIPPED buckets + the research
bucket. Drafts/retired skills (personal/, deprecated/, other in-progress/) are
excluded, EXCEPT for the pinned-anomaly test which is repo-wide so drift is
caught everywhere.
"""

from __future__ import annotations

import re

from conftest import (
    INVOCATION_VERBS,
    SHIPPED_BUCKETS,
    all_skill_files,
    bucket_of,
    is_user_invoked,
    parse_frontmatter,
    read_body,
    research_skill_files,
    skill_id,
)

TRIGGER_PHRASES = ("Use when", "Use if")


def _has_trigger_phrasing(description: str) -> bool:
    return any(p in description for p in TRIGGER_PHRASES)


def _scoped_skills():
    """Shipped buckets + the research bucket."""
    out = []
    for p in all_skill_files():
        if bucket_of(p) in SHIPPED_BUCKETS or p in set(research_skill_files()):
            out.append(p)
    return out


# --- strict flag + phrasing checks over the scoped set ---

def test_user_invoked_disable_model_invocation():
    bad = []
    for p in _scoped_skills():
        fm = parse_frontmatter(p)
        if is_user_invoked(fm) and fm.get("disable-model-invocation") is not True:
            bad.append(skill_id(p))
    assert not bad, f"user-invoked skills missing disable-model-invocation=true: {bad}"


def test_model_invoked_has_trigger_phrasing():
    bad = []
    for p in _scoped_skills():
        fm = parse_frontmatter(p)
        if not is_user_invoked(fm) and not _has_trigger_phrasing(fm["description"]):
            bad.append(skill_id(p))
    assert not bad, f"model-invoked skills lacking 'Use when/if' phrasing: {bad}"


def test_user_invoked_no_trigger_phrasing():
    bad = []
    for p in _scoped_skills():
        fm = parse_frontmatter(p)
        if is_user_invoked(fm) and _has_trigger_phrasing(fm["description"]):
            bad.append(skill_id(p))
    assert not bad, (
        "user-invoked skills in the scoped set keep trigger phrasing: "
        f"{bad} (if intentional, fold them into KNOWN_PHRASING_ANOMALIES)"
    )


# --- pinned pre-existing anomalies (repo-wide) ---
# These are user-invoked skills whose descriptions still carry trigger phrasing.
# They are drafts/retired (deprecated/, personal/), out of the strict scope.
# If one is fixed OR a new one appears, this test fails -> update the constant.

KNOWN_PHRASING_ANOMALIES = {
    "deprecated/ubiquitous-language",
    "personal/edit-article",
}


def test_known_phrasing_anomalies_are_pinned():
    actual = set()
    for p in all_skill_files():
        fm = parse_frontmatter(p)
        if is_user_invoked(fm) and _has_trigger_phrasing(fm["description"]):
            actual.add(skill_id(p))
    assert actual == KNOWN_PHRASING_ANOMALIES, (
        "Phrasing-anomaly set drifted.\n"
        f"  expected (KNOWN_PHRASING_ANOMALIES): {sorted(KNOWN_PHRASING_ANOMALIES)}\n"
        f"  actual:   {sorted(actual)}\n"
        "If you fixed one, drop it from the constant; if a new one appeared, "
        "either fix the description or add it here."
    )


# --- UI -> UI cross-invocation (conservative, verb-gated) ---
# A user-invoked skill must not INVOKE another user-invoked skill. Static text
# can't perfectly tell "invoke" from "mention", so we gate on an invocation
# verb within ~40 chars before the `/name` token. Two intentional exemptions:
#   - source `ask-router`: a router that names every user-invoked skill by design
#   - target `setup-skills`: ADR 0001 hard-dependency pointer from to-issues/
#     to-prd/triage (they tell the user to run /setup-skills if config is missing)

ASK_ROUTER = "ask-router"
EXEMPT_UI_TARGETS = {"setup-skills"}
_WINDOW = 40
_VERB_RE = re.compile(r"\b(" + "|".join(INVOCATION_VERBS) + r")\b", re.IGNORECASE)


def _referenced_with_verb(body: str, target: str) -> list[str]:
    """Snippets where `/target` is preceded (within _WINDOW chars) by an invocation verb."""
    hits = []
    for m in re.finditer(r"/" + re.escape(target) + r"(?![\w-])", body):
        start = m.start()
        window = body[max(0, start - _WINDOW) : start]
        if _VERB_RE.search(window):
            lo = max(0, start - _WINDOW)
            hits.append(body[lo : m.end()].replace("\n", " ").strip())
    return hits


def test_user_invoked_does_not_invoke_another_user_invoked():
    scoped = _scoped_skills()
    ui_names = {
        parse_frontmatter(p)["name"]
        for p in scoped
        if is_user_invoked(parse_frontmatter(p))
    }
    offenders = []
    for p in scoped:
        fm = parse_frontmatter(p)
        if not is_user_invoked(fm):
            continue
        src = fm["name"]
        if src == ASK_ROUTER:
            continue
        body = read_body(p)
        for target in ui_names:
            if target == src or target in EXEMPT_UI_TARGETS:
                continue
            for snippet in _referenced_with_verb(body, target):
                offenders.append(f"{src} -> /{target}: ...{snippet!r}")
    assert not offenders, (
        "User-invoked skills appear to invoke another user-invoked skill:\n  - "
        + "\n  - ".join(offenders)
    )
