---
name: reference-kicad-trapped-pads
description: "How to close a pad that will not route — four techniques that beat routing harder, learned closing the last pads on GEMv1"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 856dd879-5a4b-4102-aab5-c77236bdc770
  modified: 2026-08-17T04:25:30.381Z
---

On GEMv1's 70x47 board, **not one** of the four genuinely hard pads was fixed by
routing harder. The router was never the bottleneck; geometry, redundant copper
and pour behaviour were.

**1. Classify the open BEFORE routing anything.** Read
`unconnected_items[].items[].description` in the DRC JSON. `Pad 2 [GND] of R16
<-> Zone [GND] on F.Cu` is a POUR problem — the pad sits in a clearance void the
pour cannot reach, and the fix is a short stub or a stitching via, not a route.
`Pad 1 [VBAT] of C20 <-> Track [VBAT]` is a real routing problem. One agent went
from 58 opens to 13 real ones in minutes this way; 45 were pour fragments.

**2. Move the PART onto the net, not the net to the part.** C20-1 was
unroutable — every legal via site within 1.2 mm was inside C20's own solder pad,
and via-in-pad is out on a reflow board. Moving C20 4.57 mm so its VBAT pad lands
directly ON the existing 1.20 mm VBAT trunk cost zero corridor, needed no route,
no via and no neck, and improved the decoupling distance from 4.45 to 3.36 mm.

**3. Check whether the wall is REDUNDANT copper before ripping it.** R16-2 was
sealed by a LED_PWR_EN segment — but LED_PWR_EN contained a closed LOOP, two
paths to the same pad. Deleting the whole redundant arm cost nothing (union-find
the blocking net with the segments removed; if it stays one component the wall
was free), and the GND pour then filled the pocket by itself. Trim the trunk
afterwards or you get `track_dangling`. Freerouting leaves these loops around.

**4. Prove unsatisfiability instead of laddering width.** R16-2 needed a legal
via at x <= 60.135 (clear of a 1.20 mm B.Cu trunk running UNDER its pad) and
x >= 60.560 (clear of R16-1's pad). Empty interval — no width saves it. Two
inequalities beat four failed re-route attempts.

Also: **shrink before you move.** A `hole_to_hole` shortfall of a few hundredths
is fixed by taking one drill 0.30 -> 0.25 (buys 0.025 mm; both drills buys 0.050
and leaves real margin). Nothing has to follow a shrink, and the annular ring
grows. And **harden fragile pads**: a pad connected ONLY through a pour passes
every check until an unrelated refill reshapes the pour out from under it. Query
"if the pours were deleted, would this pad still be connected?" and give the
survivors a via plus a stub. A backup stub is in PARALLEL with the pour, so a
netclass width rule does not veto it — that rule exists to stop a narrow segment
being the ONLY conductor. Ask "series or parallel?" first.

MEASUREMENT TRAPS that invent trapped pads which are not trapped:
- Ladder trace width to `min_track_width` from the design rules (0.15 here), not
  to 0.20. The board legitimately necks to 0.18 mm at U2's 0.5 mm-pitch pins and
  flares back, DRC clean. Three of us wrongly declared a pad permanently trapped
  by stopping at 0.20.
- But do not over-trust a free-space flood either: it answers "can copper leave
  the pad", not "and then reach the rest of the net". A 0.05 mm flood said C20-1
  escaped; a 0.025 mm maze router said no path at any width. The router was right.
- Grid resolution IS an obstacle. C28-2 needed a 0.12 mm stub; a 0.10 mm
  board-wide grid cannot represent one. A 0.04 mm local window solved it in
  seconds after the coarse router had failed repeatedly.

Tools built for this, in `C:\KiCadProjects\GEMv1_workfiles\`: `pf_21_whowalls.py`
(removes each neighbouring net in turn to find who is doing the walling),
`pf_17_c20solve.py` (0.025 mm local maze solver), `pf_26_accept.py` (physical
acceptance test), `pf_27_necks.py` (series vs parallel width audit),
`s67_escape.py` (escape/fragility analysis).

Related: [[project-gemv1-70x47-shipped]], [[reference-kicad-silent-defects]]
