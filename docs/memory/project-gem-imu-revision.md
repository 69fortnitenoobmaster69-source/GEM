---
name: project-gem-imu-revision
description: GEMv1 rev c71 adds the LSM6DS3TR-C IMU on IO47/IO48/IO14; the controller in the zip is now this revision
metadata: 
  node_type: memory
  type: project
  originSessionId: 856dd879-5a4b-4102-aab5-c77236bdc770
  modified: 2026-08-20T19:11:27.096Z
---

The controller was revised on 2026-08-20 to add head-motion sensing, because the owner
ruled the IMU drives the eyes and had to be integrated now, not later. Working folder
`C:\KiCadProjects\GEMv1_c71_imu` (copy of `GEMv1_c70`, which is untouched).

**Part:** LSM6DS3TR-C, **LCSC C967633**, LGA-14 2.5×3 mm, 6-axis, **no magnetometer** —
panel current puts 16–21 µT at the sensor and that interference *tracks the displayed
picture*, so it can never be calibrated out. Plus R34/R35 4.7 k pull-ups (C25900, Basic
tier) and C36/C37 100 nF (C1525). 88 → 93 footprints, +32 vias.

**Firmware pin map (final):** `SDA = GPIO47`, `SCL = GPIO48`, `INT1 = GPIO14`.
U7 pin 12 (CS) is tied to +3V3 to select I²C; pin 1 (SDO/SA0) to GND → address **0x6A**.

**The control law** (docs/09, four research passes): one first-order IIR on the raw gyro
rate, `y = a·y + b·ω`, and the eyes **LEAD** the head (positive sign, τ ≈ 0.15 s) — not
counter-rotate. No fusion, no calibration. Gyro drift is a non-issue: under the washout a
constant bias settles to a fixed `b·τ` offset = 0.13 of one pixel.

**Build note that decides whether it works:** bolt the controller to the **shell**, not to
a foam liner. Observers see eye position relative to the shell.

**Four traps hit, all recorded in AGENTS_CHAT entry 30:**
1. Pins must be chosen *with* the seat. IO15/16/17 (U1's left edge) forced all three
   signals past J1 through a 0.8 mm channel that fits two; six route orders failed.
2. Freerouting slots inner planes unless the DSN declares them `(type power)` — its first
   result put 19 tracks across the GND and +5 V planes.
3. Freerouting also rewrites nets you did not ask for. Import the SES into a throwaway
   board copy and graft only the target nets across.
4. LGA fanout must be done **before** autorouting, not after.

**Why:** re-deriving any of this costs hours, and traps 2 and 3 produce boards that pass
DRC while being electrically wrong.

**State:** DRC 0, unconnected 0, every net one piece, `make_fab.py` 28 passed / 0 failed.
The delivery zip's `4-controller-GEMv1-small` folder **is now this revision**; folder 1
(the 90×60 original) and the panel/battery folders are untouched. Related:
[[project-gem-tier-execution]], [[project-gempack1-fab-scripts]].
