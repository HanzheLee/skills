"""Frontmatter invariants for every SKILL.md in the repo (all buckets)."""

from conftest import all_skill_files, parse_frontmatter


def test_every_skill_has_name_and_description():
    missing = []
    for path in all_skill_files():
        fm = parse_frontmatter(path)
        if "name" not in fm or "description" not in fm:
            missing.append(str(path))
    assert not missing, f"skills missing name/description in frontmatter: {missing}"


def test_name_matches_folder():
    mismatches = []
    for path in all_skill_files():
        fm = parse_frontmatter(path)
        if fm.get("name") != path.parent.name:
            mismatches.append((str(path), fm.get("name"), path.parent.name))
    assert not mismatches, f"frontmatter name != folder name: {mismatches}"
