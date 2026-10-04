---
name: project-gemv1-rev2
description: "GEMv1 rev2 shipped Sep 20 2026 - pull-downs, inductor moves, charger deleted, 4-layer gerbers, J2 recess + JST LCSC fixed"
metadata: 
  node_type: memory
  type: project
  originSessionId: 1fb3d946-566d-441a-adc4-5213159b4d46
  modified: 2026-09-20T21:00:00.000Z
---

GEMv1 rev2 lives in `C:\KiCadProjects\GEM_rev2\1-controller-GEMv1`; originals in
TESTING9 untouched. Delivered by overwriting `Desktop\GEM-FAB-latest.zip` in
place - only the `1-GEMv1` folder changed, the battery pack and LED flex folders
are byte-identical (verified by md5).

**The three requested changes are done and verified.** Nine 10k 0402 pull-downs
R45-R53 on U5's eight LED data inputs plus the panel power-enable; L1 moved to
4.48 mm pad-to-pad from U2 on LX (was 29.31) and L2 to 2.12 mm from U4 on SW_3V3
(was 28.99); U3/R5/D2 (TP4056) deleted with J2 kept for data. **ERC 0.**

**The reported gerber bug is confirmed and fixed.** The rev1 zip genuinely had no
`In1_Cu` or `In2_Cu` while its gbrjob declared 4 layers. rev2 ships all four with
real content (F 24186 / In1 6280 / In2 8447 / B 8137 draw ops). Export names
every layer explicitly rather than trusting a default.

**USB pair rebuilt (Sep 20).** Was DM 81.94 mm / 7 vias and DP 101.51 mm / 8 vias,
uncoupled, 0.2 mm, routed ACROSS the In2.Cu +5V plane - 19.57 mm intra-pair skew,
15 vias. Now a coupled 0.27 mm / 0.22 mm pair on B.Cu over the In2.Cu plane:
DM 82.69 / DP 82.80, **0.12 mm skew**, 8 symmetric vias, 96.7 ohm differential
against the stackup now defined in the board (1.6 mm 4-layer, F->In1 0.2104 mm
prepreg, er 4.29). USB_DM/USB_DP are in the USB netclass at 0.27 mm.

What made it work, after five failed attempts: **route the corridor FIRST, then
place the transition vias on each conductor's own side of it.** Offsetting a
corridor +/-(W+S)/2 and placing vias by searching around the pads independently
puts a conductor on the side its partner's via is on whenever the via pair's axis
is not perpendicular to the corridor - at U1 the vias stack vertically while the
corridor arrives diagonally, and DM landed 0.09 mm from DP's via. Also required:
each via must clear the PARTNER's whole offset polyline (a corridor that turns
immediately makes "the side at corner 0" meaningless), and the pair must be
checked against ITSELF - two 0.5 mm vias at the 0.44 mm conductor pitch simply
overlap, so the ends have to fan out to >= 0.8 mm.

**Silkscreen fixed (Sep 20): 182 -> 0.** The cause was NOT placement density - it
was the LCSC/MPN fields added to the footprints, which land on F.SilkS visible
and get plotted as real silk text. Moved every non-Reference/Value field to F.Fab
and hidden, then re-placed six refdes. See [[reference-kicad-file-parsing]].

**J2 recess FIXED (Sep 20).** The recess was **0.870 mm**, not the 0.325 mm the
courtyard suggested - see [[reference-connector-mating-direction]]. J2 moved
+0.970 mm in y, so its body now **overhangs the Edge.Cuts centreline by
0.125 mm**. Everything of J2's nets inside its courtyard was translated rigidly
with it, which is what keeps the hand-built A6/A7 and B6/B7 flip-side jumpers
(they clear the pad band by tenths) from being turned inside out. 22 blockers
ripped, 4 nets re-routed. **USB pair survived: DM 83.657 / DP 83.775 mm,
0.118 mm skew, 8 symmetric vias.**

Two vias sat inside J2's NPTH posts after the move and my checker missed them -
it tested J2's pads against tracks but not against vias. Nothing on the whole
board sits below y 52.155, so the bottom 0.87 mm strip was empty; a board-edge
notch was the alternative and was rejected because a USB-C plug boot is up to
12.35 mm wide and would need the notch that wide, whereas a flush connector
needs nothing.

**JST LCSC FIXED (Sep 20).** C160407 = SM08B-SRSS-TB (8P), C160409 = SM10B (10P).
The board's J3/J4 use the 10-pad footprint - pad 10 carries DATA_A4/DATA_B4 - and
the panel's mating J1 orders C160409. Fitting the 8-pin part would have left two
LED data channels with no contact. Schematic now says C160409 /
SM10B-SRSS-TB(LF)(SN); **the BOM had to be regenerated for this.**

**Final board vs the previously delivered one** - better in every category, same
24 track_width advisories net-for-net:
unconnected 0 -> 0 - dangling tracks 5 -> **1** - dangling vias 2 -> **0** -
track_not_centered_on_via 2 -> **0** - zero clearance/short/hole/silk. ERC 0,
parity 30 (rev1 baseline 32).

**Dangling cleared to ZERO and a real defect found underneath it (Sep 20).** The
owner pushed on the contradiction - "if removing a loose end breaks something,
it is not a loose end" - and they were right. The last one survived because my
tools matched the DRC item by POSITION only and two +3V3 tracks share an anchor,
so the "removing it breaks connectivity" evidence was measured on the wrong
track. It was a spur; deleting it was correct.

Chasing that found a **0.116 mm copper neck carrying LED_D8 on its own**, below
JLCPCB's 0.127 mm limit, invisible to DRC because `min_connection_width`
defaults to 0. The .kicad_dru now carries a connection_width rule, which
immediately found a second one (an 8-segment router staircase into R22.2, now a
single straight trace). See [[reference-kicad-thin-copper-necks]].

Final DRC: **unconnected 0, dangling 0, via_dangling 0, not_centered 0,
connection_width 0, clearance 0, shorts 0, silk 0** - the only remaining entries
are the 24 track_width fanout advisories from my own netclass-width rule. ERC 0.

**PARITY CLEARED 30 -> 2 (Sep 20).** Three classes: 11 footprints stored on the
board WITHOUT their library prefix ("R_0402_1005Metric" vs the symbol's
"Resistor_SMD:R_0402_1005Metric"), 17 fields the symbol had and the footprint
did not (MPN, Sim.*), and 2 footprint-filter hints. `fix_parity.py` copies the
symbol's Footprint field onto the board FPID and syncs the fields.

**Any field added to a footprint defaults to F.SilkS and VISIBLE** - that is what
put 182 silk violations on this board once. The script forces every added field
to F.Fab hidden; silk stayed at 0.

**PARITY IS NOW 0.** The last 2 were footprint-filter hints on stock symbols.
Three places you could change a filter, and only one is right:
- the schematic's CACHED copy -> cache now differs from the library ->
  2 `ERCE_LIB_SYMBOL_MISMATCH`. Wrong.
- the stock KiCad library itself -> overwritten on the next update. Worse.
- **a fork in the project's own `gem_lib`** -> cache matches its library AND
  the filter matches the footprint. Right.

`fork_symbols.py` copies the cached definition into gem_lib, fixes the filter
there, and repoints the instance: `Device:Polyfuse` -> `gem_lib:Polyfuse_PPTC_2920`,
`Connector:Conn_01x02_Pin` -> `gem_lib:Conn_XT30_1x02`. **Sub-symbols are named
`<Parent>_0_1` / `<Parent>_1_1` - rename those with the parent or the symbol
loses its pins and graphics.** Result: ERC 0, parity 0, F1/J1 nets unchanged.

**TWO OF MY OWN MEASUREMENT BUGS, both found late:**
- **ERC JSON nests violations under `sheets[].violations`, not at the top
  level.** Reading `erc['violations']` returns [] on a report with plenty. Every
  "ERC 0" I quoted came from that key - they happened to be right because the
  CLI's own "Found N violations" line said 0, but the parser was worthless.
  **Trust the CLI line, or walk sheets[].**
- **Testing "which layer references this trace" by iterating zones and
  `break`ing on the first hit attributes points to whichever layer comes first
  in the list.** In1 preceded In2, so I reported 18.5% In2 / 63% In1 when the
  truth is **65.5% In2 / 15.9% In1 / 18.5% none**. Test each layer
  independently.

**Still open, carried deliberately:**
- **MH1 needs a NYLON screw** - it is 1.65 mm from U1's antenna keepout, far
  inside Espressif's 15 mm rule. Nothing electrical flags this.
- `run_dfm` reports 6 annular_ring 0.000 - all NPTH (J2's 2 posts, MH1-MH4).
  NPTH has no annular ring; tool false positive, unchanged from before.

Schematic parity is **30, below the rev1 baseline of 32** - the rest is inherited
(R37-R44 footprint prefix, Sim.Library fields, JST/fuse/XT30 filters). I added
the missing LCSC to R37-R44 as well as the new R45-R53.

Working scripts are in `C:\temp\gem_checks` - see [[reference-freerouting-traps]]
for the re-route recipe and [[reference-pcb-router-geometry-traps]] for the
checker bugs that cost the most time here.
