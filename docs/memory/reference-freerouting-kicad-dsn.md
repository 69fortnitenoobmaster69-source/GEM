---
name: reference-freerouting-kicad-dsn
description: "Three ways the KiCad -> Freerouting handoff silently produces a wrong board, and the fix for each"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 17e9d8ef-96ee-41d3-8110-0bc3d878f154
  modified: 2026-09-06T05:28:37.157Z
---

Sep 6 2026, learned finishing the GEMv1 EXP3 controller. Freerouting *can*
finish a board KiCad's own tools and a hand-rolled maze router could not — but
only if the DSN is corrected first. All three of these fail silently.

**1. KiCad exports ALL FOUR copper layers as `(type signal)`.** Freerouting has
no way to know In1.Cu / In2.Cu are solid GND and +5V pours, so it routes signals
straight through them — 159 segments on this board. That is every clearance and
short error, *and* the reason the pours come back fragmented into unconnected
islands. Fix: rewrite those layers to `(type power)` in the DSN before running.
Verify afterwards by counting non-plane-net segments on In1/In2 and comparing
with the shipped board (this one: 14 vs the shipped 18 — I added none).

**2. Do NOT mark existing wiring `(type protect)`.** It seems right ("only add,
never rip up") and is actively harmful: protected wires stop counting as
*connections*, so Freerouting re-routes already-routed nets on top of
themselves. Identical result twice: 15 unrouted, 109 violations. Leave KiCad's
default `(type route)`.

**3. Stitch ground/power pins to their plane BEFORE routing.** This is the big
one. On a fine-pitch part the traces leaving neighbouring pins fence a GND pad
into a scrap of pour that reaches nothing, and by then there is no room for a
via and no clear run to one. Freeing space displaces traces that then cannot be
put back. Placing the stitching vias on the *placed, unrouted* board took
unconnected 22 -> 2 in one run. Same principle as fanning out before routing:
claim what must exist while the board is still empty.

`pcbnew.ExportSpecctraDSN(board, path)` / `ImportSpecctraSES(board, path)` are
callable directly, so none of this needs the MCP backend. After import, sanity
check the copper extent against the board size — a DSN/SES scale error shows up
instantly as copper off the board.

Freerouting's own "N unrouted / M violations" is NOT the answer; run kicad-cli
DRC. It reported 13 unrouted / 132 violations on the run that KiCad scored at 2
unconnected.

Related: [[reference-freerouting-traps]], [[reference-pcb-router-geometry-traps]],
[[project-gem-exp3-controller]].
