# LEDsFlexV6 — the eye panel

**100.32 × 88.32 mm**, 0.12 mm two-layer polyimide flex, **1825 RGB LEDs**.
Two of them, one per eye. Fab files in `deliverables/GEM-FAB-latest.zip` under
`3-LEDsFlexV6/`.

This is the part the whole product exists for: the thing that sits in the eye
socket and lets the wearer see out.

---

## Build

| | |
|---|---|
| size | 100.32 × 88.32 mm (the board file says 100.42 — the 0.1 mm is Edge.Cuts line width; the fab cuts the centre line) |
| thickness | **0.12 mm** |
| layers | 2 |
| copper | **0.5 oz** outer |
| dielectric | 25 µm polyimide |
| finish | ENIG, 1 U" gold |
| coverlay | black, both sides, PI 12.5 µm / AD 15 µm |
| stiffener | **polyimide 0.2 mm, under J1 only** |

> **0.12 mm, not 0.11.** JLCPCB pairs 0.11 mm flex with 1/3 oz copper only; 0.5 oz
> requires 0.12. The 0.01 mm is below the resolution of anything that depends on it.

---

## The grid, and the holes

A **49 × 49 lattice on a 1.69 mm pitch** — 2401 sites.

| | |
|---|---|
| LEDs | **1825** |
| relief openings | **576** (24 × 24, 3.38 mm pitch, r = 0.731 mm) |
| | 1825 + 576 = 2401 |

**The openings are not spaces between LEDs — they replace LEDs.** 24 % of the
grid is a hole you can see and breathe through. That is the product: the
see-through field from the history, built at scale.

> **Why 1.69 mm.** It is not a preference — it is the smallest pitch where a data
> link still fits the channel between an opening and a pad:
> `1.690 − 0.731 − 0.520 = 0.439 mm` of channel, against
> `0.10 trace + 0.1016 clearance + 0.20 copper-to-edge = 0.4016 mm`.
> **0.037 mm of margin.**

---

## Parts

| ref | part | LCSC | qty |
|---|---|---|---|
| LED1–1825 | **TZ-H1010-RGB** (built-in IC) | C41347988 | 1825 |
| C1–1825 | 100 nF 0201 | C5142565 | 1825 |
| R1–R4 | 330 Ω 0402 | C25104 | 4 |
| J1 | JST SH SM10B-SRSS-TB | C160409 | 1 |

**LEDs on the front, capacitors on the back** — one decoupling cap per LED,
sitting directly behind it.

### The LED

| | |
|---|---|
| package | SMD-4P, 1 × 1 mm, pads 0.37 × 0.37 mm |
| drive | **5 mA constant current per die**, 15 mA per LED at full white |
| VDD | **3.5 – 5.5 V** |
| data | 800 kbps, DI → DO chained |
| series resistor | ~500 Ω suggested; **330 Ω** fitted |

**Constant current matters:** IR drop does not change what an LED draws. The only
requirement is that **VDD stays above 3.5 V** at every LED. On a 5 V rail that is
a 1.5 V budget.

---

## Power, one eye

| | |
|---|---|
| total at the 15 W cap | **1328.5 mA** |
| — its own quiescent | 638.8 mA (1825 × 0.35 mA) |
| — its channel share | 689.8 mA |
| J1 connector limit | 2500 mA — **53 % used** |
| temperature at the cap | 68.6 °C |

J1 carries three +5 V contacts, three GND, and four data.

---

## The four chains

Walked LED by LED from the connector:

```
J1 pad 10 -> DATA4 -R2-> DIN_A ->  444 LEDs, ends at LED12
J1 pad  8 -> DATA3 -R4-> DIN_B ->  444 LEDs, ends at LED24
J1 pad  6 -> DATA2 -R3-> DIN_C ->  444 LEDs, ends at LED36
J1 pad  4 -> DATA1 -R1-> DIN_D ->  493 LEDs, ends at LED1825
                                  ----
                                  1825, each exactly once
```

**Unequal on purpose** — the eye is not a rectangle, and the wire order follows
its shape. The last LED of each chain has its data-out unconnected, which is
correct.

The mapping lives in `panel_chain_map.csv` and is **generated** into the
firmware's `panel_map.h` and the app's `panelMap.js`. Never hand-edited.

---

## Planes

| zone | layer | note |
|---|---|---|
| +5 V | B.Cu | the LED supply |
| GND | B.Cu | interleaved with it |
| GND | F.Cu | **a 295 mm² strip by the tail only — not a field pour** |

The front is given over to data routing. **Every LED power pad therefore needs a
via to reach the back** — there is no front plane to connect to in the LED field.

---

## The open defect — via-in-pad

**All 3650 power vias on the shipped revision sit inside the LED solder pads.**

JLCPCB's flex guidance, Tip 3:

> *"Avoid designing vias in pads in FPC, as unlike rigid PCBs, FPC cannot do resin
> plugging for such holes, leading to solder wicking."*

Filling is unavailable on flex at **any layer count or via size** — the flex order
form has no via-covering option, and POFV needs a 0.20 mm hole minimum against our
0.15 mm.

Severity is bounded by thickness: a 0.15 mm hole on 0.12 mm flex can absorb
**15.5 %** of the paste on a 0.37 mm pad. The same via on 1.6 mm rigid would
absorb 207 %. **Thin flex is what makes it survivable rather than certain.**

### The fix, in `panel-v6-work/`

| | shipped | reworked |
|---|---|---|
| vias | 3664, **3655 in pads** | 2489, **0 in pads** |
| topology | 2 dedicated per LED | **1175 shared** (one via, two LEDs) + 1300 single |
| coverlay dam | n/a | min **0.110 mm** |
| DRC / ERC | 0 / 0 | **0 / 0** |
| components moved or rotated | — | **0** |

Orthogonal neighbours' same-net power pads sit exactly **1.02 mm** apart, so one
via at the midpoint serves both with a short stub each. All shared vias are
**vertical** — a mixed pattern was rejected on sight and uniformity costs nothing.

**Not yet shipped.** Verification phases 2–6 remain: see `docs/VERIFICATION.md`.

---

## Ordering

Via geometry is **0.15 mm hole / 0.35 mm pad**, which is JLCPCB's **extreme
2-layer tier** (0.10/0.30, extra cost) rather than regular (0.30/0.55). You do not
select this on the form — **JLCPCB prices it from the gerbers** during the audit.
`Confirm Production file: Yes` is what gets you a say before it is built.

0.55/0.30 regular-tier vias were tested and reach only 68 % of LEDs, so the
surcharge stands.
