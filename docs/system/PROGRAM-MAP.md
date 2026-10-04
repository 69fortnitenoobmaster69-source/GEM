# Program map — every file, and where it leads

Every program in the firmware and the app, what it does, and what it connects
to. The last section traces a signal from a line of C to an LED on the flex.

Read from the **delivered zips** — `GEM-FIRMWARE-latest.zip` (130 files) and
`GEM-APP-latest.zip` (127 files). The copies under `C:/KiCadProjects/` are a
stale fork; do not read those.

Descriptions are the files' **own header comments**, compressed. Where a file
explains why it exists, that reason is kept — it is usually the only place it
is written down.

---

## How this is built

Two rules shape the whole structure, and everything else follows from them.

| rule | consequence |
|---|---|
| **`gem_core` contains no ESP32** | the logic compiles and runs on a PC, so the tests mean something |
| **`shared/` is the only copy of the wire format** | the app and the firmware cannot disagree about bytes without a test failing |

Each rule is enforced by exactly one narrow doorway:

```
firmware:  lib/gem_core  ──► gem_hal.h ──►  lib/gem_hal_esp32  ──► the chip
app:       web/src/**    ──► lib/gemBLE.js ──►  shared/**       ──► the bytes
```

`gem_hal.h` is the **only** header `gem_core` may include from the chip side.
`gemBLE.js` is the only file in the whole web app that knows Bluetooth exists —
all 9 UI files that talk to a board import `@/lib/gemBLE` and nothing lower.

---

# Part 1 — Firmware

```
4-firmware/
  src/main.cpp              wiring + the two rules            48 KB
  src/sim/                  the whole system on a PC           3 files
  lib/gem_core/             the brain, portable C99            44 files
  lib/gem_core/artwork/     built-in eye art                   4 files
  lib/gem_hal_esp32/        the chip-specific half            11 files
  test/                     14 groups, all passing            17 files
  tools/                    generators and verifiers          14 files
  docs/                     bring-up + budget                  2 files
  flash/                    prebuilt images, nothing to build
  goldens/  watch/          acceptance references, demo GIFs
```

## `src/main.cpp` — the wiring

Includes **17** core headers directly and owns no logic of its own. It states the
two rules that decide the firmware's shape (see `FIRMWARE.md`) and sets up the
tasks. Everything it pulls in:

`batt_cutoff` · `gem_anim` · `gem_asset` · `gem_assetplay` · `gem_cmd` ·
`gem_expr_hold` · `gem_frame` · `gem_hal` · `gem_head_motion` · `gem_lit_count` ·
`gem_pose` · `gem_posemix` · `gem_power_cfg` · `gem_reply` · `gem_sdf` ·
`gem_tone` · `led_power_cap`

## `lib/gem_core` — the brain (44 files)

Plain C99. The `.c` files carry no commentary of their own; each says *"see the
header"*, and the headers are where the reasoning lives.

### Power and safety

| file | what it decides | leads to |
|---|---|---|
| `gem_power_cfg.h` | **every power constant**, each with units in its name and a cited source | included by `batt_cutoff`, `led_power_cap`, `main`, sim, `test_frame` |
| `led_power_cap.h/.c` | what a frame costs in current, the panel cap, and brightness mapped underneath it | `main`, `selftest`, sim, `test_frame` |
| `batt_cutoff.h/.c` | OCV-compensated low-battery cutoff. Replaces a fixed 3.45 V test against *terminal* voltage, which trips early under load | `main`, `selftest`, sim, `test_powerseq` |
| `gem_power_seq.h/.c` | the mandatory rail up/down **order and dwells** — "the most safety-critical code in the firmware", and 100 % testable with no hardware | `hal_gpio_power.c` supplies the real pins |
| `gem_lit_count.h/.c` | RGB frame → lit-channel count. The missing input `led_power_cap` always took as an argument | `gem_cmd`, `main`, sim, `test_frame` |

### Picture generation

| file | what | leads to |
|---|---|---|
| `gem_frame.h/.c` | the 49×49 lattice, the chain buffer, **and the map between them**. Getting that map wrong is the single most likely cause of a wrong-looking eye | included by 15 files — the most depended-on header in the tree |
| `gem_anim.h/.c` | blink, gaze, dilation, expression; draws from `artwork/eye_mask.h` | `gem_cmd`, `gem_expr_hold`, `gem_input`, `main`, sim |
| `gem_sdf.h/.c` | morphing between two hand-drawn eyes via chamfer signed-distance fields | `main`, ported into the app as `gemMorph.js` |
| `gem_pose.h/.c` | what an expression **is**, and how the eye moves between two | `gem_anim`, `gem_posemix`, `main` |
| `gem_posemix.h/.c` | several sources wanting the eyes at once, blended rather than one winning | `main` |
| `gem_expr_hold.h/.c` | an expression is a **reaction**, so it decays to neutral. A face does not latch | `main` |
| `gem_gemanim.h/.c` | playback of a baked `.gemanim` sequence. **A GIF is never decoded on the ESP32** — `tools/gifbake.py` does it on the PC | `main` |
| `gem_asset.h/.c` | an eye package arriving over Bluetooth in pieces | `gem_assetplay`, `gem_cmd`, `gem_store_fmt`, `main` |
| `gem_assetplay.h/.c` | **drawing** an uploaded package. Exists because the upload path was complete and nothing yet displayed the result | `main` |
| `panel_map.h` | **GENERATED** — the panel as wired, hardware truth only, no artwork | `gem_frame` |
| `artwork/` | `eye_mask.h`, `frame_dark_sclera.h`, `demo_anim.h/.gemanim` | `gem_anim`, `gem_frame` |

### Sensing — what drives expression

| file | what | leads to |
|---|---|---|
| `gem_audio_feat.h/.c` | microphone PCM → features the eyes can react to | fed by `hal_mic_pdm.c` |
| `gem_tone.h/.c` | picks an expression from **voice pitch**. The phone does the semitone maths and trains a band per expression | `main` |
| `gem_head_motion.h/.c` | head rotation → where the eyes look. One first-order IIR per axis on the **raw gyro rate** | fed by `hal_imu_i2c.c`; `gem_cmd`, `main` |
| `gem_imu.h` | the motion sensor behind an interface — LSM6DS3TR-C, I²C | implemented by `hal_imu_i2c.c` |
| `gem_input.h/.c` | **who gets the eyes** when four sources want them: phone, IMU, microphone, idle animation | `gem_cmd`, `main` |

> This is the product decision made real: expression comes from **sound and
> motion, not cameras** — cheaper in space, power and complexity.

### Talking to the app

| file | what | leads to |
|---|---|---|
| `gem_cmd.h/.c` | the phone protocol **with the transport removed** — bytes in, state change out | mirrored by the app's `gemProtocol.js` |
| `gem_reply.h/.c` | the board's answers back. Before it, the only board→phone traffic was a 32-byte status broadcast at 4 Hz | decoded by the app's `gemProtocol.js`; `test_reply.c` writes the fixtures the app is tested against |
| `gem_store_fmt.h/.c` | the on-flash layout for a saved package. Artwork used to live only in PSRAM, which a power cycle wipes | `hal_store_flash.c` |
| `gem_led_backend.h` | the LED transmit interface, so the driver is replaceable **and the timing risk is measurable** | `hal_led_rmt.c`, `hal_led_null.c` |

## `lib/gem_hal_esp32` — the chip half (11 files)

| file | peripheral it lands on | note |
|---|---|---|
| `gem_hal.h` | — | the **only** header `gem_core` sees from this side |
| `hal_led_rmt.c` | **RMT**, 4 TX channels, 8 chains in 2 passes | 31 KB, the biggest file in the firmware |
| `hal_led_null.c` | nothing | the `noleds` build — everything runs, no pixel lights |
| `hal_gpio_power.c` | GPIO | the real pins behind `gem_power_seq.c`; holds `DATA_PINS` and the boot guard |
| `hal_adc_vbat.c` | **ADC1 channel 0** (IO1) | ADC1 not ADC2: ADC2 shares its arbiter with the radio |
| `hal_imu_i2c.c` | **I²C**, IO47/IO48, address 0x6A | LSM6DS3TR-C behind `gem_imu_drv_t` |
| `hal_mic_pdm.c` | **I2S0**, IO12 clock / IO13 data | not a choice — only I2S0 has the S3's PDM receive path, so the mic pins were fixed by silicon |
| `hal_ble_nimble.cpp` | **BLE (NimBLE)** | ~half the flash and ~100 kB less RAM than Bluedroid |
| `hal_nvs.c` | NVS | settings: orientation, colour order, timing — each one cost a bring-up session to learn |
| `hal_store_flash.c` | flash partition | eye packages survive a power cycle: *eyes go on once and stay* |
| `library.json` | — | PlatformIO manifest |

## `src/sim` — the whole system, on a PC

| file | what |
|---|---|
| `sim_main.c` | runs the **real** `gem_core` modules and dumps what the LEDs would get. Not a model of the firmware — it links the actual modules |
| `sim_demo.c` | the whole system as one thing, because unit tests are exactly what integration bugs hide between |
| `sim_morph.c` | watch the eye deform between moods — "does it look like an eye changing expression" is not a unit test |

## `test` — 14 groups, 17 files

| file | what it pins down |
|---|---|
| `test_power.py` | the **Python reference** for the power model |
| `selftest.c` | the compiled C reproduces the values `test_power.py` pins |
| `test_powerseq.c` | the mandatory power order, against a mock recording every `(gpio, level, time)` write |
| `test_frame.c` | the grid↔chain map and anything that would silently draw a wrong eye |
| `test_asset.c` | bulk upload — the only path that writes data into the head from outside |
| `test_assetplay.c` | drawing an uploaded package, and morphing between its expressions |
| `test_store.c` | a saved package returns **exactly** as sent, or is refused. No third outcome |
| `test_reply.c` | a reply is complete and parseable, or not produced at all |
| `test_timing.c` | the LED transmit budget, checked rather than asserted in prose |
| `test_pose.c` | the eye **deforms** instead of snapping — checks intermediate states |
| `test_head.c` | the head-motion law does what the design claims |
| `test_tone.c` | the face follows a **sustained** tone and ignores single odd frames |
| `test_audio.c` | microphone features. Signals are **synthetic and the output says so** — no mic exists yet |
| `test_input.c` | the command decoder, **fuzzed**: it is the only input reachable from outside the head |
| `test_gemanim.c` | frame-sequence playback against the owner's own animation |
| `test_reaction.c` | sound as a weight, weighted blending, shape morphing |
| `test_appstream.c` | **the app's bytes, decoded by the firmware's own C** |

> `test_appstream.c` is the only test that checks the firmware against something
> other than itself. Its input is produced by the app's `emit_stream.mjs`.

## `tools` — 14 files

**Generators** (output is committed; never hand-edit the output):

| tool | produces |
|---|---|
| `gen_panel_map.py` | `lib/gem_core/panel_map.h` from `panel_chain_map.csv` |
| `eye_mask.py` | `artwork/eye_mask.h` |
| `gifbake.py` | a `.gemanim` asset from a GIF — decoding happens here, once, on the PC |

**Verifiers** (read-only, exit 0 = pass):

| tool | what it refuses to let drift |
|---|---|
| `verify_chain.py` | does the firmware's wiring match **the board's**? |
| `check_power_constants.py` | the power constants exist in **three** places — pin them |
| `check_headers.py` | validates the generated artwork headers by parsing, since there is no compiler here |
| `check_gemanim.py` | the baked asset still **is** the owner's GIF |
| `check_bringup_doc.py` | the bring-up doc's command table matches the firmware. They drifted once, silently |
| `compare_golden.py` | Stage 1 acceptance, done honestly — an exact image equality check would be the wrong test |
| `budget_eye_shape.py` | recomputes the power budget on the **eye shape**, not the full panel |
| `sim_view.py` | turns the simulator's wire-order dump into something you can look at |

**Builders:** `build_tests.bat` (ends `ALL HOST TESTS PASSED`), `build_sim.bat`,
`build_selftest.bat`.

## Root and binaries

| | |
|---|---|
| `platformio.ini` | environments, including `esp32s3_noleds` |
| `sdkconfig.defaults`, `sdkconfig.esp32s3` | **132 KB / 124 KB** — the SDK is compiled from source to enable PSRAM ECC |
| `partitions_gem.csv` | flash layout |
| `version.txt` | `1.0.0` |
| `flash/` | prebuilt `firmware.bin` + `.factory.bin`, plus `flash/noleds/`. `BUILD-INFO.txt` records the exact toolchain and **confirms `CONFIG_SPIRAM_ECC_ENABLE 1`** |
| `goldens/`, `watch/` | acceptance images, and GIFs produced by running the real code |

---

# Part 2 — App

```
5-app/
  shared/     the protocol and a simulated board. ONE copy.   10 files
  web/        the browser app (Vite + React)
  tools/      cross-language tests, run by the FIRMWARE        8 + fixtures
  docs/       SPEC-v2.md
  native/     NOT PRESENT - planned, not in the deliverable
```

## `shared/` — the wire format, once (10 files)

Nothing here imports React, React Native or any Bluetooth library. Only
`gemProtocol.js` is imported by its siblings; everything else is a leaf.

| file | what | imported by |
|---|---|---|
| `gemProtocol.js` | the mirror of `gem_cmd.h` / `gem_asset.c` / `gem_reply.c`: intentions → byte arrays, byte arrays → objects | `gemPackage`, `gemService`, `gemSimBoard`, `gemUpload`, `web/lib/gemCommands` |
| `gemUpload.js` | chunking, retry, checksum. **Handed a `write` function; knows nothing of Bluetooth** | `gemBLE`, `check_sim`, `emit_stream` |
| `gemPackage.js` | a designed eye → the package the board expects. The app holds 2401 hex strings (holes included, because the board's frame is rectangular even where the flex is not) | `ExpressionStudio` |
| `gemService.js` | bench/bring-up commands — orientation, colour order, LED bit timing, mic channel, motion signs. **Runtime settings because a real head does not exist yet** | `BringUpPanel`, `gemCommands` |
| `panelMap.js` | **GENERATED** from `panel_chain_map.csv` (1825 rows) | `check_panel`, `check_power_split`, `check_sim`, `emit_stream` |
| `eyeDesign.js` | the eye as the hardware has it. **Nothing here may treat the panel as a full rectangle** — a pixel on a hole cannot light, and counting it inflates the current estimate that decides brightness | 5 web files + 3 tools |
| `eyeTween.js` | the same tween the firmware runs, so the preview shows what the board will do. Must match `gem_pose.h` | `ExpressionStudio` |
| `gemMorph.js` | a **line-for-line port of `gem_sdf.c`** — chamfer SDF, orthogonal 4, diagonal 6, plain lerp. Ported rather than approximated, because a crossfade here would promise a different animation than ships | `ExpressionStudio`, `LiveView` |
| `gemToneTrain.js` | captured pitches → a trained band. The trained value is the **median** of samples | `ToneTraining` |
| `gemSimBoard.js` | **a GEM board in software.** Decodes the same bytes and answers with the same replies | `gemBLE` |

> **The simulator is wired into the live BLE layer.** `gemBLE.js` imports
> `gemSimBoard`, so demo mode runs the real command builders, the real upload
> state machine and the real reply decoder. Demo mode used to report a fake
> battery voltage and silently discard every command.

## `web/` — the browser app

### The chokepoint

```
9 UI files ──► lib/gemBLE.js ──► lib/gemCommands.js ──► @shared/gemProtocol
                    │
                    ├──► @shared/gemUpload      (chunked upload)
                    └──► @shared/gemSimBoard    (demo mode)
```

The 9 that import `@/lib/gemBLE`: `Connect`, `ExpressionStudio`, `LiveView`,
`Service`, `AdvancedPanel`, `BringUpPanel`, `MotionTuning`, `TimingPanel`,
`ToneTraining`. **No component imports a protocol file directly.**

### Pages (4)

| page | what the user does |
|---|---|
| `Connect.jsx` | find and pair a board |
| `ExpressionStudio.jsx` | **the main screen, 27 KB** — design eyes and expressions |
| `LiveView.jsx` | watch what the board is doing now |
| `Service.jsx` | maintenance and diagnostics |

### Studio panels (13)

| component | what |
|---|---|
| `EyeCanvas.jsx` | draw and preview the eye |
| `MoodGrid.jsx` | the expression set |
| `ColourPicker.jsx`, `BrightnessSlider.jsx` | colour and brightness |
| `MotionTuning.jsx` | how the eyes move |
| `TimingPanel.jsx` | frame and animation timing |
| `ToneTraining.jsx` | **teach it which sound means which expression** (10 KB) |
| `BringUpPanel.jsx` | first-power-on checks against a new board |
| `TestPatterns.jsx` | test patterns for a new panel |
| `BoardLibrary.jsx`, `PackageGrid.jsx` | stored artwork slots |
| `AdvancedPanel.jsx`, `StatusPanel.jsx` | the rest |

### Plumbing

| file | what |
|---|---|
| `lib/gemBLE.js` | **the only file that knows about Bluetooth** (12 KB) |
| `lib/gemCommands.js` | UI actions → protocol calls |
| `lib/customMoods.js` | user-made expressions |
| `lib/AuthContext.jsx`, `api/base44Client.js`, `base44/` | the Base44 scaffold the web app was started from |
| `components/ui/` | **49 files of shadcn/ui boilerplate** — generated primitives, not GEM logic |
| `App.jsx`, `main.jsx`, `pages.config.js`, `index.css` | app shell, routing, Tailwind |
| `vite.config.js` | defines the **`@shared` alias** that makes one copy possible |
| `dist/` | a built bundle (600 KB JS). Build output, not source |

## `tools/` — the cross-language tests

Run from the **firmware's** `build_tests.bat`, so the two cannot drift apart
without something failing.

| test | direction |
|---|---|
| `emit_stream.mjs` | app builds a real upload → written to a file for the **firmware's C** to decode |
| `check_replies.mjs` | bytes the **firmware actually produced** (`fixtures/*.bin`, written by `test_reply.exe`) → decoded by the **app's JS** |
| `check_sim.mjs` | the whole customer journey against the simulator, using the same app code that talks to hardware. **The refusals matter as much as the successes** |
| `check_panel.mjs` | is `panelMap.js` still the panel the board was built as? Checks internal invariants *and* against the board |
| `check_power_split.mjs` | does the app promise the brightness the **board** delivers? Runs `allowedBrightness()` against the firmware's split arithmetic |
| `check_morph.mjs` | the preview morph behaves like the board's — "ported" is a claim, and constants drift |
| `check_tonetrain.mjs` | the training maths that decides whether the suit can tell expressions apart |
| `gen_panel_map.mjs` | **generates** `shared/panelMap.js` |

> Two of these cross the language boundary in **opposite directions**. That is
> the only thing that actually proves one protocol rather than two.

`tools/gem-bench.html` is a standalone 186 KB bench page — app, firmware
behaviour and panel in one file, no install.

---

# Part 3 — Where it leads to the controller board

## The pin table, verified against copper

Firmware constants live in `lib/gem_core/gem_power_seq.h`. Board nets were read
out of the shipped `GEMv1.kicad_pcb` (EXP3 lineage, 76 × 53 mm, 4 layers).
**All 18 agree.**

| firmware constant | GPIO | module pad | board net | goes to |
|---|---|---|---|---|
| `GEM_PIN_LED_D1` | 4 | 4 | `LED_D1` | U5 ch 1 → J3 pin 10 |
| `GEM_PIN_LED_D2` | 5 | 5 | `LED_D2` | U5 ch 2 → J3 pin 8 |
| `GEM_PIN_LED_D3` | 6 | 6 | `LED_D3` | U5 ch 3 → J3 pin 6 |
| `GEM_PIN_LED_D4` | 7 | 7 | `LED_D4` | U5 ch 4 → J3 pin 4 |
| `GEM_PIN_LED_D5` | 15 | 8 | `LED_D5` | U5 ch 5 → J4 pin 10 |
| `GEM_PIN_LED_D6` | 16 | 9 | `LED_D6` | U5 ch 6 → J4 pin 8 |
| `GEM_PIN_LED_D7` | 17 | 10 | `LED_D7` | U5 ch 7 → J4 pin 6 |
| `GEM_PIN_LED_D8` | 18 | 11 | `LED_D8` | U5 ch 8 → J4 pin 4 |
| `GEM_PIN_BOOST_EN` | 8 | 12 | `BOOST_EN` | U2 TPS61088 enable |
| `GEM_PIN_LED_PWR_EN` | 9 | 17 | `LED_PWR_EN` | Q1 AO4407A load switch |
| `GEM_PIN_MIC_CLK` | 12 | 20 | `MIC_CLK` | MK1 SPH0641LU4H-1 |
| `GEM_PIN_MIC_DATA` | 13 | 21 | `MIC_DATA` | MK1 |
| `GEM_PIN_IMU_INT` | 14 | 22 | `IMU_INT1` | U7 LSM6DS3TR-C |
| `GEM_PIN_STATUS_LED` | 21 | 23 | `STATUS_LED` | D3 |
| `GEM_PIN_IMU_SDA` | 47 | 24 | `IMU_SDA` | U7 |
| `GEM_PIN_IMU_SCL` | 48 | 25 | `IMU_SCL` | U7 |
| `GEM_PIN_CHG_STAT` | 2 | 38 | `CHG_STAT` | charger status |
| `GEM_PIN_VBAT_SENSE` | 1 | 39 | `VBAT_SENSE` | divider → ADC1_CH0 |

`GEM_PIN_FORBIDDEN(p)` excludes **IO33–37** — those are the octal PSRAM's
pins on an N16R8 and touching them crashes the chip.

## One lane, end to end

```
gem_frame.c                 builds the 49x49 lattice
  -> panel_map.h            which site is which LED in which chain
  -> hal_led_rmt.c          encodes it, RMT channel, pass 1 of 2
  -> GPIO IO4               ESP32-S3-WROOM-1 pad 4,  net LED_D1
  -> R21  100 R             limits current into the AHCT input
  -> U5 pin 2  (A1)         74AHCT541, +5V unswitched, both ~OE to GND
  -> U5 pin 18 (Y1)         net SH_OUT1          <-- outputs run Y8..Y1
  -> R25  33 R              edge-rate damping
  -> net DATA_A4  ->  J3 pin 10
  ============ the JST SH 10-way flying lead ============
  -> panel J1 pin 10  ->  net DATA4
  -> R2  330 R              on the panel
  -> LED1's DI
  -> 444 LEDs, DI -> DO, ending at LED12
```

> **The order reverses inside U5.** The 541's outputs are Y8…Y1 across pins
> 11–18, so channel 1 exits on the pin nearest channel 8's end. IO4 therefore
> reaches J3 pin **10**, and **IO7 reaches J3 pin 4 — the 493-LED chain.** The
> firmware's own comment on `GEM_PIN_LED_D4` says *"panel 0 chain D — 493 LEDs"*,
> and the panel walk confirms J1 pin 4 leads to the 493-LED chain. Consistent
> from the constant to the last LED.

## The eight lanes

| | panel 0 (J3) | panel 1 (J4) |
|---|---|---|
| RMT pass | 1 | 2 |
| chains | IO4, IO5, IO6, IO7 | IO15, IO16, IO17, IO18 |
| LEDs | 444 + 444 + 444 + **493** = 1825 | same |

Both connectors carry 3 × `+5VSW`, 3 × `GND`, 4 × data, and both mounting pegs
on GND.

---

# Part 4 — Generated files, and what generates them

**Never hand-edit the right-hand column.** A hand-edit here is how four chains
once all ended up driving the wrong connector, with ERC, DRC and parity all
blind to it.

| source of truth | generator | output |
|---|---|---|
| `panel_chain_map.csv` (from the board) | `firmware/tools/gen_panel_map.py` | `lib/gem_core/panel_map.h` |
| `panel_chain_map.csv` | `app/tools/gen_panel_map.mjs` | `shared/panelMap.js` |
| the eye artwork | `firmware/tools/eye_mask.py` | `artwork/eye_mask.h` |
| a GIF | `firmware/tools/gifbake.py` | `artwork/*.gemanim` + `.h` |
| `test_reply.exe` output | — | `app/tools/fixtures/*.bin` |

Two separate generators read the **same** CSV so the firmware and the app agree
about the panel by construction rather than by discipline.

---

# Part 5 — Known drift

Recorded rather than quietly fixed, because the code is right and only the words
are wrong:

| where | says | truth |
|---|---|---|
| `src/main.cpp` Rule 1 | `U5` is a `74AHCT125` with "all four `~OE` pins" | shipped board fits a **74AHCT541 octal**, TSSOP-20, with **two** `~OE` pins (1 and 19), both to GND. The rule's substance — permanently enabled, on the unswitched rail — still holds |
| `app/README.md` | `native/` imports the same `shared/` | `native/` is **not in the deliverable**. The decision was made; the tree is not built |
