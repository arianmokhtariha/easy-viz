"""``scripts/check_pr_body.py``: the PR description rules from the root guide.

The PR body becomes the squash commit's message on ``main``, so a chat-only section
that slips through stays in the history for good.
"""

import re

import pytest
from conftest import ROOT, load_script

check = load_script("check_pr_body")

BODY = (
    "## Outcome\nbar_plot gains `other`.\n\n"
    "## Why this way\nOne option instead of a second function.\n\n"
    "## Product impact\nA new keyword option.\n\n"
    "## Verification\n### Checks\n- `uv run pytest`: 760 passed\n\n"
    "## Knowledge sync\n- `docs/conventions.md`: the new name.\n\n"
    "🤖 Generated with [Claude Code](https://claude.com/claude-code)\n"
)


def test_a_body_with_the_five_sections_passes() -> None:
    assert check.problems(BODY) == []


def test_the_sections_match_the_root_guide() -> None:
    # The guide lists the sections, marking those that stay in chat; the script
    # must check the same list, or the two drift apart.
    guide = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    reporting = guide.split("## Reporting", 1)[1].split("\n## ", 1)[0]
    items = re.findall(r"^\d\. \*\*(.+?)\*\*(.*)$", reporting, flags=re.MULTILINE)
    assert tuple(name for name, rest in items if "chat only" not in rest) == (
        check.SECTIONS
    )
    assert tuple(name for name, rest in items if "chat only" in rest) == (
        check.CHAT_ONLY
    )


@pytest.mark.parametrize("heading", ["Decisions needed", "Next step"])
def test_a_chat_only_section_is_refused_by_name(heading: str) -> None:
    found = check.problems(f"{BODY}\n## {heading}\nMerge when ready.\n")
    assert found == [
        f"'## {heading}' belongs in the chat report only, not in the PR body. "
        "Remove the section."
    ]


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("## Product impact\n", ""),  # missing
        ("## Outcome\n", "## Summary\n"),  # renamed
        ("## Verification\n", "## Outcome\n"),  # repeated
    ],
)
def test_missing_or_repeated_sections_are_refused(old: str, new: str) -> None:
    assert check.problems(BODY.replace(old, new))


def test_reordered_sections_are_refused() -> None:
    swapped = BODY.replace("## Outcome", "## TMP").replace(
        "## Why this way", "## Outcome"
    )
    found = check.problems(swapped.replace("## TMP", "## Why this way"))
    assert any("in this order" in problem for problem in found)


def test_em_dashes_are_refused_outside_code_only() -> None:
    assert check.problems(BODY.replace("instead of", "\N{EM DASH} not")) == [
        "1 em dash(es) outside code. Rewrite with a colon, a comma or two sentences."
    ]
    fenced = BODY + "```\n## Next step \N{EM DASH} shown in an example\n```\n"
    assert check.problems(fenced) == []
