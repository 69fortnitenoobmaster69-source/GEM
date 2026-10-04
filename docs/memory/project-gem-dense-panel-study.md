---
name: project-gem-dense-panel-study
description: "The 2x-density LED panel feasibility study - where the tools live, the verdict, and the 2.3mm physics ceiling"
metadata: 
  node_type: memory
  type: project
  originSessionId: 959135ee-2eb5-48a8-be0e-96cc657ce195
  modified: 2026-08-31T17:59:23.751Z
---

Owner asked (Aug 31 2026, before the 3-board order) whether a 2x-linear-density panel
(pitch 1.5555, 2,296 LEDs/eye, holes kept) is feasible. Full study in
`C:\KiCadProjects\GEM_thermal_study\` and the geometry prototypes in
`C:\KiCadProjects\LEDsFlexV4_EXPERIMENT\`.

**Durable infrastructure created (survives session temp cleanup):**
- The Elmer FEM thermal pipeline was rescued from the OLD session scratchpad
  (856dd879...) into `GEM_thermal_study\` - build_mesh.py, run_thermal.py, go2.py,
  run2.py, template.sif, verify/ slab case. ElmerSolver 26.1 on PATH.
- `dense_thermal.py` extends it with **Edge.Cuts gr_circle hole subtraction**
  (the original mesher silently ignored all 729 holes - re-running the original
  panel with holes subtracted moved the hotspot 62.8 -> 69.3 C, a +6.5 C flattery).
- `flex_model.py` + `flex_limits.json`: rigid-island bend model
  (R_web = R_face*L_web/p, eps = c*p/(R_face*L_web), Kirsch K_t from hole edge),
  calibrated against the field-proven original panel.
- TZ-H1010 datasheet PDF + extracted text also copied into GEM_thermal_study.

**Key pinned numbers** (citations in flex_research_notes.md / power_options.md /
fab_dfm.md / data_feasibility.md in the same folder):
- ED copper (JLC flex is ED-only): >=2% elongation min; fatigue 0.44% @1e5 cycles.
- Dense 1.5555mm: 2.2-4.9% strain at eyelid R12 -> FAIL one-time AND dynamic;
  fab FAIL (0.157mm copper-to-cut-edge vs 0.3 rule; coverlay dams impossible at
  0.226mm gaps -> whole LED field gangs into one opening, losing ~10x fatigue credit).
- **The physics ceiling is ~2.3mm pitch (~1.7x LEDs), not 2x linear (4x count).**
- Dense quiescent floor 1.607A = 8W of heat while showing NOTHING; brightness-parity
  (9.11A) puts ~45W into the head vs skin limit 43C - unwearable regardless of battery.
- Commercial flexible LED film precedent: P1.2-P3 products bend to R500-800mm only -
  a face needs R12-80mm. Nobody ships face-curvature fine-pitch; this is why.

Verdict doc: `C:\KiCadProjects\GEM_DENSE_FEASIBILITY_VERDICT.md`. Ordering the
current 3 boards was explicitly unaffected (they carry the PLAN 8.3 scope
measurement any dense revision would need anyway).

**GEN2 (the redesign the owner asked for, same day):** owner said "modify till it works."
Result: `LEDsFlexV4_EXPERIMENT\LEDsFlexV4_GEN2.kicad_pcb` (+.kicad_pro) - 34x34 at
2.5455mm, **1,156 LEDs/eye (1.47x)**, scaled-ORIGINAL architecture (holes at diagonal
interstices shrunk with pitch to 1.196mm, open area 16.3% preserved), caps moved to the
BACK under each LED. **0 DRC violations** with the panel's own rules. Strain 0.93% vs 1.0
limit; pad-to-hole 0.374 vs 0.30 JLC rule; coverlay dam 1.18 vs 0.50. n=35 (1,225) is the
zero-margin edge. FEM (gen2_matrix.json, 18 runs): at today's cap ~10-30C hotter hotspot
than original at identical power - same thermal class. Power: **the 1S cell limit
re-derives today's 3.110A cap exactly**, so GEN2-at-cap = zero controller changes (0.61x
per-pixel brightness); full parity = the 2S battery revision (buck TPS56C215 C473372) +
per-sector rail-gating FETs. Data: 8 lanes LCD_CAM (4 chains/eye of 289, 111fps ceiling),
2x 74HCT245 (C5979), new connector pinout both ends. Verdict artifact published; before
GEN2 fab: JLC DFM ticket (fab_dfm.md), physical bend coupon at 2.55mm, PLAN-8.3 scope test.
