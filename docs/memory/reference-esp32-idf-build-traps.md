---
name: reference-esp32-idf-build-traps
description: "Two verified traps when changing ESP-IDF sdkconfig from a PlatformIO Arduino project - build flags silently do nothing, and this machine's spaced username blocks the IDF build"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 856dd879-5a4b-4102-aab5-c77236bdc770
  modified: 2026-08-28T15:44:35.440Z
---

Both found the hard way on 2026-08-28 while enabling PSRAM ECC on GEM_firmware
(`C:\KiCadProjects\GEM_firmware`, pioarduino platform, `framework = arduino`).

## 1. A `-D` build flag CANNOT change an sdkconfig option

With `framework = arduino`, PlatformIO links **precompiled** ESP-IDF libraries. Anything
that lives in IDF startup code — PSRAM init, cache config, ECC — is already compiled with
whatever sdkconfig the Arduino core was built against. Adding
`-D CONFIG_SPIRAM_ECC_ENABLE=1` to `build_flags` **compiles cleanly and changes nothing**.
It looks like success. It is not.

The route that works on pioarduino is `custom_sdkconfig`, which triggers a hybrid compile
that rebuilds the IDF from source:

```ini
custom_sdkconfig =
    CONFIG_SPIRAM_MODE_OCT=y
    CONFIG_SPIRAM_ECC_ENABLE=y
```

Confirmation that it is being honoured appears in the build log as
`Add: CONFIG_SPIRAM_ECC_ENABLE=y`. Look for that line — not for a clean exit.
Consequence: the first build afterwards takes tens of minutes, and any prebuilt
`flash/*.bin` in a release zip is stale until it is rerun.

Verify option names against the IDF source, not from memory:
`https://raw.githubusercontent.com/espressif/esp-idf/v5.5/components/esp_psram/esp32s3/Kconfig.spiram`

## 2. This machine's username breaks any IDF build

`espidf.py` contains literally:

```python
if any(" " in p for p in (FRAMEWORK_DIR, BUILD_DIR)):
    sys.stderr.write("Error: Detected a whitespace character in project paths.\n")
```

`FRAMEWORK_DIR` sits under the PlatformIO core dir, which defaults to the home directory —
here `C:\Users\Libano Perez Nicolas\.platformio`. The space in the account name is fatal.
Plain Arduino builds never hit this because they never compile the IDF.

**A directory junction does NOT work around it.** `mklink /J C:\pio <target>` creates fine,
but PlatformIO `realpath()`s the package directory and Windows resolves the junction
straight back to the spaced original. Verified: `os.path.realpath('C:/pio')` returned the
spaced path.

The fix is a genuinely separate core dir: copy `packages` and `platforms` (~3.9 GB,
66k files) to a space-free path and set `PLATFORMIO_CORE_DIR`. Do **not** copy `penv` —
the virtualenv has absolute paths baked in; let PlatformIO recreate it.

```
robocopy "C:\Users\Libano Perez Nicolas\.platformio\packages" C:\pio_gem\packages /E /MT:16
```

**robocopy exit 1 means SUCCESS** ("files were copied"). Only 8+ is an error. Running it
through PowerShell makes the whole command report failure on a perfectly good copy, and
running it through Git Bash mangles the spaced source path into exit 16 / zero files —
use PowerShell with the path in single quotes.

This is the same root cause as the CLAUDE.md rule that KiCad projects live in
`C:\KiCadProjects\` rather than the home path.

## 3. `board_build.partitions` is invisible to the IDF build

Only the **Arduino** builder reads `board_build.partitions`. The moment the IDF is
actually compiled, the partition table comes from Kconfig instead, and
`CONFIG_PARTITION_TABLE_CUSTOM_FILENAME` defaults to `partitions.csv`. A project whose
table is named anything else dies with
`FileNotFoundError: ... /partitions.csv` — pointing at a file that never existed, which
reads like a corrupt checkout rather than a config mismatch. Fix without changing any
offset:

```ini
    CONFIG_PARTITION_TABLE_CUSTOM=y
    CONFIG_PARTITION_TABLE_CUSTOM_FILENAME="partitions_gem.csv"
```

General shape of this trap: **turning on hybrid compile silently moves settings from
PlatformIO's board model to the IDF's Kconfig**, and anything the `platformio.ini`
expressed the PlatformIO way has to be restated the Kconfig way. Expect more than one.

## 4. A stale checksum makes the build SUCCEED with the setting absent

The worst one. After a few failed hybrid builds, a later run finished in **33 seconds**
and reported SUCCESS. `sdkconfig.esp32s3` said `CONFIG_SPIRAM_ECC_ENABLE=y`. The binary
did not have it.

The failed runs had already written `sdkconfig.defaults` with a `# TASMOTA__<md5>`
checksum for the current config. The next run read that, concluded the config was already
applied, skipped the SDK rebuild entirely — and linked the **stock precompiled**
`libesp_psram.a`, which is built with ECC off. Config file, build output and exit code all
said it worked.

**Exit code, and even the generated sdkconfig, are NOT evidence the setting is in the
binary.** Three checks that are:

* **Wall time.** A real SDK rebuild is ~6 minutes. 33 seconds means it linked prebuilt libs.
* **Timestamps in the libs package.** Hybrid compile rewrites the `.a` files IN PLACE
  under `framework-arduinoespressif32-libs/<mcu>/lib/`, so the linker map path never
  changes and looks identical either way. Compare mtimes: after a real hybrid build
  `libesp_psram.a`, `libbt.a`, `libesp_system.a` are minutes old while untouched ones like
  `libarduino_tinyusb.a` are months old.
* **Disassemble a function the option changes.** For PSRAM ECC,
  `esp_psram_impl_get_available_size` computes `size * 15 / 16` only when ECC is on:
  `slli a8,a10,4` / `sub a8,a8,a10` / `srli a8,a8,4`. With ECC off it is a plain store.

The cure is a full clean: delete `.pio`, `.dummy`, `sdkconfig.defaults` and
`sdkconfig.<env>` before rebuilding.

**Setting `PLATFORMIO_CORE_DIR` to a copy also protects the real install** — because
hybrid compile overwrites libraries inside the packages folder, building against the copy
leaves the user's own PlatformIO untouched.

Related: [[project-gem-thermal-ceilings]] — why ECC is wanted at all (it lifts the
ESP32-S3-N16R8's ambient ceiling from 65 C to 85 C), [[reference-kicad-file-parsing]].

**SOLVED 2026-08-30 — the spaced username is NOT a blocker.** The check is narrow:
`espidf.py` line ~2519, `if any(" " in p for p in (FRAMEWORK_DIR, BUILD_DIR))`. Only those
two. BUILD_DIR under `C:\KiCadProjects\...` is already fine; only FRAMEWORK_DIR, which
lives under the PlatformIO core dir, carries the space.

Junctions fail AND `subst` fails — both confirmed by trying them — because PlatformIO
realpath()s the package directory and both resolve back to the spaced original. What works
is a genuine copy:

    robocopy "%USERPROFILE%\.platformio" C:\pio_gem /E /XD .cache dist /MT:16
    set PLATFORMIO_CORE_DIR=C:\pio_gem
    pio run -e esp32s3

`.cache` and `dist` are download caches: 5.7 GB copied instead of 6.3. **Measured: 8 s to
copy, 57 s to build.** Read the failing check in the vendor's source before assuming a
platform limitation is a wall - it named exactly two variables, and only one was the problem.
