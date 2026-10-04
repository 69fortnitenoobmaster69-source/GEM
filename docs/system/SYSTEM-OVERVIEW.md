# System overview — how the three boards, the firmware and the app fit together

**This describes the real product.** Every number is taken from the fab files,
the firmware source, or `deliverables/00-SYSTEM-CHECK.md`.

For where the idea came from, see `docs/product/PRODUCT-HISTORY.md` — that file
is history and its numbers are obsolete by design.

---

## The pieces

```
                        ┌──────────────────────────────┐
   phone / browser ─BLE─►│  GEMv1   controller board    │
   (the app)             │  ESP32-S3-WROOM-1-N16R8      │
                         │  76 x 53 mm, 4 layers        │
                         └───┬──────────────────┬───────┘
                             │ J3               │ J4
                   8 data lanes + power    (same, other eye)
                             │                  │
                  ┌──────────▼──────┐  ┌────────▼────────┐
                  │ LEDsFlexV6  (L) │  │ LEDsFlexV6  (R) │
                  │ 1825 LEDs       │  │ 1825 LEDs       │
                  │ 100.32x88.32 mm │  │                 │
                  └─────────────────┘  └─────────────────┘
                             ▲
                             │ XT30
                  ┌──────────┴──────────┐
                  │ GEMPack1  battery   │
                  │ 48 x 30 mm          │
                  │ protection + charge │
                  └──────────┬──────────┘
                             │
                        10 Ah Li-ion cell
```

| board | size | job |
|---|---|---|
| **LEDsFlexV6** ×2 | 100.32 × 88.32 mm, 0.12 mm flex | the eyes — 1825 RGB LEDs each |
| **GEMv1** | 76 × 53 mm, 4-layer 1.6 mm FR4 | the brain and the power conversion |
| **GEMPack1** | 48 × 30 mm, 2-layer 1.6 mm FR4 | cell protection, charging, and the path to the controller |

Plus **firmware** on the ESP32-S3, and an **app** that talks to it over
Bluetooth LE.

---

## The power path, end to end

Taken from the board copper, not the schematic symbol names:

```
10 Ah cell + ──► GEMPack1 J3.1 (BATP) ──[board copper]──► J2.2 ──┐
         − ──► J3.2 (BATN) ──► FS8205A x4 (Q1..Q4) ──► GND ──► J2.1 ──┤ XT30
                                                                      │
GEMv1 J1.2 (VBAT) ◄───────────────────────────────────────────────────┘
        │
        ├─► L1 2.2 uH ─► U2 TPS61088 boost ──────────► +5V
        │                                              │
        │                            ┌── D4 ───────────┤   diode-OR
        └────────────────────────────┤                 │
                                     └── D5 ◄──────────┘
                                          │
                                   U4 TLV62569 buck ─► L2 ─► +3V3
                                          (ESP32, IMU, microphone)

+5V ─► Q1 AO4407A load switch ─► +5VSW ─► J3 pins 1,2,3
                                        └► J4 pins 1,2,3 ─► panel J1 pins 1,2,3
```

### Why the diode-OR matters

`U4`'s input is a **diode-OR (D4/D5, RB521S-30)** from VBAT and +5 V, so the
3.3 V buck takes whichever is higher. Before that change the 3.3 V rail tracked
the cell down as it discharged; now it measures **3.318 V and stays there**
however far the cell has sagged.

> **Do not "simplify" this by feeding U4 from +5 V alone.** The boost's enable is
> pulled *down*; feeding U4 only from the boost creates a deadlock where neither
> can start. That is recorded in `memory/reference-gem-u4-boot-deadlock.md`.

---

## The power budget

The ceiling is an **owner decision: 15 W total.**

| | |
|---|---|
| whole-device panel cap | **2657 mA** (15.0 W less a 1.00 W electronics reserve) |
| quiescent, both panels | 1277.5 mA (3650 LEDs × 0.35 mA) |
| channel budget, both eyes | 1379.5 mA |
| **one eye, total** | **1328.5 mA** |
| per-eye connector limit (J3/J4) | 2500 mA — 3 contacts at 1 A, derated |
| measured at that cap | board 14.63 W, panel 68.6 °C, controller 60.9 °C |

Because the LED is **constant current**, voltage drop does not change what it
draws. The only requirement is that **VDD stays above 3.5 V** at every LED.

---

## The data path

Each panel is driven by **four independent chains**, so eight lanes total across
both eyes. They leave the ESP32 through a **74AHCT541 octal buffer (U5)** —
3.3 V logic will not reliably clock a 5 V LED — and arrive at the panel's J1.

All 18 of the firmware's pin constants were checked against the shipped board's
copper and all 18 agree. The whole trace, GPIO to LED, is in `PROGRAM-MAP.md`.

Walked LED by LED from the connector (`scripts/chain_walk.py`):

```
J1 pad 10 -> DATA4 -R2-> DIN_A ->  444 LEDs, ends at LED12
J1 pad  8 -> DATA3 -R4-> DIN_B ->  444 LEDs, ends at LED24
J1 pad  6 -> DATA2 -R3-> DIN_C ->  444 LEDs, ends at LED36
J1 pad  4 -> DATA1 -R1-> DIN_D ->  493 LEDs, ends at LED1825
                                  ----
                                  1825, each exactly once
```

The chains are **unequal on purpose** — the artwork is not a rectangle, and the
wire order follows the eye shape. Each passes through a **330 Ω series resistor**
(R1–R4) before the first LED.

> The last LED of each chain has its data-out going nowhere. That is correct —
> it is the end of the chain.

---

## Who owns which decision

| decision | lives in |
|---|---|
| what a frame looks like | app → firmware `gem_frame` / `gem_anim` |
| what a frame costs in current | firmware `led_power_cap` |
| how bright it is allowed to be | firmware, from the cap and the measured rail |
| when the cell is too flat | firmware `batt_cutoff` |
| which LED is at which lattice site | `panel_map.h` (firmware) and `panelMap.js` (app), both **generated** from the board |

**The panel map is generated from the board, never hand-written.** If the board
changes, regenerate both. A hand-edit here is how four chains all ended up
driving the wrong connector once — and ERC, DRC and parity were all blind to it.

---

## Read next

| | |
|---|---|
| the eye panel | `LED-PANEL.md` |
| the controller | `CONTROLLER-BOARD.md` |
| the battery board | `BATTERY-BOARD.md` |
| the firmware, file by file | `FIRMWARE.md` |
| the app, file by file | `APP.md` |
