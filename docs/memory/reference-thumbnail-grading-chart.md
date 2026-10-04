---
name: reference-thumbnail-grading-chart
description: "Grading chart for CityDefense Roblox ad thumbnails - score before spending, catches the 'looks AI' failure"
metadata: 
  node_type: memory
  type: reference
  originSessionId: c0823556-e876-4a6a-9283-000d87fcb7d0
  modified: 2026-07-28T14:33:32.891Z
---

`Downloads/CityDefense/THUMBNAIL_GRADING_CHART.md` — scoreable rubric for Roblox ad
thumbnails, built from measured pixel stats on real live games. **Read it before
building or judging any thumbnail or icon.** Written 2026-07-28 after the owner
rejected my composites as "AI and poor".

**The four things that actually decide it** (50 of 100 points, and the four a
compositing pipeline cannot fake): ground plane + contact shadow / background is a
nameable place / measured brightness + saturation / every subject mid-verb.

**Auto-fails I actually committed** — cut-outs on a two-stop radial gradient, no
contact shadows, default idle poses straight from the model file, rim colour
assigned by team (cyan=yours, orange=theirs) instead of by a light source in frame,
and PIL-drawn beams. Rendering the models at higher resolution in Blender did NOT
fix any of these; it improved the asset and left the composite equally fake.

**Measure luminance as LINEAR luminance, not HSV Value.** I reported "meanV 0.24-0.32,
inside the target band" — the chart's band is linear luminance and my set actually
measured **0.056-0.114 with 78-93% of pixels under 0.15**. All seven failed. HSV V
flatters a dark image badly.

**The cheapest correct move** when a composite scores under 55: ship a raw in-engine
screenshot instead. Garden Tower Defense hit ~754M visits on a plain screenshot with
no GFX and no text.

Related: [[project-citydefense-aura-system]], [[feedback-user-tests-i-fix]].
