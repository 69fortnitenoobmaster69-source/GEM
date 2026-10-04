---
name: project-gem-j4-dark
description: "SUPERSEDED Sep 20: all 8 channels now driven (see project-gem-v6-eight-channel). Kept for the original J4-dark finding that ERC/DRC/parity are blind to."
metadata: 
  node_type: memory
  type: project
  originSessionId: 1fb3d946-566d-441a-adc4-5213159b4d46
  modified: 2026-09-21T01:08:19.235Z
---

**The firmware lights only the panel on J3. J4 receives no data at all.**
Found 2026-09-20 tracing the board net-by-net against the firmware pin table.
Nothing in ERC, DRC or schematic parity can see this - both sides are internally
correct, they just disagree with each other.

**The board, traced end to end** (ESP32 -> series R -> 74AHCT541 -> series R ->
connector):

| GPIO | net | buffer | connector |
|---|---|---|---|
| IO4 | LED_D1 | SH_IN1/OUT1 | **J3** pin 10 (DATA_A4) |
| IO5 | LED_D2 | SH_IN2/OUT2 | **J3** pin 8 (DATA_A3) |
| IO6 | LED_D3 | SH_IN3/OUT3 | **J3** pin 6 (DATA_A2) |
| IO7 | LED_D4 | SH_IN4/OUT4 | **J3** pin 4 (DATA_A) |
| IO15 | LED_D5 | SH_IN5/OUT5 | **J4** pin 10 (DATA_B4) |
| IO16 | LED_D6 | SH_IN6/OUT6 | **J4** pin 8 (DATA_B3) |
| IO17 | LED_D7 | SH_IN7/OUT7 | **J4** pin 6 (DATA_B2) |
| IO18 | LED_D8 | SH_IN8/OUT8 | **J4** pin 4 (DATA_B) |

**The firmware** (`hal_led_rmt.c` CHAIN_PIN, `GEM_LED_CHAINS 4`) drives exactly
**IO4, IO6, IO5, IO7** - all four of which the board routes to J3.
`gem_power_seq.h` declares no pin at all for IO15/16/17/18, so nothing in the
firmware can ever reach J4.

**The firmware's own comment states the wiring it expects:**
`IO4 = J3.5 / IO6 = J3.7 / IO5 = J4.5 / IO7 = J4.7`. On this board J3.5, J3.7,
J4.5 and J4.7 are all **GND** - data sits on pins 4, 6, 8, 10. So the comment
predates this connector.

**Three separate disagreements:**
1. IO5 and IO7 carry panel B's data but land on J3 -> **J4 dark**.
2. The board has 4 data channels per panel; the firmware uses 2.
3. `GEM_LEDS_PER_PANEL 784` / `GEM_CHAIN_LEN 392` vs the shipped V6 panel BOM's
   **1825** LED placements - see [[project-gem-thermal-ceilings]]. The firmware
   is configured for the older, smaller panel.

**FIXED IN FIRMWARE 2026-09-20** - the board was left alone. Four files:
- `gem_power_seq.h` - added `GEM_PIN_LED_D5..D8` = 15,16,17,18 with
  `GEM_PIN_OK` static asserts (15 and 17 clear the 33-37 PSRAM range)
- `hal_led_rmt.c` - `CHAIN_PIN` = D1, D3, **D5, D7** = IO4, IO6, IO15, IO17,
  and the stale J3.5/J4.5 comment replaced with the traced wiring
- `hal_gpio_power.c` and `gem_power_seq.c` - both `DATA_PINS` arrays follow, so
  power-up/down still parks every driven line low before the rail moves
- `test/test_powerseq.c` - asserts on the driven set

`tools/build_tests.bat`: **exit 0, ALL HOST TESTS PASSED**, 28 pass lines. The
sequencing test now prints IO4/IO6/IO15/IO17 going low at t=0 and again on
power-down.

**SUPERSEDED 2026-09-20 - all eight channels are driven now.** The 4-channel limit
was an RMT limit, not a board one: the S3's LCD_CAM i80 bus is 8/16 lanes wide and
`hal_led_i80.c` drives all eight from one DMA transfer. The panel-count mismatch in
point 3 below is fixed too - the firmware is on the real 2 x 1825 V6 geometry. See
[[project-gem-v6-eight-channel]] for the whole thing, including the traced
GPIO->chain table, which corrects the connector pins in the table above.

The original finding, kept because the *reasoning* still holds: the S3 has 4 RMT TX
channels per group (`SOC_RMT_TX_CANDIDATES_PER_GROUP`), so driving all 8 needed a
different backend.
D2/D4/D6/D8 stay undriven and their 74AHCT541 outputs sit low via the R45-R52
pull-downs.

Related: [[project-gemv1-rev2]], [[project-gem-fw-panelmap-bench]]
