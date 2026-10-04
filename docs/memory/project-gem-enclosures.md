---
name: project-gem-enclosures
description: GEMv1 and GEMPack1 3D-printed enclosures - built Aug 29 2026, geometry decisions and the two board defects they exposed
metadata:
  type: project
---

Two SLA enclosures built in Fusion via scripted geometry, exported to `Desktop\GEM-case\`.
Plan: `~/.claude/plans/c-users-libano-perez-nicolas-desktop-ge-rosy-kettle.md`

- **GEMv1 case** 75.00 x 54.40 x 15.31 mm, ~23 g. Door slides along X, rails on the +/-Y walls.
- **GEMPack1 case** 163.70 x 89.00 x 22.00 mm, ~51 g. Board bay + open cradle for a 138x47x48 mm
  hard-case 4S pack. Door slides along Y, rails on +/-X. Cradle shifted to X>=15 so it does not
  bury the USB-C; the XT30 cutout opens into the cradle so the pack lead plugs in internally.

**Geometry rules that were derived, not assumed** (re-derive if the boards change):
- Rail wall bosses must thicken **outward**. At 3.2 mm inward they overlap the ESP32-S3-WROOM-1
  module by 0.15 mm and clash with the XT30.
- Slide axis must be chosen so no rail groove sits on a wall carrying a tall connector (cutouts need
  3 mm to the groove). That is what forces X on GEMv1 and Y on GEMPack1.
- M2.5 **nut traps do not fit** - at GEMv1 hole (2.90,-44.10) only 0.43 mm remains to the cavity wall.
  Thread-forming screws into printed pilots instead. Heat-set brass inserts are impossible anyway:
  cured resin is a thermoset and scorches rather than reflowing.
- Latch retention face is **90 deg, not 75** - release is by depressing the hook through a 3.0 mm
  hole, never by pulling, so vertical is strictly more secure.

**Two board defects the case work exposed** (see [[project-gem-connector-fixes-aug23]]):
- GEMv1 USB-C is still **recessed 1.10 mm** inside the board edge as of the Aug 28 export. The PCB
  itself blocks the plug overmould, so no case geometry fixes it. GEMPack1 got the fix (overhangs 1.05).
- GEMv1 mounting hole (2.10,-8.20) is **3.45 mm** from the ESP32-S3 module, inside Espressif's 15 mm
  metal keep-out. That position needs a **nylon** screw. Nothing electrical will flag this.

**Where the cases actually live (cost an hour to learn).** Both enclosures are **unsaved
`Untitled` documents** in Fusion - the owner calls them "untitled 4" (GEMv1 controller) and
"untitled 5" (battery). They are NOT in the data panel, so `document search` and
`dataFile` walks will never find them; enumerate `app.documents` instead. The saved
`GEMPack1_Case` f3d in "New Project" is a **different, abandoned open-tray design**
(197.4 x 53 x 18, two-pack cradle) - editing it is editing the wrong thing. The tell is
that its body does not match the shipped STL. Always cross-check a Fusion body's bbox
against the STL in `Desktop\GEM_Cases.zip` before assuming a document is the source.
Parametric f3d snapshots of both now sit in `Desktop\GEM-caseackup\`.

**Battery case rebuilt for ONE 1260100 cell (Aug 30 2026).** Was 184.60 x 94.80 x 29.02 for
two 2S 7200 mAh packs; now **153.40 x 67.10 x 18.92** for a single LiPol `1260100`
(3.7 V 10000 mAh, 37 Wh) whose datasheet max envelope is **102.0 x 60.5 x 12.3 mm**. The
old case width was set by the two packs, not by the 48 x 30 mm board, so all three
dimensions shrank. Every clearance from the two-pack design was preserved exactly: 3.50 mm
to the stop rib, 1.50 mm to the end wall, 1.50 mm each side, 2.50 mm headroom. The
lengthwise `pack_divider` is gone - but it **owns `BatteryCase_Body`**, so suppressing it
orphans every downstream body reference; instead bury it in the solid floor (z 0 -> 1.2) so
its Join contributes nothing. Board bay, connector cutouts, bosses, rails, hooks, latches
and vent style are untouched; vent grids keep their hole size, pitch and phase and are
simply trimmed to the smaller shell.

**Pre-existing defects found while resizing, NOT introduced by it** (verified against the
untouched backup):
- Five features have always been unhealthy - `Extrude22`, `Extrude24`, `Extrude25`,
  `Group1`, `Extrude30` - leftovers of an orphaned first door set that also strands two
  stray hook bodies (`Body5`, `Body6`). The shipped STL was built with them.
- **The side vents do not ventilate.** They are a `SymmetricExtentDefinition` of 1.5 mm on
  a mid-wall plane through an **1.8 mm** wall, so they stop 0.15 mm short of both faces -
  sealed internal voids, not holes. In the original: cut 45.75..47.25 in a 45.60..47.40
  wall. For SLA this also traps uncured resin. One-line fix if wanted: raise that symmetric
  distance above 1.8 (e.g. 2.4). Left as-is because the owner scoped the job to size only.

Nothing has been printed. The rail+latch coupon (4 clearances, dots 1-4 = 0.08/0.12/0.16/0.20 mm)
must be pulled first - SLA sliding clearance is printer-specific. Pack retention in the cradle is
still deferred at the owner's request.

## Controller case expanded for the 76x53 board (2026-09-08)

The EXP3 controller grew **70x47 -> 76x53**, all of it on the RIGHT and BOTTOM edges.
The old case was 72.70 x 51.20 outside - the new board was larger than the whole case.

**Expanded by split-and-shift on the mesh, NOT by scaling.** Scaling 76/70 would have
thickened every wall 8.6 %, fattened the posts and distorted the openings. Instead: pick a
plane, move everything beyond it by 6.000 mm, and only the triangles straddling the plane
stretch. Planes chosen to clear the posts - case X=63.0 (posts span 64.6-69.6),
case Y=-40.0 (posts span -46.6 to -41.6), door X=63.0 and door Y=-70.2 (the door is laid
out 61 mm below the case in the same file and needs its OWN plane).

Result: case **78.70 x 57.20**, door **77.10 x 55.26**, height UNCHANGED at 10.76 / 2.02.
Triangle counts identical to the originals - nothing added or lost, only moved. Scripts:
`TESTING9/cases/expand_controller.py` and `pack_cases.py`.

**Case coords relate to board coords as X_case = X_board, Y_case = -Y_board** - confirmed
against all four posts. The case already carried a constant ~0.150 mm X offset from the
board's hole centres (old board MH2 67.100 vs case post 66.950); the expand preserved it
exactly and introduced no new error.

**STILL WRONG after the expand: the two right-wall FPC openings.** J3/J4 went 8-pin to
10-pin AND moved in Y (old J3 y 19.13-30.23, J4 30.48-41.58; new J3 4.58-18.43, J4
19.57-33.42). A pure shift puts them ~17 mm out in Y and 0.6 mm off in width. They need
re-cutting. XT30 (left, unmoved), USB-C (bottom, +6 Y) and all four posts ARE correct.

**Battery case needs nothing** - that board is still exactly 48 x 30.

Traps hit: Fusion's `exportManager` silently writes ZERO-BYTE files for MeshBody geometry
and returns success, so the 3MF was hand-built in Python and verified by reading it back
into Fusion. `MeshBody.isVisible` has no setter - use `isLightBulbOn`.

**PORT SLOTS RE-CUT TO PHONE-CASE FIT (2026-10-02).** Owner: the green board was
showing through both slots; wanted them "barely bigger than the ports, less than
a millimetre". Done on the mesh case in the active Untitled doc.

**The board sits with its PCB TOP at z = 3.640 mm** (GEMPack1_PCB 30 x 48 x 1.440,
bottom z 2.200). **That is the number that matters** - any slot floor below it
shows the laminate edge. Both slots were cut far below it.

| | silhouette at the wall | before | after | floor vs PCB top |
|---|---|---|---|---|
| J1 USB-C | 8.940 x 3.200 (r~1.0) | 9.707 x 4.875, floor 2.520 | **9.427 x 3.525, floor 3.720** | was -1.12, now **+0.08** |
| J2 XT30 | 8.376 x 3.376 | 14.030 x 8.125, floor 1.217 | **8.817 x 3.833, floor 4.550** | was -2.42, now **+0.91** |

Clearance now **0.17-0.24 mm per side**, all under the 1 mm asked for.

**Identify the connectors from the BOARD FILE, not the Fusion body names.** The
STEP imports as `SOLID:1`, `CONN-SMD_2060-452`, `USB-C_...`. From GEMPack1.kicad_pcb:
**J1 = USB-C charge in, J2 = XT30 TO CONTROLLER (that is `SOLID:1`), J3 = the WAGO
2060 CELL connector.** J3 correctly has NO external slot - it opens into the
battery cradle, which is why the region x 10-34 / y -33..-20 has only floor at
z<=1.2. Do not "fix" that.

**The XT30 sizing question that nearly went wrong:** I first sized its slot to pass
the MALE plug (imported CONN-TH_XT30PW-M.step, section perpendicular to mating =
**8.900 x 5.000 mm**) because a plug that cannot enter is the classic defect.
Owner corrected it: **the XT30 uses BARE WIRES, nothing mates through the wall**,
so the slot is sized to the port itself. Ask before assuming a port is a mating
port.

**Method (mesh case, no parametric original):** measure wall faces (outer x
-1.902, inner x -0.302, so 1.600 mm wall) -> build plug + cutter STLs in Python
-> `meshBodies.add(path, MillimeterMeshUnit, None)` (design is DIRECT, so no
baseFeature) -> `meshCombineFeatures` Join with Enhanced algorithm -> stitch ->
Cut -> stitch. ~90 s total. Result 93,962 tris, volume 31,973 -> **32,133.8 mm3**
(+160.8 of added plug material), bbox unchanged 209.401 x 67.103 x 18.922,
**watertight 0 defects**.

**VERIFICATION TRAP - two of my own checks were wrong before one was right:**
1. Measuring "the opening" by collecting mesh NODES on the wall plane reads the
   PLUG SEAM after a join, not the hole - it reported the plug outline verbatim.
2. Point-in-triangle against triangles at exactly x = -1.902 under-selects,
   because stitching leaves the wall face slightly non-planar (nodes at -1.901,
   -1.898, -1.878...). It reported the whole sample window as open.
   **Only RAY CASTING through the wall band x[-1.95,-0.25] gives the true
   aperture**, and it must be run on the EXPORTED FILE. Offset the grid
   (+0.137, +0.211) so samples never land on shared edges.

Backup of the pre-edit mesh: scratchpad `tools\BACKUP_case_before.stl` (91,710
tris). The Battery Door was not touched - it carries no ports.
