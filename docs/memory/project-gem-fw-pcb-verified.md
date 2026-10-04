---
name: project-gem-fw-pcb-verified
description: "Sep 21 2026: every firmware pin and all 8 LED chains traced through the exported netlists to the parts they drive; what was confirmed, and the two firmware comments that are now stale"
metadata: 
  node_type: memory
  type: project
  originSessionId: 1fb3d946-566d-441a-adc4-5213159b4d46
  modified: 2026-09-21T12:47:05.496Z
---

Owner asked to check the firmware against the PCBs "via actual code and not words said
there". Done from XML netlists (`kicad-cli sch export netlist` -> `C:\temp\gem_checks\sch\`)
walked by `power_trace.py` / `power_trace2.py` / `chain_trace.py`. **18 of 18 GEM_PIN_*
defines match**; nothing in the firmware is pointing at the wrong pad.

**The eight chains, end to end** - GPIO -> 100R -> U5 74AHCT541 (An->Yn) -> 100R -> DATA_x
-> J3/J4 pin -> panel J1 same pin -> 330R -> DIN_x:

| GPIO | U5 | ctrl net | hdr pin | panel | chain |
|---|---|---|---|---|---|
| 4 / 15 | A1->Y1 | DATA_A4 / B4 | 10 | DATA4 | A, 444 |
| 5 / 16 | A2->Y2 | DATA_A3 / B3 | 8 | DATA3 | B, 444 |
| 6 / 17 | A3->Y3 | DATA_A2 / B2 | 6 | DATA2 | C, 444 |
| 7 / 18 | A4->Y4 | DATA_A / B | 4 | DATA1 | D, 493 |

**The "two reversals cancel" claim in `gem_power_seq.h` is TRUE** - confirmed from the
netlists, not the comment. Controller reverses (Y1->DATA_A4), panel reverses again
(DATA4->DIN_A). GPIO order really is chain order A,B,C,D. Do not "fix" it.

**Strap-dependent things that could have been silently wrong, all correct:**
- U7 pin 1 SDO/SA0 -> GND, so 0x6A, matching `GEM_IMU_I2C_ADDR`. (WHO_AM_I is also 0x6A -
  different thing, same number.)
- MK1 pin 2 SELECT -> GND = the LEFT PDM slot; `hal_mic_pdm.c` defaults LEFT.
- R1 = R2 = 220k, ratio exactly 2, matching `gem_vbat_mv()`'s `x2`.
- U1 pad 39 is IO1 = ADC1_CH0 = `VBAT_CHAN ADC_CHANNEL_0`.
- CHG_STAT has R7 pulling to +3V3, so active-low, matching `== 0 ? 1 : 0`.
- U5's ~OE1/~OE2 both hard-tied GND on +5V unswitched - exactly the hazard the power
  sequence exists for.

**Two firmware comments are now stale (no logic wrong, fix only if asked):**
1. `gem_power_seq.h` says BOOST_EN "has NO pull resistor - the net has exactly two pads".
   The board has **R36, 10k to GND**, as well as U1.12 and U2.2.
2. Same file says the data lines have **33R** series. The board has **100R** on the
   controller and **330R** on the panel, so its ~130 mA/line hazard figure is ~4x high.

**App package -> firmware is proved by running both**, not reading either: `build_tests.bat`
runs node on the app's own `tools/emit_stream.mjs` and feeds the bytes to the C decoder ->
"the app and the firmware agree byte for byte", 49x49 read from `panelMap.js`.
`check_replies.mjs` needs the firmware's output dir as argv[2] (`...\4-firmware\sim_out`) or
it reports FAIL for missing .bin files - that is not a real failure.

**Panel data in the zips was already current** - regenerating `panel_chain_map.csv` from the
final board differs only in float formatting (`12.05` vs `12.049999`) and 600 rows writing
`-90` instead of `270`. `verify_panel_map.py` IDENTICAL, `check_panel.mjs` identical.

All three zips now carry `schematics/` (firmware, app) or `SCH_<board>_EXP3.pdf` per board
folder (fab). Report: `dad\00-SYSTEM-CHECK.md`.

**2026-09-21 addendum - pull-downs and USB flashing.** The firmware docs (README "ONE THING
THAT NEEDS YOUR DECISION", HW_BRINGUP section 0, main.cpp header) said the 8 data lines and
LED_PWR_EN have no pull-downs and asked the owner to decide. The rev2 netlist has
**R45-R52 10k on SH_IN1-8** (the U5 74AHCT541 input side of the 100R R21-R24/R37-R40) and
**R53 10k on LED_PWR_EN** (IO9 -> Q2 2N7002 gate, beside R16 100k). README + HW_BRINGUP
section 0 corrected in the zip; the main.cpp comment was left so the shipped bins are exactly
the archive's source (no rebuild). **USB-C flashing is real**: J2 D+/D- -> U6 USBLC6 ->
U1.14/U1.13 native USB-Serial/JTAG, CC1/CC2 5.1k, BOOT=SW2/IO0/R20, RESET=SW1/EN/R19+C24,
`ARDUINO_USB_MODE=1` + `USB_CDC_ON_BOOT=1`. **VBUS feeds only C5 and U6 - the battery must
be plugged in to flash.** Blank module: hold BOOT, tap RESET, release BOOT once; after that
esptool auto-resets. How the images were proved: [[reference-esp32-image-proof]].

Related: [[project-gem-delivered-zips-are-truth]], [[project-gem-batp-bottleneck]],
[[project-gem-v6-eight-channel]], [[project-gem-j4-dark]]
