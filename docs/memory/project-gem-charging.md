---
name: project-gem-charging
description: "Oct 2 2026: what happens when the PL-9059156WR pack charges - 1.985 A not 3 A, the dead CHG_STAT net, why charging while connected never fills, and the case resize"
metadata:
  node_type: memory
  type: project
  originSessionId: 98a5dd30-6c35-4197-89ea-72426a09ec97
  modified: 2026-10-02T12:38:31.298Z
---

**Done 2026-10-02.** Owner was evaluating **BatterySpace PL-9059156WR**: 3.7 V 10 Ah,
37 Wh, own 8.0 A protection PCB, **159 x 62 x 9 mm**, 158 g, 6" 18 AWG leads, $60.89,
**not UN38.3 tested (prototype only)**. Scripts: `C:\temp\gem_v2\step25_charge.py`,
`step26_charge_thermal.py`; case: `C:\temp\gem_chg\resize_battery_case.py`.

## The charger is on the BATTERY board, not the controller

GEMPack1 carries **U1 = IP2312U_VSET** (C605432) + its own **USB-C J1**, L1 1 uH, RT1
100k B4250 NTC, D1/D2 status LEDs, **U2 DW01A** + **4x FS8205A** protection on the
NEGATIVE side, and J2 XT30 out. The controller has no charger at all.

**The charge current is 1.985 A, NOT 3 A.** DS p7: `I_CC = 135000 / R_ICHG`, and
**R3 = 68k**, so 135000/68000 = 1.985 A (+/-10 % setting accuracy -> 1.79-2.18 A). The
"3 A" is the PART's rating, the schematic text label and the LCSC description. A previous
session had recorded 2.0 A flagged "vendor formula UNVERIFIED" - now verified.
Other DS figures worth not re-deriving: V_TRGT 4.15/**4.20**/4.23 · trickle 100 mA below
3.0 V · CV entry when I < 300 mA, then a **4-minute sampled check against 4.15 V** (there
is no ITERM) · recharge at 4.10 V · **24 h hard deadline**, 4 h max in CV · VIN UVLO 4.5 V
with **current foldback, not stall** ("compatible with small current adapters") · OVP
5.6 V · NMOS 25/30/35 mOhm · theta_JA **60 C/W**, OTP 135 C · efficiency 92-96 %.
**VSET is multiplexed onto the D1 LED pin**: a pull-DOWN picks 4.3/4.35/4.4 V. Checked -
U1.1 carries only LED_CHG to D1's cathode, anode pulled UP via R8 1k to VBUS, so NO
pull-down, so it reads NC and floats at 4.2 V. Correct as built, and it matters.

## THE FIRMWARE'S CHARGE DETECTION IS A DEAD NET

`GEM_PIN_CHG_STAT` = IO2, read as "LOW means charging", described in four places as a
**TP4056's ~CHRG**. There is no TP4056 on this hardware. Netlist: `CHG_STAT` connects to
exactly **R7.2 and U1.38, with R7.1 on +3V3** - a 100k pull-up and nothing else, plus an
internal pull-up in `hal_gpio_power.c`. So it reads HIGH forever,
`gem_chg_is_charging()` is always 0, and `GEM_BLE_F_CHARGING` is never set (the app never
decodes that flags byte either). **The XT30 carries two power wires; there is physically
no path for charge status between the boards.** Comments corrected 2026-10-02; the pin and
flag were KEPT because removing them is a protocol change. Making it real needs a board rev.
This is the [[reference-connector-mating-direction]] class of cross-board defect that ERC,
DRC and parity are all blind to.

## Charging while still connected to the controller NEVER FILLS IT

Charger 1.985 A vs the green eyes' 3.855 A at the cell, so the cell keeps supplying
~1.87 A. Run time stretches 2.59 h -> 5.35 h and the pack never charges. **And `LED_CHG`
is driven straight off the IP2312U's own status pin (U1.1 -> D1), so the CHARGING light
glows the whole time while the pack drains** - the one visible signal says the opposite of
the truth. Tell people to charge detached.

**Detached is the clean case**: the full 1.985 A into the cell, **5.04 h of CC** for 10 Ah
plus the tail, and the controller is not powered so NO firmware rule applies.
Eyes shed + plugged in: 1.861 A net, 5.37 h.

## The charger cannot see the cell

**U1.5 (BAT feedback) sits on BATP at L1.2**, so everything from there to the cell is
OUTSIDE the regulation loop: BATP copper 9.909 + WAGO (unpublished) + leads 6.354 + PCM
<=50 + the cell's DC R. At 1.985 A that is **58 mV on sourced terms alone, 158 mV with the
PCM at its ceiling, 187-277 mV with a cell term**. In CV the current tapers so most comes
back, but termination is that 4-minute sampled check, so the charge can end short.

## The charge path had never been measured. It is routed at signal width

First measured 2026-10-02 (added `VBUS,SW` to `step3a_raster.py`, 4 new hops to
`step3_gerber.py`): **VBUS J1->U1.8 = 71.774 mOhm**, SW 23.872, BATP L1.2->J3.1 9.909,
GND J1->U1.9 1.342, GND FET drains->U1.9 1.894. **VBUS is 75.0 mm of 0.20 mm trace, every
segment**, carrying 1.555 A: IPC-2221 wants 0.28 mm at 2 oz for a 10 K rise, so it runs
**17 K** and burns 0.173 W. Classic signal-width-trunk, in the one net nobody had looked at.
`step2_components.py` had a silent hole: `elif key not in C and not key.startswith("CHG_")`
excused every charge part, so `CHG_L1` and `CHG_J1` had NO records while the completeness
check still printed PASS. Records added, escape hatch deleted.

## Thermal: a non-event

**CORRECTED: the side-wall vents are OPEN, not sealed.** I first reported them sealed and
had the test backwards - I looked for Y-facing surfaces INSIDE the 1.800 mm wall, and a
real through-hole has none, so finding none meant the opposite of what I said. A ray cast
along +Y through the wall settles it: both rows go all the way through. The surfaces I did
find at y 32.75 and 33.35 are the door rail and latch at z 15.88-18.00, not vent floors.
**Measure a hole by casting a ray through it, never by looking for its floor.**

The vent survey, at 0.25 mm resolution on the +Y wall, is the thing to reuse:
**LOWER row** one continuous slot, **x 46.00 -> 139.00 = 93.25 mm** long, ~2 mm tall at
z 4.0-6.0. **UPPER row** 14 discrete holes, each **1.75 mm** wide on a clean **7.00 mm
pitch**, x 42.75 to 135.25, at z 10.5-11.5. So any insertion must go **past x = 139** (the
only place both rows are solid) and be a **multiple of 7.00 mm** so the hole phase
continues. Inserting mid-bay stretches the slot into one long opening - a first attempt at
x = 97.5 turned 93.25 mm into 150 mm, and was discarded. 0.902 W of sourced heat in the closed case
is **2.54 K** of air (two formulations agree; k swept 0.13-0.25). Hottest part is the
IP2312U die at **52 C against a 135 C shutdown, 39 %**. The cell self-heats 0.06-0.24 W.
No FEM run and none needed - 2.5 K against limits 98 K away.

**The one tight number:** reading RT1 as the cavity air, the charger first halves its
current at **40.3 C ambient** and stops at 42.7 C, while **the cell's charge window ends at
40 C**. 0.3 C apart, protection on the wrong side. Saved only by RT1 sitting on the board
(warmer than the air, so it derates earlier) - which is not a design margin. Also: as built
the cold inhibit is at **7.7 C, not the DS's 0 C** (R5 = 90.9k with a B4250 RT1 against the
DS's 82k/B4100) - conservative, but it will refuse to charge in a cold garage.

## The pack does not fit, and the case WAS regrown - in Fusion, mesh route

Shipped case 153.40 x 67.10 x 18.92 external; **cell bay measured 107.00 x 63.500 x
14.68 mm** (inner walls at y = +/-31.750, wall 1.800). The design's own clearance scheme is
cell + 5.00 in X (3.50 to the stop rib + 1.50 to the end wall), + 3.00 in Y, so a 159 mm
pack needs **164.00 mm of bay: +57.00 mm**.

**DONE 2026-10-02, in Fusion, through its MESH features** - `meshPlaneCutFeatures` +
`meshCombineFeatures` + `StitchAndRemoveMeshRepairType`, ~35 s, no conversion and no
entitlement needed. I had first reported this impossible after the SOLID route failed; the
mesh route was there all along and `dir(root.features)` showed it.
Method and every trap: [[reference-fusion-mesh-limits]].

**Result, measured off the exported STL:** case 153.400 -> **209.399 mm**, door 151.400 ->
**207.398**, bay 107.00 -> **163.00 mm** (4.00 mm clearance on a 159 mm pack), width 63.500
and wall 1.800 both unchanged, both meshes watertight, and the GEMPack1 board compartment
agrees to **0.9 micron** over 177 sample rays. `GEM_Cases.zip` updated in place, STL and
3MF both, Controller parts byte-identical.

**The vents survived, which was the whole point.** Not by stretching - by cutting at
**x = 143.875** (past every vent, where the wall is solid), moving the far piece out 56 mm,
and filling the gap with a **56 mm slice of the original wall that carries its own vents**.
So the lower slot became **two openings, 93.00 and 51.00 mm** - neither longer than the
93.25 mm that shipped - and the upper row went 14 -> **24 holes with an unbroken 7.00 mm
pitch**. 56 mm is 8 of those pitches, which is why it is 56 and not 57.

**The door pays for it:** its holes run on a **6.25 mm** pitch and 56 is not a whole number
of those, so one gap on the lid is **12.75 mm instead of 6.25**, at x = 132. The wall vents
were kept in phase instead - they are the ventilation and the structure.

**Y was deliberately not grown**: every global Y cut also moves the board bay's floor vent
grid at x 11.7-32.7 and the boss at (26.83, 12.32), and the board has not changed. So the
pack gets 0.750 mm a side rather than the design's 1.50. It fits.

## The 3.100 V floor is now a restriction, not a tripwire

The owner's instruction: the controller is not supposed to REACH 3.100 V, so if the
firmware says that and does not do it, make it do it. It said it in three places and did
none of it - `GEM_I_CELL_MAX_MA` is commented "Maximum the cell can deliver while holding
V_ctrl >= 3.2 V", the superseded 3110 mA cap was derived against a 3.2 V floor, and
`GEM_P_DELIV_MAX_MW` went with them. **All three had ZERO code references** and main.cpp
passed a CONSTANT cap. A fixed current cap cannot hold a voltage.

**NEW `led_cap_for_vsense()`** in `led_power_cap.c`: a closed loop on the MEASURED terminal
reading. Guard 3200 mV (floor + 100), gain 2000 uA/mV (about a third of the ~5300 uA/mV
unity-gain figure derived from the measured chain), down-step <= 100 mA, up-step 20 mA,
release band 50 mV, one step per 250 ms because the ADC runs at 4 Hz. **Closed loop rather
than a voltage-to-current table on purpose:** a table needs the chain resistance, and the
cell's DC resistance is the one number no vendor publishes.

Simulated against the measured chain, full pack drained, cell DC R swept:

| cell DC R | before: floor reached / rail flips | with the governor |
|---|---|---|
| 15 mOhm | 1765 / 1167 | **0 / 1** |
| 20 mOhm | 2431 / 1611 | **0 / 1** |
| 30 mOhm | 3736 / 2481 | **0 / 1** |
| 60 mOhm | 7488 / 4983 | 0 / 641 |
| 100 mOhm | 11969 / 7971 | 0 / 2691 |

At the owner's own <=20 mOhm cell spec: the floor is never reached while the cap still has
room, and the rail sheds exactly ONCE. **It also removes the flicker of
[[reference-gem-cutoff-chatter]]** - same defect from the other end.

**Two details that matter and were found by simulating, not by reasoning.** The governor
must run ONLY while the rail is live: a reading taken with the panels shed is unloaded, and
releasing on it brings the rail back at the full cap, which rebuilds the chatter exactly.
And on shedding, the cap is **reset to the quiescent floor**, so the rail returns at the
lightest possible load - without that, 60 mOhm still chattered 1153 times.

**The honest limit:** with the rail live every LED draws its quiescent current whatever the
brightness, so the panel floor is 1.2775 A and no cap goes below it. V_ctrl therefore still
reaches 3.100 V at a cell OCV around **3.37 V**, and below that shedding is all that is
left. The governor covers a full cell down to 3.37 V; below that it is hardware.

Pinned by `TestSupplyGovernor` (11 cases incl. a closed-loop drain at 5 resistances) and
the same checks in C in `selftest.c`; one is a **bite test** asserting a CONSTANT cap DOES
breach, so the rest cannot pass vacuously. All six constants fenced by
`check_power_constants.py`. 50 Python tests, ALL HOST TESTS PASSED against the delivered
zip, both images build, `led_cap_for_vsense` in both symbol tables.

## The board placed in the case - and BOTH connector openings are wrong

**Owner spotted it:** the XT30 and USB-C holes look the same size and should not be. They
are. Both were cut to USB-C size.

**Board placement, derived not guessed.** Its three M2 mounting holes match the case's
three 1.00 mm bosses at Z 2.20 - centre distances agree 7.70/8.0, 25.4/25.5, 29.8/30.2 mm.
The transform is a clean +90 deg about Z, no mirror, components up:

    case_X = 0.52 - board_Y    case_Y = board_X - 24.00    case_Z = board_Z + 2.20

PCB sits **Z 2.200..3.640**, on the bosses, **1.00 mm clear of the floor at Z 1.20**.
640 sample points through the board volume: **zero** contact with the case.

**The connectors, measured off the board STEP in case coords:**

| | needs | hole | short |
|---|---|---|---|
| XT30 | Y 10.350..23.650 (13.30), Z 1.760..8.960 (7.20) | Y 12.75..21.50 (8.75), Z 4.75..8.50 (3.75) | **4.55 x 3.45 mm** |
| USB-C | Y -21.470..-12.530 (8.94), Z 2.910..7.011 (4.10) | Y -21.50..-12.25 (9.25), Z 3.75..7.25 (3.50) | 0.60 mm in Z |

Collision test: **6.7 % of the XT30 volume is inside the end wall** (jammed all four
sides), 0.8 % of the USB-C catches the bottom of its hole. **The board cannot go in.**
The USB-C also stops **1.37 mm short of the outside face**, so its plug must reach into
the wall.

**FIXED 2026-10-02.** Both openings recut with 0.40 mm clearance a side:
**XT30 8.75 x 3.75 -> 14.10 x 8.16 mm**, **USB-C 9.25 x 3.50 -> 9.74 x 4.90 mm**. The XT30
bottom was taken down to the bay floor at Z 1.20 rather than leaving a 0.16 mm sliver of
wall, which would not print. Afterwards the PCB, the female, the receptacle, the **mated
male plug** and the **seated overmould** all sample **0** points inside the case (before:
female 240/3600, receptacle 18/2304). Nothing else moved - 5630 points outside the two cuts
identical, both vent rows unchanged, wall still 1.800 mm.

**THE TWO CONNECTORS ARE NOT THE SAME PROBLEM, and that is the lesson:**

- The **XT30 female passes THROUGH the wall** and protrudes 5.03 mm past the outer face, so
  the male plug mates entirely OUTSIDE the case. The opening is therefore sized by the
  **female** (13.300 x 7.200 mm). The male's own section is 13.300 x 7.000 - smaller - so
  it never controls. Asking "what are the mating plug's dimensions" gives the wrong answer
  here; the question is which part occupies the wall.
- The **USB-C receptacle stops 1.37 mm short of the outer face**, so the PLUG comes in to
  meet it. That is legal and not the "recessed connector" failure: **USB-IF allows the
  receptacle to sit up to 6.5 mm behind the surface the overmould seats against**. So the
  opening is sized by the **receptacle** (8.940 x 4.101), which is bigger than the plug
  shell (8.250 x 2.880), and the overmould (12.35 x 6.50 mm at its spec maximum) seats on
  the outside face. Only a recess deeper than 6.5 mm would be unrescuable.

**Sizes come from real models, not from catalogue text.** XT30PW-M measured 13.300 x 13.950
x 7.000 from the project's own vendor STEP; the USB-C plug shell 8.250 x 2.880 from KiCad's
USB_C_Plug_ShenzhenJingTuoJin model; the overmould maximum from the USB-IF spec.

**How the cut was made:** build each cutter as a box with
meshBodies.addByTriangleMeshData (8 vertices, 12 outward-wound triangles), then
meshCombineFeatures with CutMeshCombineType. 160.8 mm3 removed, result still closed and
oriented. No solid conversion anywhere - see [[reference-fusion-mesh-limits]].

**Measure a connector opening from the board STEP in WORLD coordinates.** Component
bodies in a KiCad STEP are stored in LOCAL coordinates - use
`body.createForAssemblyContext(occ).boundingBox`, never the raw body bbox. The raw one is
the part's own size at its own origin and will put every connector in the wrong place.

## Deliverables, all current as of 2026-10-02

- **FAB** - drill geometry byte-compared against a fresh Usage: kicad-cli [--version] [--help] {fp,jobset,pcb,sch,sym,version}

Optional arguments:
  -v, --version  prints version information and exits 
  -h, --help     Shows help message and exits 

Subcommands:
  fp            Footprint and Footprint Libraries
  jobset        Jobset
  pcb           PCB
  sch           Schematics
  sym           Symbol and Symbol Libraries
  version       Reports the version info in various formats export of the live
  board: **identical**, 257 PTH + 6 NPTH hits. (Its internal 00-VERIFICATION.md header
  still says 2026-09-21; cosmetic only.)
- **STEP** - the controller STEP was **stale** and is re-exported. `_pre.json` inside the
  zip carries the sha256 of the .kicad_pcb each STEP came from, and its own note says
  "re-export if it no longer matches" - it no longer matched. All three match now. New controller STEP measures
  76.000 x 53.000, 247 bodies, F1 absent.
- **FIRMWARE** - rebuilt with the supply governor, ALL HOST TESTS PASSED against a fresh
  extract.
- **CASES** - battery case and door regrown.
- **APP** - unchanged; the cap cross-check still passes.

## The LED display link - limits, and the wire you cannot upsize

Netlist-verified pinout, IDENTICAL at both ends (controller J3/J4 and panel J1), so the
cable is a **straight 1:1, not a crossover**:
pins 1,2,3 = +5V · 4,6,8,10 = DATA1..4 · 5,7,9 = GND · MP = GND. Grounds sit between the
data lines.

- JST SH SM10B-SRSS-TB: **1.0 A per contact**, 20 mOhm initial / 40 mOhm end-of-life
  contact resistance, -25..+85 C. Three power contacts, so **3.0 A per panel**.
- One panel cannot exceed **1328.5 mA** structurally: 638.75 mA panel quiescent +
  689.75 mA (half the artwork budget). That is **442.8 mA a contact, 44 %, margin 2.26x**.
  The firmware's own GEM_I_PANEL_CONNECTOR_UA (2.5 A) never fires - the per-eye clamp
  binds first.
- **28 AWG is the CEILING, not a choice**: the SSH-003T-P0.2 crimp takes AWG #32 to #28.
  There is no heavier-wire option on this connector. 3 conductors each way = 141.9 mOhm/m
  loop; 100/200/300 mm cost 18.9/37.7/56.6 mV. The panel's own copper is already a
  238 mOhm loop, so 300 mm adds only 18 %.
- **The harness length has STILL never been decided** - step2_components.py records it as
  "NOT DECIDED, reported per 100 mm". It is the last open number in the chain.
- Ready-made 10-way SH cables are NOT stocked by Digi-Key/Mouser/Adafruit (Adafruit say
  openly they avoid 1 mm pitch). Routes: generic pre-made (sold as **same-side OR reverse**
  terminals - only one gives pin 1 to pin 1, and getting it wrong puts +5 V on a data
  line), crimp your own from SHR-10V-S-B housings (Digi-Key 455-1385-ND), or a custom
  assembly house, which also settles the length.
- USB-C would have been sturdier/keyed/serviceable but is NOT needed on capacity: 44 % of
  rating with the 15 W cap holding it there. Not worth a board revision alone.

## The system cross-check - step28_system_check.py

Run against the EXPORTED NETLIST, not a document:
**18 of 18 named pins land on the right net** · 8 data in / 8 out of the 74AHCT541 ·
3 power + 4 data + 3 ground on each panel connector · **all 32 commands agree** by name
and opcode between gem_cmd.h and the app's gemProtocol.js · all 15 key parts present.

Two signals are wired but unused, both deliberate: **IO14/IMU_INT1** (the firmware polls
the LSM6DS3TR-C over I2C at 208 Hz instead) and IO2/CHG_STAT (no charger on this board).

**Two bugs in my own checker, both of which PASSED vacuously at first:** the commands are
an `enum`, not `#define`, so a #define regex found 0 commands and the "all opcodes agree"
check passed on an empty set; and the constant is `GEM_PIN_IMU_INT`, not `..._INT1`.
**A comparison that finds nothing to compare must fail, not pass** - the fixed version
asserts the table was actually parsed before comparing it.

## The whole chain, one run, at the SHIPPED cap - 2026-10-02

`GEM_LAMPS=275 python step24_14W.py`. **This had never been run at the real operating
point.** The newest complete run was 14.0 W, BELOW where the board sits, and it predated
the governor. And the charge-path work earlier that day had BROKEN the solver: adding a
second BATP hop and a second GND hop made two R() lookups ambiguous, and step4 refused to
run rather than guessing. **Adding measurement hops can break the solve that consumes
them** - fixed by making both lookups specific.

**14.673 W = 3.179 V x 4.616 A** at cell 3.70 V, 24 C, panel 2652.5 mA.
**26 limits checked, 0 over.** Peaks: pack (2 oz) **43.96 C**, controller (1 oz outer,
1/2 oz inner) **60.56 C**, eye (18 um flex) **68.70 C**.

Binding: **the LED's own 70 C range at 98 %** - by design, since the 15 W ceiling was SET
by that. Next: 3V3 rail 90 %, boost VIN 87 %, eye X5R 81 %. Nothing else over 90 %.

**Spikes are tracked separately and none is near:** boost peak switch **5.259 of 7.997 A
(66 %)**, L1 saturation 55 %, L1 rms 77 %. Peak = average + half ripple with the inductor
at its -30 % tolerance.

**The green eyes land on this exact point:** the governor renders 1254 lit channels at
56/256 = **2649.1 mA**, this run is 2652.5, the cap is 2657.0 - all within 0.3 %, because
the cap is a CURRENT budget and the hardware only sees the total, not how it is spent.

**THE 1 W RESERVE IS REALLY 0.327 W.** The cap was derived as "15.0 less 1.00 W for the
electronics" at a flat 94.5 % efficiency. The full solve, with the real efficiency curve
and measured copper, gives 14.673 W - so the margin to the ceiling is **0.327 W**, about
one BLE transmit burst. The 1.00 W was an allowance against a measured 0.483 W of
electronics, NOT 1 W of spare on top. Do not quote the headline.

Quality: converged 3 passes (last move 0.106 K), **energy audit 100.00 % on all three
boards**, independent transient agrees to **0.002 K**, KCL 0.001 %.

Related: [[project-gem-enclosures]], [[project-gem-15w-limit]],
[[reference-gem-cutoff-chatter]], [[project-gem-battery-4s-candidate]],
[[reference-kicad-thin-copper-necks]]
