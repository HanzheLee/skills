"""Contract-block invariants for the research skills."""

from conftest import research_skill_files

CONTRACT_HEADING = "## Contract"
ALL_EIGHT_FIELDS = (
    "Purpose:",
    "Inputs:",
    "Outputs:",
    "Preconditions:",
    "Postconditions:",
    "Stop conditions:",
    "Forbidden:",
    "Composition:",
)


def _contract_section_text(body: str) -> str:
    """Text from '## Contract' up to (not incl.) the next '## ' heading."""
    start = body.find(CONTRACT_HEADING)
    assert start != -1, "no '## Contract' heading (caller should guard)"
    rest = body[start + len(CONTRACT_HEADING) :]
    nxt = rest.find("\n## ")
    return rest if nxt == -1 else rest[:nxt]


def test_every_research_skill_has_contract():
    missing = []
    for path in research_skill_files():
        body = path.read_text(encoding="utf-8")
        if CONTRACT_HEADING not in body:
            missing.append(path.parent.name)
    assert not missing, f"research skills without a '## Contract' block: {missing}"


def test_every_research_skill_has_all_8_contract_fields():
    offenders = []
    for path in research_skill_files():
        body = path.read_text(encoding="utf-8")
        section = _contract_section_text(body)
        absent = [f for f in ALL_EIGHT_FIELDS if f not in section]
        if absent:
            offenders.append((path.parent.name, absent))
    assert not offenders, (
        "research skills missing Contract fields:\n  "
        + "\n  ".join(f"{name}: {absent}" for name, absent in offenders)
    )


def test_contract_is_first_section():
    offenders = []
    for path in research_skill_files():
        body = path.read_text(encoding="utf-8")
        # first '## ' heading in the body
        m = None
        for line in body.splitlines():
            if line.startswith("## "):
                m = line
                break
        if m != CONTRACT_HEADING:
            offenders.append((path.parent.name, m))
    assert not offenders, (
        "'## Contract' is not the first section in: "
        + ", ".join(f"{n} (first={h!r})" for n, h in offenders)
    )
