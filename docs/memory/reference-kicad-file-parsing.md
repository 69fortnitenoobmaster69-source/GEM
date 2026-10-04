---
name: reference-kicad-file-parsing
description: "Seven .kicad_pcb parsing gotchas that fail silently — F.CrtYd, (net \"NAME\"), footprint zones, and three that produce confidently WRONG geometry: vias hidden as pads, layer-blind clearance, roundrect-as-rect"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 9f4ef212-1d81-4f8e-be20-b49b74200476
  modified: 2026-10-02T21:51:33.866Z
---

When hand-parsing a `.kicad_pcb` with a sexp reader (faster than round-tripping big queries
through MCP), two things fail **silently as zeros** rather than as errors:

1. **The courtyard layer is `F.CrtYd` / `B.CrtYd`, not `F.Courtyard`.** Matching the long name
   makes every footprint's courtyard come back empty. If the code then falls back to pad extents,
   it keeps running and produces plausible-but-wrong areas — on GEMv1 that silently dropped the
   ESP32's 48 × 21 antenna keep-out and understated the minimum board size by ~2×.
   (The MCP's `get_component_geometry` reports `courtyard_bbox` correctly — cross-check against it.)

2. **KiCad 10 (`(version 20260206)`, `generator_version "10.0"`) writes `(net "NAME")` on
   segments and pads** — the net *name* directly, not an integer netcode indexed into top-level
   `(net N "name")` declarations. Code written for KiCad 7/8 builds an empty netcode→name map,
   so every net-filtered total comes out 0.00 with no exception raised.

3. **A footprint can carry its own zones, and `board.Zones()` does not list them.** The
   ESP32-S3-WROOM-1's antenna keep-out is a rule area *inside* the footprint, reachable only via
   `footprint.Zones()`. Every survey written against `board.Zones()` reported "keep-out rules on
   the board: none" for the whole job while a 48 × 21 mm exclusion sat there.

4. **`pcbnew.FootprintSave()` silently DROPS footprint zones.** Saving a board footprint into a
   `.pretty` writes everything except its rule areas, so the saved copy differs from the board and
   `lib_footprint_mismatch` can never be cleared that way. Worse, the library then holds a WROOM-1
   with no antenna exclusion — a trap for whoever places it next. Related: `FootprintLoad()` +
   `SetPosition()` double-offsets a footprint zone by the position vector, silently moving the
   keep-out (44 mm, on GEMv1). Verify a footprint's zone bbox after any library round-trip.

5. **Thermal vias are often declared as footprint PADS, not `(via ...)` elements.** A
   PowerPAD footprint puts them in as `(pad "21" thru_hole circle ... (layers "*.Cu"))` on the
   pad's own net. Counting `(via ` returns **zero** and reads as "this thermal pad has no vias" —
   a confident, actionable, wrong conclusion. On GEMv1 that made me plan to add six vias to U2
   that were already there, correctly, to TI SLOA120 spec. **Count drilled pads too**, and note
   the giveaway: `size == drill` means `np_thru_hole` (non-plated, no annular ring).

6. **Comparing copper without checking layers invents shorts.** A clearance checker that
   compares every object to every other reported a 0.003 mm gap between OD_G and OC_G on a board
   passing DRC at 0 — they simply cross on opposite sides. **A board that passes DRC cannot
   contain a short, so a checker that finds one is broken.** Segments carry `(layer "F.Cu")`;
   pads carry `(layers "F.Cu" "F.Mask")` or `*.Cu` for through-hole.

7. **Modelling a roundrect pad as a plain rectangle understates clearance** by up to
   `r(sqrt2 - 1)` at the corners. At `roundrect_rratio 0.25` on a 0.6 mm pad that is 0.062 mm —
   enough to turn a compliant 0.226 mm gap into a fake 0.164 mm violation and abort a valid edit.
   Use the rounded-rect SDF: `hypot(max(ax,0),max(ay,0)) + min(max(ax,ay),0) - r` where
   `ax = |dx| - (w/2 - r)`. Corner radius is `rratio * min(w,h)`; `oval` and `circle` are
   `min(w,h)/2` and `w/2`. Transform the point into the pad's frame first — **a pad's own `at`
   angle is ABSOLUTE**, the footprint rotation is already folded in.

**How to apply:** any per-layer or per-net total that comes back exactly `0.0` is a parse failure,
not a finding — check the file's `(version ...)` and grep the actual token before trusting it.

**A pass rate of exactly 0 % or 100 % is the same signal as a 0.00 total.** A 1825-cell via-fit
study on the GEM panel reported 100 %, then 0 %, then 0 % again — three different parser bugs,
each of which looked like a clean engineering answer: a bounded-lookahead pad regex dropped the
last pad of every footprint (1825 missing obstacles → 100 %), and `(net \d+ "…")` matched nothing
in KiCad 10 so every pad net came back empty, which disabled the same-net exclusion and walled
off every pad with its own decoupling cap 0.035 mm away (→ 0 %). The real figure was ~33 %.
**Assert the parse against the file's own token counts before using the result** —
`assert len(pads) == s.count('(pad "')` and `assert >90 % of pads carry a net name` would have
caught both in seconds. Write the guard first; a degenerate rate is never evidence. A result that is
confidently non-zero can still be wrong: before acting on any geometric finding, ask what the
checker would have to be ignoring (layer, shape, plating) for that number to be an artefact.
Sanity-check one number against the equivalent `kicad-mixelpixx` tool before building an argument
on a script's output. When a footprint is modified deliberately and DRC reports a mismatch,
forking it into the project library is the textbook fix but does NOT work in pcbnew scripting if
the footprint has a rule area — take the warning instead.

Related: [[reference-kicad-silent-defects]], [[project-gemv1-controller-compaction]]

## Adding a BOM field to a footprint puts TEXT ON THE SILKSCREEN (Sep 2026)

Setting LCSC / MPN / Description on a board footprint (`FOOTPRINT.SetField`)
creates the field on **F.SilkS and VISIBLE**. It is then plotted as real silk
text, and on a dense board it lands across neighbouring pads: 9 MPN and 9 LCSC
fields produced **182 silkscreen DRC violations**. Always follow SetField with
`SetLayer(F.Fab)` and `SetVisible(False)` for anything that is not Reference or
Value - it is documentation, not artwork.

**This is nearly impossible to find by the obvious route.** The violations report
as `silk_over_copper` / "Silkscreen clipped by solder mask" and, when there are
many, KiCad names ONLY THE PAD - never the silk item - so there is nothing to
chase. Deleting every footprint silk *graphic* changed the count not at all,
because graphics were never the cause.

Two traps made it worse:
- `footprint.GetFields()` is the only enumeration that sees these. `Reference()`
  and `Value()` do not, and neither does `GraphicalItems()`. Code that walks
  those three misses every custom field.
- The API layer name is **F.Silkscreen**; the FILE token is **F.SilkS**. Same
  family as F.CrtYd/F.Courtyard. A `grep -c 'F.Silkscreen'` on a .kicad_pcb
  returns ~2 on any board and silently "proves" whatever you wanted - it made a
  strip-everything control test look like it had changed nothing.

The reliable diagnosis is to count silk items **by s-expression kind** in the
file (`fp_line`, `fp_text`, `property`, `gr_text`) and diff against a known-good
revision. `property` on silk going 124 -> 156 was the whole answer.

DRC also evaluates **hidden** silk text - visibility only controls plotting - so
hiding a field does not clear a violation; it has to move off the silk layer.
