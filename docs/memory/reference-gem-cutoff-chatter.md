---
name: reference-gem-cutoff-chatter
description: "FIXED 2026-10-02 by the supply governor. The GEM cutoff used to chatter above ~20-25 mOhm of cell resistance, because the floor is tested loaded and recovery unloaded"
metadata:
  node_type: memory
  type: reference
  originSessionId: 98a5dd30-6c35-4197-89ea-72426a09ec97
  modified: 2026-10-02T12:38:54.245Z
---

**Found 2026-10-02 and FIXED the same day** - not by changing the cutoff, but by the
supply governor in [[project-gem-charging]], which keeps V_ctrl off the floor so the
cutoff only ever fires once, at the quiescent floor, where the rebound is too small to
re-trigger recovery. At the owner's <=20 mOhm cell spec the rail now sheds exactly once.
The mechanism below is still worth knowing - it is the general lesson, and it still
applies at cell resistances 3-5x outside spec.

## The mechanism

`batt_cutoff.c` sheds the panel rail when the **terminal reading** hits
`GEM_VSENSE_FLOOR_MV` (3100), level-triggered with no debounce. It restores when the
**OCV estimate** reaches `GEM_OCV_CUT_MV + GEM_OCV_HYST_MV` (3550).

Shedding the rail removes ~3.7 A of load, so the terminal reading **jumps by the whole
I x R of what was just removed - 451 mV** on the measured chain. The OCV estimate is built
from that same terminal reading, so the rebound lands straight in it and re-satisfies the
restore test on the very next frame. The rail comes back, the load returns, the reading
falls to 3100, and it sheds again.

**`batt_cutoff.c`'s own comment is wrong about this.** It says the rebound "does NOT count
toward recovery - that is what makes the cutoff chatter-free by construction". What does
not count is the *I x R compensation term* (`i_panel_ua` is 0 once shed). The rebound in
`V_sense` itself absolutely counts, because `ocv_est = v_sense + comp`.

## The number

Driven frame by frame through the real `batt_cutoff.c`, `led_power_cap.c` and
`gem_panel_action()` (`C:\temp\gem_chg\chargeloop.c`, `chatter_threshold.c`), with the
measured two-sided chain and the green eye both sides:

| cell DC resistance | chatter band in OCV | eyes go dark and return |
|---|---|---|
| 15 mOhm (the published AC figure) | none | 0 |
| **20 mOhm** | **none - this is the boundary** | 0 |
| 25 mOhm | first chattering case | - |
| 30 mOhm | 32 mV | 64 times |
| 60 mOhm | 144 mV | 287 times |
| 100 mOhm | 293 mV | 586 times |

**The boundary is between 20 and 25 mOhm of cell DC resistance** - which is the SAME
number the +3V3 rail already forced in [[project-gem-batp-bottleneck]] ("the cell must be
<=20 mOhm"). Two unrelated constraints landing on one figure makes that spec doubly
load-bearing: meet it and the cutoff is clean, miss it and the eyes flicker at the end of
every discharge.

**A charger does not cause it and does not fix it** - it only moves where it happens, to a
lower OCV, because it holds the terminal reading up. The chatter is a property of the
discharge path.

## Why it was invisible

- The band sits in the last few percent of the discharge, which nobody had simulated to.
- The claim that it could not happen was written in the header as a reasoned argument, so
  it read as a conclusion rather than an assumption.
- `test_power.py`'s `test_median_rejects_single_spike` passes because it pushes five
  distinct values; `main.cpp` never does (the 5-deep median window is 208 ms at 24 fps
  while the ADC refreshes every 250 ms, so it is normally a median of five copies of one
  conversion, and the 3-frame debounce is satisfied inside one sample's lifetime).

## The general lesson, which is the durable part

**A protection threshold tested on a loaded measurement and a recovery threshold tested on
an unloaded one are not two points on one scale.** Shedding the load moves the
measurement, so the hysteresis you think you have is the stated hysteresis MINUS the load
rebound - and here the rebound is 4.5x the hysteresis. Either test both on the same load
condition, or make the shed state latch for a dwell. Same family as the level-vs-edge trap
in [[reference-integer-iir-deadband]].

Related: [[project-gem-charging]], [[project-gem-15w-limit]],
[[project-gem-fw-pcb-verified]]
