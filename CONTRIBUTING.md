# Contributing

Thanks for helping. WiseStack is used on real projects, so every change needs to be checkable.

| Step | Do this |
|---|---|
| 1 | Open an issue first for anything bigger than a typo, so we agree on what "right" looks like |
| 2 | Branch from `main` and keep each pull request to one change |
| 3 | Add or update a test in `tests/` for any change to `wise/` or `server/` |
| 4 | Run `python -m unittest discover -s tests` and make sure it passes |
| 5 | Add a line to `CHANGELOG.md` under the next version |
| 6 | If a live run taught you something, log it with `wise lessons` and say which part of WiseStack it should change |

Rules that keep the toolkit honest:
- A check never passes on numbers alone when a reference image exists. Say what it compares.
- Never write to a user's files in place. Save copies.
- Keep the Rhino side runnable in Rhino 8 Python 3 with RhinoCommon only.
