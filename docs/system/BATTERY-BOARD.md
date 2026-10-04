# GEMPack1 — the battery board

**48 × 30 mm**, 2-layer 1.6 mm FR4. Fab files in
`deliverables/GEM-FAB-latest.zip` under `2-GEMPack1/`.

> 48.00 × 30.00 mm measured off the shipped `Edge_Cuts.gbr`. The 48.1 × 30.1
> sometimes quoted is the outline *including* its 0.1 mm line width — the fab
> cuts the centre line.

---

## What it does

Sits between the cell and the controller and does three things:

1. **Protects the cell** — over-current, over-discharge, short circuit
2. **Charges it** from USB-C
3. **Delivers power** to the controller over XT30

---

## The cell

A **10 Ah Li-ion pack**. The printable case in `GEM_Cases.zip` is
**209.4 × 67.1 × 18.9 mm**, regrown specifically for it.

> **Cell internal resistance is a real selection criterion, not a detail.**
> At the firmware's cap with the cell at 3.70 V:
>
> | | 60 mΩ pouch cell | 6 mΩ high-discharge cell |
> |---|---|---|
> | cell current | 5.59 A | 5.06 A |
>
> A high-resistance cell sags harder, which makes the firmware's supply governor
> pull brightness down sooner. **The cell must be ≤ 20 mΩ.**

---

## Protection

**FS8205A ×4 (Q1–Q4)** in the ground return:

```
cell + ──► J3.1 (BATP) ──[board copper]──► J2.2 ──┐
cell − ──► J3.2 (BATN) ──► Q1..Q4 ──► GND ──► J2.1 ──┤ XT30
                                                      │
                            GEMv1 J1.2 (VBAT) ◄───────┘
```

**XT30 polarity is consistent:** pack `J2` pin 1 = GND, pin 2 = BATP; the
controller's `J1` matches.

> XT30 polarity has bitten this project before. KiCad's AMASS XT30 footprints are
> **pad 1 = NEGATIVE, pad 2 = POSITIVE** across all six variants. Wiring pin 1 to
> + reverses the battery. Always check against the footprint's own silk and fab
> markers. See `memory/reference-xt30-easyeda-numbering.md`.

---

## Charging

| | |
|---|---|
| actual charge current | **1.985 A**, not the 3 A the part suggests |
| charging while the system runs | **never completes** — the load takes the headroom |
| `CHG_STAT` | **a dead net** — the status output goes nowhere |

Those three are measured facts, recorded in `memory/project-gem-charging.md`.
Charge with the system off.

---

## Limits it imposes

| | |
|---|---|
| cell | 10 Ah, **≤ 20 mΩ required** |
| full chain draw at the 15 W cap | 14.673 W across 26 checked limits, **0 exceeded** |
| cell current, 6 mΩ cell | 5.06 A |
| what bounds loop current now | the boost's 8.00 A switch limit (F1 was deleted) |

---

## The low-voltage end

`GEM_VSENSE_FLOOR_MV = 3100`. The firmware's governor walks the panel current cap
down as the terminal reading approaches it, so the rail is kept **off** the floor
rather than reacting once it arrives.

The floor guards the **cell**, not the ESP32 rail — since the D4/D5 diode-OR, the
buck holds +3V3 at 3.318 V off +5 V however far the cell has sagged.

> Earlier revisions had **cutoff chatter** — the system would trip, unload,
> recover, re-load and trip again. Fixed by the supply governor. The lesson: a
> *loaded* trip point and an *unloaded* recovery point are not one number.
> See `memory/reference-gem-cutoff-chatter.md`.
