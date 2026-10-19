"""Check a pull request description against the root guide's Reporting rules.

The repository squash-merges with the PR body as the commit message, so the body
becomes part of ``main``'s history. The pull-request workflow
(``.github/workflows/pr.yml``) pipes every description through this check::

    gh pr view 13 --json body --jq .body | uv run python scripts/check_pr_body.py

The body must have exactly the ``##`` sections in ``SECTIONS``, in that order
(``###`` subsections are free), none of the sections that belong only in the chat
report, and no em dashes. Lines inside code fences are not checked.

Stdlib only: CI runs it without installing the project.
"""

import re
import sys

# The PR body's sections, in order (root guide, Reporting: sections 1-5).
SECTIONS = (
    "Outcome",
    "Why this way",
    "Product impact",
    "Verification",
    "Knowledge sync",
)
# Sections of the end-of-task message that never go into the public history.
CHAT_ONLY = ("Decisions needed", "Next step")
EM_DASH = "\N{EM DASH}"
FENCE = re.compile(r"\s*(```|~~~)")


def _prose_lines(body: str) -> list[str]:
    """Return the lines of ``body`` outside code fences."""
    lines: list[str] = []
    fenced = False
    for line in body.splitlines():
        if FENCE.match(line):
            fenced = not fenced
        elif not fenced:
            lines.append(line)
    return lines


def problems(body: str) -> list[str]:
    """Return every way ``body`` breaks the rules; empty when it follows them."""
    lines = _prose_lines(body)
    headings = [line[3:].strip() for line in lines if line.startswith("## ")]
    found: list[str] = []
    for heading in headings:
        if heading in CHAT_ONLY:
            found.append(
                f"'## {heading}' belongs in the chat report only, not in the PR "
                "body. Remove the section."
            )
        elif heading not in SECTIONS:
            found.append(
                f"unknown section '## {heading}'. Use only: {', '.join(SECTIONS)}."
            )
    kept = [heading for heading in headings if heading in SECTIONS]
    if kept != list(SECTIONS):
        found.append(
            f"the sections are {', '.join(kept) or 'missing'}. Use each once, in "
            f"this order: {', '.join(SECTIONS)}."
        )
    dashes = sum(line.count(EM_DASH) for line in lines)
    if dashes:
        found.append(
            f"{dashes} em dash(es) outside code. Rewrite with a colon, a comma or "
            "two sentences."
        )
    return found


def main() -> None:
    """Read the body from stdin; exit with every problem found, if any."""
    # Decoded explicitly: GitHub sends UTF-8, whatever the console's encoding.
    found = problems(sys.stdin.buffer.read().decode("utf-8"))
    if found:
        raise SystemExit(
            "check_pr_body: the PR description breaks the Reporting rules in "
            "CLAUDE.md:\n" + "\n".join(f"- {problem}" for problem in found)
        )
    print("check_pr_body: the PR description follows the Reporting rules.")


if __name__ == "__main__":
    main()
