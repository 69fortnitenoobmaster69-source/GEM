---
name: reference-layer-blind-measuring-tools
description: Three GEM measuring mistakes - a distance that ignored planes, vias hiding as pads, and comparing two different solver paths
metadata:
  type: reference
---

**`audit_decoupling` measures a straight line between two pads.** It knows nothing about
plane layers. On GEMv1 it reported "U2 +5V output cap at 15.40 mm", which reads like
15 mm of trace. There is no +5V trace at all: +5V is a 2796 mm2 solid plane on In2.Cu,
reached by a via 0.60 mm from U2's pad 15, and In2.Cu sits 0.2104 mm above the B.Cu GND
plane. The loop is via-plane-via; the 15.40 mm is ~8 % of it and the vias are the rest.
**Before acting on a decoupling distance, check whether the net is a plane** - walk
`board.Zones()` for that net. If it is, the distance is not the path.

**Counting `PCB_VIA` objects misses thermal vias built into a footprint.** U2's VQFN
thermal pad carries six 0.300 mm PTH drills as *pads*, so a PCB_VIA scan said "0 vias in
the thermal pad, nearest GND via 3.74 mm" and the return path looked absent. It was never
absent. **Check `pad.GetDrillSize()` on every pad**, not just the track list.

**C:\temp\gem_v2 has TWO resistance paths and they do not agree.** Mixing them invents or
hides a 10 % change:
- `step3_gerber.py` + `gsolve.py` - shipped gerbers, area-preserving coarsening,
  physical terminal margins. **This is what wrote `out/step3_resistance.json`** (its
  top level says `"source": "shipped gerbers"`). Trust this one.
- `step3b_measure.py` + `resolve.py` - pcbnew raster, and `resolve.py` line 24 still
  coarsens with `.max()`, which widens every copper boundary by up to a cell per halving.
  On fine structure (GND: 67 F.Cu islands, thermal spokes, antipads) that blew the
  two-resolution spread out to 6.5 %; on one solid plane it only showed 2.8 %. At ds=1
  there is no coarsening, so full-resolution solves on this path are unaffected by it -
  but they still disagree with the gerber path by ~11 % from the rasteriser alone.

The same hop read **12.795 mOhm on the pcbnew path and 14.308 on the gerber path**.
Always re-measure on the path the baseline came from, and check the top-level `source`.

**Verify an A/B isolates what you think.** Reconstructing the pre-change board and
XOR-ing the two gerber rasters proved it: 11,431 changed pixels, every cluster of 3 px
or more within 0.6 mm of a new via, 59 isolated specks of rasteriser noise. Judge by
cluster, not by the farthest single pixel - one stray pixel first made it look like
something 22 mm away had moved. The reconstruction also reproduced the shipped
17.072 mOhm exactly, which is what made the comparison believable.

**`step6_thermal.main()` writes `out/step6_thermal.json` itself**, so loading that file
as the "before" after calling main() compares a run against itself. Solve both sides in
one run. **Never run two solves that write the same output file** - two background runs
raced here, the later one overwrote the other's JSON and the logs interleaved into nulls.

Result on GEMv1: one 0.30 mm via carried the whole 3 A boost output (127 A/mm2). Six in
parallel -> 21 A/mm2, +5V output copper **17.072 -> 14.308 mOhm (-16.2 %)**, controller
peak -0.23 K. GND J1->U2 did **not** move with the stitch (+0.2 %); it had already gone
2.442 -> 2.710 mOhm from the U4 diode-OR work, which sits on that ground path.

See also [[reference-my-router-blind-spots]], [[reference-raster-resistance-bias]],
[[reference-gem-fd-resistance]], [[reference-kicad-silent-defects]].
