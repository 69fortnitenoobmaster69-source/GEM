# panel-v6-work — the via-in-pad rework (WORK IN PROGRESS)

**This is not shipped.** The seven files in `../deliverables/` are the shipping
revision. This folder is the fix for one defect in the eye panel.

## The defect

All 3650 power vias on the shipped panel sit **inside** the LED solder pads.
JLCPCB's own flex guidance, Tip 3:

> "Avoid designing vias in pads in FPC, as unlike rigid PCBs, FPC cannot do resin
> plugging for such holes, leading to solder wicking."

Filling is unavailable on flex **at any layer count or via size** - the flex
order form has no via-covering option, and POFV needs a 0.20 mm hole minimum
(ours are 0.15 mm).

## The fix

| | shipped | here |
|---|---|---|
| vias | 3664, **3655 inside pads** | 2489, **0 inside pads** |
| topology | 2 dedicated vias per LED | **1175 shared** (one via, two LEDs) + 1300 single |
| stubs | - | 3650 at 0.15 mm |
| coverlay dam | n/a | min **0.110 mm** |
| DRC / ERC | 0 / 0 | **0 / 0** |
| chains | 4 | **4, walked LED by LED** |
| components moved or rotated | - | **0** |

Orthogonal neighbours' same-net power pads sit exactly **1.02 mm** apart, so one
via at the midpoint serves both with a short stub to each. All shared vias are
**vertical** - a mixed horizontal/vertical pattern was rejected by the owner on
sight, and uniformity costs nothing.

## Scripts

| script | what it does |
|---|---|
| `pattern_search.py` | geometry, clearance and routing primitives - the others exec it |
| `solve_vonly.py` | the solver: vertical-only shared vias + singles |
| `apply_shared.py` | writes the solution into the board |
| `verify_connectivity.py` | every LED power pad reaches a via |
| `chain_walk.py` | walks all 4 chains from J1, proves order |
| `backplane_shared.py` | every via lands on its own back plane |
| `phase1_bite.py` | **liveness** - injects 8 faults, proves DRC notices |
| `check_untouched.py` | proves no component moved or rotated |
| `render.py` | layer-aware images for human review |

Run order: `solve_vonly.py 0.35 0.15 0.15` -> `apply_shared.py` -> refill zones
-> `phase1_bite.py` -> the verifiers.

## Still to do

See `../docs/VERIFICATION.md` phases 2-6. Nothing here has been promoted into
`../deliverables/`.
