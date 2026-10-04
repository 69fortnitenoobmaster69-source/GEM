---
name: reference-elmer-fem-traps
description: "Four ways an Elmer board-thermal model returns a confident wrong number - density units, bbox meshing, render flips, and the two-solver check that catches them"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 17e9d8ef-96ee-41d3-8110-0bc3d878f154
  modified: 2026-09-05T05:37:32.309Z
---

Found Sep 5 2026 while arbitrating a 5 C disagreement between two solvers on the
same board. All four pass every visible sanity check.

**1. `Heat Source` is W/kg, not W/m3.** Elmer multiplies it by *the body's own
density*. So a volumetric power `q` must be written as `q / rho_of_that_body`. A
generator that divides everything by copper's 8960 under-delivers by 79 % on any
body whose material is the substrate (rho 1900). It fails **silently and
selectively**: a board with a pour under every component is 100 % correct, and the
same code on a board without one loses 12 % of its total power. The printed
"component heat = 5.780 W" line was the number *requested*, not the number
applied. **Audit the applied power, not the requested power.**

**2. A raster mesh is the BOUNDING BOX, not the board.** An L-shaped or tailed
outline leaves large corners of phantom substrate that sit at exactly ambient,
conduct nothing, and then stretch the bottom of any auto-scaled colour ramp -
reading as a huge cold region a reviewer will (correctly) ask about. Mask by
ray-casting the real Edge.Cuts loops. Cut-outs matter too: ignoring 576 apertures
was worth **+6.2 C**.

**3. Check the render's vertical orientation with an asymmetric board.** If the
mesher writes node r at `y = y0 + r*pitch` and KiCad's SVG is also y-down from the
same y0, then grid row 0 IS image row 0 and any `[::-1]` is a bug. It is invisible
on a square panel. The decisive test costs one line: `argmax` the field, map it to
mm both ways, and see which lands on the biggest heat source - a boost converter
at (30.49, 27.63) versus bare board settles it instantly.

**4. Two independent solvers agreeing on ONE board proves nothing.** These two
agreed to the decimal on the board that could not express the bug and differed by
5 C on the board that could. Run the cross-check on the case with the *most*
different geometry, and prefer a **discrete face-flux energy audit** (sum the four
corner nodes of every surviving face, weight A/4) over a bbox-area estimate - the
exact one closed to +0.00005 % and the approximate one to -0.77 %, and only the
exact one would have caught this.

Board-level physics worth keeping: a thin flex panel with distributed sources is
**convection-limited, not conduction-limited**. Mean rise `P/(h*A*2)` is untouchable
by copper weight; conduction only owns the peak-to-mean spread. Doubling copper
bought 1.1 C. Related: [[project-gem-panel-v6-dense]], [[project-gem-thermal-ceilings]].
