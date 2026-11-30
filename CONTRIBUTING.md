# Contributing

Thank you for helping. Pull requests are welcome: fixes, new adventures and maps, rules the code should keep, translations,
voices, effects.

## How it works here

This repository is published from the maintainers' own working copy. A merged pull request is carried over into that copy
by hand, so the next publication keeps it. That is why a review can take a few days, and why we ask for small, focused pull
requests (one fix or one feature each).

## What we accept

- Code under the GNU AGPL v3 (`LICENSE`), your own work. Content (adventures, maps, pictures, sounds) under CC BY-NC-SA 4.0
  (`LICENSE-CONTENT.md`). By opening a pull request you agree that the maintainer may also publish your contribution under
  other licences, commercial ones included (this keeps a commercial licence possible for the whole project).
- Rules content from the **System Reference Document 5.2.1 only** (CC-BY-4.0, see `NOTICE.md`). No text, tables, names of
  non-SRD subclasses, spells, feats or creatures, nor art from the published books, even reworded. Your own original
  adventures, places and characters are welcome.
- Pictures and sounds you made or may share under a licence that allows it; say which tool or licence in the pull request
  (and in `audio/LICENSES.md` for a sound).
- No personal data: no character sheets of real players, no campaign journals, no keys, no addresses.

## Before you open the pull request

1. Read `AGENTS.md` (it is written for coding agents but holds the layout of the project and the checks).
2. `node --check` on every JS file you changed, `python -m py_compile` on every Python file.
3. Run a test table on another port and play what you changed (see `AGENTS.md`, section 1, step 9, for a scripted game master
   that costs nothing). Say in the pull request what you played and what you saw.
4. French screens must stay as they are: a text of the screens goes through a key in `web/l10n/fr.json` (and its English in
   `web/l10n/en.json`) once those files exist in this copy; the data keep their French identifiers, which the code compares.
5. A rule that must always hold (turns, actions, slots, concentration...) goes in code (`server/rules.py` or the board in
   `web/app.js`), not only in the game master's prompt.

## Tests

`python tools/run_tests.py` runs the fast tests (the rules the table keeps, the board, the adventures' data: no server, no
model, a few seconds) and prints PASS or FAIL for each with a summary. Every push and pull request runs them on GitHub
Actions (Python 3.11 and 3.12, `.github/workflows/tests.yml`): a pull request is reviewed once they are green. A fix of a rule
comes with a check that would have caught it.

Issues are welcome too: describe what you did, what you expected, what happened, and the table's log line if there is one
(`runtime/logs/`).
