---
name: reference-kicad-courtyard-not-extent
description: "A footprint's courtyard is not its copper extent; EasyEDA parts can have pads reaching outside it"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 856dd879-5a4b-4102-aab5-c77236bdc770
  modified: 2026-08-16T00:06:20.561Z
---

**Never use the courtyard to decide whether a part fits at a board edge.** Use
the pads' own bounding boxes.

The WAGO 2060-452 (C2765055) has two large solder tabs declared as
`(at -4.63 2.00 90.00) (size 2.000 6.000)` — the pad carries **its own 90 degree
rotation**, so it reaches **7.63 mm** from the anchor while the courtyard claims
only **6.81 mm**. A placement search driven off the courtyard put copper straight
over the board outline: 0.00 mm edge clearance, a scrapped board rather than a
warning.

Two other traps in the same fix:

- **`GetBoardEdgesBoundingBox()` includes the Edge.Cuts line WIDTH.** It reported
  the bottom edge at y=40.05 while the boundary KiCad enforces is the line
  centreline at y=40.00. That 0.05 mm left the pads at 0.46 mm against a 0.50 mm
  rule. Use `GetBoardPolygonOutlines(poly, True)` instead.
- **A rectangular copper pour on a board with rounded corners overhangs the
  corner radii.** Build zone outlines by taking the board outline and
  `Inflate(-clearance)`.

Scripts: `wago_nudge.py`, `wago_final_y.py`, `pack_zone_outline.py` in
`C:\KiCadProjects\GEMv1_workfiles`.

Related: [[reference-kicad-silent-defects]], [[reference-jlcpcb-cpl-pad-numbering]]
