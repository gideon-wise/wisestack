---
description: Build or rebuild one stage from the spec, then run its checks
argument-hint: "<stage id>"
---

Build stage $ARGUMENTS following `worker.md` and the stage's checks in the spec: run the stage script, snapshot, `wise_check`. Report the verdict. Never claim PASS without the check result.
