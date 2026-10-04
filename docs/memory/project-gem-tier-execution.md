---
name: project-gem-tier-execution
description: "2026-08-19 tier execution state — pour shipped (loop 9-17 mOhm), firmware/artwork delivered, cell envelope decision PENDING with owner"
metadata: 
  node_type: memory
  type: project
  originSessionId: 856dd879-5a4b-4102-aab5-c77236bdc770
  modified: 2026-08-20T03:46:27.640Z
---

State of the GEM tier plan after the 2026-08-19 execution (approvals: Tier0 #2/#3/#5/#6,
Tier0 #1 and #4 declined; Tier1 both; Tier2 approved but gated):

- **Tier1-7 pour SHIPPED**: GEMPack1_TEST got 7 zones + 29 vias (AMP's plan,
  `tier1_audit.json`); measured loop 9.1-17 mOhm vs 60 target (OHM re-measured
  independently at 0.05 mm). Delivery zip folder 3 updated (PTH 158, B.Cu gerber ~2x).
  The as-built board was really 189-222 mOhm — the plan's 282/427 figures were both
  wrong (427 = naive series sum). BATP alone was 176 mOhm; GND was already a 1.25 mOhm
  sheet. Never widen the Q2/Q4 feed tracks — they sit 0.20 mm off the gate-net web.
- **Firmware delivered** in `C:\KiCadProjects\GEM_firmware\src\` (cutoff + cap,
  27/27 Python tests, MSVC selftest passes — cl.exe is at
  `C:\Program Files (x86)\Microsoft Visual Studio\18\BuildTools`, NOT on PATH) and
  artwork in `...\GEM_firmware\artwork\` (1045/471/52 counts exact, chain mapping
  board-verified). Cap default 3110 mA (as-built rail), 3313 only after Tier2.
- **OWNER DECISION PENDING (Tier1-8)**: no verified high-discharge cell reaches 10 Ah
  inside the old 9.3x73x129 envelope. Closest fit: Grepow GRP9856117, 7.4 Ah 15C
  (2.96 h at 2.5 A). All 10 Ah candidates need +25 mm on an axis. Option A/B framed in
  `C:\KiCadProjects\GEM_CELL_AND_GATE.md`. Also: J3 is a WAGO push-in (18-24 AWG),
  not solder tabs — cell needs 18 AWG leads.
- **Tier2 R8 swap still GATED** on owner bench measurements (verified part: LCSC
  C2906870, 43.2k 0402 1%).
- Known cosmetic leftover: the Z1 carve stranded 10 old GND stitch vias as dead B.Cu
  annuli (F-side tied, zero current, DRC-clean) — harmless, optional cleanup on a
  future edit.

**PARKED 2026-08-20 at owner's request.** Everything unfinished is bundled in
`C:\KiCadProjects\GEM_PARKED_FOR_LATER.zip` (folder `GEM_PARKED\`, START_HERE.md
explains it in plain language). Owner cannot take the bench measurements yet and is not
building firmware yet, so Tier2 and all firmware integration are deliberately on hold.
Do not restart this work unless the owner raises it. The battery-vs-battery-board
distinction confused them repeatedly: the BOARD is finished, the CELL is a purchase.

**Why:** next session must not re-derive the loop resistance, re-open the settled
282/427 discrepancy, or wait on a cell purchase that is blocked on the owner.

**How to apply:** treat `GEMPack1_TEST` + zip as the shipped truth; before any new
GEMPack1 edit re-run `check_01_continuity.py` and regenerate fab via
`pf_109_rezip2.py` (expects PTH 158 now). Related: [[project-gempack1-fab-scripts]],
[[project-gemv1-70x47-shipped]].
