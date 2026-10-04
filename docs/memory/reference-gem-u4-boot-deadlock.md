---
name: reference-gem-u4-boot-deadlock
description: Why moving GEMv1's U4 buck input from VBAT to +5V bricks the board, and what would be needed to do it safely
metadata:
  type: reference
---

**Do not move U4's VIN from VBAT to +5V on GEMv1 without also changing R36.** It is an
unrecoverable boot deadlock, verified from the netlist, not reasoned from the schematic
picture:

1. U2's boost enable, `BOOST_EN`, has **R36 as a 10k pull-DOWN to GND** (netlist: R36
   pin 1 -> BOOST_EN, pin 2 -> GND) and is otherwise driven only by the ESP32's IO8.
2. So at power-up the boost is **OFF** and +5V is 0 V.
3. +3V3 comes only from L2, the output of U4. If U4's input were +5V, the 3.3 V rail
   would be 0 V.
4. The ESP32 is powered only from +3V3, so it never boots, so it never drives IO8 high,
   so the boost never starts. **Dead board, rework-only.**

To do it safely you must ALSO make the boost self-start - change R36 to a pull-UP. That
is safe at power-up on rev2 (R53 pulls LED_PWR_EN down so Q2 keeps +5VSW off, and
R45-R52 pull the buffer inputs down) but it removes software power-down and defeats
`gem_power_seq`. A diode-OR from VBAT and +5V is the other option, at the cost of parts
and a drop.

**With `GEM_VSENSE_FLOOR_MV` staying at 3100 the U4 change is not needed anyway** - see
[[project-gem-15w-limit]]. It only widens the ESP32's supply margin from 63 mV to 318 mV.

GENERAL LESSON: before moving any supply pin onto a downstream rail, trace what enables
that rail. A regulator fed from a rail its own load must switch on is a deadlock, and
ERC, DRC and schematic parity are all blind to it.
