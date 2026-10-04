---
name: reference-esp32-image-proof
description: "How to prove an ESP32 firmware.bin is the build you think it is, with no hardware: esp_app_desc at 0x20, config tables as byte patterns, nm symbols, per-.o sizes for a -D selected backend, and which sdkconfig.h really applied"
metadata:
  type: reference
---

Used 2026-09-21 to catch that the GEM zip's `flash/firmware.bin` was not a GEM build at all.

1. **esp_app_desc_t sits at offset 0x20 of firmware.bin** (magic 0xABCD5432): version[32]
   at +16, project_name[32] at +48, time[16] at +80, date[16] at +96, idf_ver[32] at +112.
   The stale image said project `arduino-lib-builder` (a raw framework image); the real one
   says `GEM_firmware 1.0.0`. Read this before trusting any BUILD-INFO.
2. **Config tables are byte patterns.** `struct.pack("<4H",444,444,444,493)` (chain lengths),
   the base table `0,444,888,1332`, the pin table as u8 AND as i32 - test `in b` on the
   .bin. Present/absent is a yes/no proof of which panel a build targets. Text markers
   ("1825", "panel_map") are usually NOT in the binary; the numbers are.
3. **nm**: `C:\pio\packages\toolchain-xtensa-esp-elf\bin\xtensa-esp32s3-elf-nm.exe firmware.elf`.
   A `-D`-selected backend (GEM_LED_BACKEND_NULL) is proved by its statics (`CHAIN_PIN`,
   `s_led`) appearing only in the full image, and by the `.o` sizes under
   `.pio/build/<env>/lib*/...` (hal_led_rmt.c.o 91,936 vs 7,408 bytes). BOTH files compile
   in BOTH envs, so "the .o exists" and "gem_hal_led_backend is in nm" prove nothing.
4. **Which sdkconfig really applied**: pioarduino hybrid compile writes the rebuilt libs to
   `C:\pio\packages\framework-arduinoespressif32-libs\esp32s3\qio_opi\include\sdkconfig.h`;
   grep that (`CONFIG_SPIRAM_ECC_ENABLE 1`). The project's `sdkconfig.esp32s3` is only the
   input. A 46 s build means those libs were already cached - the "tens of minutes" first
   build had run before.
5. Git Bash has no `strings`; use python. `cat > file` with no input before a
   `python - <<EOF` heredoc hangs the shell (cat waits on stdin) - write scripts to a file.
6. Old and new bins of the same source differ in size (663,200 vs 692,192 here) - a size
   match with an old BUILD-INFO is a quick "nothing was rebuilt" tell.

Related: [[project-gem-fw-pcb-verified]], [[reference-esp32-idf-build-traps]],
[[project-gem-delivery-folder]]
