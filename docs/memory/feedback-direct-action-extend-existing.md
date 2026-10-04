---
name: feedback-direct-action-extend-existing
description: "User wants direct action in Studio and extending existing systems, not rebuilds"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: c0823556-e876-4a6a-9283-000d87fcb7d0
  modified: 2026-07-21T13:29:50.229Z
---

On CityDefense, the user wants me to act directly and extend what already exists.

**Why:** They imported assets and built the systems already; they interrupt when I over-investigate or start designing a new subsystem that's already present (e.g. troop auras already existed as `Config.Skins.Armor` + `AuraController.build`/`AuraFX` — I wrongly started mapping a "new troop-aura category").

**How to apply:** Before assuming something needs building, grep for it — the feature/GUI/config likely exists. Prefer adding data entries + reusing helpers over new plumbing. Make edits directly in Studio, keep destructive ops in Edit mode, and verify visually with `screen_capture` when feasible. When picking content (e.g. auras), name-match to theme and set rarity by name as they requested. See [[project-citydefense-aura-system]].
