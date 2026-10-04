---
name: project-gem-thermal-ceilings
description: What limits each GEM board's temperature - never the laminate, always a component, and the ESP32-S3-N16R8's 65 C ceiling is the tightest
metadata:
  type: project
---

Measured by Elmer FEM on the real copper (ambient 25 C, still air, h = 10 W/m2K), verified
by energy audit to ~98.5% and by an independent transient run:

| board | layers | runs at | binding part | its limit | margin |
|---|---|---|---|---|---|
| Battery GEMPack1 | 2 | 66.3 C (at 2 oz) | X5R caps, IP2312U, DW01A | 85 C | 19 |
| Controller GEMv1 | 4 | 53.4 C | **ESP32-S3-WROOM-1-N16R8** | **65 C** | **12** |
| Panel LEDsFlexV4 | **2** (not 4) | 62 C | X5R caps x784 | 85 C | 23 |

**TESTING9 re-solve, 2026-09-07, at 4.13 A** (the earlier table was 3.89 A, and the
battery board's copper has since been re-cut so Q2/Q4 each get their own feed):

| board | peak | where | R of the current path | in a 40 C head |
|---|---|---|---|---|
| Battery GEMPack1 | 40.4 C | Q1 (FS8205A) | BATP J3.1->J2.2 = 8.6 mOhm | 55 C |
| Controller GEMv1 | 60.8 C | U2 (TPS61088) | VBAT F1.2->L1.1 = 14.7 mOhm | 76 C |
| Panel LEDsFlexV6 | 66.5 C | LED395, mid-array | +5V = 9.2 mOhm | 82 C |

ESP32-S3 itself sits at 51.7 C, well below U2. Board totals: battery 0.354 W,
controller 1.442 W, panel 5.794 W.

**RE-SOLVED 2026-09-20 on the current copper, and the power budget is the weak
part of every one of these numbers.** Plate solver (`ctrl_thermal_now2.py`,
raster `thm/ctrl_now`), #F checks both pass: energy audit **100.00%**, and an
independent backward-Euler transient settles to within **0.004 C** of the steady
solve. Geometry is now right - coverage F 73.6 / In1 73.7 / In2 77.8 / B 85.0 %
against 54.4 / 80.4 / 50.3 / 61.7 in the Sep 17 raster - and the inner layers are
modelled at **0.5 oz**, which the earlier script had at 1 oz.

| case | I cell | injected | Tmax 25 C | Tmax 40 C | U1 25 C | U1 40 C |
|---|---|---|---|---|---|---|
| quiescent | 1.92 A | 1.39 W | 46.9 | 61.9 | 46.8 | 61.8 |
| realistic | 4.13 A | 2.76 W | 70.0 | 85.0 | 63.6 | **78.6** |
| cap | 5.21 A | 3.79 W | 87.6 | 102.6 | 76.5 | **91.5** |

At the firmware cap in a 40 C head, U1 lands **6.5 C over** even the 85 C ECC
ceiling, and F1 reaches 97.8 C against its own **-40..+85 C** rating.

**Two assumed ESRs were wrong and are now datasheet-backed:** L1 SRN6045TA-2R2Y
is **15 mOhm** DCR, not the flat 25 mOhm `ctrl_thermal.py` assumed; F1
SMD2920P500TF is **5 mOhm initial / 25 mOhm max** after trip or reflow, not 25
flat. Correcting them drops the realistic case from 3.27 W to 2.76 W.

**But this still injects ~1.9x the 1.442 W the Sep 7 Elmer run used at the same
4.13 A, so one of the two is wrong and it is not the heat spreading.** The two
unverified terms that dominate the gap are **U1 at a flat 0.50 W** and
**cu_LX = R x Icell^2, which treats a boost SWITCH node as if it carried DC**.
Pin those down before quoting any of the table above as fact.

**Also worth checking: F1 is a 5.0 A hold PPTC and the cap case draws 5.21 A
cell current** - above hold before any derating, and PPTC hold falls steeply
with temperature. The trip is time-dependent so it may never bite in practice,
but the margin is negative on paper.

**Stored .npy results in `GEM_thermal_study` are in KELVIN.** T-controller.npy
max 326.5 K is the 53.4 C figure; read as Celsius it looks like a dead board.

**STATE IT AS RISE ABOVE AIR, NOT AS AN ABSOLUTE (2026-09-20).** Owner asked
what the 25 C and 40 C actually are. They are AMBIENT AIR assumptions - 25 C is
a room, 40 C was an inherited guess about the inside of a foam head. Neither is
measured, and quoting absolutes hides that.

The model is exactly linear in ambient (0 / 25 / 40 C give 41.1 / 66.1 / 81.1),
so the board has ONE number:

| case | board peak | ESP32 |
|---|---|---|
| panel cap, 3.11 A | **+41.1 C above air** | **+32.3 C above air** |
| realistic, 2.0 A | +25.5 C | +21.6 C |

Absolute temperature is just air + that. Mean rise is 29.5 C, so the peak is
1.39x the mean - that ratio is the spreading non-uniformity.

**The useful form of the limit: the ESP32 reaches 85 C when the AIR around the
board reaches 52.7 C** (63.4 C at the realistic load). So the design question
is not "is the board OK at 40 C" - it is "how hot does the air in the head
actually get", which is a cheap thing to log and has never been measured.

**THE ESP32 CURRENT, DERIVED NOT GUESSED (2026-09-20).** Owner: work out the
CPU load from the DATA RATES, not from a datasheet maximum. Right, and it
overturned my figure.

**This board has NO WIFI.** `CONFIG_BT_ENABLED=y`, NimBLE only, no `esp_wifi`
anywhere in src or lib. So the 355 mA I had been using as the "busy" case is a
**WiFi TX peak that cannot occur here**. That case is deleted.

Actual workload from the firmware constants (30 FPS, 1568 LEDs, 8 channels):
- LED output 37632 bits/frame = 5.88 ms of shifting, but that is **RMT + DMA**,
  not CPU
- render 4704 values x 30 FPS = 3-12% of one 240 MHz core
- **YIN pitch, 512-sample window every 16 ms, is the heaviest single task at
  ~7% of a core**
- BLE is command-only, IMU is I2C - both negligible

So a few tens of percent of one core. And `CONFIG_PM_ENABLE` is NOT set, so the
clock sits at 240 MHz whatever the load - CPU utilisation barely moves the
current. Only a radio would, and there is none.

**Cross-check, and it lands:** the firmware's own `GEM_P_BASE_UW = 458900`
(0.4589 W non-panel at the cell) back-solves through the buck and boost to
**98 mA / 0.321 W for ESP32+IMU+mic**. My SPICE "typical" used 110 mA /
0.362 W - within 12%.

**Final SPICE-driven thermal, firmware budget, panel cap:**

| Tamb | W | peak | >80 C | U1 |
|---|---|---|---|---|
| 25 C | 2.382 | 66.1 | 0 mm2 | 57.3 |
| 40 C | 2.382 | **81.1** | 13 mm2 | **72.3** |

U1 sits **12.7 C under the 85 C ECC ceiling**. The board is fine.

**Spotted in passing, NOT chased:** the firmware has
`GEM_N_LED_PER_PANEL 784` (and panel_map.h agrees) but the shipped V6 panel BOM
has **1825** LED placements. If the V6 panel is what ships, the quiescent floor
is 1825x2x0.35 mA = **1.28 A, not the 0.549 A** `GEM_I_Q_TOTAL_UA` assumes, and
the brightness budget is built on the smaller number. Worth checking.

**WHERE THE CONTROLLER'S HEAT ACTUALLY COMES FROM - and an independent check
of the model (2026-09-20).** Owner asked the right question: 3 A goes to the
LEDs and ~2 A to the board, so how is it 2.5 W?

**The LED current is NOT the heat.** All 3.11 A leaves through J3/J4 and heats
the PANEL. Only **0.075 W** of it stays here, in the +5VSW copper it crosses.

**The heat is on the BATTERY side**, because delivering 15.55 W to the panel
from a 3.2-4.2 V cell makes the boost draw **4.2-5.6 A**, and that current is
squared through a **32.0 mOhm series chain** before it even reaches U2:

| | R | at 5 A |
|---|---|---|
| L1 inductor DCR | 15.0 mOhm | 0.375 W |
| VBAT copper | 9.2 mOhm | 0.230 W |
| F1 PPTC | 5.0 mOhm | 0.125 W |
| VBAT_RAW copper | 2.8 mOhm | 0.070 W |
| **series total** | **32.0** | **0.80 W** |

plus boost conversion ~0.76 W at the firmware's 95.5%, plus the board's own
0.67 W (U1 0.50 + U4 0.11 + U5 0.05 + U7 0.01) = **2.23 W**.

**Independent validation:** solve `Icell*Vb = Rser*Icell^2 + (Ppanel+own)/eff`
using ONLY the panel power, the measured series R and an efficiency - nothing
from the thermal model. Result: 1.99-2.45 W of board heat at 95.5% across the
cell's voltage range, 3.10-3.62 W at 90%. The model's 2.46 W sits inside that,
so it is sound. Do this balance before trusting any board-thermal total.

**Caveat found doing it: `GEM_I_CELL_MAX_MA` 5208 is a PROTECTION CEILING, not
the cell current at the panel cap.** Self-consistently it is ~4.79 A at 3.7 V.
Every I^2R term scales with Icell^2, so pairing 5.208 A with the 3.110 A panel
cap makes the cap case ~10% pessimistic - in the safe direction, but know it.

**Honesty split of the model: 40% measured, 54% flat assumptions**, the two
largest being **U1 at a flat 0.500 W** and **U2's blended 16.86 mOhm Rds** -
neither ever checked. They carry 45% of the total.

**THE SPREADING CEILING IS 2.4 C - measure it before chasing copper.** Owner
asked to attack the hot SPOT specifically. The decisive experiment is to set
keff as if **every layer were 100% copper over the whole board** and re-solve:
that is the best any amount of pouring, widening or filling could ever do.

At the firmware cap, 40 C ambient:

| | peak | >80 C | >75 C |
|---|---|---|---|
| as built | 81.4 C | 43 mm2 | 815 mm2 |
| 100% copper within 12 mm of the spot | 80.1 | 1 | 764 |
| 100% copper within 20 mm | 79.6 | 0 | 687 |
| **100% copper EVERYWHERE (ceiling)** | **79.0** | **0** | **416** |
| h=20, light airflow, copper as built | **65.4** | **0** | **0** |
| h=55, gap pad | 54.3 | 0 | 0 |

**Airflow erases both hot bands; copper cannot, even in the limit.** Coverage
near the spot is already In2 94%, B.Cu 95% - only F.Cu is thin at 70%, and that
30% is mandatory clearance, not fillable space.

**Tried and REVERTED: opening the pours up.** The zones carried
`min_thickness 0.25` and pad `clearance 0.25` against a 0.15 mm design rule.
Setting both to 0.15 added **899 mm2** of copper (In1 +273, In2 +235, F.Cu +5V
+244) - but produced **4 floating GND islands** and narrow copper necks that
the connection_width rule caught. Worth about 0.4 C by the ceiling analysis;
not worth 4 unconnected islands, so it went back. Note `connect_pads yes`
already means SOLID pad connections here, so there was no thermal-relief win to
take either.

**ADDING OUNCES WITH AREA, NOT THICKNESS - the trick that actually worked
(2026-09-20).** Owner's idea: use layers that have space. Correct, and the
measurement that unlocks it is this - **coverage percentage is the wrong metric**.
B.Cu reads 85% covered and only **5.6%** free for a new 1.2 mm track, which looks
hopeless. But nearly all of that is GND pour, and **a pour is not an obstacle:
it retreats around a new track when refilled**. Ignore pours and B.Cu is
**71.4%** free board-wide and **76.6%** free along the VBAT corridor.

So a SECOND VBAT conductor went on B.Cu in parallel with the 13 mm In1 trunk.
The two vias bracketing that trunk already span F.Cu..B.Cu, so **no new via was
needed** - the run just lands on them. The straight line is blocked on every
layer; it had to be ROUTED around a few crossings (16.95 mm for a 13.06 mm gap).
B.Cu is also 1 oz against In1's 0.5 oz, so the same width carries twice the
copper.

VBAT F1->L1: **17.056 -> 13.910 (widening) -> 9.224 mOhm** (parallel run).
0.463 -> 0.250 W, a **213 mW** saving on a 2.68 W board, with no fab change and
no power reduction. Cost: 36 mm2 of the B.Cu ground plane, 1.1% of it.

Cumulative thermal effect at the firmware cap, 40 C ambient:

| | peak | >80 C area | >75 C area | board W |
|---|---|---|---|---|
| before | 84.5 C | 303 mm2 | 1797 mm2 | 2.676 |
| after | **81.4 C** | **43 mm2** | **815 mm2** | 2.464 |

Peak only -3.1 C, but the area above 80 C fell **86%** and above 75 C **55%** -
the field is flat, so a few degrees off the top cuts a disproportionate slice
out of the hottest island. **Report hot AREA, not just peak.**

**Copper is now done: 21% of board heat, no single element dominant** (VBAT's
worst is 35 mW spread over many short F.Cu runs). The remaining 63% is U2 0.607
+ U1 0.500 + L1 0.457 W, all part-level.

**L1 should NOT be swapped.** Its SRN6045TA-2R2Y is 15 mOhm / 6 A / 9.5 A sat.
Every lower-DCR 6x6 2.2 uH part at JLCPCB (13-14 mOhm) is rated **4.6 A**,
below the 5.208 A cap cell current, with 6.5-6.75 A saturation instead of 9.5.
That trades 54 mW for 1.4 A of rating and 3 A of saturation margin.

**THE CONTROLLER IS CONVECTION-LIMITED, NOT COPPER-LIMITED (2026-09-20).** Owner
asked to spread the heat with wider copper rails. Measured: of 2.676 W at the
firmware cap, **copper carries only 0.70 W (26%)** - the rest is made inside
parts (U2 0.607, U1 0.500, L1 0.457, F1 0.136). So copper changes can only ever
attack a quarter of the problem, and the numbers say so:

| change | W | peak 25 C | peak 40 C | delta |
|---|---|---|---|---|
| as built, h=10 still air | 2.676 | 69.5 | 84.5 | - |
| widen the worst In1 trunk 1.20->1.70 mm | 2.591 | 68.2 | 83.2 | -1.3 |
| 1 oz INNER copper (fab option) | 2.512 | 64.8 | 79.8 | -4.7 |
| 2 oz outer + 1 oz inner | 2.361 | 60.2 | 75.2 | **-9.3** |
| h=15 (vents) | 2.676 | 58.0 | 73.0 | -11.5 |
| h=20 (light airflow) | 2.676 | 52.1 | 67.1 | **-17.4** |
| gap pad one face, h_eff 55 | 2.676 | 40.0 | 55.0 | **-29.5** |

**2 oz OUTER + 1 oz INNER simulated in full (2026-09-20), #F checks pass**
(energy audit 100.00%, independent transient 60.15 C vs steady 60.15 C):

| case | W | peak 25 C | peak 40 C | U1 @40 |
|---|---|---|---|---|
| design 2.50 A | 1.225 | 42.9 | 57.9 | 57.9 |
| realistic 4.13 A | 1.840 | 52.1 | 67.1 | 65.6 |
| cap 5.21 A | 2.361 | 60.2 | 75.2 | **72.2** |

Board power 2.676 -> 2.361 W. At the cap in a 40 C head U1 gains **12.8 C of
margin** against the 85 C ECC ceiling, where as-built it had 7.3 C. USB pair
goes 96.7 -> 93.5 ohm, which is CLOSER to the 90 ohm target and well inside
76.5-103.5, so impedance is a mild win, not a risk. (`calc_impedance` IGNORES
its copperThickness argument - it echoes 0.035 whatever you pass. Compute the
thickness effect with the IPC-2141 effective-width correction instead.)

**The inner-layer count was 106, not 30 - and 1 oz inner is still NOT reached.**
The "30" came from text-parsing the layer out of DRC item descriptions, which
misses vias ("on F.Cu - B.Cu") and PTH pads (no layer at all), both of which
have inner copper. **Scope the rule to the layer in the DRU and let KiCad
attribute it** - `(rule ... (layer "In1.Cu") (constraint clearance (min 0.2mm)))`.

Attacked with `inner_clr2.py`: push a VERTEX (the point where track ends and
often a via coincide) so every segment meeting it follows and connectivity
cannot break. Got **106 -> 67**, board staying clean throughout (0 unconnected,
0 clearance/short/dangling, USB pair untouched at 0.118 mm skew). The 39 that
opened are real yield margin even at 0.5 oz, so they shipped.

The remaining 67 are all AT a vertex but too congested to push without breaking
the board's own 0.15 mm rule. They need genuine re-routing at a 0.2 mm design
rule, not nudging. **So 1 oz inner remains unavailable.**

**Verify each move BEFORE applying it.** The first attempt pushed 72 vertices
then checked: inner fell 106 -> 86 but 14 of the board's own rules broke and the
whole pass was discarded, good moves with the bad.

**Hole CLEARANCE is same-net exempt; hole-to-HOLE is NOT.** Hole-to-hole is a
drilling limit, so two same-net vias still have to respect it. Exempting it
pushed a +5VSW via into the partner via I had added earlier, and that single
violation blocked four passes.

**But 2 oz outer is NOT a fab checkbox on this layout.** It needs 0.20 mm
trace/space; probing the board with those limits gives **300 clearance
violations and 46 track-width violations**, tightest gap exactly 0.1500 mm -
the router used the full allowance in 300 places. Split by layer: **188 are
F.Cu-only plus all 46 widths** (that is the 2 oz outer part, and it is a
re-route), while only **30 are purely inner-layer**. So **1 oz inner alone is
the tractable half**: -4.7 C for 30 clearance fixes, no outer rework.

**Getting heat off the board beats every copper option, free.** But the gap-pad
row assumes the case can shed what it receives; inside a sealed foam head the
case interior IS the 40 C ambient, so venting the head is the only version of
this that actually works.

**The one segment worth widening, found by ranking every resistor:** VBAT's
In1.Cu run (28.76,44.99)->(19.53,35.75), 13.07 mm at 1.20 mm, was **10.70 mOhm
= 290 mW, 63% of all VBAT loss and 11% of the whole board's heat**. It is on a
**0.5 oz inner layer**, which is why. Corridor allows 1.70 mm and no more;
widened and shipped. 2 oz OUTER barely touches it (17.06 -> 14.32 mOhm) because
the loss is inner-layer, not outer - always find out WHERE the resistance is
(`where_R.py`) before widening anything.

**Two false alarms of mine, both from bad scans - do not repeat:**
- "U1 and U2 have zero thermal vias" - wrong. U2 has **6** (0.30 mm), U1 has
  **12** (0.20 mm), all F.Cu->B.Cu. They are through-hole **pads sharing the pad
  number**, not `PCB_VIA` objects, so a via scan sees none.
- "the exposed pads have no paste" - wrong. Both have windowed paste (6 and 9
  apertures in the shipped gerber). `pad.IsOnLayer(F.Paste)` is False on the
  main pad because the paste is separate apertures. Check the GERBER.

**The laminate is never the limit.** FR4 is good to ~130 C continuous, polyimide flex to
~200 C. Nothing on these boards stresses the substrate. Always look for the
lowest-rated *component*.

**The ESP32-S3-WROOM-1-N16R8 is rated -40 to +65 C, not 85.** The R8 (octal PSRAM) parts
carry a reduced range. **Enabling PSRAM ECC in firmware raises it to 85 C**, costing 1/16
of the PSRAM (~0.5 MB). That is 20 C of headroom for a config flag and is the cheapest
thermal fix available on the whole project.

**FIXED AND VERIFIED 2026-09-08 - but it was broken for months first, and the way
it broke will recur.** The ECC libraries now exist: `esp32s3/sdkconfig` has
`CONFIG_SPIRAM_ECC_ENABLE=y` and `qio_opi/include/sdkconfig.h` has the matching
define, after 124 IDF libraries were rebuilt. Firmware grew 12,641 bytes of flash.
So the ESP32-S3 ceiling IS 85 C now, and 66.7 C in a 40 C head is fine.

**How it was broken:**
platformio.ini's `custom_sdkconfig` does carry `CONFIG_SPIRAM_MODE_OCT=y` +
`CONFIG_SPIRAM_ECC_ENABLE=y`, and sdkconfig.defaults / sdkconfig.esp32s3 agree. But the
libraries that actually get linked - `framework-arduinoespressif32-libs/esp32s3/qio_opi/
include/sdkconfig.h` - contain **zero ECC defines**, in BOTH core dirs. The hybrid IDF
rebuild has never produced ECC libs on this machine.

Why it silently skips: `matching_custom_sdkconfig()` in the platform's `arduino.py` reads
the FIRST LINE of the project's `sdkconfig.defaults`, expecting `# TASMOTA__<md5>`, and
compares that md5 to `md5(custom_sdkconfig.strip() + mcu)[:16]`. Ours is
`190f38e6e6892e8d` and it MATCHES - so the platform concludes the libs are already built
and skips. **The marker lives in the project; the libraries live in the core dir.** Copying
or refreshing the core dir (which is exactly what C:\pio_gem is - a space-free copy) throws
away the libs and leaves the marker behind, and it then never rebuilds again.

To force it: change that first line so the hash does not match, then build. Verify by
grepping `qio_opi/include/sdkconfig.h` for ECC - never by the build succeeding, and never
by the comments. Both GEM_firmware and TESTING9/4-firmware carry the stale marker.

Before the fix the controller's binding part was the ESP32-S3 at 65 C (51.7 C measured,
66.7 C in a 40 C head - 1.7 C OVER). After it, the binding part is the X5R caps at 85 C. Also note a `-D` build flag compiles
clean and changes nothing, because PSRAM init is in a precompiled .a.

**The real exposure is ambient, not the boards.** Every figure above is against 25 C room
air. Inside a foam fursuit head the air is hotter; if the interior sits at 40 C everything
shifts +15 C and the controller lands at 68 C, over the ESP32's 65 C limit.

**Time to steady state is ~12 minutes on every board** (battery tau 2.7 min, controller
2.7, panel 13 s). A 4-8 hour session is 20-40x that, so the steady-state numbers ARE the
4-8 hour numbers. Nothing creeps upward.

**Model caveat for anyone re-running it:** the mesh is one layer of full-thickness hexes
and gives copper cells copper's DENSITY through the whole 1.6 mm, so it holds ~1.64x too
much heat and warms 1.64x too slowly. Conductivity was blended; density and heat capacity
were not. This does NOT affect any steady-state result (steady state is independent of
heat capacity) - only warm-up time, and in the safe direction.

Related: [[project-gem-battery-4s-candidate]] - a 14.8 V pack cuts current 4.6x and so
I2R heat ~21x, which would nearly erase the battery board's thermal problem.

**BRIGHTNESS-AS-DUTY: TRIED AND REVERTED THE SAME DAY (2026-08-30).** The slider used to be
`led_slider_map()` - a CURRENT target where u=100 always landed exactly on the 3110 mA
panel cap. Adding a colour or growing the eye divided the same current across more
channels, so the picture DIMMED while the slider stood still. Owner: "if someone wants
to increase eye size or use 2 or 3 colors, then so be it. they lose battery life. just
how phones work too."

New: `GEM_BRIGHT_POLICY` in gem_power_cfg.h, defaulting to `_DUTY`. `led_slider_duty()`
+ `led_scale_for_frame(slider, lit, cap, policy, &guard)` in led_power_cap.c. The ONE
production caller was `main.cpp:617`; everything else was tests and sims. `_CAP` is kept
and tested as a byte-exact rollback.

**The fact that shaped the fix:** 3110 mA is NOT a battery-life budget. gem_power_cfg.h:130
derives it from "the pack delivers at most ~3.313 A before V_ctrl collapses below 3.2 V" -
past it the TLV62569 3.3 V buck hits dropout and the ESP32 RESETS. So the cap survives as a
BROWNOUT GUARD that reports itself, never as a brightness policy. On 1S it bites at 512
channels; on the 2x2S 7200 mAh 14.8 V pack the ceiling is ~14200 mA / 2730 channels (the
5 A `GEM_I_LOOP_DESIGN_MA` loop at 14.8 V = 74 W), where it effectively never fires.

Measured on the bench: plain green eye 664 ch -> 3.87 A -> 5.17 h; filled cyan blend
1792 ch -> 9.51 A -> 2.13 h; filled white 2616 ch -> 13.63 A -> 1.49 h. Brightness held
at 100% throughout - the cost lands on hours. App side: `PACKS`, `channelBudget()`,
`panelCurrentMa()`, `runtimeHours()` added to eyeDesign.js; ExpressionStudio copy changed
from "dims to N%" to hours. All 33 Python + the C selftest + golden image pass.

**REVERTED, and the reason is the BOARD, not the cell.** Owner stopped it: "I don't know
if the battery and controller board can handle more watts, like nine point fifty one amps."
Correct. Computed IPC-2221: the +5V trunk is 0.94 mm of 1 oz copper, sized for 3.11 A at a
20 C rise. The same copper at 9.51 A is a **+254 C** rise (13.63 A -> +575 C) against FR4's
~130 C. And the TPS61088 would need **13.4 A** on its input at 3.7 V to deliver 9.51 A of
panel current, against a 10 A switch limit - it would current-limit and the inductor would
saturate first. NEITHER number moves when the battery changes.

So `GEM_BRIGHT_POLICY` is back to `_CAP`; `led_slider_duty` / `led_scale_for_frame` stay
implemented and tested as the one-line switch for the day a board revision exists (wider
trunks, 2 oz copper, a different converter). `test_cap_policy_is_an_exact_rollback` proves
the restored path is byte-identical to the original. Full suite green after the revert.

**The lasting correction: 3110 mA is a CONTROLLER-BOARD number, not a pack number.** A
bigger pack buys run time and nothing else. The bench now shows both meters (granted
brightness AND hours) so the trade is legible, and the cap does not move with the pack.

**5 A CHECK, 2026-10-01 - every board, every part against its limit (owner asked for it).**
Exact operating point 5.000 A cell = panel at the 3.110 A cap, heat from the chain model
(FET bank corrected to 9 mOhm: two 18 mOhm FETs in SERIES per FS8205A, four in parallel -
the lib had RON=9m per package = 2.25 mOhm bank). Plate solves, audit 100.00%, h=10.
Scripts `ctrl_5A.py`, `pack_5A.py`, `panel_5A.py`, `heat_at_5A.py`; maps `thermal_out/5A_*.png`.

| board | heat | 25 C room | 40 C head |
|---|---|---|---|
| pack 1 oz / 2 oz | 0.63 / 0.45 W | 49.9 / 41.9 | 64.9 / 56.9 |
| controller as built / F1 deleted | 2.61 / 2.49 W | 69.1 / 67.2 | 84.1 / 82.2 (U1 76.4) |
| eye, 1.555 A each (7.09 W) | still / +radiation h=17 | 84.2 / 61.3 | 99.2 / 76.3 |
| eye, ONE eye lit 2.471 A (11.14 W) | | 117.8 / 81.8 | 132.8 / 96.8 |

Findings: (1) **F1 trips at 5 A in ANY room** - it sits at 64 C (25 C room) where its hold
is 3.2 A; delete it. (2) **The eyes are the hot item**: the TZ-H1010 driver IC is only
SPECIFIED to 70 C (abs max 150; `GEM_thermal_study/TZ-H1010.pdf` p3/p4) and the 1825
0201 caps are X5R 85 C (TCC0201X5R104K100ZT) - over in a still-air head at the cap.
(3) **The firmware caps TOTAL current only**: `lit.panel[]` exists but main.cpp uses
`lit.total`, so one eye white + other dark = 2.471 A in one panel = 118-133 C. Needs a
per-eye clamp (same 1.555 A). (4) ESP32's 85 C rating is ONLY because PSRAM ECC is on
(65 C without, which 76 C would bust). (5) Plate 8.34 C/W matches Elmer-real 8.42 C/W.
Radiation (eps 0.9, ~7 W/m2K at 80 C) is the biggest unknown and is NOT in the model.

**THE 5 A LIMIT IS NOT ENFORCED, AND ENFORCING IT DOES NOT COOL THE EYES (2026-10-01).**
Owner holds 5 A as a strict limit for controller + eyes. The firmware enforces only
`GEM_I_PANEL_CAP 3.110 A` of LED current; `GEM_I_LOOP_DESIGN_MA 5000` and
`GEM_I_CELL_MAX_MA 5208` are **defined and never read** (grepped: zero non-comment uses).
Because the eyes are a CONSTANT-POWER load, cell current RISES as the cell empties:
4.53 A at 4.20 V, 5.42 at 3.70, 6.20 at 3.40. So 5 A is exceeded over most of the run today.

Rule that makes it real, every constant already in the firmware:
`I_panel_max = ((4.85 x V_sense x 0.955) - 0.4589 W) / 4.977 V` (4.85 not 5.0 because V_sense
sits after the pack resistance; 5.0 there lands the cell at 5.17 A).

What it buys, swept on the datasheet chain (94 mOhm: cell 15 + its PCM 50 + leads 6.4 + our 22.6),
`hard5A.py` / `thermal_hard5A.py`, 24 C:

| | today | with the rule |
|---|---|---|
| cell peak | 5.42 A | 5.01 A |
| controller | 2.56 W, 66 C | 2.39 W, 65.2 C |
| battery board | 0.55 W, 42 C | 0.46 W, 41.7 C |
| **each eye** | **7.43 W, 83 C** | **7.43 W, 83 C - UNCHANGED** |
| run ends at | 3.70 V cell | 3.60 V cell (LONGER) |

**Why the eyes do not benefit: they are hottest at FULL battery**, where the cell draws only
4.53 A and the 5 A rule is not active at all. Brightness is untouched down to 3.9 V, then falls
to 88 % by 3.6 V. The eye problem needs a LOWER LED CAP or moving air - the 5 A rule cannot
touch it. Map: FigJam frame "GEM with a hard 5.0 A limit" + `Downloads\GEM_5A_Tree_readable.html`.

**SUBSTRATE-THICKNESS PAIR AT 12 W, 2026-10-02 (owner asked: 1.6 mm vs flex).**
EXP3 panel, 1825 LEDs, 12.00 W spread evenly, 5.00 V / 2.400 A, h=10, 25 C,
0.5 oz copper held fixed in both so the substrate is the ONLY variable. Private
copies in `C:\KiCadProjects\LEDsFlexV6_THERM\{rigid16,flex011}` - the shipped
EXP3 project was not touched. Scripts `GEM_thermal_study\run_thick.py` (coupled
current+Joule+heat) and `run_thick_ap.py` (aperture-cut, energy audit).

| substrate | no apertures | **apertures cut** | C/W |
|---|---|---|---|
| 1.60 mm FR4 | 108.2 C | **121.3 C** | 8.029 |
| 0.11 mm polyimide | 113.1 C | **126.0 C** | 8.417 |

**Thickness is worth only 4.7 C, and that is the real finding.** Lateral spreading
is k*t: copper gives 7.2e-3 W/K either way, and 1.582 mm of FR4 adds just 0.47e-3
on top. The substrate cannot matter much because the copper already dominates.
What DOES change is the dead tail - on flex it sits at ambient 25 C, on FR4 at
34 C, because polyimide conducts nothing.

Two independent solvers agree to 0.1 C (108.3 vs 108.2), the flex case reproduces
the project's own documented **8.417 C/W** exactly, and the energy audit closes to
**+0.0001%**. Apertures cost +13 C at 12 W (the documented +6.2 C at 5.78 W,
scaled - the model is linear).

**12 W is roughly 2x what this panel can hold.** Binding part is the TZ-H1010's
own driver IC, specified only to **+70 C** (datasheet p4; abs max Topt is 150 C),
tighter than the 1825 X5R caps at 85 C. Ceilings on the flex: **5.35 W / 1.07 A**
for 70 C in a 25 C room, 3.56 W in a 40 C head, 7.13 W if 85 C is accepted.
Copper's own Joule term is only 0.103 W of the 12 W (0.9%), so the current-path
model barely matters here.

Electrical point chosen from the datasheet: rail 5.00 V (VDD range 3.5-5.5),
3 x 5 mA constant-current channels = 75 mW/LED at full white, so 12 W / 1825 =
6.575 mW each is ~8.8% duty. Related: [[reference-kicad-flex-thickness-declaration]].

**6.5 W IS THE OPERATING POINT (owner said 12, then 7, then 6.5 - 2026-10-02).**
All three solved; 6.5 W is the live one. 7 W figures below in the same table. Same pair, 5.00 V / 1.400 A, 3.836 mW per LED. Power is a
parameter now: `GEM_PTOT=7.0 python run_thick_ap.py`, outputs power-tagged.

| substrate | 6.5 W no-ap | **6.5 W apertures** | 7 W no-ap | **7 W apertures** | C/W |
|---|---|---|---|---|---|
| 1.60 mm FR4 | 70.0 C | **77.2 C** | 73.5 C | 81.2 C | 8.029 |
| 0.11 mm polyimide | 72.7 C | **79.7 C** | 76.4 C | 83.9 C | 8.417 |

C/W is identical across 6.5 / 7 / 12 W to 3 decimals - the linearity check
passing, so these two C/W numbers cover every brightness. Thickness is worth
2.5 C at 6.5 W, 2.7 at 7 W, 4.7 at 12 W.

**At 6.5 W the caps are genuinely clear and the driver IC still is not.** Flex
79.7 C = 5.3 C under the 85 C X5R rating (real margin, unlike 7 W's 1.1 C) but
**9.7 C over the TZ-H1010 driver IC's specified +70 C**. 5.35 W / 1.07 A is
where the flex reaches 70 C. In a 40 C head 6.5 W gives 94.7 C and everything
is over - the 40 C head is the binding case at ANY of these powers. The IC still FUNCTIONS to 150 C abs max - what is lost above
70 C is the datasheet guarantee on its constant-current accuracy, so the visible
symptom would be colour/brightness drift across the array, not failure.

**COPPER-WEIGHT SWEEP ON WHAT JLCPCB ACTUALLY SELLS, 6.5 W, 2026-10-02.**
Live page check: 2-layer FLEX comes in **12 / 18 / 35 um only (1/3, 0.5, 1 oz)** -
**there is no 2 oz flex**. Trace/space floor rises with it: 3/3 mil at 12 um,
3.5/3.5 at 18, **4/4 mil (0.1016 mm) at 35 um**. Rigid 2-layer is 1 oz / 2 oz.

| copper | flex 0.11 mm | rigid 1.6 mm | W under 70 C (flex) |
|---|---|---|---|
| 12 um 1/3 oz | 80.5 C (8.539) | - | 5.27 |
| 18 um 0.5 oz | **79.7 C (8.417)** as built | 77.2 C (8.029)* | 5.35 |
| 35 um 1 oz | **78.2 C (8.179)** | 75.5 C (7.771) | 5.50 |
| 70 um 2 oz | not available | 73.7 C (7.499) | - |

*0.5 oz is not offered on 2-layer rigid; reference row only.

**Doubling the copper buys 1.5 C on flex, 1.8 C on rigid.** Confirms the V6 spec's
convection-limited finding at a second power. Nothing in the whole catalogue
reaches 70 C at 6.5 W - even 2 oz RIGID is 3.7 C over. 1 oz flex raises the
70 C-compliant power from 5.35 to 5.50 W: 0.15 W, about 3% more brightness.

**1 oz flex IS orderable on this board and it is NOT a re-route.** Probed in
`LEDsFlexV6_THERM\oz1_probe`: at 1 oz rules the board throws **199 track_width
violations and ZERO clearance** - the copper-to-copper spacing already clears
0.1016 mm everywhere (bite-tested: raising the floor to 0.15 fires 499, so the
rule is live). Widening all **2989 segments 0.1000 -> 0.1016 mm** gives
**DRC 0 violations, 0 unconnected**. The only obstacle was a 1.6 um shortfall.

**1 oz IS A BEND BLOCKER, and my first estimate of this was wrong - owner
caught it.** I guessed ~0.17 -> 0.22% strain "not a blocker". Running the actual
model (`flex_math.py`, which had NO driver - wrote `flex_oz.py`) says otherwise.
Calibrated first against spec s8 and it reproduces it exactly: c = 42.50 um vs
42.5, R_min 32.8 vs 32.8, ganged 34.7 vs 34.6, Kt back-solves to 1.644.

| copper | c (ganged) | R_min | margin vs tightest head R63.1 | strain @R63 | **P(survive) @R63** |
|---|---|---|---|---|---|
| 12 um 1/3 oz | 38.6 um | 29.8 mm | 2.12x | 0.472% | **99.3%** |
| 18 um 0.5 oz | 44.9 um | 34.7 mm | 1.82x | 0.549% | **96.5%** |
| 35 um 1 oz | 62.9 um | 48.5 mm | **1.30x** | **0.769%** | **63.7%** |

Monte Carlo 60k draws, scatter on L_isl, c, Kt (swept 1.644-2.238 because
flex_math s5 says the chart is unpinned) and eps_all. **1 oz on the tightest of
the owner's 9 measured heads is a ~36% copper-crack risk, for 1.5 C.** Settled:
stay at 0.5 oz. Strain goes as c, and c is 42.5 -> 59.5 um nominal when the foil
doubles - thickness buys heat spreading and costs bend, the two pull opposite.

Use the **1.0% STATIC** allowable (conform-once part, spec s8), not the 0.0044
fatigue number in flex_limits.json - but note 0.5 oz at 0.549% is already over
the fatigue line, so if the panel ever flexes REPEATEDLY the whole question
reopens at every copper weight.

**EVERY HEAT-REDUCTION OPTION SOLVED, 6.5 W, SHAPE+HOLES FIXED (2026-10-02).**
Owner: outline and all 576 apertures must not change. 17 Elmer solves,
`run_heat_options.py` / `run_rad_selfconsistent.py` / `run_head40.py`, audit
1.00000 every run. Bend gated with `flex_stacks.py`.

**THE MODEL WAS MISSING RADIATION AND IT IS WORTH ~20 C.** Flagged as "the
biggest unknown and NOT in the model" in the Oct 1 entry; now solved properly.
h_rad must be SELF-CONSISTENT - fixing it at its 80 C value (7.10) while the
board then settles at 50 C overstates it. Iterating on the area-mean surface
temperature converges in 3 passes to **h_rad 6.15** (25 C surround), giving
**79.7 -> 59.8 C, free**. Nothing is built or changed; the panel was always
doing this.

| option | who | 25 C room | bend |
|---|---|---|---|
| as-built model, no radiation | - | 79.7 | 1.82x |
| 2-layer 0.20 mm flex | JLCPCB | 79.1 | **FAILS 0.88x** |
| 1 oz copper | JLCPCB | 78.2 | tight 1.30x |
| 4-layer 0.20 mm 1/3 oz | JLCPCB | 76.8 | OK 1.58x |
| 4-layer 0.20 mm 0.5 oz | JLCPCB | 75.9 | tight 1.27x |
| 100% copper pour (CEILING) | KiCad | 75.8 | - |
| vents h=15 | SYSTEM | 62.3 | - |
| **radiation, self-consistent** | **FREE** | **59.8** | - |
| airflow h=20 | SYSTEM | 53.3 | - |
| radiation + vents h15 | both | 52.1 | - |

**Every fab/layout lever is <=4 C and the two best are bend-tight or
bend-failing. 100% copper pour - an UNBUILDABLE upper bound - is only 3.9 C,
so drawing a real pour is not worth it.** F.Cu genuinely has no pour (3 zones
exist: 2 big B.Cu, 1 tiny F.Cu in the tail), and it still would not matter.

**40 C head, the case that decides it:**
94.7 (no rad) -> **73.0 rad** -> **66.0 rad+vents h15** -> 64.5 +4-layer ->
61.5 rad+airflow h20. So **radiation + any venting clears the 70 C driver IC
in a 40 C head.** Venting the head is the whole answer; the PCB is already
right. Keep 0.5 oz, 2-layer, 0.11 mm, shape as drawn.


**THE 40 C HEAD IS DEAD - REAL DEPLOYMENT IS A CONVENTION FLOOR (2026-10-02).**
Owner: panels are GLUED INTO EYE SOCKETS, ~95% exposed to room air, NO case, no
enclosure, room 18-24 C, and the wearer walks so there is constant airflow.
Every "40 C head interior" figure in this file is superseded - that environment
does not exist. Delete it from reasoning, not just from the tables.

**h WAS NEVER DERIVED AND I HAD IT WRONG TWICE.** `run_thermal.py` H_CONV = 10.0
is inherited, uncommented-on, and the 15/20/30 I labelled "vents/airflow/fan"
were round numbers I invented. Derived properly in `air_h.py` (Churchill-Chu
vertical, McAdams horizontal, flat-plate forced, linearised Stefan-Boltzmann):

| Ts | nat conv vertical | h_rad eps 0.9 / 0.78 / 0.5 / 0.3 |
|---|---|---|
| 60 C | **6.02** | 6.44 / 5.58 / 3.58 / 2.15 |

forced: 0.5 m/s -> 9.32 · 1.0 -> 13.18 · 1.4 -> 15.60 · 2.0 -> 18.64 W/m2K.

**So still-air total = 6.0 + 2.2..6.4 = 8.2..12.5, which BRACKETS the inherited
10. h=10 already contained radiation.** My "radiation is a free -20 C" claim
double-counted and is RETRACTED. Emissivity is also not 0.9: Kapton datasheet is
0.78 hemispherical, and the front face is ~26% LED packages (0.9) + ~25% exposed
ENIG copper (**0.15, gold is a poor emitter**) + ~44% bare PI -> **eps ~0.70**.
F.Cu coverage 30.8%, B.Cu 68.3% (`layer_cover.py`).

**Elmer ran out of RAM (Fusion360 holding 5 GB) so new solves are read off an
h-curve fitted to the 7 existing solves:** `peak rise = 531.58/h + 1.722` at
6.50 W, **max residual 0.24 C** across h = 10..30. Use `h_curve.py` - it is as
good as a solve inside that range and costs nothing.

**THE ANSWER: THE GLUE IS THE WHOLE DESIGN DECISION.** A 0.11 mm panel's
through-thickness resistance is 1.3% of its convective resistance, so a glued
back face is exactly equivalent to both faces at h/2. Peak at a 24 C room, 6.5 W:

| back glued | still | 0.5 m/s | 0.7 m/s | 1.4 m/s |
|---|---|---|---|---|
| **0%** | 73.8 | 63.3 | **59.4** | **52.0** |
| 50% | 86.5 | 75.2 | 70.1 | 60.5 |
| 100% | 109.9 | 97.8 | 90.8 | 77.2 |

Air speed needed to hold 70 C at 24 C: **0.29 m/s back open, 2.10 m/s back
glued** - and normal walking is only 1.4 m/s, so a fully bonded back CANNOT be
cooled by walking. **Bond the RIM ONLY, keep >=75% of the back open.** With the
back open the panel runs 52-63 C walking and the design is comfortable; the only
marginal case is standing still in a 24 C room at 73.8 C, which is 3.8 C over the
driver IC's characterised 70 C and nothing like a failure (abs max 150 C).

Power holding 70 C, back open, 24 C room: still 5.91 W · 0.5 m/s 7.66 W ·
0.7 m/s 8.53 W · 1.4 m/s 10.82 W. So 6.5 W is fine the moment they move.
Scripts: `air_h.py`, `h_curve.py`, `con_floor.py`, `con_floor_bond.py`.


**PERIMETER-ONLY BOND CONFIRMED BY OWNER - THIS IS THE SHIPPING ANSWER
(2026-10-02).** Only the panel's RIM is glued to the socket; the whole back face
is on open air. So the good branch of the glue study is the real one.

Costed properly by HEAT FLUX, not area, off the real Elmer field: the rim is the
COOLEST board, so a bead blocks less heat than its area suggests. A 3 mm bead
covers **11.6% of the area but only 9.1% of the back-face flux** -> faces_eff
1.909 instead of 2.000. Bead width barely matters: 2 mm costs 1.2 C, 3 mm 1.8 C,
8 mm 5.2 C. `rim_bond.py`.

| 3 mm bead, 6.5 W | 18 C | 21 C | 24 C |
|---|---|---|---|
| standing still | 70.5 | 73.1 | **75.6** |
| crowd pace 0.7 m/s | 54.5 | 57.3 | **60.0** |
| normal walk 1.4 m/s | 47.3 | 50.1 | **53.0** |

**Verdict: the panel is fine as built.** Moving, it runs 47-60 C with 10-23 C of
margin on the driver IC. The only soft spot is standing still in the warmest
room at 75.6 C - 5.6 C past the IC's CHARACTERISED 70 C, nowhere near the 150 C
abs max, and it clears the moment they move. Power holding 70 C at 24 C:
still 5.65 W · 0.5 m/s 7.69 · 0.7 m/s 8.43 · **1.4 m/s 10.49 W**.

**TRAP: the forced flat-plate correlation goes to ZERO as U->0**, so using it
alone put a FAKE 85 C spike at 0.1 m/s - hotter than standing still. Mixed
convection needs Churchill's blend `h = (h_nat^3 + h_forced^3)^(1/3)`, which
returns natural convection at U=0. `air_h.h_mixed`. Always blend; never hand a
forced correlation a near-zero velocity.

**TRAP: eroding the board mask to find a rim band ate inward from all 576
APERTURE rims too**, reporting a 2 mm bead as covering 88% of the board. Erode
the OUTLINE-ONLY mask (before apertures are punched), then intersect with the
real mask.

**1 OZ CANDIDATE BUILT AND FULLY TESTED, AWAITING OWNER APPROVAL (2026-10-02).**
Owner asked for 1 oz at 0.11 mm. **That combination does not exist at JLCPCB** -
their 2-layer flex ties copper to dielectric: 0.11/0.12/0.2 mm are 12 or 18 um
only; **35 um forces the 50 um core and 0.19 mm finished**. Built as 1 oz /
0.19 mm in `C:\KiCadProjects\LEDsFlexV6_1OZ`; EXP3 md5-verified untouched.

Change set: 2989 tracks 0.1000 -> 0.1016 mm (1 oz floor is 4/4 mil for BOTH
width and space; clearance already passed, only widths needed it), thickness
0.19, dru + pro floors to 0.1016. Outline, 576 apertures, BOM, placement, netlist
all identical. **No re-routing was needed.**

| check | result |
|---|---|
| DRC all severities | 0 violations, 0 unconnected |
| DRC bite-test | 500 fire @0.15 clearance, 199 @0.15 width - LIVE |
| ERC all severities | 0 violations |
| ERC bite-test | 2 fire on one orphaned global label - LIVE |
| DFM at 1 oz flex limits | pass, 0 |
| decoupling | 1825/1825 LEDs at 0.335-0.749 mm; only J1 flagged (connector) |

**Electrical at 5.00 V / 1.300 A / 6.50 W:** +5V plane **9.2 mOhm** (was 17.9),
copper I2R 0.016 W, SPICE 50-section ladder puts the LAST LED at **4.9878 V**,
12.2 mV drop, **+1.488 V over the 3.5 V datasheet minimum**. J1 is 3 pins +5V /
3 GND / 4 data + 2 GND pegs -> **0.433 A per contact against JST's 1 A** (43%).
Data 330 R into 5-20 pF: worst 10-90% rise 14.6 ns vs a 1250 ns bit = 1.17%.
19/19 SPICE models re-verified.

**Datasheet ratings pinned:** JST SM10B-SRSS-TB **1 A/contact, 50 V, -25..+85 C**.
R 0402WGF3300TCE **62.5 mW, 50 V, -55..+155 C**. Cap X5R 10 V -55..+85 C. LED IC
characterised -20..+70 C. **70 C stays the binding limit of the whole board.**

**Thermal gain is 0.9-1.7 C** (24 C room, rim-bonded: standing 73.9 vs 75.6,
walking 52.1 vs 53.0). Its own h-curve: **peak rise = 503.40/h + 2.292**,
validated at h=15 to 0.14 C.

**BEND IS THE WHOLE COST:** c 44.9 -> **63.4 um**, R_min 34.7 -> **48.9 mm**,
margin vs the tightest measured head **1.82x -> 1.29x**, strain 0.549 ->
**0.775%**, Monte Carlo survival **96.5% -> ~64%**. Report delivered to
`Downloads\CityDefense\1OZ-CANDIDATE-REPORT.md`. **Owner decides; nothing switched.**

**SHIPPED: 0.5 oz, 0.11 mm DECLARED, FAB REGENERATED IN PLACE (2026-10-02).**
Owner chose 0.5 oz and told me to stop declaring 1.6 mm. `LEDsFlexV6_EXP3` now
carries `(thickness 0.11)` AND a real stackup block - 0.01 mask / 0.018 Cu /
**0.054 Polyimide** / 0.018 Cu / 0.01 mask, `copper_finish "ENIG"`. KiCad's
BoardThickness INCLUDES the solder mask (GEMPack1_EXP3 proves it:
0.01+0.07+1.44+0.07+0.01 = 1.60), so the dielectric is 0.054 not 0.074.
Changing `(thickness)` ALONE is not enough - without a stackup the gbrjob keeps
saying FR4 and 35 um. gbrjob now reads 0.11 mm / Polyimide / 0.018 / ENIG.
DRC 0, ERC 0, unconnected 0 after the edit. Backups
`LEDsFlexV6.kicad_pcb.bak-1p6mm-*` and `fab_exp3.bak-1p6mm-*`.

**FOUND DOING IT - THE DELIVERED SILKSCREEN GERBER WAS WRONG, AND HAD BEEN ALL
ALONG.** `fab_exp3/gerber/LEDsFlexV6-F_Silkscreen.gbr` carried **7308 D03 pad
flashes** on the Legend/Top layer = 1825x4 LED pads + 8 resistor pads (the caps
and J1 are NOT in it). The board puts **zero** pads on silk - every pad lists
only `"F.Cu" "F.Mask" "F.Paste"`, and `subtractmaskfromsilk no`,
`sketchpadsonfab no`, `plotpadnumbers no`. Proved pre-existing by exporting silk
from the UNTOUCHED pre-edit backup: 0 flashes, same 5530 D01 draws. So the
shipped file was silk + an extra copy of the pad shapes. Fixed by the
regeneration. **Lesson: diff a regenerated gerber against the delivered one by
D01/D03 COUNTS, not by file size - the line work was identical in both.**

Everything else in the set is byte-identical: F.Cu, B.Cu, both masks, both
pastes, Edge.Cuts, PTH, NPTH all match ignoring the timestamp. **BOM and CPL were
NOT regenerated** (md5 unchanged) - the CPL is the hand-corrected one with a
`.bak-uncorrected` beside it, and a plain re-export would have destroyed it.
