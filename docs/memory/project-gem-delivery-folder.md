---
name: project-gem-delivery-folder
description: "What each of the 5 deliverables in dad\ is, which project tree each comes from, and the Sep 21 2026 cleanup - plus the stale STEP trap"
metadata:
  type: project
---

`Downloads\CityDefense\optimized\segmented\dad\` is the ONLY delivery folder. After the
2026-09-21 cleanup it holds exactly five deliverables plus the report:

| file | what | source tree |
|---|---|---|
| `GEM-FIRMWARE-latest.zip` | firmware `4-firmware/` + `panel_chain_map.csv` + `schematics/` | the zip itself is the truth |
| `GEM-APP-latest.zip` | app `5-app/` + same CSV + `schematics/` | the zip itself is the truth |
| `GEM-FAB-latest.zip` | gerbers/drills/BOM/CPL/SCH per board + `00-VERIFICATION.md` | `C:\KiCadProjects\GEM_rev2` |
| `GEM-STEP-latest.zip` | 3 boards as STEP (+ a 0.11 mm flex panel variant) + `_pre.json` | `C:\KiCadProjects\GEM_rev2` |
| `GEM_Cases.zip` | printable enclosures 3mf+stl; battery **209.4**x67.1x18.9 (grown 2026-10-02 for the 159 mm 10 Ah pack), controller 78.7x57.2x10.8 | Fusion (unsaved docs) |

**The STEP trap that bit on Sep 21:** the shipped STEPs were exported 2026-09-08 from
**TESTING9**, not from the tree the gerbers come from, and the controller model still had
the **charger IC that rev2 deleted**. Nothing flags that - a STEP carries no provenance.
So `_pre.json` now stores the **sha256 of each .kicad_pcb** the STEP was exported from;
compare it before trusting a STEP. Re-export recipe:
`kicad-cli pcb export step --force --subst-models --no-unspecified --no-dnp -o <out> <pcb>`
(controller 8 s, panel 24 s). For the 0.11 mm flex variant, copy the panel .kicad_pcb
**into its own project folder** and set the thickness there - exporting from a temp folder
breaks `${KIPRJMOD}` and all 3655 LED models vanish silently (file drops 4.6 MB -> 1.3 MB).

**Deleted 2026-09-21** (owner asked): `_before-fab-fix/`, `_before-mathfloor-fix/`,
`dad/robot_arm_fusion/` (an older copy - the newer one with its build report lives in
`GEM-step/robot_arm_fusion/`, and it is a robot-arm project, nothing to do with GEM).

**Still stale, OUTSIDE dad, not deleted:** `C:\KiCadProjects\GEM-step\` (2026-08-27, holds
the superseded **LEDsFlexV4** panel). `C:\pio` stays - owner said so twice.

**2026-09-21 12:27 - firmware zip rebuilt with flashable images.** `4-firmware/flash/` had
Aug 30 binaries for the 784-LED panel marked DO NOT FLASH (and app_desc said
`arduino-lib-builder`). Rebuilt both envs from the zip's own source at
`C:\KiCadProjects\GEM_fw_2026-09-21` (a copy of the zip with `.pio`/`sim_out` removed;
disposable) with `PLATFORMIO_CORE_DIR=C:\pio` - 46 s + 38 s, because C:\pio already holds the
hybrid-compiled IDF libs with PSRAM ECC. New zip 3.35 MB, sha256 22dad387...; `flash/` =
normal images + `noleds/` + `flash.cmd` + `BUILD-INFO.txt` (hashes and proof). The rebuild
script is `C:	emp\gem_checksw_zip_update.py`: replaces entries in place and verifies the
other 119 stay byte-identical. Also corrected inside the zip: README.txt and HW_BRINGUP.md
section 0 no longer ask the owner to decide on 9 pull-downs - rev2 has R45-R53. The Gmail
draft `r-6071612823541128463` carries the new sizes/hashes; no attachments (owner attaches).

Related: [[project-gem-delivered-zips-are-truth]], [[project-gem-fab-sep21]],
[[reference-esp32-image-proof]],
[[project-gem-enclosures]], [[feedback-update-in-place]]

**2026-10-01: copper weight is now WRITTEN in the FAB zip** (`00-VERIFICATION.md`, 'Order
settings - copper weight'): GEMPack1 2 oz, GEMv1 1 oz, LEDsFlexV6 18 um flex. It is an
order-form choice, not a gerber property - the controller once shipped 1 oz while its file said
2 oz. Rebuilt in place by the same entry-replacement pattern (`fw_zip_update.py` style).

**2026-10-02 final pass - the folder now holds 6 board photos too**, loose PNGs beside
the zips: `BOARD-{1-controller-GEMv1,2-battery-GEMPack1,3-panel-LEDsFlexV6}-{top,bottom}.png`,
from `kicad-cli pcb render --side top|bottom --quality high --background opaque -w 2000 -h 1400`
(controller ~15 s, panel ~40 s). Both controller and battery backs are EMPTY of parts; the
panel is LEDs front / 1825 caps + J1 back. GEMPack1's back silk reads `3.7V 10Ah LiPo PACK`
and `5A MAX -- CHARGE 2A` - an independent witness that agrees with the measured 1.985 A
charge and the 4.616 A draw.

**The trap that pass found: `tools\build_tests.bat` looked for the app at
`..\gem_app\` and `GEM-APP-latest.zip` unpacks as `5-app\`.** So 6 cross-language checks
skipped for everyone, forever, and the run still ended `ALL HOST TESTS PASSED, except 6
... SKIPPED` - which reads as a pass. A skip is not a failure, so nothing ever went red.
Fixed to search `..\gem_app`, `..\5-app`, `..\..\app\5-app`, `..\..\5-app` and PRINT which one it found.
**Generalise it:** when one deliverable's optional check depends on another deliverable,
verify it by extracting both the way a reviewer would and confirming the check RAN - and
never let a self-reported hint ("extract it as X") stand unverified, because no zip here
produced `gem_app\`. Also: `00-SYSTEM-CHECK.md` section 0 had said the STEPs
were stale AND that they were re-exported today, two paragraphs apart; `_pre.json`'s
sha256 settled it (all 3 match) - re-read a long doc's own section 0 at the end, the
contradiction only shows when the two paragraphs are read together.

**2026-10-02 13:30 - dad\ HAD TWO WRITERS AT ONCE.** While this session was working, the
session titled **"LED Flex PCB thermal simulation"** (remote-control active) was editing the
same folder: it moved the six board PNGs into a new **`png\`** subfolder, re-rendered the two
panel images, and rewrote GEM-APP / GEM-FIRMWARE / GEM-FAB / GEM-STEP between 12:14 and 13:08.
My firmware fix survived because that session built on the version I had written, but that was
luck, not design. **Before editing anything in dad\, list the folder with timestamps and run
`list_sessions` - a zip whose mtime is newer than your own last write means someone else is in
there.** Entry-replacement repacking (read all entries, substitute, assert the rest
byte-identical) is what keeps a collision from silently dropping files.

**The lid defect, 2026-10-02:** growing the battery lid cut through its recessed end panel and
stretched it from 17.5 mm to 73.5 mm - 56 mm of lid too thin and with no vents. (Not a hole;
I said hole twice and was wrong both times.) Fixed by re-growing from `C:\temp\gem_case\BatteryDoor_orig.stl`; report section 13.
The originals of both case parts live at `C:\temp\gem_case\Battery{Case,Door}_orig.stl` -
keep them, they are the only pre-grow copies. See [[reference-fusion-mesh-limits]].

**Finding it:** the path sits five levels below the home folder, so a `find -maxdepth 4`
from the user folder misses it and makes it look as though no delivery folder exists. Go
straight to `Downloads\CityDefense\optimized\segmented\dad\`.

**Updating the FAB zip (2026-10-02): edit the delivered BOM and CPL, do not regenerate
them.** The shipped CPL is EasyEDA-corrected per part, and the shipped BOM has no library
prefixes, CRLF endings and its own merged comment lines - a fresh `kicad-cli` export
differs on all 103 rows while only one or two parts actually changed. Before editing,
prove nothing moved: every symmetric R/C/L must still equal the board anchor exactly, and
every fitted part's CPL-minus-anchor offset must still be the one `00-VERIFICATION.md`
records (J1 5.590 mm/+180, U1 3.625, J2 1.575, U5/Q1/U6 +270, U4/Q2 +180). Check the new
gerbers drop in by diffing `Edge_Cuts.gbr` and the NPTH drill against the delivered ones -
byte-identical means the plot origin and options match. Account for every changed plated
hole. Leave the other two boards' files untouched and they stay byte-identical.
See [[reference-jlcpcb-cpl-alignment]] and [[feedback-update-in-place]].
