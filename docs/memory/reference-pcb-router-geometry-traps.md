---
name: reference-pcb-router-geometry-traps
description: Five bugs that make a hand-rolled PCB clearance check pass copper it should reject - the segment-crosses-rectangle one caused 33 shorts
metadata: 
  node_type: memory
  type: reference
  originSessionId: 17e9d8ef-96ee-41d3-8110-0bc3d878f154
  modified: 2026-09-20T20:10:00.000Z
---

Found Sep 2026 writing an A* router for GEMv1 when Freerouting stalled. Each of
these produces copper that LOOKS routed and fails DRC.

**1. A segment-to-rectangle distance that never tests CROSSING.** The obvious
implementation measures distance from the segment to the four corners, plus
distance from each endpoint to the rect, plus "is an endpoint inside". A segment
that passes straight THROUGH a long pad is far from every corner and has neither
endpoint inside, so it returns a large distance and the router drives through the
pad. This alone produced **33 shorting_items**. Fix: test the segment against all
four rect edges for proper intersection first, return 0 on any hit.

**2. `pad.GetSize()` is in the FOOTPRINT frame, not the board.** Every rotated
part gets the wrong obstacle shape - a 1.55 x 0.60 connector pin rotated 90 deg
was modelled 0.60 x 1.55. Use `pad.GetBoundingBox()` for board space, in BOTH the
obstacle build and the escape-distance maths.

**2b. `snapshot_geometry` stores a pad box as (left, TOP, right, BOTTOM).**
Unpacking it as (left, right, top, bottom) makes the x-distance compare X against
a y coordinate, which came out ~0 nearly everywhere and marked **100% of every
layer blocked**. The symptom is not a wrong route - it is "NO PATH" on every
link, which reads like a congested board rather than a bug. When a raster router
finds nothing anywhere, print the blocked fraction per layer before believing it.

**2c. A net's own via hole must not block that net's own track.** Building the
hole list without net names (as `snapshot_geometry` does) walls each endpoint in
at its own via - and a DRC gap anchor sits exactly there. KiCad's hole clearance
is same-net exempt; the hole list has to carry the net.

**2d. `heapq` falls through to comparing the payload on equal cost.** Pushing
`(cost, node, direction)` raises `TypeError: NoneType < tuple` the first time two
entries tie and one has `direction=None`. Push a monotonic counter second.

**2e. A* has no memory of the vias it already dropped on the current path**, so
two of its own can land inside each other's hole-to-hole keep-out (0.259 mm
against a 0.4995 mm rule). Raising the via cost is the wrong lever - it makes the
router avoid vias entirely and report NO PATH. Ban the offending spot and replan:
a lazy constraint, added only once violated.

**3. Keepout rule areas can live inside a FOOTPRINT, so `board.Zones()` misses
them.** The ESP32-S3-WROOM-1 carries its antenna keepout (no tracks, no vias, no
fill) as a footprint zone. Walk `footprint.Zones()` too and check
`GetIsRuleArea()`. Two traces were routed straight through the antenna clearance
before this was added.

**4. Inner-layer copper blocks VIAS even though it never blocks F/B tracks.** A
through via drills past In1/In2. Keep inner-layer geometry in a separate list used
only by the via check.

**5. Never call an O(obstacles) legality test from inside A*.** A per-cell
`via_ok()` walking ~1700 obstacles made the search effectively never terminate.
Rasterise a via-legality grid once per net instead.

Also: **placement must be checked against COPPER, not just other footprints.**
Checking footprint-vs-footprint only, then placing, gave 51 violations - every one
a part sitting on a track or via that was already there. And check COURTYARDS
separately; that was another 13. The order that works is: build obstacles from
pads + tracks + vias + holes + rule areas, then accept a position only when the
clearance, hole-clearance (0.25), hole-to-hole (0.50), edge (0.50) and courtyard
tests all come back empty.

**Read the rules out of the .kicad_pro, do not assume them.** GEMv1 wants
0.15 clearance, 0.13 min annular and a 0.60/0.30 Default via; routing with
0.45/0.30 gave 39 annular_width errors. Route at 0.20 rather than the bare 0.15
minimum or the solder-mask apertures merge and DRC calls it a mask bridge.

Related: [[reference-kicad-pcbnew-swig-traps]], [[reference-freerouting-traps]],
[[project-gem-connector-fixes-aug23]].

## Three more, found Sep 2026 on GEMv1 rev2

**6. Segment-to-SEGMENT distance has the same crossing hole as #1.** Taking the
min over the four endpoint-to-segment distances is exact for disjoint and
parallel segments and WRONG for an X crossing: all four endpoints are far from
the other segment, so a dead short reports a comfortable clearance. This passed
four GND stubs straight across VBAT, SH_IN3, SH_IN4 and +3V3. Fix: solve for the
proper intersection parameters and force distance to 0 when both are in [0,1].
Test it on five cases - crossing, parallel, T-junction, disjoint, and a
DEGENERATE point-segment (vias are modelled as zero-length segments, and a naive
intersection test divides by zero there).

**7. Via copper radius is not `drill/2 + 0.15`.** That estimate is right only for
the default via. A Power-netclass 0.8 mm via on a 0.4 mm drill is 0.40 mm radius,
not 0.35 - so the checker under-reports by 0.05 mm and DRC finds the clearance
violation you just passed. Read it: `via.GetWidth(via.TopLayer())/2`. In KiCad 10
`PCB_VIA::GetWidth()` with NO layer argument raises an assert and returns
garbage, which is silent in a script that does not read stderr.

**8. Track-to-HOLE clearance is a separate rule and easy to omit entirely.** NPTH
pads carry no copper, so they never appear in a per-layer pad list and every
copper check passes while a track runs 0.245 mm from a 2.7 mm mounting hole.
Keep a hole list (via drills AND pad drills) and test every new segment against
it at the board's hole-clearance rule, not just vias.

**9. Shrink the DRILL to fix both annular width and hole-to-hole.** Annular is
`(dia-drill)/2` and hole gap is `centres - (d1+d2)/2`, so a smaller drill fixes
both at once and moves no copper - no clearance risk, no re-route. Growing the
copper or moving the via usually fails in the congested spot that caused it.
Watch the algebra: the gap grows by only HALF the total drill reduction. Round
the result DOWN to a standard tool afterwards, or the drill file ends up with
0.227/0.228/0.252 tools and the fab charges for the extra bits.
