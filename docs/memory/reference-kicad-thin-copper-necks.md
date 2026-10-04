---
name: reference-kicad-thin-copper-necks
description: "KiCad connectivity counts any overlap as connected, even 5 um; min_connection_width defaults to 0 so a sub-fab-limit neck passes DRC silently"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 1fb3d946-566d-441a-adc4-5213159b4d46
  modified: 2026-09-20T23:11:53.697Z
---

**A fifth silent defect, to sit alongside the four in
[[reference-kicad-silent-defects]].**

KiCad's connectivity is a yes/no geometric test: **any overlap at all counts**.
Two tracks that graze by 5 microns are "connected", the net shows complete, and
DRC reports nothing. Etching does not work that way - a contact that thin is
inside the fab's own tolerance and may simply not exist on the finished board.

On GEMv1 rev2, two LED_D8 tracks on In1.Cu nearly met end-to-end but were offset
by 0.163 mm, so they only grazed. The copper neck at that joint measured
**0.116 mm**, below **JLCPCB's 0.127 mm minimum trace width**, and it was the
**sole path** for that net. Zero DRC violations.

**The check exists and is off by default.** `DRCE_CONNECTION_WIDTH` ("Copper
connection too narrow") is governed by `min_connection_width`, which is **0** in
a stock project, which disables it. Turn it on:

```
(rule "Minimum copper connection"
	(constraint connection_width (min 0.15mm)))
```

On this board that fired exactly once and found a second neck the geometric scan
had missed - an **8-segment 45 degree staircase** left by the router's 0.1 mm
raster, whose zigzag waist was narrow and which bit into pad R22.2 by only
26 microns. One straight 1.277 mm trace into the pad centre replaced all eight.
Watch for staircases generally: they are raster artefacts, always longer than
the straight line, and the waist is invisible to every other check.

**The geometric scan that finds the rest:** `marginal.py <mm>` in
`C:\temp\gem_checks` lists every same-net contact thinner than the threshold and,
for each, re-runs the flood fill with that contact removed to say whether it is
the **sole** path or merely parallel to solid copper. 74 thin contacts on this
board, **0 load-bearing** - the parallel ones are noise and must not be chased.

Related: [[reference-kicad-dangling-tracks]], [[reference-kicad-silent-defects]],
[[project-gemv1-rev2]]
