# Scripts

Covers: scripts/check_pr_body.py

## Responsibilities
Developer tools run from the repository root with `uv run python scripts/...`, by
hand or, for `release_notes.py` and `check_pr_body.py`, by a workflow. They are
never imported by the library.

## How it works
| Script | Doc | What it does |
|---|---|---|
| `build_gallery.py` | [build_gallery.md](build_gallery.md) | regenerates the showcase data, executes the gallery notebooks, renders their figures and the README images |
| `render_theme_samples.py` | [render_theme_samples.md](render_theme_samples.md) | renders a sample sheet per built-in theme for visual review |
| `release_notes.py` | [release_notes.md](release_notes.md) | checks the changelog's format and prints one version's GitHub release text; run by the release workflow |
| `check_pr_body.py` | this page, below | checks a pull request description against the root guide's Reporting rules; run by the pull-request workflow |

### `check_pr_body.py`
The repository squash-merges with the PR body as the commit message, so whatever the
body says stays in `main`'s history. The script reads a body from stdin and lists
every problem in one run:
- the `##` sections must be exactly `SECTIONS` (sections 1–5 of the root guide's
  Reporting), each once and in order; `###` subsections are free
- `CHAT_ONLY` sections (Decisions needed, Next step) get their own message, since
  they are the likeliest slip: the chat report has them
- no em dashes, a common tell of machine-written text

Lines inside code fences are skipped, so an example can quote anything. The script
can't judge the rest of the tone rules, which stay with the author.

## Invariants
- Scripts may import from `easy_viz` (including internal modules). The library never
  imports from `scripts/`; tests load a script by path (`load_script` in
  `tests/conftest.py`) to test its pure functions.
- Output for review goes to `.review/` (gitignored). Only `build_gallery.py` writes
  tracked files: the gallery notebooks, the showcase data and
  `docs/images/readme/`, all generated, never edited by hand.

## Pitfalls
- **Run from the project environment** (`uv run`), so the scripts use the same
  easy-viz and Plotly versions as the tests. Two exceptions:
  - `build_gallery.py` runs in an isolated Python 3.14 environment built from the
    same lock file ([decision 0009](../../decisions/0009-gallery-sql-duckdb.md)).
  - `release_notes.py` and `check_pr_body.py` run with `uv run --no-project` in
    CI, where the project is not installed, so they must stay standard-library
    only.
