---
name: setup-wisestack
description: Install and connect WiseStack, then prove it works: install, doctor, connect the AI app, connect Rhino, first preflight.
disable-model-invocation: true
---

# Set up WiseStack

| Step | Do | Pass when |
|---|---|---|
| 1 | In the WiseStack folder: `./install.sh` (macOS, Linux) or `.\install.ps1` (Windows) | It ends with `ready` |
| 2 | `wise doctor` | Every line says OK. Fix each FIX line with the command it gives |
| 3 | `wise setup claude-code`, `claude-desktop` or `cursor`, then paste what it prints (Claude Code plugin users: `/plugin marketplace add gideonwise/wisestack`, `/plugin install wisestack@wisestack`) | The `wise_*` tools appear in the AI app |
| 4 | Connect Rhino: McNeel RhinoAI, rhinomcp, a local bridge, or `_-RunPythonScript` with scripts in a folder without spaces | A test script prints the Rhino version |
| 5 | Open a saved working copy of a Rhino file, then `/wise-preflight` | It reports Rhino version, units, tolerance and object count, and writes `.wise/ledger.jsonl` |

Report the result of each step in one line. Never change Rhino's firewall, the person's files or their AI app settings without asking. Give them the exact command instead.

Optional: give roles to different models. A strong model leads and plans, a cheaper model builds, and a different model family verifies when you have one.
