### Preflight. "Nothing is modelled until the ground is checked."

1. Confirm a Rhino MCP is connected: list its tools. No tool that can run Python in Rhino means stop and tell the person which one to install (McNeel RhinoAI, or rhinomcp).
2. Run `wise_rhino_snippet(action="preflight")` through the Rhino MCP. Record Rhino version, file path, saved state, units, tolerance and object count in the ledger as a `note`.
3. Stop if the file has never been saved, or if it is the person's only copy. Ask them to save a working copy. Do not save for them.
4. Units and tolerance must match the spec. If they differ, stop and ask. Never change them yourself.
5. Run `wise_init` for the workflow if the project has no `.wise/` folder yet.
6. Take a baseline snapshot (`S_baseline`) of the existing file before any change.
7. Set a budget in the spec (`budget.usd` or `budget.tokens`) if the person gave one. Log spend as `cost` rows at each stage.
