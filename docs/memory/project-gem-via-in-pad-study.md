---
name: project-gem-via-in-pad-study
description: Oct 2 2026 - SOLVED at 100% with shared vias; the 38% ceiling was my own same-net clearance bug. JLCPCB still cannot fill flex vias at any layer count
metadata:
  type: project
---

**The problem.** All 3650 LED/cap power vias on LEDsFlexV6 sit *inside* 0.37 mm
solder pads (via-in-pad). JLCPCB's own flex guidance, Tip #3, verbatim:

> "Avoid designing vias in pads in FPC, as unlike rigid PCBs, FPC cannot do resin
> plugging for such holes, leading to solder wicking."

**Filling is impossible at JLCPCB on flex, at any layer count or pad size.** The
flex order form has no via-covering field; the via-covering article is FR-4 only;
POFV is free on 6-20 layer rigid and needs a 0.20-0.50 mm hole (ours is 0.15).
Going to 4-layer flex does NOT unlock it and gives *less* margin: the 4-layer
extreme via tier is 0.15/0.35, exactly our geometry, where 2-layer extreme is
0.10/0.30. Other fabs (e.g. Flex Plus) do fill flex vias.

**Severity is bounded by thickness.** Barrel volume as a share of the paste on a
0.37 mm pad: **15.5%** at 0.15 mm hole on 0.12 mm flex, vs 207% for the same via
on 1.6 mm rigid. Enlarging the hole is backwards - 0.30 mm leaves 0.035 mm of pad
and loses 62% of the paste.

**Relocating the vias off the pads: measured, verified, and not enough.**
1825 cells on a 1.69 mm pitch, both planes on B.Cu (+5V and GND), front is data.
Final figures with the real per-pair clearance ([[reference-kicad-dru-travels-with-project]]):

| via | cells fixed |
|---|---|
| 0.35/0.15 (extreme tier) | **759 = 41.6%** |
| 0.55/0.3 (regular tier) | 501 = 27.5% |
| 0.6/0.3 (Default netclass) | 2 = 0.1% |

After dropping the 60 cells whose relocated via ended up dangling (the back plane
no longer reaches it after refill - a dead LED that DRC reports only as a
WARNING), the verified result is **699 of 1825 cells = 38.3%**, DRC 0 errors
0 warnings, 3650/3650 power pads connected, built in `C:\KiCadProjects\LEDsFlexV6_VIAFIX`.

**So 2252 of 3650 joints keep via-in-pad regardless.** Relocation is not a fix; it
is a partial mitigation that costs a full re-verify. Both vias per LED are
mandatory - the F.Cu GND zone is a 295 mm2 strip by the tail, NOT a field pour,
so a GND pad has nothing to connect to on the front.

**Do not hand this board to Freerouting** - it strips `(wiring)` and re-routes from
scratch, destroying the solved cells. Everything above was done by deterministic
scripted placement from measured coordinates, no autorouter.

Scripts: `scratchpad/solve_v4.py` (solver), `step12_apply.py` (board edit),
`prune_dangling.py`, `verify_connectivity.py`, `step0_backplane.py`.

Related: [[reference-jlcpcb-flex-extreme-via]], [[reference-kicad-silent-defects]],
[[project-gem-panel-v6-dense]]


## SOLVED - 100% with shared vias (Oct 2 2026, later)

**The 38% ceiling was my bug, not the board.** I was applying clearance between
SAME-NET objects: a +5V via was required to stay 0.375 mm from +5V pads. Same-net
copper needs **no clearance** - only a solder-mask web (~0.10 mm) so the via does
not sit inside a pad's mask opening. Correct limit is `VIA_DIA/2 + 0.10 = 0.275`.
Fixing it took the shared-via midpoint test from **0/1750 to 1750/1750**.

It was found because a cap-position sweep scored a flat ZERO at every offset - a
parameter that should have mattered doing nothing means the blocker is elsewhere.
Enumerating EVERY obstacle at a blocked point (not stopping at the first) showed
the blockers were `LED pad net=+5V` and `CAP pad net=+5V` against a +5V via.

**The design — `C:\KiCadProjects\LEDsFlexV6_SHARED`:**

| | EXP3 | SHARED |
|---|---|---|
| vias | 3664 (3655 in pads) | **2450, zero in pads** |
| topology | 2 dedicated per LED | 1209 shared + 1232 individual |
| stubs | - | 3650 at 0.15 mm |

Orthogonal neighbours' same-net power pads sit exactly **1.02 mm** apart
(1.69 pitch - 0.67 pad spacing), so ONE via at the midpoint serves both with a
short stub each. 1209 such pairs. Result: **3650/3650 pads served, 1825/1825
LEDs, 1214 fewer holes.**

Verified: DRC 0 errors 0 warnings · ERC 0 · 2446/2446 vias on their own back
plane · min 0.4349 mm to the opposing plane (0.375 needed) · 3650/3650 pads
connected, 0 orphans · 0 vias inside any pad.

**Both planes are on B.Cu and interleaved, so neither voids around the new vias** -
an unchanged GND zone fill after a refill is CORRECT here, not stale. Check the
margin to the opposing plane before suspecting a bad refill.

**Via size is still 0.35/0.15 = extreme tier.** 0.55/0.3 (regular tier, no
surcharge) only reaches 68% of LEDs - the shared vias all fit at that size but
the individual ones do not. A hybrid saves nothing: JLCPCB prices the board by
its smallest via.

**Not a greedy-search problem.** Greedy placement sat at 37-42% regardless of
stub width (0.2/0.15/0.1 gave an identical 676) or hardest-first ordering,
because cells consume each other's space. A uniform pattern removes that cascade
entirely - neighbouring vias land a fixed 1.69 mm apart by construction.

Scripts: `scratchpad/solve_shared.py`, `apply_shared.py`, `backplane_shared.py`,
`verify_connectivity.py`, `why_midpoint.py` (the all-blockers diagnostic).
