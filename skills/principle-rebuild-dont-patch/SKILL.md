---
name: principle-rebuild-dont-patch
description: WiseStack principle. Each stage is a script that clears its own objects and rebuilds them from the spec.
disable-model-invocation: true
---

# Rebuild dont patch

Each stage is a script that clears its own objects and rebuilds them from the spec. When corrections compound, rebuild. Two failed patches on one stage means go back to the rules.
