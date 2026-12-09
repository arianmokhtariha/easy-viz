# 0014: The PR body is the public record of a change

**Status:** accepted · **Date:** 2026-10-19

## Context
The repository squash-merges pull requests, and its squash setting uses the PR body
as the commit message. Whatever a PR body says therefore ends up in `main`'s
history, where anyone reading the project sees it.

Until now the root guide gave the PR body and the end-of-task chat message the same
seven sections. Two of them, *Decisions needed* and *Next step*, are notes to the
product manager ("Merge when you're happy with it"). In history they read as noise,
and they go stale the moment the PR merges. All twelve PRs merged before this record
carry them. Their wording also leaned on patterns typical of machine-written text,
such as a bold label on every bullet.

## Decision
Product manager, 2026-10-19:
- **The PR body holds only the technical record:** Outcome, Why this way, Product
  impact, Verification and Knowledge sync (without the list of documents read).
  Decisions needed, next steps and anything addressed to the product manager stay in
  chat. The body is kept current through feedback rounds, because the merge takes it
  as it stands then.
- **Both texts follow a written tone rule** (root guide, Reporting): plain and
  specific, without the common tells of machine-written text.
- **A check enforces the structure.** The `Pull request` workflow runs
  `scripts/check_pr_body.py` on every description: the five sections in order, no
  chat-only section, no em dashes.
- **Merged history stays as it is.** The rule applies from this record on.

## Alternatives
- **Rewrite the twelve merged commit messages:** a force-push to `main` would give
  every commit a new ID. Release 0.1.0's tag, GitHub release and PyPI build
  attestation (the signed record of the commit it was built from) would then point
  at a commit outside `main`'s history. The product manager chose to leave history
  alone.
- **Edit the old PR descriptions only:** cleaner PR pages, but the commits would
  still disagree with them. Not done, for the same reason.
- **Change the squash setting to use commit messages instead:** branch commit
  messages are short and written mid-work, so `main` would lose the reasoning the PR
  bodies carry.
- **Keep one report for both audiences:** simpler to write, but it puts notes that
  are only true for a day into permanent history.

## Consequences
- **Easier:** `main`'s history reads as a record of what changed and why; the
  structure is checked, not remembered.
- **Harder:**
  - two texts per task instead of one, though they share five sections
  - tone beyond the em dash can't be checked by a script and stays with the author
  - commits before this record keep the old format
