# GEMv1 — the controller board

**76 × 53 mm**, 4-layer rigid, 1.6 mm FR4. Fab files in
`deliverables/GEM-FAB-latest.zip` under `1-GEMv1/`.

> Measured off the shipped `GEMv1-Edge_Cuts.gbr`, not from a project folder.
> An earlier 70 × 47 mm revision exists and is **not** what ships — the
> delivered board is the EXP3 lineage, which grew to fit the octal buffer.

---

## What it does

Three jobs:

1. **Convert power** — cell voltage up to +5 V for the LEDs, and down to +3V3 for
   the logic
2. **Run the firmware** — ESP32-S3, the IMU, the microphone, Bluetooth LE
3. **Drive the panels** — 8 data lanes through a level shifter to J3 and J4

---

## The main parts

| ref | part | job |
|---|---|---|
| **U1** | ESP32-S3-WROOM-1-**N16R8** | the processor, 16 MB flash / 8 MB octal PSRAM |
| **U2** | TPS61088 | boost, VBAT → +5 V |
| **U4** | TLV62569 | buck, → +3V3 for ESP32 / IMU / mic |
| **U5** | **74AHCT541** (octal, TSSOP-20, C50989) | 3.3 V logic → 5 V LED data, **8 lanes in one package** |
| **Q1** | AO4407A | load switch, +5V → +5VSW |
| **D4/D5** | RB521S-30 | the diode-OR feeding U4 |
| **L1** | 2.2 µH | boost inductor |
| — | LSM6DS3TR-C | IMU, on IO47/48/14 |

---

## Power

```
J1.2 VBAT ─┬─► L1 ─► U2 boost ───────────► +5V ─► Q1 ─► +5VSW ─► J3/J4 pins 1,2,3
           │                               │
           └──► D4 ──┐          ┌── D5 ◄───┘
                     ├─► U4 buck ─► L2 ─► +3V3
                     └──────────┘
```

**The diode-OR is not optional wiring — it is what makes U4 safe to feed from
+5 V.** U4 takes whichever of VBAT or +5 V is higher, so the 3.3 V rail measures
**3.318 V and holds** however far the cell sags. Before this change it tracked
the cell down.

> **Never move U4 to +5 V alone.** The boost's enable is pulled *down*; a
> +5V-only U4 deadlocks at boot and the board will not start.
> See `memory/reference-gem-u4-boot-deadlock.md`.

`F1` was deleted on 2026-10-02. The boost's **8.00 A switch limit** is what bounds
loop current now.

---

## Data out

8 lanes — 4 per eye — leave the ESP32 at 3.3 V, pass through **U5, a 74AHCT541
octal buffer**, and exit on **J3** (left eye) and **J4** (right eye), 10-way JST
SH each. Three contacts are +5VSW, three are GND, four carry data.

Each lane carries **two series resistors**, doing different jobs:

| | |
|---|---|
| **100 R** before the buffer | GPIO → `SH_INn`. Limits current into the AHCT input |
| **33 R** after the buffer | `SH_OUTn` → `DATA_*`. Edge-rate damping into the flex |

> **The lane order reverses at the connector.** `SH_OUT1` lands on J3 pin **10**
> and `SH_OUT4` on J3 pin **4**, because the 541's outputs run Y8…Y1 across pins
> 11–18. So IO4 drives one of the panel's 444-LED chains and **IO7 drives the
> 493-LED one** — exactly what the firmware's own pin comment claims. Verified
> pad by pad; the full trace is in `PROGRAM-MAP.md`.

> **U5's two `~OE` pins (1 and 19) are tied to ground and it runs from the
> UNSWITCHED +5 V.** It
> is live whenever the boost is, and can never tri-state. That is why the
> firmware drives the data pins low in a `constructor(101)`, and why **rev2 fits
> 10 k pull-downs on IO4–7 and IO15–18** to cover the ROM-bootloader window the
> firmware cannot reach. Without them, a floating input oscillates and pushes
> ~130 mA per line into unpowered LEDs.

---

## Limits

| | |
|---|---|
| per connector (J3 / J4) | **2500 mA** — 3 contacts × 1 A, derated |
| one eye draws, at the 15 W cap | **1328.5 mA** — 53 % of that |
| boost switch limit | 8.00 A |
| controller temperature at the cap | 60.9 °C |
| **ESP32-S3-N16R8 rating** | **−40…+65 °C**, not 85 — octal PSRAM parts are derated |

> **PSRAM ECC in firmware raises the N16R8 limit to 85 °C** for about 0.5 MB of
> RAM. 20 °C of headroom for a config flag — it is enabled, which is why the build
> compiles the SDK from source.

---

## Flashing

USB-C, but **the board is not powered from USB** — VBUS reaches only the ESD
chip. The battery, or 3.7 V on J1, must be connected or the PC sees nothing.

See `FIRMWARE.md` and the firmware's `docs/HW_BRINGUP.md`.
