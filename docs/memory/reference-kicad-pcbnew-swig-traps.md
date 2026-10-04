---
name: reference-kicad-pcbnew-swig-traps
description: "KiCad 10 pcbnew Python traps that crash or silently corrupt - Remove() poisoning, flip-before-Add segfault, layer-aware GetWidth, same-net zones not merging"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 17e9d8ef-96ee-41d3-8110-0bc3d878f154
  modified: 2026-09-04T13:20:27.296Z
---

KiCad 10.0.3 `pcbnew` Python, hit while building LEDsFlexV5. `pcbnew` itself is
**fast** — a 10 MB / 1571-footprint board loads in 0.7 s, saves in 0.3 s, refills
both zones in 2.9 s. If a script seems to hang it is your code, not the load;
`GetNetsByName()` and per-pad O(n²) scans were the real culprits.

**`board.Remove()` poisons every SWIG wrapper the process later obtains.** After
removing footprints, `GetFootprints()` starts handing back raw `SwigPyObject`s
with no methods — and **a fresh `LoadBoard()` in the same process is poisoned
too**. Deleting and re-adding must be **two separate processes**. Snapshotting the
geometry you need into plain tuples before the first `Remove()` is not enough.

**Flipping a footprint before `board.Add()` segfaults.** `FootprintLoad()` then
`SetLayerAndFlip()` then `FindPadByNumber()` dies with SIGSEGV. Call
`b.Add(f)` FIRST, then set position, flip, orientation and nets.

**`PCB_VIA.GetWidth()` / `SetWidth()` need a layer argument** —
`v.GetWidth(pcbnew.F_Cu)`. Calling it bare raises a wxWidgets assert
(`PCB_VIA::GetWidth called without a layer argument`) and aborts the script.

**Same-net zones that merely OVERLAP do NOT merge.** KiCad gaps them by priority,
so a spine rectangle plus tooth rectangles on one net fills as N disconnected
regions and DRC reports the pads as unconnected. It also errors outright with
`zones_intersect` ("intersecting zones must have distinct priorities") — and
giving them distinct priorities silences the error **without** merging the copper.
Build a comb as **one zone with one polygon**, not as overlapping rectangles.

**KiCad 10 net syntax has no net numbers.** Everything is `(net "NAME")` — pads,
segments and vias alike. A parser written for `(net 12 "GND")` silently finds
**zero** nets and every downstream count comes out 0. (Companion to
[[reference-kicad-file-parsing]], which covers `F.CrtYd` and segment nets.)

**A zone island that holds a pad is never removed by island removal**, so
`ISLAND_REMOVAL_MODE_ALWAYS` will not clean up a fragmented pour — and the
fragments still show as unconnected. Diagnose by counting, per island, how many
pads and vias fall inside it: on LEDsFlexV5 that showed 378 of 379 islands had a
pad but **no via**, which named the real defect immediately.

`kicad-cli pcb drc --severity-all --format json` is the fastest honest gate and
reports `violations` and `unconnected_items` separately. Check whether the
unconnected endpoints are `Pad` or `Zone`: all-`Zone` means no part is actually
stranded. Related: [[project-gem-panel-v5-infill]].
