---
name: setup-wisestack
description: Install and connect WiseStack: Python packages, the wisestack MCP server, a Rhino MCP (McNeel RhinoAI or rhinomcp), and a first preflight run.
disable-model-invocation: true
---

# Set up WiseStack

1. Python 3.10 or newer with `pip install mcp pyyaml numpy pillow` (or use `uv`, which the plugin's MCP config calls).
2. A Rhino MCP that can run Python in Rhino:
   - McNeel RhinoAI (built into Rhino 9, or the Rhino 8 plug-in "Rhino-MCP-Platform"), or
   - rhinomcp (`uvx rhinomcp` plus its Rhino plug-in).
3. Add the WiseStack plugin (`/plugin install` in Claude Code, or the plugins folder in Cursor or Grok Build). The `wisestack` MCP server starts with it.
4. Open a saved working copy of a Rhino file.
5. Run `/wise-mode` and ask for a preflight. It should report Rhino version, units, tolerance and object count, and write `.wise/ledger.jsonl` in your project folder.
6. Optional: set model roles. A strong model plans and reviews gates. A cheaper model builds stages. A different model family checks, when you have one.
