---
name: reference-kicad-swig-save-reorders
description: close_project silently saves and reorders the whole board, so byte or hash comparison of re-exported gerbers fails while the geometry is identical
metadata:
  type: reference
---

`close_project` on the kicad-mixelpixx SWIG backend returns `"saved": true` and **rewrites the
.kicad_pcb whether or not you asked it to**. On LEDsFlexV6_EXP3 that grew the file
**14.87 -> 15.45 MB** with every element count unchanged (3664 vias, 3001 segments, 3655
footprints, 10970 pads, 3 zones, 12 lines, 5 texts).

The rewrite **reorders board items**, so gerbers re-exported afterwards emit the same shapes in
a different sequence. A text hash or `diff` then reports every single layer as changed —
including Edge.Cuts and a 4-segment stiffener rectangle, which obviously cannot have moved.
That looks exactly like a corrupted board and is not one.

**Why it matters:** it also invalidates any sha256 of the .kicad_pcb pinned elsewhere, e.g.
the `_pre.json` manifest in GEM-STEP-latest.zip, which records the board hash each STEP came
from. Re-pin it after any close.

**How to apply — compare gerbers by coordinate multiset, never by hash:**
parse `%ADD<n><shape>*%` aperture definitions, track the current D-code, and collect a
`Counter` of `(aperture shape, X, Y, D01/D02/D03)`. Equal aperture sets plus equal operation
multisets means identical geometry. Same for drills: `Counter` of `(tool diameter, X, Y)`.
That test passed on all 10 layers plus an identical 3664-hole drill set (3660 x 0.15 mm,
4 x 0.25 mm) when the order-sensitive test failed on all 10.

Also: `export_gerbers` after a close fails with "boardPath is required" — call `open_board`
(parameter is `boardPath`, not `filename`) first. And a fresh `export_gerbers` uses
`.gtl/.gbl/.gts/...` extensions while the delivered sets use `.gbr` throughout, so never swap
a whole exported set into a delivered zip — patch the one file that actually changed.

Related: [[reference-kicad-pcbnew-swig-traps]], [[reference-kicad-file-parsing]],
[[reference-kicad-flex-step-export]]
