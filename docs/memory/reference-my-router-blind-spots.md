---
name: reference-my-router-blind-spots
description: Four defects in my own PCB scripts that each looked like a fact about the board
metadata: 
  node_type: memory
  type: reference
  originSessionId: 17e9d8ef-96ee-41d3-8110-0bc3d878f154
  modified: 2026-09-06T05:28:53.637Z
---

Sep 6 2026. On GEMv1 EXP3 I reported "11 links cannot be routed" three separate
times as a property of the board. Every time it was a defect in my own code, and
every one failed *conservatively* — which is the expensive direction, because a
too-cautious tool's output looks exactly like a real constraint.

**1. Tracks modelled as bounding boxes.** A diagonal trace across 40x30 mm
blocks 1200 mm2 that way; its copper covers about 8. Measured on that board:
782 mm2 of real copper modelled as 3185 mm2 of obstacle, **4.1x too much**, so
the router saw 79% of a 19%-full board as solid. 419 of 952 traces were
diagonal — the normal case, not an edge case. Store a centreline plus
half-width; measure segment-to-segment.

**2. Placement never tested whether a pin could LEAVE.** clash() proved parts sat
on clear copper with clear courtyards, but at 0.65 mm pitch nothing escapes
sideways between two TSSOP pads (0.35 mm gap, 0.50 needed), so the lane in front
of each pad is the only way out. The buffer was placed with both pin rows facing
existing copper and four pads sealed in pockets of 0.06-0.56 mm2. The board had
**3079 legal positions** with full fan-out room; the one chosen was not one.
Also: the lane must be RESERVED before routing, or the first long trace takes it.

**3. `str(item.m_Uuid)` returns the SWIG proxy repr**, not the UUID — it is
`item.m_Uuid.AsString()`. Every uuid lookup against a DRC report missed, so a
whole cleanup pass reported "snapped 0 / deleted 0" and looked like there was
nothing to do. `PCB_TRACK` is also not hashable — dedupe by uuid string.

**4. A gap-filler that only parses "Pad N [NET] of REF"** skips every
Track-to-Track gap and prints "routed 0 of 0" — indistinguishable from success.
Once a net is partly routed most gaps are described by track ends, not pads.

**The habit that fixes all of them: measure the thing you are asserting.**
Before claiming a board is too congested, count its channels — a full-width
free-rectangle scan and a per-band clear-lane count take minutes and turn
"impossible" into a placement decision. On that board: the bottom strip was the
ONLY horizontal crossing (34 lanes), and there was NO vertical crossing between
x=8 and x=60 at all. The parts were simply on the wrong side of a 52 mm wall.

Related: [[reference-pcb-router-geometry-traps]], [[reference-freerouting-kicad-dsn]],
[[reference-kicad-pcbnew-swig-traps]].
