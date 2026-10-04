---
name: reference-freerouting-traps
description: "Freerouting failure modes that cost hours on GEMv1 — silent no-ops, the 10x SES unit gap, and what actually controls inner-layer usage"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 856dd879-5a4b-4102-aab5-c77236bdc770
  modified: 2026-08-17T04:24:57.724Z
---

Freerouting v2.3.0, `C:\Users\...\.kicad-mcp\freerouting.jar`, Java 25 at
`C:\Program Files\Eclipse Adoptium\jre-25.0.4.7-hotspot`. Needs
`-Djdk.net.unixdomain.tmpdir=C:\Temp` and `-mt 1`.

**`-mp 100` is what fills the inner layers.** Inner-layer routing happens in the
LATER passes — the early ones do short outer-layer pin escapes. A run that stops
early looks exactly like "the inner layers are dead". Measured on GEMv1: an old
route gave F.Cu 52% / In1 2% / **In2 0.0%, not one segment** / B.Cu 45%, i.e. a
4-layer board routed as 2, with both live layers horizontal-dominant (83% / 62%)
so B.Cu competed with F.Cu instead of providing crossing capacity. A re-route at
`-mp 100 -mt 1` gave F.Cu 25.4 / In1 33.4 / **In2 34.4** / B.Cu 6.7.

**The "dedicated power plane" message is NOISE, not a cause.** Freerouting logs
`Layer 'In1.Cu' has been automatically configured as a dedicated power plane
because it contains a large conduction area covering >50% of the board` — and
then routes on that layer anyway. Confirmed twice: a board with both messages
still put 29% and 28% of its track length on those layers, and a control run
with pours present tracked a pours-stripped run almost exactly (953.03 vs 956.73
score, 4 vs 3 unrouted, same 38 violations). I wrongly concluded it was the root
cause and stripped the pours for nothing. The >50% figure appears to be computed
on the zone OUTLINE (drawn 1 mm outside the board, so effectively always 100%),
not filled area — a zone at 44.9% filled still triggered it. It also never fires
for outer layers.

**`(autoroute_settings ... (layer_rule ...))` inside `(structure ...)` silently
does nothing on this build.** Parens balance, no error, exit code 0 — and it
parses the DSN into a nearly empty board and "routes" it in 11 seconds to a 0 KB
session file. The tell is a log line saying it started with ~2 unrouted nets
where a real run says 76-135. Do not set preferred directions this way.

**DSN and SES DO NOT USE THE SAME UNITS.** Both declare `(resolution um 10)`.
KiCad's DSN exporter writes plain MICROMETRES (66 mm board = 66000, 1.20 mm
track = 1200). Freerouting's SES writes TENTHS of a micrometre (660000, 12000).
Ten times. Importing with the DSN's scale put a 66 mm board's copper at 570 mm;
the only symptom was 154 `track_dangling` + 4 `via_dangling`, and the widths
looked plausible because they scaled too. Calibrate from the session's own
`(place REF x y)` records against actual footprint positions and assert it.

**Grep the log for "dedicated power plane" and the unrouted-item count AS SOON
AS THE RUN STARTS.** Those lines print once at load. Capturing stdout with
subprocess `capture_output` hides them until the run ends — one agent lost 20
minutes mid-route that way. A 90-second `-mp 1` probe answers it.

**If you drop a net from the DSN you must also delete its `(plane ...)`
declarations.** KiCad exports every pour as `(plane GND (polygon F.Cu ...))`.
Leaving four planes referring to a removed net ran 705 seconds and died with a
NullPointerException, producing a worse board than not dropping it at all.

MCP `import_ses` needs `open_project` immediately before it or it writes a stale
cached board. `pcbnew.ImportSpecctraSES` returns True and writes nothing.

**RE-ROUTING AN ALREADY-ROUTED BOARD: BOTH OBVIOUS STRATEGIES LOSE.** GEMv1 rev2
(2026-09-19), 3 parts moved + 9 added into a routed 4-layer board, 46 connections
needing work:

- `includeWiring:false` (strip, the documented practice) routed well — **1 unrouted,
  25 violations** — but **deleted all 144 GND stitching vias**. GND/+5V export as
  `(plane ...)` so they are excluded from routing, and nothing ever re-makes the vias
  that tie pads and zones through the stack. Result: F.Cu / B.Cu / In1.Cu GND became
  three disconnected islands, **68 unconnected**, and Freerouting routed signals
  *through* In1.Cu so the GND plane fell from **3107.6 to 2069.9 mm²**.
- Keeping the wiring (`ExportSpecctraDSN` unmodified, `-mp 12`) was far worse:
  started at 49 unrouted, finished **30 unrouted and 185 violations**. It rips up
  good copper, exactly as the incremental warning says.

**What worked instead: a surgical cut.** Delete only foreign copper colliding with
the moved/added parts, leave everything else. 71 items, of which only 5 were GND
vias (139 survived, In1.Cu plane stayed 3107.6 mm²), and shorts went 48 -> 0.
**Compare nets PER PAD, not per part** — a first pass that skipped a net if any pad
of the part used it left VBAT tracks crossing L1's LX pad; per-pad comparison caught
14 more items.

**The #E fix is a `.kicad_dru` file, not a netclass.** Netclass `track_width` is only
the width the router *uses*; the only width KiCad *enforces* is board-wide
`min_track_width` (0.15 mm here), which is why a 1.2 mm Power trunk necked to
0.5608 mm passed DRC silently on rev1. Adding
`(rule "..." (condition "A.NetClass == 'Power'") (constraint track_width (min 1.15mm)))`
turned that into 95 hard violations immediately — including the 6 segments at
0.5608 mm and 4 at 0.6010 mm. Expect it to also fire on legitimate <1.5 mm pad
fanout and cap stubs; split them with the #E distance-to-nearest-pad test.

The MCP kicad-mixelpixx Python backend dies on long sessions ("Python process for
KiCAD scripting is not running") and does not recover without a client restart.
`pcbnew.ExportSpecctraDSN(board, path)` works as a direct replacement; it needs the
output directory to already exist or it reports success and writes nothing.

Related: [[project-gemv1-70x47-shipped]], [[reference-kicad-file-parsing]]

## The full-reroute recipe that finally worked (GEMv1 rev2, Sep 2026)

Incremental rip-up on a congested board DIVERGES - every pass closed ~10 nets and
broke ~14, from 45 unconnected up to 59, and again 8 -> 29. Freerouting's global
rip-up went 84 unrouted -> 1 in about five minutes. Stop hand-routing and let it
re-route everything; the reason earlier attempts failed is fixable:

1. `pcbnew.ExportSpecctraDSN(board, path)`, then STRIP the `(wiring ...)` block.
2. Freeroute `-mt 1 -mp 100`.
3. `pcbnew.ImportSpecctraSES(BOARD*, path)` - it takes a **loaded board object**,
   not a path, as argument 1. Passing a path raises a TypeError that is easy to
   swallow and then the board is simply unchanged while everything downstream
   still "succeeds". Assert the import by counting copper endpoints that land
   outside the board outline.
4. Refill zones. **Do this after every routing change** - stale fills produce
   phantom clearance and hole_clearance violations against the zone (125 + 35 in
   one run) that all vanish on refill.
5. **Restore the GND stitching vias.** A full re-route drops all of them because
   planes are excluded from routing, and that alone was 76 unconnected.
6. Stitch the planes properly: label islands PER LAYER, union them through
   existing vias and TH pads, then via each orphan group to the main body where
   they overlap. +5V was in 38 pieces with only 2 inter-layer ties, leaving a
   464 mm2 and a 193 mm2 chunk of plane floating - pre-existing, invisible
   without this analysis.

**The single biggest win was ZONE CLEARANCE, not routing.** The zones were set to
0.500 mm, so the pour was held that far off every track and could not reach into
tight areas at all - that is what strands IC ground pins after a re-route.
0.25 mm took unconnected from 31 to 17 in one step. Do not go tighter reflexively:
0.20 and 0.18 both measured WORSE (19), because a tighter fill creates more
separate fragments. Sweep it and measure.

**Freerouting artefacts to clean up afterwards:** it ignores FOOTPRINT-level rule
areas (it put 2 vias inside the ESP32 antenna keepout and 1 over the board edge),
and it leaves zero-length tracks - 11 of them - which show up later as
`tracks_crossing` against whatever they sit on.

**Verifying against a board you intend to modify is a shorting bug.** A monotone
"never rip anything" mode that still computes a rip set and verifies against the
board-minus-rips, while never actually deleting them, produced 3 real shorts. If
nothing will be deleted, the rip set must be empty.

**Never leave two routers running.** Stopping the harness task did not kill the
shell, and two passes wrote the same .kicad_pcb concurrently. Check for stray
processes by command line, and rebuild from a snapshot deterministically.
