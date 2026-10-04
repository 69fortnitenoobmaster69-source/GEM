---
name: reference-ipc2221-not-for-vias
description: IPC-2221 is a curve fit for long traces cooled by convection; applying it to a via overstates the rise ~600x. Vias are conduction-limited.
metadata: 
  node_type: memory
  type: reference
  originSessionId: 1fb3d946-566d-441a-adc4-5213159b4d46
  modified: 2026-09-20T23:31:58.510Z
---

**I applied the IPC-2221 trace formula to a via and reported 20-29 C when the
real figure is 0.03-0.05 C.** Caught on GEMv1's +5VSW rail, 2026-09-20.

IPC-2221 (`I = k * dT^0.44 * A^0.725`) models a **long** conductor whose only
escape for heat is convection from its own surface. A via is the opposite case:
0.4 mm drill, 1.6 mm long, bonded at both ends into wide copper. It is
**conduction-limited**, and the copper it joins fixes its temperature.

Do this instead:

    R  = rho * L / A,   A = pi * drill * plating     (25 um typical, 20 um IPC class 2)
    P  = I^2 * R
    dT = P * L / (8 * k * A)                          uniform generation, both ends held

For a 0.4 mm / 25 um via at 1.5 A: R = 0.88 mOhm, P = 1.97 mW, **dT = 0.031 C**.
IPC-2221 claims the same via is good for only 1.11 A at a 10 C rise. It is out
by nearly three orders of magnitude, always in the alarming direction.

**Where IPC-2221 IS right:** actual traces. Use `calc_trace_width`. GEMv1's
1.2 mm 1 oz trunk at 3.1 A needs 1.43 mm for a 10 C rise and 0.94 mm for 20 C,
so it sits around 13 C - which the FEM then confirmed was immaterial anyway
(the whole +5VSW rail is 0.09 W of a ~3.8 W board).

**The check that would have caught it sooner:** a DC solve of the rail on the
real copper (`rail_dc.py`). It ranks every resistor by dissipation, and no via
appeared anywhere near the top - the 8.11 mm shared trunk at 3.0 A led with
29.9 mW. If a part is not dissipating, it is not hot, whatever the curve fit
says.

Related: [[project-gem-thermal-ceilings]], [[reference-elmer-fem-traps]],
[[project-gemv1-rev2]]
