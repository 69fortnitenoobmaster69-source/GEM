---
name: project-gem-connector-fixes-aug23
description: Owner-caught connector defects fixed in the three GEM board projects on 2026-08-23; zips NOT regenerated yet
metadata:
  type: project
---

Owner eyeballed the three boards in KiCad 3D (2026-08-23) and caught real defects. The
delivery zip Downloads\GEM-jlcpcb-3-boards.zip WAS regenerated same day on owner's order:
fresh gerbers+drill for controller and panel (kicad-cli, explicit layers; controller =
protel ext, panel = .gbr ext + Stiffener=User.1 + drill maps), CPL J1 rows patched
(controller: 13.0000,-32.4000,top,90 / panel: rot 90 bottom), BOMs and the whole battery
folder carried byte-identical; drill-diff audit accounted for EVERY hole change (ctrl
339->336 PTH, panel 1575 unchanged). Backup: .bak-before-connector-fixes. Backups: GEMv1.kicad_pcb.pre_xt30fix, GEMPack1...pre_usbfix,
LEDsFlexV4...pre_modelfix.

**Controller (GEMv1_c74_status): XT30 was BACKWARDS at copper level** - J1 at (3,37.51)
rot -90 had the mating face pointing INTO the board (memory [[reference-connector-mating-direction]]
strikes again). Fixed: J1 -> (13, 32.4) rot 90, mouth out the left edge, 0.7mm overhang.
Rerouted VBAT_RAW (trunk trimmed to x13 + 1.2mm stub), LED_PWR_EN (around via at 15.05,34.94),
USB_DP (corridor y30.15 with vertical x15.65 threading between the LPE via and the
IMU_INT1 via - 1.08mm channel), IMU_SCL (via moved 11.15,32.1 -> 10.6,31.6), +3V3
(diagonal rerouted south of pad2, necked to 0.4 at the 2.168mm pinch), 2 orphaned GND
stitch vias deleted. Final: 0 DRC, 0 unconnected.

**USB-C 3D models on controller AND battery: offset (0,-0.8,0)** - computed exactly, not
iterated: F.Fab body y -3.65..+3.65 vs WRL bbox y -5.05..+2.85 (KiCad wrl = 0.1 inch
units, x2.54); with rotate z180 the mouth lands 0.8mm short of the fab front; offset y
sign: POSITIVE offset pushes the model BACKWARD (local -y). Battery had +1.575 (the
"pushed back" the owner saw); both now -0.8. Model now seats on pads, battery mouth
overhangs its edge 1.3mm (reference-correct).

**CLOSED-AS-ACCEPTED: controller USB-C FOOTPRINT sits ~0.8mm recessed** - owner decided
2026-08-23 NOT to fix ("too many wires to refix"); ships as-is. (fab front 46.155 vs edge 47;
battery board same footprint overhangs 1.3mm). A full fix = move J2 +2.1mm and reroute
MIC_DATA + fanouts underneath - first attempt made 71 violations and was fully reverted;
needs a careful pass WITH owner go-ahead. Most USB cables mate with 0.8mm recess; chunky
overmolds may not click.

**Panel (LEDsFlexV4_j1back): J1 SM08B flipped 180** (rot -90 -> +90) - model and pads
AGREED with each other (leads on pads, measured); the whole connector faced inboard and
the owner ordered the mouth toward the tab edge. Signal pads now x -6.06 (inboard leads),
mouth outboard. Rerouted DATA1/DATA2 (new vias -4.5,44.45 / -3.4,47.45 - the old vias sat
exactly where flipped pads land), rebuilt the 5 GND feeds (tab's B pour is +5V; GND rides
F pour through 5 edge vias, now tied by a vertical at x -11.24). 0 unconnected; one
cosmetic isolated-copper sliver at (89.6,89.6) from refill (flex zones keep islands).

**Tooling traps burned this session:** mixelpixx delete_trace with net+layer+position
BULK-DELETES the whole net on that layer (position ignored) - delete by UUID or edit the
file; MCP mutations auto-save to disk even when the reply says saved:false, and every
save afterward claims "disk changed externally" (the open KiCad GUI touches the project)
- force save_board is the pattern; run_drc times out via MCP on the 784-LED panel - use
kicad-cli pcb drc directly (but run it IN the project dir or severity overrides are lost);
3D model alignment is computable: parse F.Fab extent + WRL point arrays (x2.54), never
iterate renders blind.

**JLCPCB order round (owner uploading, same day):** the controller CPL in the zip was RAW
KiCad anchor+angle - JLC places by ITS OWN EasyEDA footprint origin/zero, so the order
preview showed U1/J1/J2/U3/U5/U6/Q1(+invisible D2,Q2,U4,MK1) rotated/shifted. Fixed by
running the controller through the pack_cpl pad-fit pipeline (ctrl_cpl.py in
GEMv1_workfiles; fetched 16 vendor footprints into _pk via `python -m easyeda2kicad
--full --lcsc_id=Cxxx --output _pk/Cxxx/lib`). Four parts needed manual pad-table fits
(ctrl_cpl_diag.py): ganged-pad SOP-8 Q1 and EP packages defeat cpl_fit's kind-matching -
Q1 270, U1 rot 0 but origin (14.545,-16.930) CPL (vendor origin 3.63mm from ours), U3 270,
U2 VERIFIED UNCHANGED (JLC VQFN-20 == KiCad; their preview 3D art is just wrong - trust
DFM Analysis, not the order preview). Pattern: KiCad pin1-top-left vs EasyEDA
pin1-bottom-left = +270 on most SOIC/SOP/SOT parts. BOM: JLC flags two lines matching one
LCSC - merged 100k(R7,R14,R16,R18) and RESET/BOOT(SW1,SW2). Standard-Only $74: NO
alternatives exist - every mic/ESP32-module/IMU in the whole catalog is Extended tier;
the ESP32 alone forces Standard assembly, fee is threshold not per-part. Deliverable:
Downloads\GEM-controller-small-v2.zip (v2.1: merged BOM + fitted CPL + same gerbers);
owner keeps moving delivered zips OUT of Downloads - rebuild from scratchpad copies.

**Panel + battery CPL sweep (owner ordered it):** battery CPL verified byte-identical to a
fresh pack_cpl run - it was always fitted. Panel: all 784 TZ-H1010-RGB LEDs verified
matching JLC's footprint exactly (kicad rot == jlc rot both groups, worst 0.12mm - the
footprint originally CAME from easyeda2kicad); the ONE change was bottom-side J1: mirrored
fit (Rot(Mirror_x(vendor))+T = ours, top-view coords per JLC "looking through the board")
gives rot 270 (raw kicad said 90; bottom = negate). Bottom-rotation convention is genuinely
under-documented (JLC help silent, Bouni/kicad-jlcpcb-tools issue #636 open) - the
panel_cpl.py derivation stands, but EYEBALL J1 in the order preview when uploading the
panel: mouth must face the tab edge; if mirrored-wrong it is one number (90<->270).
Scripts: panel_cpl.py + ctrl_cpl.py + ctrl_cpl_diag.py in GEMv1_workfiles. The live order
zip lives on the DESKTOP now (Desktop\GEM-jlcpcb-3-boards.zip, backup .bak-before-cpl-fit).

**BLOCKER FOUND 2026-08-25 - GEMPack1 protection FET gates are TRANSPOSED (do not fabricate):**
Q1/Q3 (FS8205A, LCSC C908265) have pad6/G1 = OC_G and pad4/G2 = OD_G; they must be the
other way round. Proven THREE independent ways: (1) body-diode conduction - the FET whose
source is BATN (cell-) is the DISCHARGE fet and needs DOUT, the FET whose source is GND
(pack-) is the CHARGE fet and needs COUT; (2) FUXINSEMI FS8205A datasheet Ver2.1 rendered
from the PDF the project's own symbol cites - marking diagram gives 1=S1 2=D1/D2 3=S2
4=G2 5=D1/D2 6=G1, matching gempack.kicad_sym exactly, so the SYMBOL is right and the
NETLIST is wrong; (3) DW01-A datasheet (FINE MADE, superchip.cn v1.3) pin-2 VM description:
"VM connects through a ~1K resistor to the SOURCE of the external CHARGE-control NMOS" -
our VM_P goes via R7 1k to GND, so the GND-side FET is the charge FET and needs COUT, but
it has OD_G. Effect: board works NORMALLY day-to-day (both FETs on); over-charge,
over-discharge AND short-circuit protection are all defeated because in each case the
still-conducting FET's body diode is forward-biased for the current being blocked.
Over-charge continuation on a 10 Ah LiPo = fire risk. Fix = swap OD_G/OC_G on pads 4 and 6
of BOTH Q1 and Q3 (or equivalently at U2 pins 1/3); the two traces must cross, so it needs
a real re-route, not a net rename. ALSO: GEMPack1 has 32 holes at 0.25mm so its JLC
"Min via hole size" must be 0.25mm/(0.35/0.4mm), not 0.3mm.

**Controller via-tier experiment (2026-08-25, negative result):** enlarging all 42 sub-0.3mm
holes to 0.3mm to reach the cheap tier produces 19 DRC errors (12 clearance + 7 hole-to-hole)
because the board is 94% occupied; at 0.25mm with grown pads 9 clearance errors remain, and
with original pads the annular ring falls to 0.11mm (JLC min ~0.13mm). Conclusion: the
controller genuinely needs the 0.2mm tier (+$35). Do not retry without a full re-route.
