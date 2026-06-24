"""Registration invariants between plugin.json, the bucket READMEs, and disk.

plugin.json is `{"name": str, "skills": [path-string]}`. The engineering and
productivity buckets are fully registered, so their README User/Model-invoked
lists must match the plugin.json engineering+productivity entries exactly.

The misc/ bucket and engineering/implement + engineering/resolving-merge-conflicts
are documented/on-disk but NOT yet registered in plugin.json. Rather than fail,
that known state is pinned by `test_known_registration_gaps_are_pinned` so it
can't drift silently: registering any of them (or a new unregistered shipped
skill appearing) fails the test until the constant is updated.
"""

from __future__ import annotations

import json
import re

from conftest import PLUGIN_JSON, REPO_ROOT, SKILLS_DIR, SHIPPED_BUCKETS

ENGINEERING_README = SKILLS_DIR / "engineering" / "README.md"
PRODUCTIVITY_README = SKILLS_DIR / "productivity" / "README.md"


def _plugin_skills() -> list[str]:
    data = json.loads(PLUGIN_JSON.read_text(encoding="utf-8"))
    return data["skills"]


def _bucket_readme_skill_links(readme) -> set[str]:
    """Skill names linked from a bucket README (./<name>/SKILL.md)."""
    text = readme.read_text(encoding="utf-8")
    return set(re.findall(r"\./([a-z0-9-]+)/SKILL\.md", text))


def test_every_registered_skill_exists_on_disk():
    bad = []
    for entry in _plugin_skills():
        skill_md = REPO_ROOT / entry / "SKILL.md"
        if not skill_md.is_file():
            bad.append(entry)
    assert not bad, f"plugin.json entries with no SKILL.md on disk: {bad}"


def test_engineering_and_productivity_readme_matches_plugin_json():
    eng = _bucket_readme_skill_links(ENGINEERING_README)
    prod = _bucket_readme_skill_links(PRODUCTIVITY_README)
    readme_set = {f"engineering/{n}" for n in eng} | {f"productivity/{n}" for n in prod}

    plugin_eng_prod = {
        e.lstrip("./").removeprefix("skills/")
        for e in _plugin_skills()
        if e.startswith("./skills/engineering/") or e.startswith("./skills/productivity/")
    }

    assert readme_set == plugin_eng_prod, (
        "engineering+productivity README links != plugin.json:\n"
        f"  only in READMEs:    {sorted(readme_set - plugin_eng_prod)}\n"
        f"  only in plugin.json: {sorted(plugin_eng_prod - readme_set)}"
    )


# On-disk skills in shipped buckets that are deliberately NOT in plugin.json.
KNOWN_UNREGISTERED = {
    "engineering/implement",
    "engineering/resolving-merge-conflicts",
    "misc/git-guardrails-claude-code",
    "misc/migrate-to-shoehorn",
    "misc/scaffold-exercises",
    "misc/setup-pre-commit",
}


def test_known_registration_gaps_are_pinned():
    on_disk = set()
    for bucket in SHIPPED_BUCKETS:
        for skill_md in (SKILLS_DIR / bucket).glob("*/SKILL.md"):
            on_disk.add(f"{bucket}/{skill_md.parent.name}")

    registered = {
        e.lstrip("./").removeprefix("skills/") for e in _plugin_skills()
    }
    actual_unregistered = on_disk - registered

    assert actual_unregistered == KNOWN_UNREGISTERED, (
        "Unregistered-shipped-skill set drifted.\n"
        f"  expected (KNOWN_UNREGISTERED): {sorted(KNOWN_UNREGISTERED)}\n"
        f"  actual:   {sorted(actual_unregistered)}\n"
        "If you registered one (add to plugin.json + READMEs), drop it from "
        "the constant; if a new unregistered shipped skill appeared, either "
        "register it or add it here."
    )
