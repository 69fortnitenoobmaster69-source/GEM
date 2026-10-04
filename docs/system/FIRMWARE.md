# Firmware — what runs on the controller

Source: `deliverables/GEM-FIRMWARE-latest.zip`.
Target: **ESP32-S3-WROOM-1-N16R8** on GEMv1.

Status, in the firmware's own words: *"finished enough to test. It has never run
on a real board yet, because the boards are not built."* **14 test groups, all
passing**, on the host.

---

## The two rules that decide its shape

Both are stated at the top of `src/main.cpp`, and both exist because of a
specific hardware fact.

### Rule 1 — the data pins go low before anything else

`U5` is a buffer whose output-enable pins are **tied to ground**, running from
the **unswitched** +5 V rail. It can never tri-state and is live whenever the
boost is.

> **The comment in `main.cpp` is stale here, and the rule still holds.** It names
> `74AHCT125` with "all four `~OE` pins" — a 14-pin quad. The shipped board
> fits a **74AHCT541 octal** (TSSOP-20, C50989) with **two** `~OE` pins, 1 and
> 19, both wired to GND. So the part and the pin count in that comment are wrong
> and the architectural fact the rule depends on — permanently enabled, on the
> unswitched rail — is correct. Fix the comment, not the code.

A GPIO leaves reset as a **floating input**. A floating AHCT input oscillates and
pushes 5 V into the DIN pins of unpowered LEDs through their ESD diodes — about
**130 mA per line** after the 33 R series resistors, on parts fitted 3650 times.

So `gem_boot_guard()` is a `constructor(101)`, the earliest hook an Arduino image
has, and `setup()` repeats it.

> **What it cannot fix:** the ~200–300 ms of ROM bootloader before firmware runs.
> Only **10 k pull-downs on IO4–7 and IO15–18** close that window. Those are a
> board change, recorded in `docs/HW_BRINGUP.md`, and they are **fitted on rev2**.

The pin list is `DATA_PINS` in `hal_gpio_power.c`, with a **static assert on its
own length** — a short initialiser would silently park GPIO0 instead of a data
line.

### Rule 2 — core 1 belongs to the LEDs

The RMT refill interrupt has a **~60 µs deadline** and fires **~47,000 times a
second**. Core 1 runs the render task and nothing else that does work. BLE, the
IMU, the microphone and the ADC all live on core 0.

**Why it fires that often: 8 chains through 4 channels.** The ESP32-S3's RMT
group has only four TX channels, so a frame goes out in **two passes** — pass 1
is chains 0–3 (one eye), pass 2 is chains 4–7 (the other). The GPIO matrix is
re-pointed between passes and the outgoing pads are parked driven-low. About
15.84 ms a pass, **31.7 ms a frame**.

> The split is **by panel, not by half-eye**, on purpose: the two eyes latch
> ~16 ms apart, which reads as nothing. Splitting each eye in half would put the
> seam *inside* an eye, and a vertical break across a moving iris is visible.
>
> The LCD_CAM / I2S parallel peripheral is the textbook 8-lane answer and would
> halve the time. It is documented in `hal_led_rmt.c` as the considered
> alternative — **the shipped driver is RMT.**

Two consequences handled explicitly:

- every settings change happens on core 1 **between frames** — the BLE callback
  only ever enqueues
- NVS writes happen on core 1 between frames too, because a flash erase disables
  the instruction cache for milliseconds and would tear a frame in flight

---

## Layout

```
flash/              prebuilt images - nothing to compile
lib/gem_core/       the brain. Plain C. Runs on a PC and on the chip.
lib/gem_hal_esp32/  the part that talks to the actual chip
src/main.cpp        wiring and task setup
src/sim/            a fake board, so it can be tested with no hardware
test/               14 groups, all passing
tools/              art pipeline, panel-map generation, verification
docs/HW_BRINGUP.md  the ordered checklist for the day boards arrive
watch/              GIFs produced by running the real code
```

**`gem_core` has no ESP32 in it.** That is why the logic can be tested on a PC,
and it is why the tests mean something.

---

## `lib/gem_core` — the brain

### Power and safety

| file | what it decides |
|---|---|
| `gem_power_cfg.h` | **every power constant.** LED counts, per-channel current, the 15 W cap, the per-eye split, connector limits |
| `led_power_cap.c` | what a frame costs, and how bright it may therefore be |
| `batt_cutoff.c` | when the cell is too flat to continue |
| `gem_power_seq.c` | the order rails are brought up and down |
| `gem_lit_count.c` | how many channels a frame actually lights — the input to the cost |

Key constants, all per device unless stated:

```
GEM_N_LED_PER_PANEL        1825
GEM_N_PANELS                  2
GEM_I_CH_UA                5000   5 mA per die, 15 mA per LED at full white
GEM_I_LED_Q_UA              350   quiescent, per LED
GEM_I_PANEL_CAP_AS_BUILT_UA 2657000   15.0 W less a 1.00 W reserve
GEM_I_PANEL_CONNECTOR_UA    2500000   per panel, J3/J4
GEM_VSENSE_FLOOR_MV            3100
```

**The supply governor.** `g_cap_ua` starts at the 15 W ceiling and
`led_cap_for_vsense()` walks it **down** as the measured terminal voltage sags
toward `GEM_VSENSE_FLOOR_MV`. The point is to keep the rail *off* that floor
rather than react once it arrives.

> **Caveat the firmware states about itself:** this is an **average** current cap.
> If the LEDs' internal 1 kHz PWM phases align at the frame latch, the
> instantaneous peak is ~(1/duty) × the average. A scope measurement is still
> outstanding before the cap is trusted for transient stability.

### Picture generation

| file | what |
|---|---|
| `gem_frame.c` | assembles the frame that gets sent |
| `gem_anim.c` | animation state and timing |
| `gem_sdf.c` | signed-distance-field eye rendering |
| `gem_pose.c` / `gem_posemix.c` | where the eye is looking, and blending between poses |
| `gem_gemanim.c` | the GEM animation container format |
| `gem_asset.c` / `gem_assetplay.c` | stored artwork packages and playback |
| `gem_expr_hold.c` | holding an expression once triggered |
| `panel_map.h` | **generated** — which of the 49×49 lattice sites hold an LED, and the wire order of the four unequal chains |
| `artwork/` | the built-in eye art |

### Sensing — what drives expression

| file | what |
|---|---|
| `gem_audio_feat.c` | microphone → audio features |
| `gem_tone.c` | tone/pitch detection, which selects expression |
| `gem_head_motion.c` | IMU → where the eyes should look |
| `gem_input.c` | buttons |

**This is the decision from the history made real:** expression comes from
**sound, not cameras**. Cheaper in space, power and complexity.

> The IMU drives the eyes so they **lead** the head — look first, then turn.

### Talking to the app

| file | what |
|---|---|
| `gem_cmd.c` | command decoding — the wire protocol's firmware half |
| `gem_reply.c` | replies back to the app |
| `gem_store_fmt.c` | the stored-package format |

---

## `lib/gem_hal_esp32` — the chip-specific half

| file | what |
|---|---|
| `hal_led_rmt.c` | **the big one (31 KB)** — drives all 8 LED lanes over RMT |
| `hal_gpio_power.c` | rail switching and the `DATA_PINS` boot guard |
| `hal_adc_vbat.c` | battery voltage sensing — feeds the governor |
| `hal_imu_i2c.c` | LSM6DS3TR-C |
| `hal_mic_pdm.c` | PDM microphone |
| `hal_ble_nimble.cpp` | Bluetooth LE |
| `hal_nvs.c`, `hal_store_flash.c` | settings and artwork storage |
| `hal_led_null.c` | a backend that lights nothing — this is the **"noleds"** build |

Swapping `hal_led_rmt` for `hal_led_null` is what makes the first bring-up step
safe: everything powers up and talks to the phone, but no pixel ever lights.

---

## Building and flashing

```powershell
$env:PLATFORMIO_CORE_DIR = 'C:\pio_gem'
python -m platformio run
```

Three traps, all from the firmware's own README:

- **PowerShell, not Bash**
- it is `python -m platformio`, **not `pio`** — `pio` is not installed
- `PLATFORMIO_CORE_DIR` must be set **first**, in the same window

> **Why:** the build compiles Espressif's SDK from source to enable **PSRAM ECC**.
> That compiler refuses any path containing a space, and the account name here is
> `Libano Perez Nicolas`. A junction does **not** help — Windows resolves it back
> to the spaced path. The first build takes tens of minutes; later ones are fast.

PSRAM ECC is not cosmetic: the **N16R8 is rated −40…+65 °C**, not 85 like most
ESP32-S3 parts. Enabling ECC raises it to 85 °C for about 0.5 MB of RAM — 20 °C
of thermal headroom for a config flag.

### Flashing

```
flashlash.cmd noleds     step 1 of bring-up
flashlash.cmd            everything after
```

Blank module, first time only: hold **BOOT**, tap **RESET**, release BOOT, then
run. After that the tool resets into download mode itself.

> **The board is not powered from USB.** VBUS goes nowhere but the ESD chip. The
> battery, or 3.7 V on J1, must be connected or the PC sees nothing.

---

## Tests

```
tools\build_tests.bat     ends with: ALL HOST TESTS PASSED
```

14 groups covering power, audio, pose, frames, assets, timing, store, replies and
the app's upload stream. Plus `tools/verify_chain.py`, which checks the chain map
against the board.

Two tests are **cross-language**, and they are what stops the app and firmware
drifting apart:

- the app builds an upload → the **firmware's own C** decodes it
- the firmware writes real replies → the **app's own JS** decodes them

---

## Before any of this runs on hardware

`docs/HW_BRINGUP.md` is an **ordered** checklist. The order is not a suggestion —
some steps can destroy LEDs if done early. Start with `noleds`, confirm the rails
with a meter, then proceed.
