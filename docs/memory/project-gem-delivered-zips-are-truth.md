---
name: project-gem-delivered-zips-are-truth
description: "The GEM firmware/app source of truth is the zips in Downloads\\CityDefense\\optimized\\segmented\\dad - NOT C:\\KiCadProjects\\GEM_firmware or gem_app, which are a stale fork"
metadata: 
  node_type: memory
  type: project
  originSessionId: 1fb3d946-566d-441a-adc4-5213159b4d46
  modified: 2026-09-21T03:25:59.670Z
---

**Open the delivered zip BEFORE touching anything.** Learned expensively 2026-09-20.

    C:\Users\Libano Perez Nicolas\Downloads\CityDefense\optimized\segmented\dad\
        GEM-FIRMWARE-latest.zip   ->  4-firmware/...  + panel_chain_map.csv
        GEM-APP-latest.zip        ->  5-app/...       + panel_chain_map.csv
        GEM-FAB-latest.zip, GEM_Cases.zip

`C:\KiCadProjects\GEM_firmware` and `C:\KiCadProjects\gem_app` are an **older fork**, and
they look complete enough to fool you. I spent a whole session rebuilding V6 geometry,
8-channel support, the hole mask and the power model in that fork - and every one of those
already existed in the zips, done better. The zip version is the one the owner ships.

**What the delivered packages already have** (so do not "add" these again):

- `panel_map.h` with a GENERATED `gem_panel_index[49][49]` table, `GEM_LED_NONE 0xFFFF`
- `gem_power_cfg.h`: `GEM_N_LED_PER_PANEL 1825`, N_LED 3650, N_CH_MAX 10950
- `GEM_LED_CHAINS = GEM_LED_PANELS * GEM_PANEL_CHAINS` = **8**, all wired in
  `hal_led_rmt.c` as **two serial passes of four RMT channels**, one pass per panel
  (`N_PASS = GEM_LED_CHAINS / 4`). Frame ~32 ms, ceiling ~31 fps.
- **`GEM_FPS_DEFAULT 24`, `GEM_FPS_MAX 30`** - the clamp was already lowered from 60
  because of the two passes. Owner confirmed 30 is what they want, for data and energy.
- App `shared/panelMap.js`: GENERATED from `panel_chain_map.csv` by
  `tools/gen_panel_map.mjs`, carrying `POPULATED`, `CELL_CHAIN`, `CELL_INDEX`, the real
  base36 wire order per chain, `CHAIN_LENGTHS {A:444,B:444,C:444,D:493}`, `HOLES 576`,
  `PITCH_MM 1.69`. Checked by `tools/check_panel.mjs`.
- App `isPopulated(x,y)` already stops the canvas drawing or painting a hole.
- `PANEL_IDLE_MA = 1277.5`, `CHANNEL_BUDGET = floor((3110-1277.5)/5) = 366`.

The board's own note, independently re-derived twice: the controller's buffer outputs land
on J3 in reverse pin order AND the panel's series resistors cross (DATA1->DIN_D), so the
**two reversals cancel** and GPIO order really is chain order A,B,C,D. `hal_led_rmt.c` says
"Do not 'fix' it." It is right.

**What I actually fixed on 2026-09-20** (both zips repacked in place, file lists verified
identical, backups in `dad\_before-mathfloor-fix\`):

1. `allowedBrightness()` used `Math.round`, so it recommended a brightness that was itself
   over the 3110 mA cap for **5253 of the 10950 channel counts**, worst case 258.9 mA over.
   `Math.floor` -> 0 cases. The bug was in TWO copies: `shared/eyeDesign.js` and
   `tools/gem-bench.html` (the bench duplicates the shared module by design).
2. Stale "60 fps" in `gem_cmd.c`'s clamp comment and in `build_tests.bat`'s section header.

**Not done, offered and declined:** porting my LCD_CAM i80 parallel backend
(`hal_led_i80.c`, one pass, ~16 ms, ~62 fps, no refill deadline) into the delivered
firmware. The owner chose to keep 30 fps and the two-pass RMT design. That file exists only
in the stale fork - see [[project-gem-v6-eight-channel]] for how it works if it is ever
wanted.

**To run the delivered firmware's own tests**, `build_tests.bat` expects the app at
`..\gem_app`, so extract to siblings or junction it:
`mklink /J <extract>\fw\gem_app <extract>\app\5-app` - otherwise the cross-language tests
silently skip. Exclude `sim_out` and `__pycache__` when repacking; running the suite
creates them.

Related: [[feedback-update-in-place]], [[project-gem-v6-eight-channel]],
[[reference-esp32-idf-build-traps]]
