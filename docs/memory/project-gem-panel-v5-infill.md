---
name: project-gem-panel-v5-infill
description: "LEDsFlexV5 interstitial infill - which V4 folder actually shipped, the bend law, and why the back plane had to split"
metadata: 
  node_type: memory
  type: project
  originSessionId: 17e9d8ef-96ee-41d3-8110-0bc3d878f154
  modified: 2026-09-04T13:20:10.388Z
---

Sep 4 2026. Owner asked to add LEDs **between** the existing ones on the flex eye
panel, apertures untouched. Built as `C:\KiCadProjects\LEDsFlexV5_INFILL`
(V4 untouched). Delivered `Desktop\GEM-panel-LEDsFlexV5.zip`.

**THE SHIPPED PANEL IS `LEDsFlexV4_j1back_TEST`, NOT `LEDsFlexV4`.** The plain
`LEDsFlexV4` folder is an older revision with **J1 on F.Cu at 270**; every later
variant has it on **B.Cu at 90**, and the shipped CPL says `bottom,90`. Proven by
regenerating the CPL from each of 13 candidate folders and diffing against
`GEM-jlcpcb-3-boards-v3.zip` — `j1back_TEST` matched all **1571 rows**, every
other folder was off by at least J1. I built the whole board on the wrong base
first and had to rebase. **Always identify the source folder by regenerating its
CPL and diffing against the shipped one**, never by folder name or date.

**The bend law (the owner's own framing, made exact).** A rigid-island flex sheet
turns through `theta_max = eps * SUM(L_web,i / K_t,i) / c`. **Total compliant
length is the conserved quantity; gap COUNT is not.** Halving the pitch halves
the angle each gap must supply but shortens each gap far more than half, because
the rigid island does not shrink with the pitch. On this panel a plain cell is
worth 1.4960 mm of bend credit and an infilled one 0.2236 mm — **6.7x worse**.
Reduces to the study's `r_min()` when all webs are equal, so it is consistent
with [[project-gem-dense-panel-study]] and reproduces GEN2's 0.93 % at R12.

**The binding load case is NOT the 360 deg roll - it is the R12 conform.**
Conforming the full 89.9 mm width to the study's R12 eyelid needs **429 deg**;
the free 360 deg roll needs only 360. So the infill ceiling is 9 per row (459
deg, 1.07x), not 14 (which still rolls 360 but fails R12). V4 itself is 599 deg.
The 360 deg figure is a **conform-once** number on both boards; repeated-flex
ceilings are 264 deg (V4) and 202 deg (V5).

**Only the HORIZONTAL half-pitch slot is free.** The vertical one collides with
that LED's own decoupling cap by 0.070 mm, pad on pad, and no sideways nudge
rescues it (shifting the cap far enough in x puts its corner inside an aperture).

**Every interstitial LED cuts the front GND pour** - it closes both the axial and
the diagonal ground path through its cell. Measured: 1 -> 40 -> 80 -> 160 -> 360
regions for 0/28/56/112/252 infill LEDs, i.e. **~1.4 regions per infill LED,
linear and independent of density**. Narrowing the data links to 0.10 mm changes
nothing. There is no front-layer fix.

**Fix: the back plane splits into two interdigitated combs** on 3.111 mm
horizontal bands with boundaries on the LED row centres. This works *only*
because the LED rotation alternates **by row**, putting every VDD in an even band
and every GND in an odd one. Vertical bands cannot work (the row-parity rotation
puts VDD and GND on the same side within a column).

**The capacitors were forced to the back.** A cap's +5V and GND pads share a y
coordinate, so **no horizontal band boundary can ever separate them** - on the
front they strand on pour islands with no route to ground. On the back they
straddle a boundary and touch both combs directly, **no vias at all**, in the 18
cells per row with no infill LED. 504 caps for 1036 LEDs (1 per 2.06) is still a
*better* supply than V4, where every LED ground reached the rail only through a
front pour with no via anywhere.

Result: 784 -> **1036 LEDs (+32 %)**, apertures bit-identical (0.000000 mm delta),
outline identical, DRC 0/0, DFM 0 at JLC flex limits, all three pours one region.
**1543 placements vs V4's 1571 - 28 FEWER parts** (traded 280 caps for 252 LEDs),
assembly +6.7 %. Frame rate drops to a 64 fps ceiling (518 per chain).

**SEP 4 UPDATE - the conform radius is MEASURED now, and R12 was 5x too harsh.**
The owner supplied an artifact measuring 9 fursuit head bases (eye opening W x H,
largest/smallest diameter, outward angle, eye spacing). The face curvature falls
straight out of it: **R = eye spacing / (2 x outward angle in radians)** = **R63 to
R117**, median R88. The study's assumed R12 never existed on any real head - a 90 mm
panel at R12 would be 429 deg of wrap, more than a full circle. Also: no head in the
set has an eye opening 89.9 mm TALL (tallest 80.9), so the square panel over-covers
every opening and roughly half its LEDs sit behind the shell on a typical head; on the
smallest head two panels overlap by 7.9 mm.

**THE ROUTING WALL AT FINE PITCH (the real limit, not flex).** An in-row data link
threads between an LED's own VDD and GND pads and is clean at any pitch. A link that
CHANGES ROW needs the vertical channel between two LED columns, and an aperture sits in
every one of those. Channel available = p - R_hole - pad_half; needed = trace + 2 x
clearance = 0.53 mm. So **vertical routing needs pitch >= 1.781 mm (courtyard gap
0.451)**. The owner's 0.31 mm gap is pitch 1.6396 - short by 0.141 mm - which leaves
0.389 mm and strands 36 % of the LEDs with no reachable neighbour. Also provable at
p=1.64: apertures must be >= 2p apart for a printable web, so 15 % open area forces the
(odd,odd) lattice, which blocks every channel. **15 % open area and vertical routing are
mutually exclusive at 0.31 mm.**

`C:\KiCadProjects\LEDsFlexV6_DENSE` holds the 0.31 mm board with placement + power
complete and **DRC 0/0**: 1859 LEDs, 676 apertures at Ø1.4620 (size untouched), panel
89.90 unchanged, split back combs, 4056 vias. Only the data chain is unrouted, and the
wall above is why.

Open before fab: a physical bend coupon at the 0.2256 mm web (the one number that
should be measured, not modelled); a JLC ticket on 0.3154 mm copper-to-cut-edge
against +/-0.1 mm laser tolerance; firmware panel map (the grid is NOT uniform -
9 of 27 slots, phase-rotated per row). Related: [[project-gem-thermal-ceilings]],
[[reference-kicad-pcbnew-swig-traps]].
