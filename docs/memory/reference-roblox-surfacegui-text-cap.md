---
name: reference-roblox-surfacegui-text-cap
description: Roblox legacy fonts cap at 100px - how to make world signs (SurfaceGui text) actually big
metadata: 
  node_type: memory
  type: reference
  originSessionId: c0823556-e876-4a6a-9283-000d87fcb7d0
  modified: 2026-07-31T05:30:17.508Z
---

Legacy `Enum.Font` text renders at **100px maximum**, even with `TextScaled = true`.
On a `SurfaceGui`, that means a big canvas leaves the text stranded in the middle:
a 13-stud board at `PixelsPerStud = 64` gives an 857px canvas, and 100px glyphs
fill only ~25% of it.

**Fix: lower `PixelsPerStud` so the canvas height is ~100px / labelHeightScale.**
`pps = 100 / (partHeightStuds * labelSizeYScale)`. The part stays the same
physical size; the letters get bigger on it. Verified on CityDefense's AURA sign:
pps 64 -> 16 took the text from 45% to 90% of the board width.

**Also: `TextScaled` breaks if you set `TextWrapped = false` afterwards** — it
silently falls back to the stored `TextSize` (I got 8px letters that way). Leave
TextWrapped alone when TextScaled is on.

Bolder: `FontFace = Font.new("rbxasset://fonts/families/FredokaOne.json", Enum.FontWeight.Bold)`
plus a `UIStroke` (thickness is in CANVAS px, so it scales with pps too).

Debugging trick: read `TextBounds` vs `AbsoluteSize` on the client — that ratio
tells you instantly whether the text is filling its label, no screenshots needed.
Related: [[reference-roblox-studio-mcp-quirks]].
