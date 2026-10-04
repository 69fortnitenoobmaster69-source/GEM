---
name: project-gemv1-controller-compaction
description: "Measured compaction analysis of the GEMv1 controller PCB (2026-08-16) — why it is 5415 mm2, the ranked levers, and the two traps that block the obvious shrinks"
metadata: 
  node_type: memory
  type: project
  originSessionId: 9f4ef212-1d81-4f8e-be20-b49b74200476
  modified: 2026-08-16T17:27:16.499Z
---

Analysis delivered 2026-08-16 for `C:\KiCadProjects\GEM-fab\controller-GEMv1\src\GEMv1.kicad_pcb`.
Report artifact: https://claude.ai/code/artifact/95485585-869e-4821-a340-c9b5d6aac987

**The measured baseline** (KiCad 10 file, DRC clean — 0 errors, 9 cosmetic lib warnings):
90.1 × 60.1 mm = 5415 mm², **4 copper layers**, 88 footprints **all on F.Cu**, 390 vias.
Only **33.4% of the board is occupied** (courtyards 1343 mm² + on-board antenna keep-out 458 mm²).

**The three findings that explain the size** — none is "too many parts":
- In1.Cu *and* In2.Cu are both solid GND pours. Routing splits F 1187 mm / B 586 mm /
  In1 90 mm / In2 32 mm — the two internal layers carry **6.5%** of 1896 mm total. Four
  layers paid for, two layers routed.
- Power nets are 42% of surface trace *length* but **80% of surface trace copper** (904 mm²);
  with a 0.2 mm clearance halo they deny **1393 mm² = 25.7% of the whole board** to components.
  That is what physically pushes parts apart. Moving them to a repurposed In2 power plane is the
  single biggest lever and costs no BOM and no assembly change.
- U1's antenna sits 3.2 mm *inside* the edge, putting 458 mm² of its 48 × 21 keep-out on the
  board. Espressif's own guidance is to hang the antenna off the edge; the module's antenna end
  is pad-free for 7.1 mm, so it can.

**Two traps that kill the obvious shrinks** (both verified, do not re-litigate):
1. **ESP32-S3-MINI-1 has no N16R8.** U1 is WROOM-1-**N16R8** (16 MB flash, 8 MB *octal* PSRAM).
   MINI-1 ships only -N8 (no PSRAM) and -N4R2 (2 MB *quad*). The "smaller module" is a firmware
   capability decision, not a package swap.
2. **The ten 1206 22 µF caps cannot just go to 0805.** They sit on +5V (C11–C14), +5VSW
   (C26/27/29/30) and the boost input (C1/C2) — 22 µF/10 V running at 5 V, deep in class-2
   DC-bias collapse, which is strongly case-size dependent. Size to *effective* capacitance
   from the vendor curve or you add parts back and under-decouple a 4.5 A boost.

Targets offered: **Tier A 68×46 (−42%)** no BOM/assembly change · **Tier B 55×40 (−59%)**
recommended, adds double-sided assembly · **Tier C 46×34 (−71%)** needs the two sign-offs above.

Four owner questions are open (tier choice, whether an enclosure already fixes 90×60, whether
firmware needs 8 MB PSRAM, whether the corner mounting holes are fixed). Nothing has been
changed on the board — this was analysis only, per [[feedback-economy-announce-first]]'s
announce-before-you-cut habit and [[feedback-dont-strip-proven-design]].

See [[reference-kicad-file-parsing]] for the file-format gotchas hit while measuring this.
