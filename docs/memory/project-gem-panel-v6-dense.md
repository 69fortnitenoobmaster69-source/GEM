---
name: project-gem-panel-v6-dense
description: "LEDsFlexV6 - 1825 LEDs fully routed at a 0.360 mm gap; the channel arithmetic that sets the pitch, the subdivision-graph chain, and the Elmer thermal pipeline"
metadata: 
  node_type: memory
  type: project
  originSessionId: 17e9d8ef-96ee-41d3-8110-0bc3d878f154
  modified: 2026-09-05T06:22:40.505Z
---

Sep 5 2026. `C:\KiCadProjects\LEDsFlexV6_DENSE` — 1825 LEDs, 4 chains, **DRC 0/0,
DFM 0**. Delivered `Desktop\GEM-panel-LEDsFlexV6.zip`. Supersedes
[[project-gem-panel-v5-infill]] (1036 LEDs) as the dense option; V4 and V5 untouched.

**THE PITCH IS SET BY A CHANNEL, NOT BY THE LEDs.** A data link that changes row
must cross the vertical channel between two LED columns:
`channel = pitch - aperture_radius(0.7310) - pad_half(0.5200)`, and it needs
`trace + copper-to-copper + copper-to-cut-edge`. At 0.10/0.1016/0.20 that is
0.4016 mm, so **pitch >= 1.6826 -> courtyard gap >= 0.3525**. The owner's original
0.31 mm gap leaves 0.3886 and strands 36 % of the LEDs. 0.360 was chosen; margin
is exactly `gap - 0.3525`, i.e. **0.0075 mm** at 0.36 with a 0.13 trace and
**0.037 mm** at 0.10. The laser cuts apertures to +/-0.1 mm, so any margin under
0.1 is inside the cutting noise — flagged to the owner, who chose 0.36 anyway.

**0.2 mm clearance is impossible at this density, at any pitch that keeps the
apertures.** Fix is a SCOPED custom rule in `LEDsFlexV6.kicad_dru`:
`(condition "A.NetClass == 'DATA' || B.NetClass == 'DATA') (constraint clearance
(min 0.1016mm))`. A netclass alone does NOT work — **KiCad takes the LARGER of two
netclasses**, so a DATA track against a Default +5V via still gets 0.2. Also:
`v6_strip.py` re-copies the .kicad_pro from V4, which wipes any netclass added
later — re-apply it inside the strip stage or it silently vanishes.

**THE CHAIN IS A GRAPH PROBLEM.** With apertures at every (odd,odd) site the LED
set is the SUBDIVISION of a 25x25 grid (hubs at even,even; midpoints on every
edge). **Orthogonal links alone can never cover it**: a Hamiltonian path uses at
most 2 of a hub's 4 edges, capping coverage at ~1250 of 1825. Adding the
DIAGONAL midpoint-to-midpoint link breaks the bound. Working pattern, per column
pair going down: `hub -> Hmid (horizontal) -> Vmid (diagonal) -> hub (vertical)`.

**ROTATION IS PART OF THE ROUTING.** The power-band rule leaves TWO legal
rotations per row parity, and only one of the two makes the vertical link a
straight segment — the other drives it through a VDD pad, because DO is always
vertically aligned with VDD and DI with GND. Down-going column pairs use
(even 180, odd 90); up-going use (even 270, odd 0).

**Datasheet, not assumption, on decoupling.** TZ-H1010 page 6:
"各灯珠间的退偶电容则必不可少" = the cap between EACH lamp bead is indispensable.
So 1:1, 1825 caps, moved to the BACK where each straddles the comb boundary and
touches both rails with NO vias. That also freed every front site for an LED.
Datasheet also: 5 mA/channel constant current (15 mA/LED white), VDD 3.5-5.5,
800 kbps, series resistors "typically ~500 ohm" (board has 330).

**Even edge termination.** The tile repeats every 4 columns; N must be `4k+1`
(49 = 12x4+1) so all four edges end on the same tile. 51 = 12x4+3 left a 3-wide
stub the owner spotted by eye in a 3D render.

**Border is set by what it CARRIES**, not by taste: the left border holds the GND
rail back to J1 (0.75 mm) plus four DIN lanes (4 x 0.2016), so 3.60 mm. Four DIN
lanes in one border need three ordering rules to hold at once — entry row rises
with x, top turn rises with x, target x FALLS with x — and the only assignment
that satisfies all three feeds the chains out of order (R1->D, R3->C, R4->B, R2->A).

**4 data lines on the SAME JST SH-8**: pads 4 and 8 go GND -> DATA3/DATA4, leaving
3x+5V and 3xGND. No new connector, only a new pinout at both ends.

**THERMAL — V6 runs 73.7 C, 4.4 C HOTTER than V4 at the same watts.**
`C:\KiCadProjects\GEM_thermal_study\`, Elmer FEM 26.1. Add a `JOBS` entry in
`go2.py`, then `python run2.py <name>`; `dense_thermal.py v6` is the aperture-aware
one and `render_v6.py` makes the honest picture. At 5.78 W, 0.5 oz, h=10, amb 25:
V4 62.8 holes-off / **69.3 real**; V6 67.4 / **73.7 real** = **8.417 C/W**. Two
solvers agree to 0.2 C and the face-flux audit closes to +0.00005%.

**Three silent errors, all found Sep 5 2026, all previously reported as fact:**
1. **Elmer `Heat Source` is W/kg and is multiplied by the BODY'S OWN density.**
   `run2.py` divided every source by copper's 8960, so a body on bare polyimide
   (rho 1900) emitted **21% of its heat**. V4 hid it entirely — its front pour puts
   100% of LED cells on copper — but V6 has no front pour, 15.5% of LED cells are
   on bare substrate, and **12.2% of the board heat vanished**. That WAS the 5 C
   run2-vs-dense_thermal disagreement; it was never physics.
2. **`overlay2.build` flipped every heat map vertically** (`rgb[::-1]`). `build_mesh`
   writes node r at `y = y0 + r*pitch` and KiCad's SVG is y-down from the same y0,
   so row 0 = row 0. Proof: the controller hotspot maps unflipped to U2 at
   (30.49, 27.63); flipped it lands on bare board. Invisible on square panels.
3. **The mesh is the BOUNDING BOX.** 879 mm2 (9.9%) of the V6 image was substrate
   that does not exist, sitting at exactly ambient and stretching the colour scale.

**Copper weight is nearly irrelevant here — the panel is CONVECTION-limited.**
1 oz buys **1.1 C** (67.6 -> 66.5). Mean rise `P/(h*A*2)` = 41.2 C is fixed by area
and airflow; conduction only owns the ~7.5 C peak-to-mean spread. Decay length
`sqrt(k_eff*t/2h)` = 19.0 mm at 0.5 oz vs a 44 mm half-width — that IS the cool
rim, and it is real: rise at the first LED is 79% of peak, 98% only 25 mm in.
Every LED is ON at identical power in the model (asserted 1825 of 1825, and 49 on
the cut row) - the rim is conduction, NOT a lighting pattern. J1 dissipates
**0.028 W = 0.49%** of the board, so a cool connector is CORRECT (power flows
through it, heat is made at the LEDs); the tail at ~49 C acts as a cooling fin and
puts a shallow dip across the panel at its height.

**COLOUR AND DUTY — `colour_thermal.py`. Two fixes to everything above it:
radiation, and per-colour heat.** The Elmer model has NO radiation, which is fine
at 60 C and badly pessimistic past 100 C (h_rad ~ 8 W/m2K at 100 C vs h_conv 10).
Constant-current sink on a fixed rail => **every lit channel draws 25 mW whatever
its colour**; only the light fraction differs, and the datasheet's own IV + lambda
give it: red 24.28 mW heat (97.1%), green 23.84 (95.4%), **blue 21.21 (84.8%) —
blue is 13% cheaper thermally**. White = 92.4% heat, matching the project audit's
independent "7.5% leaves as light" to 0.1%.

**THE FRAMING TRAP: holding DUTY constant makes V6 2.33x BRIGHTER as well as
hotter.** Light = N x duty, so equal brightness needs 784/1825 = 0.430 of V4's
duty — and then V4 53/58/62 C vs **V6 61/66/70 C at 20/25/30% V4-equivalent. Same
light, +8 C, full stop.** The whole cost of 2.33x the LEDs is the idle current of
1041 extra ICs. At equal DUTY instead, V6 hits 95 C on one colour at 25% and 172 C
on white — but that is a 2.33x brighter panel, not the same one.
V6 ceilings: one colour 12.8-14.6% duty under 70 C, 20.1-23.0% under 85 C (the
0201 X5R rating, which is the REAL limit — polyimide is good to ~200 C).

**MEASURE THE QUIESCENT.** Page 4's IC table is an IMAGE, so 0.35 mA/LED is the
project audit, not the datasheet. It swings one-colour-@25% from 89 C (0.20 mA) to
119 C (1.00 mA). Power the EXISTING V4 panel, send all-zero data, read supply
current, divide by 784. Also: a 40 C head interior adds ~+15 C, and one face on
foam roughly DOUBLES the rise — both bigger than any colour choice.

Bend: needs **R32.8** (R34.6 with the coverlay dams gone at 0.4501 < 0.50), against
the owner's measured **R63-R117** heads — 1.82x margin on the tightest. Related:
[[project-gem-thermal-ceilings]], [[reference-kicad-pcbnew-swig-traps]].
