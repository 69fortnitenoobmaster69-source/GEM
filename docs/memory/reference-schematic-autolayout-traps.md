---
name: reference-schematic-autolayout-traps
description: "Four traps when auto-drawing KiCad schematics — grid-cell rounding, per-net vs per-route permission, box overlap as a placement fault, and variable shadowing"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 17e9d8ef-96ee-41d3-8110-0bc3d878f154
  modified: 2026-09-09T13:35:30.167Z
---

Auto-laying out the GEM schematics (`scratchpad/final/sch_final.py`: place → rotate → A* route → box the blocks) surfaced four faults that each looked like something else.

**1. `int()` truncation vs `round()` in grid coverage.** The router marks a rectangle's cells with `range(int(x0/GRID), int(x1/GRID)+1)` but converts a point with `int(round(p/GRID))`. `563.88/1.27` is `443.99999999999994`, so the rectangle lost its last column while the wire's own cell rounded up to 444 — one wire drawn exactly along a box border, and it read as a router bug. Use `floor`/`ceil` for coverage, and add a one-cell ring if you want visible clearance.

**2. Permission belongs to the route, not the net.** "A wire may enter only the boxes holding its own pins" evaluated over all of a net's pins lets a net with one pin inside a block send *every* other segment through that block. Scope it to the two pins the current route joins.

**3. Overlapping boxes are a placement fault, not a drawing fault.** Shrinking rectangles afterwards just loses members. Form the groups before the placement is committed, freeze membership, then slide whole blocks apart as rigid bodies — relative positions inside a block survive, so the crossing optimisation isn't thrown away. Parts belonging to no block must also be pushed out, or a box claims a part that isn't its own.

**4. `s = 1 if ... else -1` clobbered the schematic text `s`.** In a long flat script inside a `for` loop, a one-letter sign variable overwrote the whole file contents; the traceback surfaced 70 lines later as `'int' object is not subscriptable`.

Separation grew the drawing, so size the sheet to the finished content (battery went A2 → A1). Paper size carries no electrical meaning.

Every edit stays gated by a netlist diff plus the full 127-rule sweep — see [[project-gem-exp3-controller]] and [[reference-my-router-blind-spots]].
