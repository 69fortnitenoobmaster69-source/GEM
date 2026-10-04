---
name: project-gemv1-70x47-shipped
description: "The Aug 2026 GEMv1 shrink to 70x47 - SUPERSEDED: the shipped board is EXP3 at 76x53 with an octal buffer; kept for the shrink method and the 3 necked Power trunks"
metadata: 
  node_type: memory
  type: project
  originSessionId: 856dd879-5a4b-4102-aab5-c77236bdc770
  modified: 2026-08-17T04:24:39.189Z
---

> **SUPERSEDED FOR THE SHIPPED BOARD — read this first.** The delivered
> `GEM-FAB-latest.zip` `1-GEMv1/` is the **EXP3** lineage: **76 x 53 mm, 4 layers**,
> U5 = **74AHCT541 octal** (TSSOP-20, C50989), 102 footprints. Measured off the
> shipped `GEMv1-Edge_Cuts.gbr` on 2026-10-04. The 70 x 47 board below is the
> earlier 4-channel c70 revision and is **not** what ships — quoting its size or
> its quad 74AHCT125 as current produced four wrong facts in the repo docs once.
> Project folder for the shipped board: `C:/KiCadProjects/GEMv1_EXP3B`.
> See [[project-gem-exp3-controller]].

**Owner decided 2026-08-17: 70 x 47 mm is the accepted size. Stop shrinking.**
66 x 45 was only to be pursued if it was already nearly done; it was not.

Shipped board: `C:\KiCadProjects\GEMv1_c70\GEMv1.kicad_pcb`
Backup: `C:\KiCadProjects\GEMv1_workfiles\c70_clean_backup\GEMv1_FINAL_0drc_0open_0fragile.kicad_pcb`
(the backup is a bare .kicad_pcb — DRC it only alongside a .kicad_pro AND the
fp-lib-table + GEMv1.pretty, or you get hundreds of phantom violations from
default rules and `lib_footprint_issues`.)

70.000 x 47.000 mm = 3290 mm², **-39.1%** from the original 90 x 60. All 88 parts.
Verified three independent ways: kicad-cli DRC 0 violations / 0 unconnected;
union-find continuity "every net is one piece of copper"; escape analysis
0 orphan / 0 fragile pads. ESP module fully on board, J1/J2/J3/J4/MK1 all on
their edges, antenna keep-out empty.

**STILL OPEN — do not send to fab until fixed.** Three Power nets carry SERIES
copper below their 1.20 mm netclass. Pre-existing since the original autoroute,
invisible to DRC because no minimum-width rule is set:

| net | run | width |
|---|---|---|
| LX (buck switch node) | 6.09 mm | 0.56 mm |
| +5VSW | 3.45 mm | 1.08 mm |
| VBAT | 3.00 mm | 0.20 mm |

Check with `pf_27_necks.py <board>`: it joins narrow segments into contiguous
runs and reports the longest, because a total hides the difference between
legitimate fanout necking (<1.5 mm, starts on a pad — normal, the board does it
at U2's 0.5 mm pins) and a trunk quietly at signal width. Redundancy stubs are
exempt: a stub in PARALLEL with a pour cannot reduce copper, only add a path.

The headroom to fix it exists — see [[reference-freerouting-traps]] for the
re-route that took In2.Cu from 0% to 34.4% of routed length.

Other project state: `C:\KiCadProjects\GEMv1_rev2` is my working copy (0 DRC,
2 open pads — superseded by c70). `C:\KiCadProjects\GEMv1` is the untouched
original. Fab outputs were never regenerated for the shrunk board.

Related: [[reference-kicad-trapped-pads]], [[reference-kicad-silent-defects]]
