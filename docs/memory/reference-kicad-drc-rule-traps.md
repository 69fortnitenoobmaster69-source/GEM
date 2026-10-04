---
name: reference-kicad-drc-rule-traps
description: "KiCad 10 .kicad_dru traps found Sep 21 2026: multi-line condition strings are dropped silently, intersectsCourtyard exempts passing trunks, enclosedByArea needs margins for round caps; plus the via-move and can_place_via lessons"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 1fb3d946-566d-441a-adc4-5213159b4d46
  modified: 2026-09-21T07:52:40.878Z
---

Found while clearing GEMv1's 24 track_width markers on 2026-09-21. Each one produced a
**clean report that meant nothing**, so the fix for all of them is the same: after ANY
edit to a rule file, neck a real trunk to half width on a copy and demand a marker.
`C:\temp\gem_checks\bite_test.py` did that (copies the project, necks LX/+5VSW/VBAT/
+3V3/USB_DP outside every exemption area, refills, DRCs, expects one marker each).

1. **A `(condition "...")` string that spans more than one line is dropped by KiCad 10
   with NO error.** kicad-cli exits 0, prints "Found 0 violations", and the rule is
   simply absent. Reformatting the same condition onto one line made it fire. Every
   condition must be one line, however long.

2. **`intersectsCourtyard('C31')` exempted an 18 mm +5VSW trunk necked to 0.5 mm** -
   the trunk merely passed through the cap's courtyard. `insideCourtyard` is the same
   (any part). There is no "fully inside a courtyard" predicate. For "this fanout only"
   use a tight named rule area and `enclosedByArea('name')`, which requires the WHOLE
   item inside; `insideArea`/`intersectsArea` are any-part.

3. **`enclosedByArea` sees the track's outline including round end caps.** A box drawn
   at exactly half the track width past the centreline endpoints leaves the caps
   0.005 mm outside and the track stays flagged. Margin = half width + 0.3 mm.

4. **`(rule_area)` zones via SWIG**: `z.SetIsRuleArea(True); z.SetZoneName(n)`, set every
   `SetDoNotAllow*` False (they default True), outline via `z.Outline().NewOutline()`.
   `RemoveAllContours()` + `NewOutline()` resizes one in place - never `b.Remove(z)` and
   re-add: **Remove() poisons the session** (the next `pcbnew.ZONE(b).Outline()` came
   back as a bare SwigPyObject). Same trap as [[reference-kicad-pcbnew-swig-traps]].

5. **KiCad hides parity markers past ~200.** DRC reported 199 footprint_symbol_mismatch
   on the panel; a direct FPID comparison found 3655 (all LEDs, R, J1 too). After fixing
   the 199, the LEDs would have surfaced as the next 200. Count by script, not by DRC.

6. **Moving a via: check what its annulus LANDS ON, not just what is attached.** A
   free-standing GND stitching via moved 0.45 mm produced 4 shorts and 2
   track_not_centered_on_via - its new annulus sat on SH_IN1/SH_IN2 tracks on other
   layers. Trial the move on a copy and DRC it; or search every candidate for
   hole-to-hole >= 0.5, copper clearance on ALL copper layers, and fill on both outer
   layers. Zero candidates within 1.5 mm is a real answer (delete the via if redundant).

7. **The MCP `can_place_via` models a pad as its bounding CIRCLE** (half-diagonal), so a
   1.32x0.60 pad 0.985 mm away reported gap -0.04 while KiCad's effective shape gave
   0.503. It is conservative, not authoritative - a "cannot place" there needs a DRC on a
   copy to settle. `get_free_space` wants `region:[x1,y1,x2,y2]` and knows nothing about
   which pour a via must land in. `run_dfm` flags every NPTH hole as "annular 0.000".

8. **KiCad 10 SWIG API**: `via.GetWidth(layer)` and `pad.GetEffectiveShape(layer)` now
   need a layer argument; the old no-arg forms assert / TypeError.

9. **`make_fab.py` (GEMv1_fab) assumes 4 copper layers** in three places: the
   GERBER/COPPER layer lists, the positional Protel-extension zip in `gpath`, and two
   `min()`s over drilled/PTH pads that are empty on a flex. The 2-layer-capable copy is
   `GEMv1_fab/make_fab_any.py`. Its JLC table is the RIGID 4-layer one: it fails the
   flex panel's 0.35/0.15 vias by design, which is a limitation of the table, not the
   panel.

10. **Re-exported gerbers must be diffed against the previous package, silk included.**
    My first re-export made every silkscreen file shrink (panel B_Silk 8155 -> 13 lines)
    with no copper change. It was not hidden text: the shipped package was plotted with
    `--subtract-soldermask`, which plots every pad in CLEAR polarity (`%LPC*%`, D03
    flashes) onto the silk layer. Draw (D01) counts identical + flashes missing = a plot
    option, not a design change. The GEM shipping recipe is
    `--no-protel-ext --subtract-soldermask --check-zones --precision 6`; after it the
    unchanged panel diffed as `same` on every file (dates and `%TO.N` net names aside).

Related: [[reference-kicad-silent-defects]], [[reference-my-router-blind-spots]],
[[project-gem-fab-sep21]]
