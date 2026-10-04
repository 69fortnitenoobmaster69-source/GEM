---
name: reference-connector-mating-direction
description: "DRC, nets, pads-on-board and courtyards are all TRUE of a connector facing the wrong way; measure the mating face separately"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 856dd879-5a4b-4102-aab5-c77236bdc770
  modified: 2026-09-20T20:10:00.000Z
---

**A board can pass every check I normally run and still be unusable, because
none of those checks look at which way a connector faces.**

GEMPack1's XT30 (J2) had: pads on the board, courtyard clear, 0 DRC errors, 0
unrouted nets, correct nets on every pad, correct CPL rotation. And its socket
face pointed **16.5 mm into the middle of the board** — a plug would have had to
pass through the PCB. It shipped into the git repo that way.

**The measurement that catches it.** Take the 3D model actually attached to the
footprint, transform the mesh into board coordinates through the footprint's own
placement, find the mating face, and ask how much board lies in front of it.
Zero or negative = it points off the edge, correct. A large positive number = it
points inward, broken. Script:
`C:\KiCadProjects\GEMv1_workfiles\mating_check.py <board>` — run it on any board
with connectors.

**How to identify the mating face from the mesh, per connector type:**
- **Female bullet (XT30-F):** find the vertices forming each bore wall; the bore
  is open at the mating face and closed at the other end.
- **Male bullet (XT30-M):** slice along the long axis and watch the width; past
  the mating face only the two bullets remain, so slices narrow sharply.
- **Wire-entry terminal (WAGO 2060):** the vendor silkscreens an arrow and the
  word "Line" on the entry face.

**Cross-check that settles any doubt:** a mating pair must face opposite ways
out of their boards. The controller's XT30-M protrudes 2.97 mm off its left edge
(correct); the pack's XT30-F faced inward. Two connectors that cannot meet is
proof, not interpretation.

The owner spotted this from a render while I had already measured the evidence,
written *"the mating face points toward the BOTTOM, not the top edge"*, and then
moved on without acting on it. **Finding it is not the hard part; not dropping it
is.**

**A faster tell than the mesh, for any SMD receptacle: the solder tails.** On
GEMv1's HRO TYPE-C-31-M-12 the 16 tails sit at local y -4.045, OUTSIDE the -3.65
F.Fab body edge. Tails always exit the rear of a side-entry receptacle, so the
mouth is the opposite face - no mesh transform needed. The 3D model agreed: its
tongue sits at mid-height spanning 6.6 mm.

**And do not measure the recess off the courtyard.** J2's courtyard is
ASYMMETRIC - it clears the body by 1.62 mm at the tail end but only 0.50 mm at
the mating face. Measuring from it said the connector was recessed 0.325 mm; the
real F.Fab body recess was **0.870 mm**, 2.7x larger. The courtyard is a
keep-out, so its margin silently subtracts from any edge measurement you take
from it. Use F.Fab. (And the edge itself is the Edge.Cuts CENTRELINE, 53.000
here, not the 53.025 that `GetBoardEdgesBoundingBox()` reports.)

Related: [[reference-kicad-silent-defects]], [[reference-jlcpcb-cpl-pad-numbering]],
[[reference-kicad-courtyard-not-extent]]
