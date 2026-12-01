---
name: rhino-connection
description: Connecting an agent to Rhino reliably: which bridge, IronPython vs CPython, timeouts that are not failures, auth resets, large-file snapshots, safe backups. Read before the first Rhino call of a run.
disable-model-invocation: true
---

# Rhino connection

Field-tested on Windows 11, Rhino 8.18, with a local loopback bridge (RhinoAIBridge, port 9544), McNeel RhinoAI and rhinomcp. Most lost hours in past runs came from the connection, not the modelling.

## Before modelling

1. **Confirm the target.** New documents can carry a coarse tolerance (0.01 m): the preflight `units` check catches it. Ping, then read document name, path, units, object count. Never edit until those match what the person expects.
2. **Know the interpreter.** Bridge `execute_script` calls run **IronPython 2.7**: no f-strings, no type hints, no Python 3 libraries. ScriptEditor files with `#! python3` run CPython. Write WiseStack Rhino code to work in both.
3. **Keep Rhino's internet block.** The bridge is loopback-only. Never open it to the LAN, never change the firewall. Downloads happen outside Rhino.

## While running

- **A timeout is not a failure.** The script may still be running. Fetch the result by its request id before doing anything else. Never resend a model-changing script blindly: guard every mutation with idempotent tags (`wise.stage`) so a resend cannot duplicate geometry.
- **Large files.** A mutating call may wait for the bridge's automatic snapshot (minutes on 300+ MB files). Keep scripts short, batch work, and take explicit backups instead of relying on automatic ones.
- **Modal dialogs and running commands block the UI thread.** Finish or escape them before scripting. Do not kill Rhino with unsaved work.
- **Auth rejected:** ask the person to run `AIBridgeStop` then `AIBridge`, wait for a new token, retry. Never print or copy a token.
- **Connection refused:** Rhino is closed or the bridge is not started.
- **Bridge client:** connect and call inside one event loop, use the bridge's bundled python.exe, and start shells with login off.
- **Driving Rhino's command line** (screen control or a macro): a pasted space acts as Enter, so keep script paths free of spaces. Click the command line first if a WiseStack result window is open.

## Views and captures

- Do not assume a view called "Perspective". Pick the first perspective view, or restore a WiseStack named view.
- Save and restore the camera around every capture. Hide grid and axes.

## Saving

- Backup without changing the open file: `doc.WriteFile(path, FileWriteOptions)` with `UpdateDocumentPath = False` (`wise_rhino.checkpoint`).
- New versions with SaveAs only after checking the path does not exist, and only when asked. Never overwrite the person's file.

## Driving Rhino on someone's own computer

- Screen control types through the clipboard. If the person copies something meanwhile, it lands in Rhino's command line (an "Unknown command" is the sign). Say so, and keep typed commands short.
- A locked screen or an unknown full-screen window stops screen control. Do the cloud-side work, then wait for the person.
- After a crash Rhino reopens an autosave as "Recovered model". Stages are idempotent, so rebuild from the spec instead of trusting the recovered state.
- **Save the working document as its own project file before any render** (`save_project.py`: a new file, never over the person's). Stage checkpoints saved the run when Rhino closed mid-render, but reopening them cost a round trip.
- Put the stage runner's results in a small floating window (Eto) so the person and the recording see every verdict. Click the command line before typing, because that window takes focus.
- **Chain long work into one script.** Stages plus save in one (`run_rest.py`), captures and renders to files in another (`render_all.py`). One typed command then survives a screen lock, and progress is read from the stage report files, not the screen.
