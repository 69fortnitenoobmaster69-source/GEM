---
name: reference-how-real-schematics-are-drawn
description: "Measured layout norms from 1734 real KiCad sheets, and the two rules that made the GEM schematics readable"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 17e9d8ef-96ee-41d3-8110-0bc3d878f154
  modified: 2026-09-09T14:35:24.568Z
---

Harvested `.kicad_sch` files from 419 public hardware repos (blob-filtered sparse clones under a SHORT path — the scratchpad path blows Windows MAX_PATH and every clone fails with "Filename too long"). 2155 files, 1734 sheets with real content. Scripts: `scratchpad/corpus/harvest.sh` + `analyze.py`.

**What the corpus says**
- median drawn wire **5.1 mm**; 94.8% under one inch; only **0.2% over 100 mm**
- **77% A4**, 9.7% A3, only **3.6% A2 or larger**
- median **22 parts per sheet** (p90 80); **789 mm² of drawing per part**
- 0.63 power symbols per part; 0.39 labels per wire
- only **10.2% of sheets draw any rectangle** — boxes are not how people organise
- 59% of repos use more than one sheet (median 2, p90 14)
- 62% of symbols at 0°, 20% at 90°

**The two rules that mattered**
1. **Placement follows the circuit, not the board.** Mirroring PCB positions is what produced a 598×493 mm A1 drawing at 2781 mm²/part with 300 mm wires. Nobody does this.
2. **Length is the objective, not crossings.** Weighting crossings 1000× against length buys one crossing by moving a part half a sheet. At a 5 mm median wire, wires can barely cross anyway.

**Result on GEM**: parts grouped into blocks from the netlist (rail-only caps assigned by PCB proximity — that is the one thing the board legitimately decides), blocks shelf-packed left→right by BFS distance from the highest-degree block, each part seeded beside the anchor pin it connects to, wires drawn only for nets that stay inside one block. Controller went A1→A2, 2781→748 mm²/part, median wire 17.8→12.1 mm, >100 mm wires 3.1%→0%, 0 crossings.

Traps hit: `s = ...` and `sq = math.sqrt(...)` — one-letter names clobbered the schematic file text held in `s` (see [[reference-schematic-autolayout-traps]]); a cold anneal (T0 8, not 40) is needed or it scrambles a good seed; keep the best-scoring state, don't take the last one.
