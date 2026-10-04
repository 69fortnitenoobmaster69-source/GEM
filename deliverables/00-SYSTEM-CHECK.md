# GEM system check — 2026-09-21, revised 2026-10-02 (sections 0, 1, 1a, 1b, 8 to 13, 9i-2)

Five things were asked for. Each one below is answered from the files themselves: netlists
exported from the shipped projects, resistances solved on the shipped copper, and the
firmware's and app's own test binaries run to completion. Nothing here is taken from a
comment in the source.

**What changed on 2026-10-02.** Three things on the controller, and the consequences run
through most of this document, so they are marked at each site rather than only here:

- **F1, the 5 A PPTC, is deleted.** At the 5 A operating point it ran 79 °C in a 40 °C
  head, where it holds about 2.25–2.9 A. It tripped, and the board would have been dead on
  arrival. The VBAT copper now runs J1 → L1 in one piece.
- **U4's input is a diode-OR** (D4/D5, RB521S-30, LCSC C727120) from VBAT and +5V, so the
  3.3 V buck takes whichever is higher. This is what moves the +3V3 rail from 3.091 V to
  3.318 V in §2b, and it changes what the 3.100 V cutoff is protecting.
- **U2's boost output is stitched to the +5V plane** with five more vias. One 0.30 mm via
  was carrying the whole 3 A output.

**Two more changes later on 2026-10-02, after the above.** Both are in the delivered
zips now:

- **The eye panel's fab data said 1.6 mm FR4.** `LEDsFlexV6.kicad_pcb` had never been moved
  off KiCad's default board thickness, so the gerber job file told the fab **1.6 mm, FR4
  1.51 mm core, 35 µm copper** — a rigid board — while the order is a 0.12 mm polyimide
  flex at 0.5 oz. Nothing in ERC, DRC, DFM or parity looks at that field. Fixed, §1a.
- **Both battery-case port slots were cut below the board** and showed the PCB edge through
  the opening. Re-cut to the connector section **at the wall**, §9i.

And the **panel current cap is 2657 mA**, not 3110 — the owner's 15.0 W ceiling less a
1.00 W electronics reserve, set by the eye panel reaching 70 °C rather than by the rail
collapsing. The firmware and the app both carry it now; they did not before.

---

## 0. What is in this folder, and what is current

Everything here is the current release. The superseded copies were deleted on 2026-09-21.

| file | what it is | dated |
|---|---|---|
| `GEM-FIRMWARE-latest.zip` | the ESP32-S3 firmware (`4-firmware/`), its `panel_chain_map.csv`, and `schematics/` for all three boards | 2026-10-02 |
| `GEM-APP-latest.zip` | the phone app (`5-app/`), the same `panel_chain_map.csv`, and `schematics/` | 2026-10-02 |
| `GEM-FAB-latest.zip` | what the fab house gets: gerbers, drills, BOM, CPL and the schematic PDF for GEMv1, GEMPack1 and LEDsFlexV6, plus `00-VERIFICATION.md` | 2026-10-02 |
| `GEM-STEP-latest.zip` | the three boards as 3D STEP (`GEM-step/` inside). Controller and battery from `GEM_rev2`; **the panel re-exported later on 2026-10-02 from `LEDsFlexV6_EXP3`**, the tree its gerbers come from, after the 0.12 mm stackup went in (§1a). `_pre.json` records the SHA-256 of each board | 2026-10-02 |
| `GEM_Cases.zip` | the printable enclosures, `.3mf` and `.stl`: battery case **209.4 × 67.1 × 18.9 mm** (regrown for the 10 Ah pack, §9g; port slots re-cut §9i), controller case 78.7 × 57.2 × 10.8 mm, plus both doors | 2026-10-02 |
| `BOARD-1-controller-GEMv1-top.png` / `-bottom.png` | the controller as KiCad's own 3D renderer draws it, from the same board file the gerbers came from (§12a) | 2026-10-02 |
| `BOARD-2-battery-GEMPack1-top.png` / `-bottom.png` | the same, battery board | 2026-10-02 |
| `BOARD-3-panel-LEDsFlexV6-top.png` / `-bottom.png` | the same, one eye panel | 2026-10-02 |
| `00-SYSTEM-CHECK.md` | this report | 2026-10-02 |

**The STEP files are current, and that is checked rather than claimed.**
`GEM-step/_pre.json` carries the SHA-256 of the `.kicad_pcb` each model was exported
from. Re-hashing the three live boards on 2026-10-02 gives:

| model | sha256 of the board it came from | the live board today |
|---|---|---|
| controller `GEMv1` | `3a9d2505…32a8694f` | **same** |
| battery `GEMPack1` | `a3489deb…53dbb23a` | **same** |
| panel `LEDsFlexV6` | `7674dd7a…` (`LEDsFlexV6_EXP3`) | **same** — re-exported later on 2026-10-02, see below |

An earlier draft of this section said the opposite — that the models predated F1's
removal and had to be re-exported before any case fit. That was written before the
controller was re-exported and was left standing by mistake; it is wrong, and the
hashes above are the answer. They are safe for a case fit as they are.

**Both panel STEP files were wrong, and both are replaced (2026-10-02, later).** The zip
carried `GEM-panel-LEDsFlexV6.step` and `GEM-panel-LEDsFlexV6-flex0.11mm.step`. Reading the
substrate faces straight out of the files settles what each actually contained:

| | substrate modelled | |
|---|---|---|
| `GEM-panel-LEDsFlexV6.step` | 0 → **1.5100 mm** | the 1.6 mm FR4 board — this panel is not rigid |
| `GEM-panel-LEDsFlexV6-flex0.11mm.step` | 0 → **0.0200 mm** | a KiCad flex-export artefact, not a real stackup |
| **the new export** | 0 → **0.0640 mm** | the declared polyimide core (§1a) |

Both were also exported from `GEM_rev2`, a different file from the `LEDsFlexV6_EXP3` board
the gerbers come from. The new export is from `LEDsFlexV6_EXP3`. Both filenames are kept for
compatibility and now hold identical, correct content.

Re-exported once more when the board went to 0.12 mm, and the thickness-bearing filename is
now **`GEM-panel-LEDsFlexV6-flex0.12mm.step`**. The declared stackup really does reach the
solid: the substrate measures 0 → **0.0640 mm** and every part datum above it rose by exactly
0.010 mm, putting the LED seating plane at **+0.1320 mm**. The overall z extent is unchanged
at −0.150 .. 2.960 mm because the tallest part sets it — so that extent is not a way to check
whether a thickness change landed.

**The controller and battery STEP files were re-exported today and they are not cosmetic re-runs.** The previous
set was exported on 2026-09-08 from `TESTING9`, a different project tree, and the controller
model still contained the **charger IC that rev2 deleted** — an extra ESOP-8 body that is
not on the board being fabricated. The battery and panel models came back with identical
product lists and face counts, so only the controller actually changed shape.

`GEM-step/` is no longer a loose folder here — the models ship as `GEM-STEP-latest.zip`,
which holds the four STEP files and `_pre.json` and nothing else. The desktop-robot-arm
project that used to sit inside it was never part of GEM and is gone from this folder.

**Deleted on 2026-09-21:** `_before-fab-fix/` (the previous FAB zip), `_before-mathfloor-fix/`
(the previous app and firmware zips), and `robot_arm_fusion/` (older copy of the script that
lives, newer and with its build report, under `GEM-step/`).

---

## 1. The zips

| file | what changed |
|---|---|
| `GEM-FIRMWARE-latest.zip` | `schematics/` added (all 3 boards). Panel data **already current** — see below. **`4-firmware/flash/` rebuilt 2026-09-21** — the Aug 30 binaries were the 784-LED four-chain build and said *DO NOT FLASH*; both images (normal and `noleds`) are now built from the archive's own source, with `flash.cmd` and a `BUILD-INFO.txt` that carries the proof (§3c). `README.txt` and `docs/HW_BRINGUP.md` §0 no longer ask for nine pull-downs that rev2 already has. |
| `GEM-APP-latest.zip` | `schematics/` added (all 3 boards). Panel data **already current**. |
| `GEM-FAB-latest.zip` | `SCH_<board>_EXP3.pdf` added beside each board's BOM/CPL/GERBER, plus `00-VERIFICATION.md`. **All three GERBER zips replaced 2026-10-02** — the panel declared a 1.6 mm FR4 board and now declares the real 0.12 mm polyimide flex, and all six silkscreen files on all three boards had stray pad flashes removed (§1a). BOM and CPL are byte-identical on every board and were not regenerated. |
| `GEM-FIRMWARE-latest.zip` / `GEM-APP-latest.zip` | **`schematics/SCH_GEMv1_EXP3.pdf` replaced 2026-10-02** — both zips carried the pre-change controller sheet, still showing F1 and without D4/D5. All three copies of that PDF are now md5-identical. |
| `GEM_Cases.zip` | `Battery/Battery Case.stl` and `.3mf` replaced 2026-10-02 — both port slots re-cut (§9i). `Battery/Battery Door.stl` and `.3mf` replaced as well, re-grown from the original after the first attempt left a hole in it (§13). Both Controller parts are untouched. |

**The panel data did not need updating.** `panel_chain_map.csv` was regenerated from the
final `LEDsFlexV6.kicad_pcb` and compared line by line with the copy in both zips:

- 1825 rows, same header;
- `ref, chain, index_in_chain, row, col` identical on every row;
- `x_mm, y_mm` agree to **1 nanometre** (the shipped file prints `12.05` where the board
  stores `12.049999`);
- the only textual difference is 600 rows writing rotation as `-90` instead of `270` —
  the same angle.

Cross-checked two more ways: the firmware's `verify_panel_map.py` reports the generated
`panel_map.h` **IDENTICAL**, and the app's `check_panel.mjs` compares every one of its
1825 LEDs against the CSV and reports **identical** (49×49 lattice, 1825 LEDs, 576 holes,
1.69 mm pitch, chains A=444 B=444 C=444 D=493, 8 chains across both eyes).

### 1a. The eye panel's gerbers said 1.6 mm FR4 (fixed 2026-10-02)

`LEDsFlexV6.kicad_pcb` carried `(thickness 1.6)` — KiCad's default, never changed — and had
no stackup at all. The exported gerber job file therefore told the fab:

```
"BoardThickness": 1.6,
"F.Cu" 0.035 mm · "F.Cu/B.Cu" 1.51 mm FR4 · "B.Cu" 0.035 mm
```

That is a rigid 1.6 mm FR4 board with 1 oz copper. The part being ordered is a **2-layer
0.12 mm polyimide flex with 0.5 oz copper and ENIG**. No check looks at this field: ERC,
DRC, DFM and schematic parity all passed with it wrong, and they still pass now.

Setting the thickness alone is **not** enough — without a stackup KiCad re-synthesises FR4
and 35 µm. A real stackup was added, and the job file now reads:

| | before | now |
|---|---|---|
| BoardThickness | 1.6 mm | **0.12 mm** |
| dielectric | FR4 1.51 mm | **Polyimide 0.064 mm** |
| copper each side | 0.035 mm | **0.018 mm (0.5 oz)** |
| finish | None | **ENIG** |

(KiCad counts the solder mask in board thickness, so 0.01 + 0.018 + 0.064 + 0.018 + 0.01
= 0.120.)

**How the 0.11 → 0.12 edit was checked.** Two numbers changed in the stackup block, nothing
else, and DRC came back 0. Closing the project then made KiCad **auto-save and reorder the
whole board** — the file grew 14.87 → 15.45 MB with every element count unchanged (3664 vias,
3001 segments, 3655 footprints, 10970 pads, 3 zones). Because items moved, a re-export differs
from the shipped files line for line, which reads exactly like a corrupted board. It is not
one: compared by aperture set and by the multiset of draw and flash coordinates instead of by
hash, **all ten layers are identical**, and the drill set is identical too — 3664 holes,
3660 × 0.15 mm and 4 × 0.25 mm, which is the via inventory and nothing else. There are no
plated through-holes on this board beyond the vias, which is why JLCPCB's 0.18 mm annular-ring
rule for PTH does not reach it. Only the job file needed replacing; the ten geometry files and
both drill files in the delivered zip were already right.

**A second defect surfaced while regenerating, and it was on ALL THREE BOARDS.** Every
delivered silkscreen gerber carried pad flashes on the Legend layer — white ink printed over
the pads. The boards put **no** pads on silk (every pad lists only `F.Cu`, `F.Mask`,
`F.Paste`, and `subtractmaskfromsilk`, `sketchpadsonfab` and `plotpadnumbers` are all off),
so none of this came from the design:

| | stray pad flashes, as delivered | line draws |
|---|---|---|
| `LEDsFlexV6-F_Silkscreen` | **7308** (1825 × 4 LED pads + 8 resistor pads) | 5530 |
| `GEMv1-F_Silkscreen` / `-B_` | **371** / **15** | 819 / 0 |
| `GEMPack1-F_Silkscreen` / `-B_` | **112** / **13** | 783 / 303 |

All six files are regenerated and now carry **0** flashes. The line work was byte-identical
before and after in every case, which is why this only shows up by comparing flash and draw
counts rather than file size. Everything else in all three gerber sets — copper, masks,
pastes, edge cuts and both drill files — is byte-identical to a fresh export, so the boards
themselves were never in question.

Everything else in the set is byte-identical ignoring the timestamp: F.Cu, B.Cu, both
masks, both pastes, Edge.Cuts, PTH and NPTH. **BOM and CPL were not regenerated** — the CPL
is the hand-corrected one, and a plain re-export would have destroyed that. After the edit:
DRC 0, ERC 0, unconnected 0.

**When ordering:** Flexible PCB · 2 layer · **0.12 mm** · outer copper **0.5 oz** · ENIG ·
coverlay both sides · **stiffener: polyimide 0.2 mm, under J1 only** · **via tier: extreme
(extra cost)** — see 1b.

0.12 mm rather than 0.11: JLCPCB pairs 0.11 mm flex with 1/3 oz copper only, and 0.5 oz needs
0.12 mm. The 0.01 mm is below the resolution of anything that depends on it — the thermal runs
were done at 0.11 mm and the peak moves by less than the uncertainty in the air coefficient.

---

### 1b. The 3664 vias sit inside pads, and that is orderable (checked 2026-10-02)

Every LED and capacitor pad on this panel has a via dropped on its centre. That is not an
accident of routing — **+5 V is a plane on the back and the LEDs are on the front**, so each
VDD pad needs a via to reach its own supply. The placement script does it deliberately, and
the V4 spec records the same thing: *one Ø0.15 via on every +5 V pad*. Same geometry in every
revision from V2 through V6.

**They are 0.15 mm hole / 0.35 mm pad, and that passes.** JLCPCB publishes two via rows for
flex, not one:

| Min. via hole size / diameter | |
|---|---|
| Regular | 0.3 mm / 0.55 mm |
| **Extreme, 2 layer** | **0.10 mm / 0.3 mm (extra cost required)** |

Ours clears the extreme tier with 50 % margin on the hole and 0.05 mm on the pad, and their
companion rule — *via diameter at least 0.2 mm larger than the hole* — is met exactly at 0.20
(their "0.25 or better" is the one figure we sit at the floor of). **So nothing in the layout
changes.** The board does not need 4 layers and the vias do not need moving.

Measuring these against 0.3 / 0.55 instead produces 10,984 violations, which is what the
regular tier says and not what this board has to be built to. The tier has to be stated on
the order, because it is the paid one.

**Enlarging the holes would make it worse, not better.** The pads are 0.37 mm square:

| drill | pad left around the hole | paste that can drain down the barrel |
|---|---|---|
| **0.15 mm (as drawn)** | **0.110 mm** | **15.5 %** |
| 0.30 mm | 0.035 mm | 62 % |

Both numbers are for this stack. Barrel volume scales with board thickness, so the same
0.15 mm via on an ordinary 1.6 mm board would swallow 207 % of the paste — **this is only
survivable because the board is 0.12 mm thick**, and the usual warnings about vias in pads do
not transfer. A 0.30 mm drill was drawn, DRC'd clean at 0 violations, and rejected on exactly
this ground: DRC does not model solder.

**One thing is still open with JLCPCB.** Their flex page lists no via fill, plug or resin row,
and their filled-and-capped via-in-pad process is published for rigid only. So these ship as
open holes, and their advice to *keep coverlay over vias* cannot apply to a via inside a pad
that has to be solderable. 15 % paste loss is a real joint, not a failed one, but whether they
will fill on flex is a question for them rather than something readable off the page.

---

## 2. Does the battery actually reach the panels?

Yes. Every hop below is a node in the exported netlists, and every resistance is either
measured on the shipped copper or a datasheet figure.

### 2a. The path, pin for pin

```
cell  ──► GEMPack1 J3.1 (BATP) ──[board copper]──► J2.2 ──╮
cell− ──► J3.2 (BATN) ──► FS8205A ×4 (Q1–Q4) ──► GND ──► J2.1 ──╮   XT30
                                                                 │
GEMv1 J1.2 (VBAT) ◄──────────────────────────────────────────────╯
   └─► VBAT ─► L1 2.2 µH ─► U2 TPS61088 boost ─► +5V        (F1 deleted 2026-10-02)
   VBAT ──► D4 ─╮
   +5V  ──► D5 ─┴─► VIN_U4 ─► U4 TLV62569 buck ─► L2 ─► +3V3  (ESP32, IMU, mic)
   +5V ─► Q1 AO4407A load switch ─► +5VSW ─► J3 pins 1,2,3  and  J4 pins 1,2,3
                                                                 │
LEDsFlexV6 J1 pins 1,2,3 (+5V) ◄─────────────────────────────────╯
   └─► every LED pad 2;  pin 5,7,9 = GND;  pins 4,6,8,10 = DATA1..4
```

**F1 is gone and nothing replaced it.** The pack's own protection board (8 A) and the
boost's 8.00 A switch limit are what bound the loop current now. F1 was the part that
actually cut the power at 5 A — see §7.

**The diode-OR is not optional wiring, it is what makes U4 safe to feed from +5V.**
BOOST_EN has R36 pulling it DOWN, so at power-on the boost is off and +5V is 0 V. A buck
taking its input only from +5V would never start, the 3.3 V rail would stay at 0 V, the
ESP32 would never boot and would never raise BOOST_EN — an unrecoverable deadlock. D4 from
VBAT keeps the buck alive at power-on; D5 from +5V takes over once the boost runs, which is
where the better rail comes from. Both cathodes are on `VIN_U4`, confirmed against the
footprint and against EasyEDA's own pin naming for C727120.

**XT30 polarity is consistent.** Pack `J2` pin 1 = GND, pin 2 = BATP; controller `J1`
pin 1 = GND, pin 2 = VBAT. Pin for pin, ground meets ground. (The controller-side net was
called `VBAT_RAW` while F1 split it in two; with F1 gone it is one net, `VBAT`.)

**J3/J4 → panel J1 is consistent pin for pin** — 1,2,3 = +5VSW ↔ +5V; 5,7,9 = GND ↔ GND;
4,6,8,10 = DATA ↔ DATA.

### 2b. Solved end to end in ngspice, on measured copper

Measured with a finite-difference solve on the rasterised pours (25–50 µm), cross-checked
against an independent track-graph solve on the controller's routed nets — VBAT 8.33 vs
9.22 mΩ, LX 1.62 vs 1.59, +5VSW→J3 10.47 vs 10.77, →J4 20.51 vs 20.11 — which agree
within 10%, and where they differ the field solve is the better number because it sees the
pours and the plated barrels.

| copper | measured | re-measured 2026-10-02 |
|---|---|---|
| pack BATP, J3.1 → J2.2 | **9.30 mΩ** | 4.82 mΩ |
| pack BATN, J3.2 → the four FET sources | 3.91 mΩ | 2.25 mΩ |
| pack GND, FET drains → J2.1 | 2.63 mΩ | 1.62 mΩ |
| ctrl VBAT, J1.2 → L1 | 3.03 + 8.33 mΩ *(split by F1)* | **11.95 mΩ, one hop** |
| ctrl LX, L1 → U2 | 1.62 mΩ | 1.60 mΩ |
| ctrl +5V, U2 VOUT → Q1 | 14.06 mΩ | **14.31 mΩ** |
| ctrl +5VSW, Q1 → J3 / → J4 | 10.47 / 20.51 mΩ | 11.13 / 22.14 mΩ |
| ctrl GND, J1.1 → U2 PGND | — | 2.71 mΩ |
| ctrl GND, U2 PGND → J3 / → J4 | — | 2.45 / 2.40 mΩ |
| panel, worst LED round trip at 1.555 A | 5.6 mV on +5V, 80.8 mV on GND | unchanged |

**Why two columns.** The right-hand column is this package's own gerbers, solved on the
area-preserving gerber raster at 25 µm with the two resolutions agreeing to 1–3 %. The
left column was measured earlier, partly on a different raster path, and is kept so the
movement is visible rather than silently replaced. Where they differ materially the right
column is the one to use.

**The +5V figure moved for a reason, not by noise.** U2's output reached the In2.Cu +5V
plane through a *single* 0.30 mm via carrying the whole 3 A — 127 A/mm² of barrel copper.
Five more were added, so six share it at 21 A/mm², and the hop measured 17.07 → 14.31 mΩ
(−16.2 %) on identical grids. The 15.40 mm "distance to the output capacitor" that
prompted the look was never a wire: +5V is a 2796 mm² plane and that number is a straight
line drawn across it.

Plated **through-hole pads are modelled as barrels**, not just vias. Without that the two
sides of the XT30's 1.9 mm pad are separate copper in the model and the answer is nonsense
— it is what produced the 34.5 mΩ figure in the first draft of this report.

The panel was solved with the load **where it actually sits** — 1825 separate LED loads,
not one lump. Copper loss on a panel is 0.122 W at 1.555 A, and the worst-placed LED
(LED74 on +5V, LED1752 on GND) sees 86 mV less than the connector.

**Result at the firmware's own current cap (3110 mA of panel, ESP32 busy, cell at 3.70 V):**

| | 60 mΩ pouch cell | 6 mΩ high-discharge cell |
|---|---|---|
| cell current | 5.59 A | 5.06 A |
| pack output | 3.263 V | 3.584 V |
| controller VBAT | 3.218 V | 3.543 V |
| +5 V rail | 4.882 V | 4.882 V |
| panel connector | 4.776 V | 4.776 V |
| farthest LED | 4.689 V | 4.689 V |
| **+3V3 rail** | ~~3.091 V~~ → **3.318 V** | ~~3.226 V~~ → 3.318 V |

**The +3V3 row is the one line of this table the 2026-10-02 work changed, and it matters.**
U4 used to take its input from VBAT, so the 3.3 V rail tracked the cell down and the worst
case above was 3.091 V — within a few tens of millivolts of the ESP32's floor. Through the
diode-OR the buck now takes the **regulated +5 V rail**, which the boost holds at 4.88 V
whatever the cell is doing, so the 3.3 V rail measures **3.318 V and stays there**. It no
longer depends on the cell's internal resistance at all, which is why both columns now read
the same.

**This changes what the 3.100 V cutoff is for.** It used to be the thing standing between
the ESP32 and a brownout, because the ESP32's rail was VBAT − 0.04 V. It is not that any
more: the rail holds itself up. What 3.100 V now does is stop the **cell** being taken
below a safe terminal voltage. **It stays at 3100** — the owner's decision — but the reason
has changed, and anyone reading the old justification would draw the wrong conclusion about
how much margin removing it would cost.

Also note: the cap itself is no longer 3110 mA. The table above is kept at 3110 because
that is the operating point it was solved at, and it is the harder case. At the 2657 mA cap
now in the firmware every figure improves.

The farthest LED sits **1.19 V above** the TZH1010's 3.5 V compliance floor in every case.
Power delivery works end to end, and the copper is sound: the battery board's positive rail
is 9.30 mΩ, which is *better* than the 9.6 mΩ a 2.305 mm IPC-2221 trace would give over the
same 45 mm. Whole-system heat at the cap is 18.6 W, of which 14.6 W is the LEDs themselves;
the battery board's share is 0.29 W.

### The one thing that needs a decision: the cell

The rail budget is dominated by the cell, not the boards. Sweeping cell internal resistance
at the firmware cap:

| cell | +3V3 at a full cell (3.70 V) | +3V3 at a part-used cell (3.50 V) |
|---|---|---|
| 5 mΩ | 3.226 V | 3.205 V |
| 15 mΩ | 3.226 V | 3.147 V |
| 20 mΩ | 3.226 V | 3.117 V |
| 30 mΩ | 3.226 V | 3.055 V *(marginal)* |
| 40 mΩ | 3.217 V | 2.991 V *(under spec)* |
| 60 mΩ | 3.091 V *(marginal)* | 2.851 V *(under spec)* |
| 100 mΩ | 2.793 V *(under spec)* | — |

**Specify a cell of 20 mΩ or less.** Lower is what you want — sag is I × R, so halving the
cell's resistance halves the loss. A 60 mΩ pouch throws away 336 mV before the board sees
anything and leaves the ESP32 rail under 3.0 V for most of the discharge; an ordinary 10 Ah
high-discharge LiPo is 5–15 mΩ and has margin everywhere. This is a purchasing decision,
not a board change.

One aside worth knowing: the +3V3 rail tops out at 3.226 V rather than its 3.318 V target
even with a perfect cell, because L2's 168 mΩ DCR costs 60 mV at 355 mA. Well in spec, but
it is why the rail has less headroom than the regulator's setpoint suggests.

---

## 3. Does the firmware match the boards? (from code, not comments)

Every `GEM_PIN_*` define in the delivered firmware, resolved through the controller
netlist to the pad it lands on and the part it drives:

| define | GPIO | U1 pad | net | what is on the other end |
|---|---|---|---|---|
| LED_D1..D4 | 4,5,6,7 | 4,5,6,7 | LED_D1..4 | R21–R24 100R → U5 A1–A4 |
| LED_D5..D8 | 15,16,17,18 | 8,9,10,11 | LED_D5..8 | R37–R40 100R → U5 A5–A8 |
| BOOST_EN | 8 | 12 | BOOST_EN | U2 pin 2 (EN) + R36 10k to GND |
| LED_PWR_EN | 9 | 17 | LED_PWR_EN | Q2 gate + R16 100k to GND |
| MIC_CLK | 12 | 20 | MIC_CLK | MK1 pin 4 |
| MIC_DATA | 13 | 21 | MIC_DATA | MK1 pin 1 |
| IMU_SDA | 47 | 24 | IMU_SDA | U7 pin 14 + R34 pull-up to +3V3 |
| IMU_SCL | 48 | 25 | IMU_SCL | U7 pin 13 + R35 pull-up to +3V3 |
| IMU_INT | 14 | 22 | IMU_INT1 | U7 pin 4 (INT1) |
| STATUS_LED | 21 | 23 | STATUS_LED | R31 1k → D3 green |
| CHG_STAT | 2 | 38 | CHG_STAT | R7 → +3V3 (pull-up, so active low) |
| VBAT_SENSE | 1 | 39 | VBAT_SENSE | R1 220k to VBAT, R2 220k to GND, C4 |

18 of 18 match. The netlist's own pin functions confirm pad 39 is **IO1**, which is
ADC1 channel 0 — exactly what `hal_adc_vbat.c` opens (`VBAT_CHAN ADC_CHANNEL_0`).

**Checks that go beyond "the pin number is right":**

- **The divider is exactly 2.** R1 = R2 = 220 k. `gem_vbat_mv()` multiplies the ADC
  reading by 2. Correct by construction, no trim needed for the ratio.
- **The IMU address is right for the strap.** U7 pin 1 is `SDO/SA0` and it is tied to
  **GND** on the board → address 0x6A → `GEM_IMU_I2C_ADDR 0x6A`. (The WHO_AM_I register
  also reads 0x6A; that is the part ID and a coincidence, and `hal_imu_i2c.c` says so.)
- **The mic slot default is right for the strap.** MK1 pin 2 (`SELECT`) is tied to GND,
  which is the LEFT PDM slot, and `hal_mic_pdm.c` defaults to LEFT with RIGHT one command
  away and a `silent_windows` counter if the choice is wrong.
- **The buffer really cannot tri-state.** U5 is a 74AHCT541 with `~OE1` (pin 1) and
  `~OE2` (pin 19) both hard-tied to GND, powered from the **unswitched** +5V. That is
  exactly the hazard `gem_power_seq.h` exists to handle, and the power-up test shows all
  eight data lines driven low at t = 0 ms before anything else, with 5 ms and 11 ms dwells.

**The eight chains, traced all the way to the LEDs:**

| define | GPIO | U5 | controller net | header | pin | panel net | R | DIN | chain |
|---|---|---|---|---|---|---|---|---|---|
| LED_D1 | 4 | A1→Y1 | DATA_A4 | J3 | 10 | DATA4 | R2 330R | DIN_A | **A**, 444 LEDs, first LED1 |
| LED_D2 | 5 | A2→Y2 | DATA_A3 | J3 | 8 | DATA3 | R4 | DIN_B | **B**, 444, first LED13 |
| LED_D3 | 6 | A3→Y3 | DATA_A2 | J3 | 6 | DATA2 | R3 | DIN_C | **C**, 444, first LED25 |
| LED_D4 | 7 | A4→Y4 | DATA_A | J3 | 4 | DATA1 | R1 | DIN_D | **D**, 493, first LED37 |
| LED_D5 | 15 | A5→Y5 | DATA_B4 | J4 | 10 | DATA4 | R2 | DIN_A | **A**, 444 |
| LED_D6 | 16 | A6→Y6 | DATA_B3 | J4 | 8 | DATA3 | R4 | DIN_B | **B**, 444 |
| LED_D7 | 17 | A7→Y7 | DATA_B2 | J4 | 6 | DATA2 | R3 | DIN_C | **C**, 444 |
| LED_D8 | 18 | A8→Y8 | DATA_B | J4 | 4 | DATA1 | R1 | DIN_D | **D**, 493 |

The firmware header claims GPIO order equals chain order A,B,C,D despite LED_D1 leaving on
a wire called DATA_A4. **Confirmed from the netlists**: the controller reverses
(Y1→DATA_A4 … Y4→DATA_A) and the panel reverses again (DATA4→DIN_A … DATA1→DIN_D). Two
reversals, they cancel. The comment is right and should not be "fixed".

**Four stale statements in `gem_power_seq.h` — CORRECTED 2026-10-02.** None of them was a
logic error; all four would have misled whoever read the file next, and one of them is the
reason the diode-OR exists:

1. "BOOST_EN (IO8) has **no pull resistor** — the net has exactly two pads, U1.12 and
   U2.2." The board has **three**: U1.12, U2.2 and **R36, a 10 k pull-down**. So the boost
   is OFF at power-on rather than floating, and the rail's state during boot is defined.
   That pull-down is also exactly why U4's input could not simply be moved to +5V — the
   buck would have been waiting for a rail that only its own load could switch on.
2. The data lines were described as **33R** series. The board has **100R** on the
   controller (R21–R24, R37–R40) and a further **330R** on the panel (R1–R4), so the
   quoted ≈130 mA per line was about 4× high.
3. U5 was named a **74AHCT125 with four ~OE pins**. It is a **74AHCT541** with two
   (pins 1 and 19), both hard-tied to GND. The hazard is the same; the part was not.
4. "Writing black pixels is NOT a low-power state: **0.549 A**." That is the 1568-LED
   panel's quiescent. On this one it is **1.2775 A** — 3650 LEDs × 0.35 mA.

Re-checked 2026-10-02 against the board as it now stands: **18 of 18 `GEM_PIN_*` still land
on the right `U1` pad and the right net.** Removing F1, adding D4/D5 and stitching the
boost touched no GPIO.

### 3c. Getting it onto the board — USB-C, and what was wrong with `flash/`

The controller's USB-C (J2) carries D+/D− through U6 (USBLC6) straight to the module's
native USB pins, U1.14 and U1.13; CC1/CC2 have 5.1 k pull-downs (R3/R4); BOOT (SW2 → IO0,
R20 10k) and RESET (SW1 → EN, R19 10k + C24) are wired the standard way; and the firmware is
built with `ARDUINO_USB_MODE=1` + `ARDUINO_USB_CDC_ON_BOOT=1`. A plain USB-C cable is
therefore the whole programmer, and the same port is the 115200 console the bring-up doc
drives. **VBUS reaches only C5 and U6** — the board is not powered from USB. The battery
(XT30, J1) must be connected to flash.

`4-firmware/flash/` in the zip held images built 2026-08-30 for the 784-LED, four-chain
panel, marked *DO NOT FLASH* by their own build record. Both variants were rebuilt today
from the archive's source with the space-free core at `C:\pio`, PSRAM ECC on
(`CONFIG_SPIRAM_ECC_ENABLE 1` in the `sdkconfig.h` the build compiled against). What proves
the new images are the 8-chain build, all read out of the binaries: the chain tables
444/444/444/493 and 0/444/888/1332, the pin table 4–7/15–18, the app descriptor
`GEM_firmware 1.0.0` (the old image says `arduino-lib-builder`), and `CHAIN_PIN`/`s_led` in
the normal image's symbol table only — `hal_led_rmt.c.o` is 91,936 bytes in the normal
build and 7,408 in `noleds`. `flash/BUILD-INFO.txt` lists every hash; `flash.cmd noleds`
then `flash.cmd` are the two commands.

Two stale statements in the firmware docs were corrected in the same pass. `README.txt` and
`docs/HW_BRINGUP.md` §0 asked the owner to decide on nine pull-down resistors; rev2 has
them — R45–R52 10k on SH_IN1–8 (the buffer side of the 100R series resistors from IO4–7 and
IO15–18) and R53 10k on LED_PWR_EN, verified from the GEMv1 netlist — and U5 is a
74AHCT541, not the 74AHCT125 the text named.

---

## 4. Does the firmware actually take the app's package?

Yes — and this is proved by running the app's encoder and the firmware's decoder against
each other, not by reading either one.

`tools/build_tests.bat` in the firmware zip runs **node on the app's own
`tools/emit_stream.mjs`**, which builds a real package with `shared/gemUpload.js`,
`shared/gemProtocol.js` and `shared/panelMap.js`, then feeds the bytes to the firmware's C
decoder:

```
package 19304 bytes -> 112 commands, 19776 bytes on the wire
1. the app's byte stream is decoded by the firmware
2. 'seven faces' 49x49, 8 frames, 32 palette entries, 19304 bytes, 109 chunks
3. the board was pointed at the new design
TEST_APPSTREAM: the app and the firmware agree byte for byte
```

49 × 49 is read from `panelMap.js`, which is generated from the board. If the app still
thought the panel was 28 × 28 the BEGIN would be refused on size — that is the exact
disagreement this pair of tests exists to catch, and it passes.

**Animated colour eyes.** The package is a palette of RGB triples plus one byte per pixel
per frame, so colour comes from the palette and animation from having more frames than
expressions. Verified end to end:

- `TEST_ASSETPLAY` — 7 expressions each draw their own frames, all 14 frames belong to an
  expression, none unreachable when the count divides unevenly, a palette index past the
  end draws black rather than garbage, switching expression **morphs instead of snapping**,
  and in stereo each eye gets its own frame.
- `TEST_GEMANIM` — 28×28, 10 frames, 3240 ms total: playback follows irregular per-frame
  timing at 30 fps, 11 frame changes per loop with 0 frames never shown, a 0 ms frame does
  not hang the player, 214 truncated prefixes all rejected, and 4000 corrupted copies
  produce 157 400 drawn frames without a read past the end.
- `TEST_ASSET` — a 22×22 50-frame 24 248-byte package uploads over the radio, verifies,
  and: a dropped write is caught **where it happens**, one flipped byte fails the checksum
  and the package stays unplayable, ending early is refused, and the BEGIN trailer selects
  14-mood stereo vs the 7-mood mono legacy layout.
- `TEST_STORE` — 11 moods, stereo and the preset flag all survive a flash round trip, and
  every single-bit corruption of a header is refused.
- `CHECK_REPLIES` (app side) decodes the bytes the firmware's `test_reply.exe` actually
  wrote: settings, slot map, design info, and a partial upload reported as
  "bytes missing — a write was dropped at 22784 of 32000".

**Microphone emotion package.** The app trains the bands and the firmware consumes them:
`shared/gemToneTrain.js` does all the semitone maths on the phone and sends plain lo/hi Hz;
`gem_tone.c` never sees a logarithm. Both halves tested:

- `CHECK_TONETRAIN` (app): a growl with one octave-error sample → median 119 Hz, band
  103–138; 130 Hz against a 120 Hz training → coached; 200 Hz → band 173–231.
- `TEST_TONE` (firmware): nothing trained → 60 voiced frames and no opinion; a sustained
  in-band tone selects after 13 frames (~416 ms of voice); a two-frame blip changes
  nothing; 3.2 s of silence keeps the face; a new tone after a pause switches; 40
  out-of-band frames leave the face alone.

Whole suite: **ALL HOST TESTS PASSED**. App tools: `check_panel`, `check_morph`,
`check_replies`, `check_sim`, `check_tonetrain` all pass.

---

## 5. The sensor equations, and how they run

### 5a. IMU → where the eyes look (`gem_head_motion.c`)

One first-order washout filter per axis, on the **raw gyro rate**. Six multiply-adds a
frame; no quaternion, no fusion, no calibration step.

```
a      = exp(-dt/tau)                       tau = 150 ms
y     ←  a·y + (1-a)·ω                      ω = gz for horizontal, gy for vertical
gaze   = k·y / (256 · 1000)                 k = 40 in Q8
gaze   = clamp(gaze, ±max_px)               max_px = 3 by default, 14 max
```

`exp(-dt/tau)` is a first-order Padé approximation, `(2-x)/(2+x)`, in Q16 — no float and
no table, and it stays in [0,1] for every positive x, so the filter cannot go unstable even
if someone sets a silly tau. State is Q16 integer throughout.

**The sign is the whole design.** The instinct is the vestibulo-ocular reflex: head turns,
eyes counter-rotate. That is real biology and the wrong sign for a character. Disney's
animatronic patent applies a *high-pass* to the eyes and a *low-pass* to the head, because
a living creature moves its eyes toward where the head is *about to go*. So k is positive
and tau is short: **the eyes lead the head**. The same filter with a negative k and
tau ≈ 2 s gives gaze-holding instead — one constant, and it is a runtime setting, so
"alive" versus "stabilised" is a knob rather than a rebuild.

**Why gyro drift does not matter**, which is the usual objection to gyro-only: under a
washout filter a constant bias b settles to a *fixed* offset b·tau, not a ramp b·t. An
uncalibrated ±1 °/s part with tau = 0.5 s gives 0.5° of permanent offset — about 0.13 of
one LED pixel. The test confirms it directly: a +1 °/s bias gives **+0 px after 1 s, 10 s
and 60 s**.

**The accelerometer is de-weighted during motion**, and that is the error that would
actually ruin it. 150 mm from the neck pivot, a normal head turn (40° in 250 ms) produces
0.77 g of non-gravity acceleration, which corrupts a tilt estimate by 37.5°. So tilt only
updates while `moving == 0` (|y| ≤ 8000 mdps):

```
tilt ← (tilt·7 + (accel<<8)/1000) / 8      only while the head is still
```

Test: tilt_x reads **0** while turning, **69 (Q8)** after leaning while still.

**How it executes.** A dedicated FreeRTOS task, opened from `loop()` on core 1 rather than
`setup()` so the I²C interrupt does not land next to the 47 kHz LED refill on the other
core. Each tick reads one sample, calls `gem_head_step(&g_head, &s, dt)`, and publishes
`gaze_x`, `gaze_y`, `head_active` into a shared struct inside a critical section. If no
sensor is fitted, `gem_imu_null` reports `valid = 0` forever — and because ω is then 0 the
filter **decays toward centre** instead of freezing off-centre. Test: null driver → gaze
(0,0), active 0; and after a real turn, +3 px during, **+0 px two seconds after stopping**.

### 5b. Microphone → emotion (`gem_audio_feat.c` + `gem_tone.c`)

Two stages. Neither is machine learning, and that is deliberate — voice-emotion
classification is a multi-week project with a training set, and reacting to sound at all
is what makes eyes feel alive.

**Stage 1 — four honest numbers per 32 ms block of 16 kHz PCM.**

```
DC blocker :  dc ← dc + (x - dc) >> 8 ,  v = x - dc      (a PDM mic's PCM has a big offset)
rms        :  sqrt(mean(v²))                              (integer Newton sqrt)
envelope   :  env ← env + (rms - env) >> s               s = 1 rising, 4 falling
floor      :  floor ← floor + (env - floor) >> s         s = 8 rising, 6 falling
onset      :  a RISING EDGE past floor + 900, re-armed below floor + 450, 200 ms refractory
startle    :  a WEIGHT 0..256, rises in ~80 ms, falls over ~500 ms
```

Three details that are load-bearing:

1. **Every filter state is Q8, not whole counts.** `state += (x - state) >> k` stops
   correcting once the error is under 2^k, so it parks up to 2^k counts from the truth
   *forever*. At k = 11 that dead zone is 2048 counts and the noise floor never leaves
   zero. Eight fractional bits push the dead zone below one count.
2. **Onset is an edge, not a level.** Testing the level re-fires every refractory period
   for as long as a sound lasts, so one clap reads as four.
3. **The rates step on *time*, not on calls.** `steps = dt_ms / 16`, clamped to 16. The
   host tests feed 16 ms blocks and the ESP32 mic HAL feeds 32 ms ones; without this every
   reaction on real hardware would be exactly twice as slow as the tests certify, with
   nothing failing to show it.

**Startle is published as a weight, not an event.** If a clap *switched* the expression the
eye would snap, and no smoothing downstream can fix a switch — it has no in-between to
interpolate. As a weight the eye is always somewhere between calm and startled. In
`main.cpp` it enters the pose mixer as `gem_posemix_add(&mix, &GEM_POSE_STARTLE, startle_q8)`,
so a bang during an angry face **stays angry while the eyes widen**.

**Stage 2 — pitch, by integer YIN.**

```
d[τ]    = Σ (x[i] - x[i+τ])²                over a 512-sample window
CMNDF   = d[τ]·τ / cumsum(d, 1..τ)          the first dip under 0.10 is the period
pitch   = 16000 / τ                          τ ∈ 40..320  →  50..400 Hz
```

The division never happens: `CMNDF < 0.10` is exactly `10·τ·d < cumsum`, which fits in
uint64 with room to spare. Scanning τ upward and stopping at the **first** qualifying dip
is what suppresses octave-down errors. Below an RMS of 80 the room is not speech and the
answer is 0. The result is smoothed with a **median of 3** across voiced frames — a median
rather than an IIR, because an integer IIR parks short of its target (the same dead-zone
trap) and pitch spikes are outliers to reject, not signal to average in.

**Stage 3 — pitch to expression (`gem_tone.c`).** The wearer trains a band per expression
from the phone. Live:

- classify on the **median of the last 15 voiced pitches**, never a single frame —
  emotional speech swings tens of semitones per second and per-frame classification would
  flicker the face like a broken sign;
- require at least **10 voiced frames** in the window before any decision (~0.5 s of real
  voice at 32 ms hops);
- require the same band to win **4 windows in a row** before the face changes;
- a pitch in **no** band changes nothing — the face keeps its expression rather than
  flapping to neutral between sentences;
- **1.5 s of silence resets the window** but keeps the standing choice, so the first word
  after a pause is judged on its own voice;
- if bands overlap, the one whose **centre** is nearest wins — a deterministic answer beats
  an arbitrary first match.

**How it executes, per frame, in `main.cpp`:**

```
gem_mic_get(&ms)                                   ← the mic task's latest block
tex = gem_tone_step(&g_tone, ms.pitch_hz, dt_ms, g_cfg.tone_lo_hz, g_cfg.tone_hi_hz, ...)
req = tex, if the tone has an opinion; else the phone's expr, if it just changed
g_cfg.expr = gem_expr_hold_step(&g_hold, req, dt_ms, g_cfg.expr_hold_ms)
gem_tween_to(...) / gem_tween_step(...)            ← 150 ms in, 300 ms out
gem_posemix_add(&mix, &GEM_POSE_STARTLE, ms.startle_q8)
```

The tone is a **request, not an assignment**: `gem_expr_hold` decides what is actually on
the face and returns it to neutral once nothing is asking, so an expression lasts a second
or two the way a real one does. A phone command enters through the same door. And safety
outranks both — `TEST_INPUT` shows a battery cutoff taking the winner away from a phone
command on the same tick.

---

## 6. JLCPCB placement — why KiCad-aligned came back misaligned, and the fix

JLCPCB does not place your KiCad footprint. It places *its* copy of each part — the
EasyEDA library footprint for that LCSC number — at the X/Y/rotation the CPL gives it.
Wherever EasyEDA draws the part rotated relative to your footprint, or with its origin
somewhere else, the part lands rotated or shifted by exactly that difference. Gerbers,
DRC, ERC and schematic parity are all blind to it, and on small packages (SOT-23, SO-8,
TSSOP) the pads still line up in a 2-D preview — only pin 1 is on the wrong side.

Every one of the 58 parts was checked by fetching its EasyEDA footprint and overlaying it
on the board's footprint **by pad number**. The rotation and offset that make the pads
coincide were applied to the CPL, and JLCPCB's placement was then simulated for every part
on every board to confirm each pad lands on its own pad.

| board | as uploaded | after correction |
|---|---|---|
| GEMv1 | 13 parts off their pads | 0 |
| GEMPack1 | 11 parts off their pads | 0 |
| LEDsFlexV6 | 0 | 0 — already right |

Controller: J1 XT30 (+180° and 5.6 mm), U1 ESP32 (3.6 mm), J2 USB-C (1.6 mm),
U5 74AHCT541 (+270°), Q1 AO4407A (+270°), U6 USBLC6 (+270°), U4 TLV62569 (+180°),
Q2 2N7002 (+180°). Battery: U1 IP2312U (+270°), Q1–Q4 FS8205A (+180°), U2 DW01-A
(+180°), D1/D2 indicator LEDs (left as exported — EasyEDA numbers their anode as pin 1, so they were right by construction; matched by pin NAME, not number),
L1 (+180°), J2 XT30 (+180° and 3.5 mm — EasyEDA numbers the female XT30’s pins opposite to KiCad; the mounting pegs settle it). Panel: nothing — the LED footprint was drawn to EasyEDA's
convention, capacitors and resistors are symmetric, and J1 sits at 90° where KiCad's and
JLCPCB's bottom-side conventions agree.

The shipped CPLs are the corrected ones. **Do not regenerate them with plain
`kicad-cli pcb export pos`** — that recreates every one of these errors. Tools:
`C:	emp\gem_checks\jlc_align.py` (the overlay) and `jlc_prove.py` (the simulation,
writes `CPL_<board>_corrected.csv`).

---

## 7. Heat at 5 A  *(superseded at the shipped cap by section 11)* — every board, and every part against its own limit (2026-10-01)

Operating point: **5.000 A from the cell**, which is the panel at its 3.110 A firmware cap
(1.555 A per eye) with the ESP32 at the firmware's own base draw. Heat sources come from
the chain model solved at that exact point (`heat_at_5A.py`; the FET bank is now 9 mΩ — two
18 mΩ FETs in series per FS8205A, four packages in parallel — which the earlier chain had
at 2 mΩ). Each board is a plate solve on its shipped copper raster with an energy audit of
100.00 %. Still air, h = 10 W/m²K both faces, for a 25 °C room and a 40 °C head interior.
The panel is also given at h = 17, which is still air plus radiation (ε ≈ 0.9 at ~80 °C);
the truth for the panel sits between the two columns.

| board | heat at 5 A | peak, 25 °C room | peak, 40 °C head |
|---|---|---|---|
| GEMPack1, 1 oz (not ordered) | 0.63 W | 49.9 °C (Q1) | 64.9 °C |
| GEMPack1, 2 oz **(as ordered)** | 0.45 W | 41.9 °C | 56.9 °C |
| GEMv1 as built, 1 oz **(as ordered)** | 2.61 W | 69.1 °C (U2) | 84.1 °C |
| GEMv1 with F1 deleted | 2.49 W | 67.2 °C | 82.2 °C |
| GEMv1, light airflow (h = 20) | 2.61 W | — | 67.2 °C |
| LEDsFlexV6, each eye 1.555 A | 7.09 W per eye | 84.2 °C still / 61.3 °C with radiation | 99.2 / 76.3 °C |
| LEDsFlexV6, one eye 2.471 A, other dark | 11.14 W | 117.8 / 81.8 °C | 132.8 / 96.8 °C |

**Part by part, 40 °C head, still air** (the harder column):

| part | runs at | its limit | verdict |
|---|---|---|---|
| ~~F1 PPTC (controller)~~ | 79 °C | held 5 A only at 23 °C; 2.9 A at 70 °C, 2.25 A at 85 °C | **DELETED 2026-10-02.** It tripped at 5 A, and in a 25 °C room too. This row is why. |
| U1 ESP32-S3-WROOM-1-N16R8 | 76 °C | 85 °C with PSRAM ECC on (65 °C without) | OK by 9 °C — **only because the firmware enables ECC** |
| U2 TPS61088 | 84 °C board, ~92 °C junction | 125 °C junction, shutdown 150 °C | OK |
| L1 SRN6045TA-2R2Y | 82 °C | 125 °C incl. its own rise; 6 A rms; 9.5 A sat. cold | OK at 5.5 A peak. Note: the boost's 9.6 A limit is above the inductor's hot saturation, so in a hard overload L1 saturates first |
| X5R caps C1, C2 (22 µF at VBAT) | 78 °C | 85 °C | OK by 7 °C; capacitance already −15 % hot |
| X5R caps C11–C14, C18, C19, C21 | 69–74 °C | 85 °C | OK |
| U5 74AHCT541, Q1, U4, U6, U7 | 69–78 °C | 125–150 °C | OK |
| J3/J4 JST SH on the controller | 66–67 °C | 85 °C incl. rise, 1 A per contact (0.52 A each) | OK |
| Q1–Q4 FS8205A (pack) | 65 °C (+3 °C junction) | 150 °C; 6 A each (carry 1.25 A) | OK, large margin |
| DW01A, IP2312U, pack X5R caps | 61–63 °C | 85 °C | OK |
| J3 WAGO 2060-452 | 64 °C | 105 °C, 9 A | OK |
| LED driver IC (TZ-H1010-RGB), both eyes lit | 99 °C still / 76 °C with radiation | electricals specified −20…+70 °C; absolute 150 °C | **over its specified window** in still air; at the edge with radiation. Current regulation and colour drift above 70 °C |
| LED driver IC, one eye lit, other dark | ~~133 / 97 °C~~ | same | **FIXED 2026-10-02.** The firmware now gives each eye half the artwork budget and shows both at the tighter brightness, so this case cannot be commanded — see below |
| J1 JST SH on the panel | 75 °C still | 85 °C incl. rise | OK by 10 °C |
| C1–C1825 on the panel (TCC0201X5R104K100ZT, X5R) | 99 °C still / 76 °C with radiation | 85 °C | **over in a still-air head**; OK once radiation is counted or the head is vented |

What this says, in order of consequence:

1. ~~**F1 is the only part that actually cuts the power at 5 A**~~ — **DONE 2026-10-02,
   F1 is deleted.** Removing it also took 2 °C off the board, in the helpful direction.
   Nothing replaced it: the loop is now bounded by the pack's own 8 A protection board
   and the boost's 8.00 A switch limit.
2. **The eyes are the hot item, not the boards.** Each eye turns 7.1 W into heat on a
   100 × 88 mm flex. In a closed 40 °C head with still air the LED driver ICs sit 30 °C
   above the window they are specified for; with radiation counted they sit at its edge.
   Venting the head (h = 20) brings the panel under 70 °C; so does holding the cap
   below about 2.2 A total. **This is what the 15.0 W ceiling is for** — see §8.
3. ~~**The firmware lets one eye take 2.471 A while the other is dark**~~ — **DONE
   2026-10-02.** `gem_lit_count` had always counted per panel (`lit.panel[]`, "for the
   connector limit") and `main.cpp` had always capped on `lit.total` alone. New
   `led_scale_for_frame_split()` gives each eye half the artwork budget and returns the
   tighter of the two brightnesses for **both**, so the eyes never differ and the
   118–133 °C case cannot be commanded. A mono design — one drawing on both panels — is
   unaffected, because it already spent half each.
   Worth recording how long this sat there: both host simulators had been running the
   per-eye clamp since the V6 port, and `sim_main.c` described it as *"the power governor,
   exactly as the ESP32 build will run it."* The ESP32 build did not run it. The logic was
   written, exercised and believed-in for weeks without being in the firmware.
4. The ESP32's 85 °C rating exists only because `CONFIG_SPIRAM_ECC_ENABLE` is on. If
   ECC is ever switched off, the module is rated 65 °C and is over it at 5 A in any
   enclosure.
5. The owner's room is 24 °C, not 25: subtract 1 °C from the 25 °C column (the model is linear in air temperature). The FigJam tree uses 24 °C.
6. The battery board is cool at 5 A; it is ordered at 2 oz, which takes 8 °C off the 1 oz figure. The controller is ordered at 1 oz; the panel is JLCPCB's 18 µm flex copper.

Pictures: `C:\temp\gem_checks\thermal_out\5A_*.png`. Scripts: `ctrl_5A.py`, `pack_5A.py`,
`panel_5A.py`, `heat_at_5A.py`, `chain_sweep2.py`.

---

## 8. The 15 W ceiling, and what the firmware and app now do (2026-10-02)

§7 ends with the eyes being the hot item and the LED driver's 70 °C window being the thing
that binds. That is what the ceiling is built on.

**The ceiling is 15.0 W for the whole controller**, held as a limit the firmware never
exceeds rather than a threshold it trips on. Less a **1.00 W reserve for the electronics**
(they measure 0.483 W; the spare half watt absorbs an ESP32 radio burst) that leaves
**2657 mA of panel current**. Both the firmware (`GEM_I_PANEL_CAP_AS_BUILT_UA`) and the app
(`PANEL_CAP_MA`) carry that number now. **Until today both still said 3110 mA** — the
decision had reached a memo and nothing else, and every test kept passing because nothing
compared the two files. There is now a check that does (`tools/check_power_constants.py`,
run by the test suite), which fails the build if the firmware, the Python reference and the
app ever disagree again.

**Measured at 14.0 W**, cell 3.70 V, ambient **24 °C**, still air, h = 10 W/m²K both faces,
on this package's own gerbers:

| board | at 14.0 W | at the 14.63 W cap |
|---|---|---|
| GEMPack1 battery | 41.6 °C | 44.0 °C |
| GEMv1 controller | 57.6 °C (U2) | 61.0 °C |
| LEDsFlexV6 eye | 66.9 °C | 68.6 °C |

Nothing is over its own limit at either point. The binding item is the LED driver's 70 °C
window, with **3.1 °C in hand at 14.0 W** and 1.4 °C at the cap. Energy audit 100.00 % on
all three boards; the independent transient agrees to 0.002 K.

**What this costs the picture, in plain terms.** Nothing is dropped and nothing is refused.
Every pixel a drawing asks for is lit; what moves is **brightness**. A design that asks for
more light runs dimmer, not shorter — run time stays roughly the same whatever is drawn,
because the budget is a current and the budget is what gets spent. The one number never to
put in front of a customer is a lamp count: it is a unit of account inside the brightness
calculation, not a limit on what they may draw.

**Each eye gets half.** The firmware splits the artwork budget between the two panels and
shows both at the tighter brightness, so one eye cannot take the lot while the other is
dark. Mono designs — the same drawing on both eyes, which is what the studio makes — are
unaffected. Only a stereo design with very lopsided artwork sees a difference, and what it
sees is a dimmer picture instead of a 133 °C panel.

**How far that goes, swept rather than argued.** Over every possible frame — every lit
count from 0 to 5475 channels on one eye, with the other dark, and the same with both eyes
loaded — the most a single panel can now draw is **1328.4 mA**, against a ceiling of
1328.5 mA (one panel's own 638.75 mA quiescent plus half the 1379.5 mA artwork budget).
That is **below the 1555 mA per eye** that §7 measured at 84.2 °C still air / 61.3 °C with
radiation. So the 2471 mA case that produced 117.8 °C and 132.8 °C is not merely less
likely — **it cannot be commanded.**

The app agrees with the board about this, and that is now tested rather than assumed:
`tools/check_power_split.mjs` runs the app's own `allowedBrightness()` against the
firmware's `led_scale_for_frame_split()` arithmetic across mono and stereo frames and fails
if they differ by more than rounding.

**Still open, and both are yours to decide rather than mine:**

- **Pitch can only address about seven faces.** The app lets a wearer build fourteen
  expressions, but voice-tone bands need about three semitones of separation to be
  reliable, and a typical 110–330 Hz voice holds seven of them. The tools to do better
  already exist (`planToneLadder()`, `suggestTone()`): measure the wearer's range once and
  assign the tones across it, instead of asking them to invent one per face.
- **The built-in eye does not look like the app's preview.** The firmware's fallback
  artwork is deliberately still the 28 × 28 drawing centred at (10, 10) on a 49 × 49 panel.
  A customer who never uploads a design sees a small, off-centre eye rather than the full
  circle the app shows. Re-running `tools/eye_mask.py` at N = 49 fills the panel.

---

## 9. Charging the 10 Ah pack — what actually happens (2026-10-02)

The pack looked at here is **BatterySpace PL-9059156WR**: 3.7 V, 10 Ah, 37 Wh, its own
8.0 A protection board, **159 × 62 × 9 mm**, 158 g, 6-inch 18 AWG leads. The vendor notes it has
not been UN38.3 tested, so it is a prototype part rather than a shippable one.

### 9a. In plain words

**Charge it with the pack unplugged from the controller.** That takes about **5 hours** and
everything behaves. The controller isn't even powered, so none of its software rules apply.

**If you leave it plugged in, it never charges.** The charger gives 1.985 A and the eyes
take 3.855 A, so the pack keeps draining — just more slowly, about 5½ hours instead of
2½. Worse, **the CHARGING light stays on the whole time**, because that light is wired to
the charger's own output and the charger really is charging; the eyes are simply eating
more than it supplies. The one signal a person would trust says the opposite of the truth.

You *can* now turn the eyes off to fix that, which you could not before — see §9e.

### 9b. The charge current is 1.985 A, not 3 A

The "3 A" on the schematic and in the parts listing is what the **chip** can do. What
**this board** is set to is decided by R3 = 68 kΩ, and the datasheet's formula is
`I = 135000 / R`, so 135000/68000 = **1.985 A**, give or take 10 % for the setting
tolerance. That is 0.1985 C, just inside the cell's own standard 0.2 C charge rate — a
gentle, correct setting. Every number below follows from it.

| | |
|---|---|
| detached, charging | **1.985 A, about 5.0 h** of constant current plus the usual tail |
| plugged in, eyes on | charger 1.985 A vs eyes 3.855 A → **cell still loses 1.87 A** |
| plugged in, eyes off | **1.861 A into the cell**, about 5.4 h |
| what the charger needs | 1.555 A at 5 V = 7.8 W from the USB-C port |
| a weak USB port | does **not** fail — below 4.5 V in, the charger quietly reduces its current |

### 9c. The charger cannot see the cell, so it stops a little early

The charger measures the voltage at its own output pin, which sits on the battery board.
Everything between there and the cell — board copper, the WAGO terminal, the pack's leads,
the pack's own protection board, and the cell's internal resistance — is outside what it
can correct for. At 1.985 A that is **58 mV on the figures we can source, 158 mV once the
pack's protection board is counted at its 50 mΩ ceiling**. During the final taper the
current falls and most of that comes back, so the practical loss is small, but the charge
does end with the cell slightly short of full.

### 9d. Everything that watches for overcharge, and the temperature limits

| | |
|---|---|
| charger float target | **4.20 V** (4.15 / 4.23 limits) |
| battery board's DW01A | cuts at 4.30 V |
| the pack's own board | cuts at 4.325 ± 0.025 V |
| the cell's own maximum | 4.20 ± 0.03 V |

100 mV of margin, and the cell sits lower still because of §9c. **Both protection boards
are idle backstops that should never fire.** Good.

Temperature. The charger's thermistor is on the **board**, in the board bay, with air
between it and the cell lying in the cradle. As built it halves the charge current at
**42.8 °C** and stops at **45.2 °C** — close to what the datasheet intends. At your 24 °C
room the inside of the case sits at **26.5 °C**, so nothing derates and nothing is near
derating: the cell is **13.5 °C inside** its 0–40 °C charge window and the charger is
16 °C from its first cutback.

One quirk worth knowing: as built it **refuses to charge below about 7.7 °C** rather than
the 0 °C the datasheet intends, because the fitted divider is 90.9 kΩ with a B4250
thermistor where the datasheet's example is 82 kΩ with B4100. That errs safe, but a cold
garage won't charge.

### 9e. Two real faults found — both now fixed

**The eyes could not be switched off.** The phone's panels-off switch worked for one video
frame and then undid itself, because the decision "may the eyes be on" was written in three
places in the firmware that disagreed — and after a reboot it came back anyway, since the
setting is saved to flash but the startup path ignored it. There is now one function that
decides it, and twelve combinations are checked by the test suite. This is the switch that
lets the charger win if you do leave everything plugged in.

**The 3.100 V floor was a tripwire, not a restriction — now it is a restriction.** The
firmware said in three separate constants that it holds the controller above 3.2 V. None of
the three was used anywhere in the code, and what it actually did was command a fixed
current and let the cell drag the rail down until the cutoff fired. A fixed current cap
cannot hold a voltage: the voltage is cell minus current times resistance, and the cell
falls.

It now follows the **measured** voltage: as the reading sags toward the floor the firmware
walks the brightness budget down to hold it off, and eases it back up when the cell can
carry it. Measured on the real chain, draining a full pack:

| cell internal resistance | before: floor reached / eyes flicker | now |
|---|---|---|
| 15 mΩ | 1765 times / 1167 | **never / once** |
| 20 mΩ | 2431 / 1611 | **never / once** |
| 30 mΩ | 3736 / 2481 | **never / once** |
| 60 mΩ | 7488 / 4983 | never / 641 |

At your own ≤20 mΩ cell specification the controller **never reaches 3.100 V** and the eyes
go dark exactly once, cleanly. That also removes the flickering reported earlier — it was
the same defect seen from the other end.

What it cannot do, so you are not surprised: with the panels powered, every lamp draws a
small current whatever the brightness, about 1.28 A in total, and no setting goes below it.
So below a cell voltage of roughly **3.37 V** the floor is reached no matter what, and
switching the panels off is the only move left. That is the hardware, not the software. The
firmware covers a full pack down to 3.37 V.

What did not change: the 15 W ceiling, the 2657 mA cap, the equal-brightness split between
the eyes, and the 3100 figure itself.

### 9f. Heat: not a problem

0.902 W inside the case while charging, which is **2.5 °C** of air. The side-wall slots
are **not** vents — measured on the shipped model, they stop 0.6 mm short of going
through — so the box is sealed, and it still does not matter at this power. The hottest
part is the charger chip at **52 °C against a 135 °C shutdown**. The cell warms by well
under a degree.

The one warm spot is the **USB-C input trace: 75 mm of 0.20 mm track** carrying 1.56 A.
IPC-2221 asks for 0.28 mm at a 10 °C rise, so at 0.20 mm it runs about **17 °C above its
surroundings — roughly 44 °C** in your 24 °C room. Everything near it is rated far above
that: the laminate to ~130 °C, the nearest capacitors to 85 °C, the connector to 80 °C.
**So it is not a problem and needs no change.** It is simply the warmest copper in the
charge path, which is worth knowing rather than worth fixing.

### 9g. The case has been regrown in Fusion for this pack

The cell bay was **107.00 × 63.50 × 14.68 mm** against a 159 mm pack — 52 mm short. It is
now **163.00 mm**, which takes the pack with **4.00 mm** of clearance. Done in Fusion, from
the original mesh, and every number below is measured off the exported result rather than
taken from Fusion's own report.

| | before | after |
|---|---|---|
| case outside | 153.400 mm | **209.399 mm** |
| door outside | 151.400 mm | **207.398 mm** |
| cell bay | 107.00 mm | **163.00 mm** |
| bay width | 63.500 mm | 63.500 mm, unchanged |
| wall | 1.800 mm | 1.800 mm, unchanged |

**The vents came through intact, which is the whole point.** They are two different
features and an earlier attempt that stretched the geometry ruined one of them:

- the **lower slot** was a single 93.25 mm opening. It is now **two openings, 93.00 and
  51.00 mm**, separated by a solid rib — so no opening is any longer than the one that
  shipped.
- the **upper row** was 14 holes of 1.75 mm on a 7.00 mm pitch. It is now **24 holes**,
  still 1.75 mm, and the pitch is an **unbroken 7.00 mm** across the whole length. That is
  why the insertion is 56 mm: eight exact pitches.

**How it was done.** Not by stretching. The mesh was cut into three pieces at x = 143.875 —
past every vent, where the wall is solid — the far piece was moved out 56 mm, and the gap
was filled with a **56 mm slice of the original wall**, which carries its own vents. So the
new section is not invented geometry; it is a copy of the real thing, repeated at exactly
its own pitch. Fusion's own mesh tools did all of it (plane cut, move, boolean join,
stitch), so nothing was hand-edited.

**Checked after export, not before:** overall length grew by exactly 56.0 mm; width and
height unchanged; both meshes watertight (every edge shared by exactly two triangles, zero
defects, before and after); and the **GEMPack1 board compartment is unchanged** — 177
sample rays through it agree to within **0.9 micron**, so the board, its posts and the
USB-C and XT30 openings all sit exactly where they did.

Two honest notes:

- Everything is **about 2 microns** off the round numbers (209.399 rather than 209.400).
  That is the tolerance of Fusion's stitch operation. A printer resolves perhaps 50
  microns, so it does not matter, but it is there.
- ~~The door has one irregular gap, 12.75 mm instead of 6.25 mm, at x = 132.~~
  **Wrong, and it understated it.** The cut had gone through the lid's recessed end
  panel and stretched it from 17.5 mm to 73.5 mm, leaving 56 mm of lid thinner than
  designed and carrying no vents at all. Found and fixed the same day; see §13. The
  case's wall vents were kept in exact phase and the case itself is sound.

Width was deliberately left alone: the pack is 62 mm in a 63.500 mm bay, so **0.750 mm a
side** rather than the 1.50 the design intends. Widening it would mean a global Y cut,
which also moves the board bay's own floor vents and its boss — and the circuit board has
not changed. It fits.

**`GEM_Cases.zip` has been updated in place**, both the STL and the 3MF for the battery
case and door so the pair cannot disagree. The two Controller parts are byte-identical to
before.

One correction to an earlier note in this document: those wall vents are **open**, not
sealed. A ray cast through the wall shows both rows go all the way through. An earlier
reading said they were sealed voids; that test looked for surfaces *inside* the wall, and a
real hole has none — so finding none meant the opposite of what was reported.

### 9i. The board placed in the case, and both connector openings recut

> **Revised 2026-10-02 (later).** The openings described below were still too big and
> both were cut *below* the board, so the PCB edge showed through them. The sizing
> basis was wrong — see **9i-2**, which supersedes the table in this subsection.

You spotted that the XT30 and USB-C holes looked the same size. They were — **both had been
cut to USB-C size**. Both are now cut to what the real parts need, and the board, both
connectors and both mating plugs have been checked against the case with zero contact.

**Where the board sits.** Its three M2 mounting holes match the case's three 1.00 mm bosses
— the three centre-to-centre distances agree 7.70/8.0, 25.4/25.5 and 29.8/30.2 mm, so this
is measured, not assumed. The board lies rotated 90°, its 48 mm along the case's length:

> case X = 0.52 − board Y · case Y = board X − 24.00 · case Z = board Z + 2.20

So the **PCB sits at Z 2.200–3.640 mm, resting on the bosses, 1.00 mm clear of the bay
floor at Z 1.20.**

**What each opening actually has to clear** — and the two connectors are not the same
problem (*the first bullet is corrected in 9i-2*):

- **The XT30 female passes *through* the wall** and sticks out 5.03 mm, so the male plug
  mates entirely outside the case. The opening is therefore sized by the **female body,
  13.300 × 7.200 mm**. (The male's own section is 13.300 × 7.000 — slightly smaller, so it
  passes too.)
- **The USB-C receptacle does not reach the outside.** It stops 1.37 mm short, so the
  **plug** comes in to meet it. That is fine: USB-IF allows the receptacle to sit up to
  **6.5 mm** behind the surface the overmould seats against, and 1.37 is well inside it —
  the shell reaches, and the overmould (12.35 × 6.50 mm at its spec maximum) seats against
  the outside face. The opening is therefore sized by the **receptacle, 8.940 × 4.101 mm**,
  which is larger than the plug shell at 8.25 × 2.88.

**Before and after**, in case coordinates, with 0.40 mm of clearance a side:

| | was | is now | what it must clear |
|---|---|---|---|
| **XT30** | 8.75 × 3.75 mm | **14.10 × 8.16 mm** | 13.300 × 7.200 |
| **USB-C** | 9.25 × 3.50 mm | **9.74 × 4.90 mm** | 8.940 × 4.101 |

The XT30 opening's bottom was taken down to the bay floor at Z 1.20 rather than stopping
0.16 mm above it — a sliver that thin would not print. *(That is exactly what made the board
edge visible through the slot; corrected in 9i-2.)*

**Checked after cutting, by sampling against the case solid:**

| | before | after |
|---|---|---|
| the PCB | 0 of 640 points touching | 0 |
| the XT30 female | **240 of 3600 (6.7 %)** | **0** |
| the USB-C receptacle | **18 of 2304 (0.8 %)** | **0** |
| the XT30 **male plug**, mated | — | **0 of 1274** |
| the USB-C **overmould**, seated | — | **0 of 1008** |

And nothing else moved: 5630 sample points outside the two cuts are identical before and
after, both vent rows are unchanged (4 lower openings, 24 upper), the wall is still
1.800 mm and the case is still 209.400 × 67.103 × 18.922 mm, closed and oriented.

**`GEM_Cases.zip` updated in place**, STL and 3MF. The door and both Controller parts are
untouched.

### 9i-2. The openings re-cut again, to the section at the wall (2026-10-02, later)

You said the green board was showing through both slots, and asked for them barely bigger
than the ports — under a millimetre — with the board placed on the case floor and measured.
Both were wrong on two counts.

**The number everything turns on: the PCB top surface is at Z 3.640 mm.** Any slot floor
below that exposes the laminate edge. Both slots were cut well below it.

**The sizing basis was wrong.** An opening has to clear the connector's cross-section
*where the wall actually is* — not the connector's overall body. Measured through the wall
band (outer face X −1.902, inner face X −0.302, so a 1.600 mm wall):

| | overall body | **section inside the wall band** |
|---|---|---|
| XT30 female | 13.300 × 7.200 mm | **8.500 × 3.500 mm** |
| USB-C receptacle | 8.940 × 4.101 mm | **8.940 × 3.200 mm** |

Sizing the XT30 to its 13.300 × 7.200 body made that slot 14.03 mm wide when 8.5 mm of
connector crosses the wall. Also, **the XT30 female does not pass through the wall** — its
nose stops at X −0.480, which is **1.42 mm behind the outer face**. And the owner confirmed
the XT30 is connected with **bare wires**; nothing mates through that wall, so the slot is
sized to the port, not to a plug. The USB-C is the phone case: the plug shell enters, the
overmould seats on the outside.

**Before and after**, both measured by ray-casting the *exported* STL, not read off Fusion:

| | was | **is now** | clears its wall section by |
|---|---|---|---|
| **XT30** | 14.030 × 8.125 mm, floor Z 1.217 | **8.817 × 3.853 mm, floor Z 4.550** | +0.16 / +0.18 mm a side |
| **USB-C** | 9.707 × 4.875 mm, floor Z 2.520 | **9.400 × 3.547 mm, floor Z 3.720** | +0.23 / +0.17 mm a side |

Both floors are now **above** the 3.640 mm PCB top — by 0.91 mm and 0.08 mm — so the board
edge is covered. Every clearance is 0.16–0.24 mm a side, inside the 1 mm asked for.

**J3, the WAGO 2060 cell connector, has no external slot and should not have one.** It opens
into the battery cradle so the pack lead plugs in internally; that region is floor-only by
design. It was left alone.

**Checked on the exported file:**

| | before | after |
|---|---|---|
| triangles | 91 710 | 93 962 |
| volume | 31 973.0 mm³ | **32 133.8 mm³** (+160.8 of plug material) |
| watertight (every edge shared by exactly 2 triangles) | 0 defects | **0 defects** |
| outside size | 209.401 × 67.103 × 18.922 mm | **unchanged** |

Done with mesh booleans — the case has no parametric original — plugging both slots,
stitching, cutting the new ones, stitching again.

**Two verification methods gave false passes before one worked**, which is worth recording:
collecting mesh nodes on the wall plane reads the *plug seam* after a join, not the hole;
and point-in-triangle at exactly X −1.902 under-selects, because stitching leaves the wall
face very slightly non-planar. Only ray casting through the wall band gives the true
aperture, and the sample grid must be offset so points never land on shared edges.

### 9h. Where the charge figures come from

`C:\temp\gem_v2\step25_charge.py` (the charge loop element by element, and the three
states), `step26_charge_thermal.py` (the closed-case heat), `C:\temp\gem_chg\chargeloop.c`
and `chatter_threshold.c` (the flicker, driven through the firmware's own code), and
`C:\temp\gem_chg\gov_sim.c` (the supply governor, run closed-loop against the measured
chain). The charge-path copper was measured on the shipped gerbers for the first time —
five new hops in `step3_gerber.py`, and `step3a_raster.py` now rasterises `VBUS` and
`SW` as well.

Two numbers in the chain stay **open on purpose**, because no vendor publishes them: the
WAGO terminal's contact resistance and the USB-C receptacle's. Neither changes any
conclusion above — the sensitivity to both is shown in §9c.

---

## 10. How the board, the firmware and the app work together (2026-10-02)

### 10a. In plain words

Three boards and two programs, and the chain runs in one direction:

> **the pack** → *XT30* → **battery board** → *XT30* → **controller** → *two 10-way cables* →
> **two LED panels**

and alongside it, **your phone** → *Bluetooth* → **the controller**.

The **controller** is the only thing with a brain on it. An ESP32-S3 module runs the
firmware; it listens to the phone over Bluetooth, keeps the eye artwork in its own flash,
draws a frame 24 times a second, and clocks that frame out to the two panels.

The **battery board** has no brain at all. It charges the cell from its own USB-C, protects
it, and passes power out of the XT30. Nothing on it talks to the controller — the XT30
carries two power wires and nothing else.

The **panels** have no brain either. Each LED has a tiny controller built into it that takes
a colour, keeps it, and passes the rest of the message down the line. The controller just
has to send 1825 colours down each of four chains, twice over, 24 times a second.

### 10b. What each part is for, and all of it is on the board

Checked against the controller's own netlist — every one of these is present:

| | part | what it does |
|---|---|---|
| **U1** | ESP32-S3-WROOM-1-N16R8 | the brain: Bluetooth to the phone, stores the eyes, renders and drives them |
| **U2** | TPS61088 | boost — lifts the battery's 3.0–4.2 V up to the **4.977 V** the LEDs want |
| **U4** | TLV62569 | buck — makes the **3.3 V** the ESP32 itself runs on |
| **U5** | 74AHCT541 | level buffer — the ESP32 speaks 3.3 V, the LEDs need a 5 V-high signal. Without this the eyes would be unreliable rather than dead, which is worse |
| **U6** | USBLC6-2SC6 | ESD protection on the USB data pair |
| **U7** | LSM6DS3TR-C | motion sensor, so the eyes can lead a head turn |
| **MK1** | SPH0641LU4H-1 | microphone — sound drives the expression |
| **Q1** | AO4407A | the switch that cuts the LED rail when the battery is flat |
| **Q2** | 2N7002 | drives Q1's gate |
| **L1 / L2** | SRN6045TA / DFE201610P | the boost and buck inductors |
| **J1** | XT30PW-M | power in from the battery board |
| **J2** | USB-C | flashing and serial only — **it does not power the board** |
| **J3 / J4** | JST SH, 10 way | left eye and right eye |

### 10c. Is it all connected correctly? Yes — and here is what was actually checked

Not read off a drawing. The controller's netlist was exported and compared against the
firmware's own pin table:

- **All 18 of 18 pins the firmware names land on the right net.** Every LED data line
  (IO4/5/6/7 to the left eye, IO15/16/17/18 to the right), the boost enable, the LED rail
  switch, the battery sense, the microphone pair, the motion sensor's three lines and the
  status LED.
- **The LED path is right end to end**: 8 data lines into the buffer, 8 out, four to each
  connector; and each connector has **3 power contacts, 4 data, 3 ground**, with the
  grounds sitting between the data lines where they belong.
- **The panel's connector is pin-for-pin identical to the controller's**, so the cable is a
  **straight 1:1** — not a crossover.
- **The app and the firmware agree on all 32 commands**, same name and same number on both
  sides.

Two things are wired but not used, and both are deliberate rather than broken:

- **IO14 / IMU_INT1** goes to the motion sensor's interrupt pin, and the firmware never
  reads it — it polls the sensor over I²C at 208 Hz instead. The wire is there if it is ever
  wanted.
- **IO2 / CHG_STAT** reaches only a 100 kΩ pull-up (see §9e). There is no charger on this
  board to drive it.

### 10d. The LED display link — the limit, and the wire

**The connector.** JST SH, 1.00 mm pitch, 10 way (`SM10B-SRSS-TB`), rated **1.0 A per
contact** with 28 AWG wire, −25 to +85 °C. Three contacts carry +5 V, so the connector's
ceiling is **3.0 A per panel**.

**What it actually carries.** One panel cannot draw more than **1328.5 mA** — that is a
structural limit, not a typical: the panel's own idle current (638.8 mA, which every LED
draws just by being powered) plus its half of the brightness budget (689.8 mA). Spread over
three contacts that is **442.8 mA each, 44 % of the rating — a margin of 2.26×.**

So the connector is not the limit, and neither is the firmware's own connector guard
(2.5 A per panel); the 15 W whole-board ceiling binds long before either.

**The wire, and this is the part with no choice in it.** The SH crimp
(`SSH-003T-P0.2`) accepts **AWG #32 to #28**. 28 AWG is the *thickest* wire that fits, so
"use heavier wire" is not an option on this connector. Three conductors in parallel each
way gives a loop of **141.9 mΩ per metre**:

| harness length | loop | drop | loss |
|---|---|---|---|
| 100 mm | 14.2 mΩ | 18.9 mV | 25 mW |
| 200 mm | 28.4 mΩ | 37.7 mV | 50 mW |
| 300 mm | 42.6 mΩ | 56.6 mV | 75 mW |

For scale the panel's own copper is already a 238 mΩ loop, so even a 300 mm harness adds
only 18 % to that. **The harness length has still never been decided** — it is recorded in
the parts list as "NOT DECIDED, reported per 100 mm until it is fixed", and the table above
is what each choice costs.

**What to order.** You need two cables, each **10-way JST SH 1.00 mm, 28 AWG, double-ended,
pin 1 to pin 1**. The ordering trap is that these are sold in two kinds — *same side* and
*reverse* terminals — and only one of them gives pin 1 to pin 1 once both connectors are
seated. **Check that before buying, and check the first one with a meter before fitting
both.** Getting it reversed puts +5 V onto a data line.

Ready-made 10-way SH cables are not stocked by the big distributors — Digi-Key and Mouser
carry the parts but not the finished 10-way assembly, and Adafruit say openly they do not
stock 1 mm pitch because it is awkward to work with. The realistic routes:

1. **Generic pre-made** — sold widely in 10/15/20/30 cm lengths, 28 AWG, in both same-side
   and reverse versions:
   [AliExpress, 2–10 pin, states same/reverse](https://www.aliexpress.us/item/3256804098040339.html)
   · [Amazon, 10-pin double-head kit](https://www.amazon.com/XUGERIP-SH1-0MM-Connector-Connectors-Pre-Crimped/dp/B0F4871BWY)
2. **Crimp your own** from the proper parts — the right housing is
   [JST `SHR-10V-S-B`, Digi-Key 455-1385-ND](https://www.digikey.com/en/products/detail/SHR-10V-S-B/455-1385-ND/759874)
   with `SSH-003T-P0.2` crimps. Needs a real 1 mm crimp tool; by hand it is miserable.
3. **A custom assembly house** if you want an exact length and a guaranteed 1:1 —
   [one example that makes this exact harness](https://www.fleconn-china.com/productinfo-274-1.0mm-Pitch-JST-SH-Connector-Wire-Harness,-2-3-4-5-6-7-8-9-10-Pin.html).
   This is the route that also settles the length question.

The JST SH spec itself is [here](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf) if you
want the contact resistance and current figures first-hand.

**On USB-C instead:** it would have been a sturdier, keyed, higher-current link and a cable
anyone can replace. But nothing measured here says the JST is short of the job — it is
running at 44 % of its contact rating with the 15 W cap holding it there. It is a
robustness and serviceability argument, not a capacity one, and it is not worth a board
revision on its own.

---

## 11. The whole chain in one run, at the shipped cap (2026-10-02)

This is the end-to-end check: the real cell, through the battery board's 2 oz copper and
its protection FETs, out of the XT30 into the controller's 1 oz copper, up through the
boost to the LED rail, down the harness into the panels — with the firmware's own governor
setting the brightness, every resistance at the temperature it actually runs at, and every
component checked against its own datasheet limit.

**It had not been run this way before.** The most recent complete run was at 14.0 W, which
is *below* where the board actually sits, and it predated the supply governor. Worse, the
charge-path work earlier today had quietly broken it: adding a second `BATP` hop and a
second `GND` hop made two lookups in the solver ambiguous, and it refused to run rather
than guessing. Both fixed, and the run below is the first complete one at the real
operating point.

### 11a. The operating point

| | |
|---|---|
| cell | 3.700 V, ambient **24 °C**, still air, h = 10 W/m²K |
| panel current | **2652.5 mA** = 1277.5 idle + 1375.0 artwork |
| board draw | **3.179 V × 4.616 A = 14.673 W** |
| 5 V rail | 5.067 V · far LED 4.901 V · 3.3 V rail 3.318 V |

**The green eyes land on exactly this point.** The firmware renders the green eye as 1254
lit colour channels and dims them to 56/256 to fit the cap — **2649.1 mA**. This run uses
2652.5 mA and the cap itself is 2657.0 mA. All three are the same operating point to within
0.3 %, because the cap is a *current* budget: the governor spends it as few bright lamps or
many dim ones, and the hardware only sees the total.

### 11b. Does it hold? Yes — 26 limits, none exceeded

Peak temperatures, 24 °C still air:

| board | copper | peak |
|---|---|---|
| battery board | 2 oz | **43.96 °C** |
| controller | 1 oz outer, ½ oz inner | **60.56 °C** |
| eye panel | 18 µm flex | **68.70 °C** |

The ten tightest of the 26:

| | now | limit | used |
|---|---|---|---|
| **LED electrical range** | 68.705 °C | 70.000 | **98 %** |
| ESP32 supply, 3V3 rail | 3.318 V | 3.000 | 90 % |
| boost input, VIN | 3.102 V | 2.700 | 87 % |
| eye 0201 caps, X5R | 68.705 °C | 85.000 | 81 % |
| buck input | 3.179 V | 2.500 | 79 % |
| far LED supply | 4.545 V | 3.500 | 77 % |
| L1 rms current | 4.616 A | 6.000 | 77 % |
| TPS61088 junction | 84.65 °C | 125.00 | 68 % |
| controller bulk caps, X5R | 56.56 °C | 85.00 | 67 % |
| **boost peak switch current** | 5.259 A | 7.997 | **66 %** |

### 11c. The spikes, which are checked separately from the averages

Averages do not blow anything up; peaks do. Three are tracked, and the peak current is
computed as the average **plus half the ripple**, with the inductor at its −30 % tolerance,
which is the worst case the part can be:

| | peak | limit | used |
|---|---|---|---|
| boost peak switch current | 5.259 A | 7.997 A | **66 %** |
| L1 saturation | 5.259 A | 9.500 A | 55 % |
| L1 rms heating | 4.616 A | 6.000 A | 77 % |

So the boost's switch sees a 5.26 A peak against a limit of 8.00 A, and the inductor is
nowhere near saturating. There is no spike condition near a limit.

### 11d. Was it solved properly, or just asserted?

- **Converged**: three passes of feeding each element's own temperature back into its
  resistance, last move **0.106 K**.
- **Energy audit 100.00 %** on all three boards — every watt in is accounted for as a
  named loss.
- **An independent transient** run settles to the same steady state within **0.002 K**.
- **KCL balance 0.001 %** across the whole network.

### 11e. The 1 W reserve — smaller than the headline

The cap was derived as "15.0 W less a 1.00 W electronics reserve", using a flat 94.5 %
efficiency. With the real efficiency curve and the measured copper, the full solve puts
the board at **14.673 W**, so the actual margin to the 15.0 W ceiling is **0.327 W**.

That is roughly one Bluetooth transmit burst, which is what the reserve exists for — but
it is 0.327 W, not 1 W, and the headline number is the one that misleads. The 1.00 W was
an allowance against a measured 0.483 W of electronics; it is not 1 W of spare on top of
everything.

### 11f. What binds, and what does not

The binding limit is **the LED's own specified temperature range, at 98 %** — which is by
design: the 15 W ceiling was *set* by that part reaching 70 °C. Nothing else is above 90 %.

Notably **not** limits: the JST SH link at 44 % of its contact rating, the pack's 8 A
protection board at 58 %, the XT30 at 31 %, the WAGO at 51 %, and the cell itself at 24 °C.

Run it yourself: `GEM_LAMPS=275 python step24_14W.py` in `C:\temp\gem_v2`.

---

## 12. The photographs, and the one defect taking them turned up (2026-10-02)

### 12a. Six pictures, both sides of all three boards

Rendered by KiCad's own 3D engine straight from the `.kicad_pcb` the gerbers were
plotted from, so they are pictures of the board being fabricated and not of a drawing
of it:

```
kicad-cli pcb render --side top|bottom --quality high --background opaque -w 2000 -h 1400
```

**`BOARD-1-controller-GEMv1-top.png`** — the ESP32-S3 module top left with its antenna
hanging off the board edge, which is why no metal fastener may come within 15 mm of it, the yellow
XT30 on the left edge, USB-C on the bottom edge, and the two white 10-way eye connectors
on the right edge. The big grey block in the middle is L1, the boost inductor.

**`…-bottom.png`** — **empty.** Not one part. That is the single-sided placement the case
depends on: the controller sits on a flat floor, and only the XT30's through-pins and the
USB-C shield legs come through.

**`BOARD-2-battery-GEMPack1-top.png`** — USB-C top left (charge in), the yellow XT30 on the
right edge with **−** and **+** printed on the silk beside the pins, and the white WAGO
2-way bottom left that the pack's bare 18 AWG leads push into. U1 is the IP2312U charger;
Q1–Q4 are the four FS8205A protection packages; RT1 is the thermistor §9d discusses.

**`…-bottom.png`** — also empty of parts, and it carries the board's own label:

> `GEMPack1 REV A` · `3.7V 10Ah LiPo PACK` · `5A MAX -- CHARGE 2A`

Worth noting, because the silkscreen is an independent witness and it agrees with the
measurements: the charge figure printed on the board is **2 A**, which is the measured
1.985 A (§9b) and not the "3 A" on the schematic label; and the **5 A** discharge ceiling
printed there sits above the **4.616 A** the whole system actually draws at the shipped
cap (§11a). The board that gets made already says the right numbers.

**`BOARD-3-panel-LEDsFlexV6-top.png`** — the 49 × 49 lattice, 1825 LEDs, with the eye
shape visible as the empty sites, and the connector tab sticking out on the left.

**`…-bottom.png`** — one 0402 decoupling capacitor behind **every** LED, 1825 of them, and
the 10-way connector. Counted out of the board file: 1825 `LED*` on the front, 1825 `C*`
and `J1` on the back, 4 resistors on the front, 3655 footprints and none unaccounted for.
So the harness leaves from **behind** the panel and nothing stands proud of the face.

### 12b. The delivered test suite could never run six of its own checks

Running `tools\build_tests.bat` out of a fresh extract of `GEM-FIRMWARE-latest.zip`
finished with:

> `ALL HOST TESTS PASSED, except 6 app-side cross-check(s) that were SKIPPED because the
> app tree is not here. Extract GEM-APP-latest.zip beside this one as gem_app\ to run them.`

Following that instruction does not work. `GEM-APP-latest.zip` unpacks as **`5-app\`**,
and the batch looked for the app at exactly one name, **`gem_app\`**. So the six
cross-language checks — the app's upload bytes against the firmware's decoder, the
firmware's replies against the app's decoder, demo mode, the morph maths, the tone
training, and the brightness promise — skipped for everyone, always, no matter what they
extracted.

A skip is not a failure, so nothing was ever wrong; but nothing was ever *checked* either,
and the closing line read as a pass. `check_power_constants.py` had already been fixed for
this exact reason and searches a list of candidate paths; the batch had never been given
the same treatment. It has now: it tries `..\gem_app`, `..\5-app`, `..\..\app\5-app`
and `..\..\5-app`, and prints which one it found so a pass cannot be mistaken for luck.

Proof, from a clean extract of the two delivered zips side by side:

```
  app tree found at ..\5-app
  PASS - the app promises what led_scale_for_frame_split() delivers
  ALL HOST TESTS PASSED          (exit 0, nothing skipped)
```

`GEM-FIRMWARE-latest.zip` was repacked in place with the two corrected files. Nothing else
in it changed — same 130 entries, the binaries untouched, since a batch file cannot alter
what was compiled.

### 12c. What was re-checked on the way through

| | result |
|---|---|
| all five zips open and pass `testzip()` | 127 / 13 / 130 / 5 / 8 entries, no corruption |
| the firmware suite, from the delivered zip, app beside it | **50 Python + every C test + 6 app-side, exit 0, 0 skipped** |
| the three STEP models against the live boards | all three SHA-256 **match** (§0) |
| the case STLs, measured out of `GEM_Cases.zip` | battery **209.40 × 67.10 × 18.92**, door 207.40 × 65.26 × 2.12, controller 78.70 × 57.20 × 10.76, door 77.10 × 55.26 × 2.02 — the battery case carries the 56 mm the 10 Ah pack needed (§9g) |
| the folder itself | the three working backups left over from today's edits deleted; no stray folders |


---

## 13. The lid was grown through one of its own features (2026-10-02, after §12)

§12 said the folder was complete. It was not. Asked to confirm the lid had been updated
along with the case, I measured it rather than trusting the file date, and it had been
grown **through a feature that was already there**.

### 13a. What was wrong

The lid has a **recessed panel** near its far end — 17.50 × 27.00 mm, where the plate is
**0.750 mm** thick instead of 1.200 mm, and which carries **no vent holes**. It is part of
the original design.

When the lid was stretched by 56 mm, the cut plane landed **inside that recess**. So the
recess was stretched along with everything else:

| | original | as it shipped | now |
|---|---|---|---|
| recessed panel, along the lid | **17.50 mm** | **73.50 mm** | **18.00 mm** |
| where | X 132.50…150.00 | X 132.50…206.00 | X 188.00…206.00 |
| plate thickness there | 0.750 mm | 0.750 mm | 0.750 mm |
| vent holes in it | none, by design | none — over 73.5 mm | none, by design |

17.50 + 56.00 = 73.50, exactly. A 56 mm stretch of the lid was left thinner than designed
and with no ventilation through it, directly over the cell.

### 13b. Why nothing caught it

Every check that had been run came back clean, **and every one of them was right**:

| check | said | why it could not see this |
|---|---|---|
| overall size | 207.398 × 65.264 × 2.125 | the ends were in the right place |
| seat in the case | X +2.003 / +0.000, Y +0.920 | the rim is untouched |
| watertight mesh | every edge shared by exactly 2 triangles | a stretched recess is perfectly closed |
| Fusion interference | 0 across all 5 bodies | nothing overlaps anything |
| §9g's vent-pitch scan | "one gap 12.75 mm instead of 6.25" | it measured spacing between slots, and saw only the edge of a 56 mm vent-free area |

None of those describe the **inside** of the part. The check that finds it is a profile
map: sample the **top surface height** on a grid and print the grid, rather than
summarising it.

### 13c. Two wrong readings of my own, worth recording

On the way to this I twice called it a **16 × 53 mm hole straight through the lid**. There
was never a hole. Both errors were in the measurement, not the part:

1. **A min/max summary read as a rectangle.** The scan collected the sample cells with no
   material and printed their minimum and maximum Y. Two open cells near Y = ±26 — ordinary
   vent slots — print as "open −26.36 … +26.14", which I read as a 53 mm-wide opening. It
   was two dots, not a band.
2. **A "wholly inside the window" triangle test.** Counting flat face triangles lying
   entirely inside the suspect window returned **0**, against 1048 elsewhere. That looked
   decisive. It was not: the recessed panel is a flat region tessellated as a few **large**
   triangles, every one of which crosses the window boundary and was therefore excluded.
   The containment rule silently deleted the evidence.

Both mistakes pointed the same way, which is what made them convincing. The thing that
settled it was the dullest possible test — **ask what is directly underneath one point**:

```
point (136.000, 0.137) on the lid that shipped:  2 triangles, Z = 15.998 and 16.750
```

Two surfaces, 0.75 mm apart. Material, not a hole — just thinner than it should be.

### 13d. The fix — re-grown, with the cut planes measured first

- The lid's vent slots sit on a ~3.1 mm pitch with **1.20 mm solid bands** between them,
  and the recess occupies X 132.50…150.00. A cut plane has to miss both.
- Cut at **X 63.40**, the centre of the solid band 62.80…64.00 — 0.60 mm of margin a side.
- Cut at **X 119.40**, inside the 9.40 mm plain run at 118.60…128.00, well clear of the
  recess, and **exactly 56.00 mm** from the first plane.
- LOW = original [0.100, 63.40] · MID = original [63.40, 119.40], 56.00 mm · HIGH =
  original [63.40, 151.50] moved **+55.998**, so the far end lands on 207.498, flush with
  the case — and the recess travels with it, intact.

### 13e. The proof, measured out of the delivered zip

| | result |
|---|---|
| the recessed panel | **18.00 mm again**, at X 188.00…206.00 — the original's 132.50…150.00 moved by 56 |
| ventilation | the slot field is continuous the whole length; no vent-free stretch |
| size | **207.398 × 65.260 × 2.120** — the same lid, to the micron |
| seat in the case | X +2.003 / +0.000 · Y +0.923 / +0.920 · Z +16.800 / +0.002 |
| watertight | yes — 39676 triangles, 59514 edges, every one shared by exactly 2 |
| **is it the original lid, just longer?** | 6624 ray probes against the original with the 56 mm shift applied: **6624 identical, 0 different** |
| `.3mf` vs `.stl` | same size, same 39676 triangles |
| the other 6 entries in the zip | byte-identical |

### 13f. The case was checked the same way and is sound

The case was grown by the same operation on the same day, so it was probed for the same
fault: 29 stations across the join region, 41 rays each, zero open cells, and its wall
vents were kept in phase deliberately (§9g). Both Controller parts have not been touched
since 2026-09-08.

**The rule this leaves behind: before stretching a part, list its features and their
extents, and put the cut plane in plain material. Then list them again afterwards and
check the inventory is unchanged.** A feature the cut passes through does not break
anything that a size, seat, watertightness or interference check can see — it just comes
out the wrong length.

---

## Where the working files are

`C:\temp\gem_v2\` — `step25_charge.py`, `step26_charge_thermal.py`, `step27_panel_link.py`
(the LED link's current and wire limits) and `step28_system_check.py` (the 18-pin, 8-chain and
32-command cross-check, run against the exported netlist).

`C:\temp\gem_checks\` — `chain_spice.py` (the whole-chain deck), `fd_prep.py` /
`fd_measure.py` / `fd_profile.py` / `panel_drop.py` / `bottleneck_ml.py` (copper
measurement), `power_trace.py` / `power_trace2.py` / `chain_trace.py` (netlist walks),
`var/chain_R.json` (every measured resistance), `sch/` (the three PDFs and XML netlists).
