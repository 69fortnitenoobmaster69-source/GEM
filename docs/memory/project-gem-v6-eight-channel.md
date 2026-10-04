---
name: project-gem-v6-eight-channel
description: "Sep 20 2026: firmware retargeted from 2x784 V4 panels to 2x1825 V6, all 8 LED channels live; SHIPPED BACKEND IS RMT IN TWO PASSES OF FOUR, not the LCD_CAM i80 designed below; the quiescent floor more than doubled"
metadata: 
  node_type: memory
  type: project
  originSessionId: 1fb3d946-566d-441a-adc4-5213159b4d46
  modified: 2026-10-02T06:44:17.332Z
---

**Done 2026-09-20.** The owner's requirement was blunt: the V6 panel is 1825 LEDs,
there are two of them, all eight channels must be used, "or the whole LED display
thing the whole purpose of it will not matter the whole project will be scrapped."
Both halves shipped. Supersedes the ceiling claimed in [[project-gem-j4-dark]].

## The panel, measured not assumed

`tools/verify_panel_map.py` (in the repo, needs KiCad's python) checks
`artwork/v6_chain_map.json` against `LEDsFlexV6.kicad_pcb`:
1825 footprints vs 1825 cells, set-identical on a grid derived from real XY, zero
collisions; 1821 two-LED link nets == 1825 − 4 chains; and each chain walked
DOUT→DIN from its DIN_x head, **IDENTICAL in order** cell for cell.

- **49×49 lattice, 1825 LEDs.** Even rows carry all 49 columns, odd rows only the
  even ones: 25×49 + 24×25 = 1825. **576 cells have no LED.**
- **Four chains split by COLUMN**, lengths **444/444/444/493** — not equal, and the
  long one is always the last chain of a panel.
- Pad 4 = DIN, pad 1 = DOUT. Each DATAn reaches the panel through a series resistor.

## The crossings cancel — do not re-derive this, trust the table

Controller: GPIO → series R → 74AHCT541 → series R → J3/J4, and the buffer outputs
land on J3 in **reverse** pin order (SH_OUT1→J3.10). Panel: J1 → series R → DIN_x,
and those cross too (**DATA1→DIN_D**, DATA4→DIN_A). Two crossings, so GPIO order
equals chain order:

| IO4/IO15 → .10 → chain 0 | IO5/IO16 → .8 → chain 1 | IO6/IO17 → .6 → chain 2 | IO7/IO18 → .4 → chain 3 (493) |

IO4-7 are **all** panel A (J3); IO15-18 are **all** panel B (J4). The old HW_BRINGUP
claim "IO4, IO6 = panel 0; IO5, IO7 = panel 1" was wrong, as was "IO4 / J3.5" — J3.5
is GND. Fixed in the doc.

## The 4-channel ceiling was an RMT ceiling, not a board one

`SOC_RMT_TX_CANDIDATES_PER_GROUP` is 4.

> **CORRECTED 2026-10-02 — THE i80 BACKEND BELOW IS NOT IN THE SHIPPED FIRMWARE.**
> `GEM-FIRMWARE-latest.zip` contains **no `hal_led_i80.c`, no `gem_ws_i80.h`, no
> `test_i80.c` and no `esp32s3_rmt` environment** — only `esp32s3` and `esp32s3_noleds`.
> Verified by reading the delivered zip, not inferred.
>
> What ships instead: **four RMT channels, two passes per frame**, in `hal_led_rmt.c`.
> `N_PASS = GEM_LED_CHAINS / N_CHAN = 2`; the GPIO matrix re-points the four RMT output
> signals between passes (`esp_rom_gpio_connect_out_signal`), reading the signal index
> back out of the matrix rather than assuming it. Pass 1 is panel 0, pass 2 is panel 1,
> so the seam falls BETWEEN the eyes, never inside one — a half-frame of lag between two
> eyeballs looking the same way is invisible; a vertical discontinuity across a moving
> iris is not. It cannot tear: all eight chains are staged into the driver's own buffers
> before `commit()`, and `wait_done()` does not return until pass 2 has latched.
>
> The cost is arithmetic, not risk: 493 × 24 bits × 1.25 µs + 300 µs latch + 750 µs
> stagger = 15.84 ms per pass, **31.7 ms per frame, a hard ~31.5 fps ceiling** — so fps
> defaults to **24** and clamps at **30** (was 30/60 against ~84 fps).
>
> `hal_led_rmt.c:11-31` records why i80 was NOT taken: it would replace the one subsystem
> whose risk is written down, mitigated and counted (the 60 µs refill deadline, the
> underrun counter, `worst_refill_us` on the phone during a soak), and it could not be
> compiled or measured on the machine the port was done on. Shipping an unbuilt DMA driver
> into the one path that can damage 3650 LEDs was judged the worse trade. **Do not
> "restore" the i80 files — they were deliberately not taken.** The notes below are kept
> because they are correct about the peripheral and are the starting point if 30 fps ever
> becomes a requirement.

**The i80 design, NOT SHIPPED — kept for the day it is needed:**
**`SOC_LCD_I80_BUS_WIDTH` is 16**, and `libesp_lcd.a` already ships for esp32s3.
`hal_led_i80.c` would drive 8 lanes as one GDMA transfer — one byte per time slot,
bit L = lane L's level.

- 1 WS2812 bit = **3 slots** at 2.4 MHz → T0H 416 ns, T1H 832 ns (WS2812B wants
  400±150 / 800±150). pclk is derived from `gem_led_timing_t`, so bring-up retuning
  still works.
- `dc_gpio_num` **must be ≥ 0** (`cs_gpio_num` may be −1). WR=IO38, DC=IO39 — both
  unconnected module pads. Free non-strapping non-PSRAM GPIOs: **10, 11, 38-42**.
- `esp_lcd_panel_io_tx_color(io, -1, ...)`: **cmd = −1 skips the command phase**
  (`cmd_value >= 0 ? cmd_cycles : 0`).
- **Stagger with a shared clock** = leading idle slots per lane; a WS2812 cannot tell
  a longer lead-in from a longer reset. 8 lanes × **125 µs** = one 1 kHz PWM period
  (was 250 µs for 4 lanes) — `gem_cmd.c` default changed.
- 42,664 B DMA + 11,832 B staging ≈ 53 KB heap. Frame 15.97 ms → **62 fps ceiling**.
- **underruns is structurally zero**, not hopefully zero: one transfer, no refill.

The encoder would live in a portable `gem_ws_i80.h` so a `test_i80.c` could encode 8 lanes
and read them back on the PC — a wrong lane/bit-order is a *valid* DMA transfer that just
lights the wrong LEDs, so it must be tested off-hardware. (Neither file exists in the
shipped tree; see the correction above.)

## The honest cost: the quiescent floor

0.35 mA/LED is a part property, so 1568→3650 LEDs takes the floor from **548.8 mA to
1277.5 mA** (~1.80 A at the cell). Consequences that are facts, not policy:

- **Any panel cap at or below 1.2775 A is unsatisfiable at any brightness.** 1.0 A
  used to be an ordinary setting. `led_brightness_for_cap` already returned 0 for
  this and documented it; the *tests* were asserting the impossible.
- Full white at the 3.11 A cap: brightness **8/256, was 27**. The C′ cap buys **407**
  single-colour LEDs at full duty, **was 553**.
- Net effect: 2.33× the pixels at roughly the same total light.

## Traps hit

- `gem_frame_t.rgb` must be **GEM_PANEL_SLOTS (1826)**, not LEDS_PER_PANEL — the 576
  empty cells all map to a discard slot. Three simulators wrote
  `sizeof(frame.rgb)`, putting 3 bytes between panels and silently **rotating panel
  1 by one LED**; it looked exactly like a mapping bug.
- Bash heredocs in this environment **collapse backslashes** — `sim_out\test.exe`
  became a tab. Use Write/Edit for backslash-heavy content.
- `hal_led_rmt.c`'s `CHAIN_PIN[GEM_LED_CHAINS]` with 4 initialisers silently became
  8 entries with **GPIO0** (a strapping pin) in the tail. Capped at `RMT_LANES 4`.
- A `uint8_t seen[]` counter overflowed at 576 cells (576 mod 256 = 64).

Both environments in the shipped `platformio.ini` build (`esp32s3`, `esp32s3_noleds`;
there is no `esp32s3_rmt`); `build_tests.bat`
exit 0, ALL HOST TESTS PASSED, golden image 0 differing pixels.

Related: [[project-gem-fw-panelmap-bench]], [[project-gem-panel-v6-dense]],
[[reference-esp32-idf-build-traps]], [[project-gem-thermal-ceilings]]
