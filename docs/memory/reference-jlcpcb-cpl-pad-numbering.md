---
name: reference-jlcpcb-cpl-pad-numbering
description: Fitting a JLCPCB CPL by pad NUMBER can lock in a silent 180-degree error; fit the whole pad cloud instead
metadata: 
  node_type: memory
  type: reference
  originSessionId: 856dd879-5a4b-4102-aab5-c77236bdc770
  modified: 2026-08-16T00:06:09.426Z
---

Building a JLCPCB CPL by fitting the vendor (EasyEDA) footprint onto ours must
match pads by **geometry**, not by pad number. Vendors disagree on numbering: on
the XT30PW-F, our KiCad footprint calls the positive pin **2** and JLC's calls it
**1**. A by-number fit reported a *perfect* 0.000 mm match while specifying the
connector **180 degrees out**.

**Why the by-number fit could not see it:** the two power pins are collinear, and
two collinear points cannot distinguish a flip. The mounting pegs could have
revealed it — they sat 10 mm from their holes — but our footprint leaves the pegs
**unnumbered**, so the by-number fit never looked at them.

**But geometry alone is also wrong.** A SOT-23-6 pad grid and an 0402 are
symmetric under 180 degrees, so pure geometry cannot orient them; only the pad
numbers say which end is pin 1 or which is the cathode. Fitting the pack board on
geometry alone "corrected" 7 parts that were already right.

**The rule: propose rotations from the numbering, then check each against every
pad including unnumbered ones. If the numbering's choice leaves a pad off its
land and another rotation seats them all, geometry wins — a pad 10 mm from its
hole is physically impossible, a pad number is only a label. Report the
disagreement, never resolve it silently.** Implemented in
`C:\KiCadProjects\GEMv1_workfiles\cpl_fit.py`.

Checked both boards: only GEMPack1's J2 was affected. The controller's XT30PW-M
(J1) is consistent at 90 degrees.

Related: [[reference-kicad-silent-defects]], [[project-gem-continuous-run]]
