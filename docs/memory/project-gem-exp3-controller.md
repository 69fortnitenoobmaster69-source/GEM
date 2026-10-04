---
name: project-gem-exp3-controller
description: "EXPERIMENT 3 - the dense panel's controller: 74AHCT541, 10-way connectors, 76x53 board, all three boards at 0/0"
metadata:
  node_type: memory
  type: project
  originSessionId: 17e9d8ef-96ee-41d3-8110-0bc3d878f154
  modified: 2026-09-06T01:30:00.000Z
---

Sep 6 2026. `C:\KiCadProjects\GEMv1_EXP3B` + `LEDsFlexV6_EXP3` + `GEMPack1_EXP3`,
delivered as `Desktop\GEM-EXPERIMENT3.zip` (43 files). Shipped projects untouched.

**FINISHED: all three boards 0 errors, 0 warnings, 0 unconnected, with ALL 72
DRC and 58 ERC rules ON** - including the five that shipped set to `ignore`
(missing_courtyard, footprint_type_mismatch, footprint_filters_mismatch,
track_not_centered_on_via, tuning_profile_track_geometries). Controller gerbers,
BOM (50 lines / 98 designators, 0 missing LCSC) and CPL all shipped.

**BATTERY NEEDS NOTHING.** Worst case 4.13 A at the cell: FS8205A 53 mW/package,
DW01-A trips at 12 A, copper drops 70 mV. **POWER PATH NEEDS NOTHING** either -
against the real 20-30% operating point the dense panel needs 2.3-2.9 A of the
existing 3.110 A cap. Rail 4.9765 V (R8/R9 47k/15k, and firmware
`GEM_V_RAIL_AS_BUILT_MV` = 4977).

**CONNECTOR IS A DEFECT FIX.** SM08B-SRSS-TB pads 9/10 are HOLD-DOWN TABS, so
the cable has EIGHT conductors and four data lines leave ONE ground return for a
whole eye - 1.29 A on a 1 A contact. -> **SM10B-SRSS-TB, LCSC C160409**, both
ends, grounds interleaved. 0.43 A/contact.

**THE BUFFER: use the 74AHCT541, NOT the '244.** The '244 is two 4-bit banks
pointing OPPOSITE ways - inputs on 2,4,6,8 *and* 11,13,15,17 - so four of eight
signals must cross the chip. That single wrong part choice caused most of the
routing pain. The '541 is flow-through: **A0..A7 on pads 2..9, Y0..Y7 on pads
18..11**, pairing monotonically. **LCSC C50989** (SN74AHCT541PWR), same TSSOP-20
footprint, same family/supply/drive. Pinout verified against KiCad's 74xx lib.

**BOARD 70x47 -> 76x53 mm**, and placement follows MEASURED capacity, not
intuition: the bottom strip (y 46.9-52.5) is the ONLY horizontal crossing on the
board (34 lanes), and there is NO vertical crossing anywhere between x=8 and
x=60. So U5 sits at **(68.30, 41.80) rot 0** in the free lower-right and the
eight input resistors sit **in the strip itself** - every data line runs
ESP32 -> west corridor (x 0.5-5.8) -> strip -> resistor, never climbing.
Mounting holes: MH1 (2.10,8.20) MH2 (73.10,2.90) MH3 (2.90,50.10)
MH4 (73.10,50.10). **The case must be redrawn.**

Routed with **Freerouting**, finished by hand - see
[[reference-freerouting-kicad-dsn]] for the three DSN corrections that made it
work, especially stitching ground pins BEFORE routing.

No net is thinner than it shipped except DATA_A/B/B2 at 0.15 mm (the board
minimum) on 6 segments; widening them causes clearance errors and they are logic
lines behind 33R. Every sub-0.30 mm via drill is inherited; smallest annular
ring 0.135 mm vs the 0.13 minimum, same as shipped.

MK1 and U2 are typed **through_hole** in board AND in `GEMv1.pretty` - both
genuinely contain plated holes (MK1 = the mic's acoustic port, U2 = six thermal
vias in the exposed pad). No copper or drill changed.


**THERMAL, measured not assumed** (Elmer FEM on the real copper, 180340
elements, ambient 25 C, still air, 4.13 A = the dense panel's 30% operating
point). Reproduced twice, identical:

    LX    inductor -> boost switch   20.4 mOhm  0.35 W   HOTTEST 34.1 C  (+9.1)
    VBAT  fuse -> boost inductor     14.7 mOhm  0.25 W   HOTTEST 31.0 C  (+6.0)
    +5VSW -> one eye's connector     10.2 mOhm  0.02 W   HOTTEST 25.7 C  (+0.7)

In a 40 C case that worst point becomes ~49 C against the N16R8's 65 C limit.

**IPC-2221 CONDEMNED TWO PATHS THAT ARE FINE.** It said VBAT 101.6 C and LX
89.8 C. Both wrong: the formula assumes a LONG UNIFORM TRACE, and the narrow
sections are 1.8 mm (VBAT) and 5.7 mm (LX) with 97.5 / 49.9 mm of 1.2 mm trunk
either side conducting the heat away. Use the FEM for short necks. Also, "fuse
-> boost VIN at 4.13 A" was a bad current assignment of mine - in a boost the
input current goes through the INDUCTOR; the IC's VIN pin draws milliamps.
Every power path's bottleneck is IDENTICAL to GEMv1_green.

**FIRMWARE MAP** (walked pad by pad through both boards, in `firmware-pinmap.json`):

    IO4  IO5  IO6  IO7   -> LEFT  eye, chains A B C D  (J3.10/8/6/4)
    IO15 IO16 IO17 IO18  -> RIGHT eye, chains A B C D  (J4.10/8/6/4)

Both eyes in the same order, so firmware can treat them as identical banks.
None is a strapping pin, none touches the octal PSRAM (IO33-37), none is the
USB pair. /OE1 and /OE2 are tied low - there is no enable line to drive.

**THE CHAINS ARE NOT EQUAL: 444 / 444 / 444 / 493**, 1825 per eye, 3650 total.
Dividing 1825 by 4 and writing 456 per chain runs three short and overruns the
fourth. Counted by walking DIN/DOUT, not assumed.

Related: [[project-gem-panel-v6-dense]], [[reference-my-router-blind-spots]],
[[reference-freerouting-kicad-dsn]], [[reference-pcb-router-geometry-traps]].
