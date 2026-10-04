---
name: project-gem-batp-bottleneck
description: "Sep 21 2026: the GEMPack1 'BATP is 34.5 mOhm' finding was MY MODEL'S BUG, not the board - it is 9.30 mOhm and fine; what the real answer is and what the cell must be"
metadata:
  type: project
---

**This memory exists to stop me repeating a false alarm.** I told the owner the battery
board's positive rail was 34.5 mOhm with a 0.30 mm neck needing 2.305 mm. **Both were
artifacts of my own measurement code.** The board is sound.

**The truth, measured properly:** GEMPack1 BATP J3.1 -> J2.2 = **9.30 mOhm**, which beats
the 9.6 mOhm a 2.305 mm IPC-2221 trace would give over the same 45 mm. BATN 3.91, GND 2.63.
At the firmware cap the battery board dissipates **0.29 W**, not 1.22. The board already
carries a 2.60 mm-wide B.Cu pour corridor from J3 to J2 (only 27 mV at 6 A end to end) and
26 vias stitching it to the J3 F.Cu block. Nothing to fix. GEM_rev2 is also the best of the
GEMPack1 revisions - _TEST and _EXP3 are all-0.20 mm with less or no pour.

**The two bugs** (both now fixed in the tools, see [[reference-gem-fd-resistance]]):
1. `resolve.py` builds barrels from `vias.json` only, and I built that from
   `GetClass()=='PCB_VIA'`. **A plated through-hole PAD is not a via**, so the XT30's
   1.9 mm pad had its F.Cu and B.Cu copper electrically separate in the model. That alone
   was 25 of the 34.5 mOhm. `fd_pads.py` now appends THT pads to vias.json as barrels.
2. `Solver.node()` probes +-4 px at the pad CENTRE. On a 1.9 mm drill the centre is the
   HOLE. `term_nodes()` in fd_measure/fd_profile now uses the pad's real size.
3. The "0.300 mm bottleneck" was `bottleneck_ml.py` treating a 0.30 mm via DRILL as a
   0.30 mm-wide trace. A via is conduction-limited - see [[reference-ipc2221-not-for-vias]].
   Do not apply the IPC trace curve to a via or a barrel.

**What IS real, and is a purchasing decision, not a board change:** the rail budget is
dominated by the CELL. At the firmware cap, +3V3 needs the cell at **<=20 mOhm**:

| cell | +3V3 at 3.70 V | +3V3 at 3.50 V |
|---|---|---|
| 5-20 mOhm | 3.226 V | 3.117-3.205 V |
| 30 mOhm | 3.226 V | 3.055 V marginal |
| 40 mOhm | 3.217 V | 2.991 V under spec |
| 60 mOhm | 3.091 V marginal | 2.851 V under spec |

Owner asked "increase or decrease?" - **decrease**. Sag is I x R. A 60 mOhm pouch loses
336 mV before the board sees anything; an ordinary 10 Ah high-discharge LiPo is 5-15 mOhm.
Also: +3V3 tops out at 3.226 V not its 3.318 V setpoint even with a perfect cell, because
L2's 168 mOhm DCR costs 60 mV at 355 mA.

Controller copper, barrels modelled: VBAT_RAW 3.03, VBAT 8.33, LX 1.62, **+5V U2->Q1 14.06**
(this one had been a 3.0 mOhm GUESS in ctrl_spice.py - it is measured now), SW_J3 10.47,
SW_J4 20.51. Panel: worst LED 5.6 mV on +5V, 80.8 mV on GND at 1.555 A.

Related: [[reference-gem-fd-resistance]], [[project-gem-fab-sep21]],
[[reference-ipc2221-not-for-vias]], [[reference-kicad-thin-copper-necks]]
