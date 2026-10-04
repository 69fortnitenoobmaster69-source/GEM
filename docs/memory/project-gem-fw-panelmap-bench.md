---
name: project-gem-fw-panelmap-bench
description: Firmware decoupled from eye artwork via panel_map.h (all host tests pass); GEM Bench artifact simulates app-to-firmware-to-panel live
metadata:
  type: project
---

**Firmware refactor (2026-08-29, live tree `C:\KiCadProjects\GEM_firmware`):** the core no
longer knows about eyes. New `lib/gem_core/panel_map.h` carries the hardware truth (28x28,
784/panel, chain len 392, `gem_led_index()` - PCB-verified serpentine). `gem_frame.h` now
includes THAT; `artwork/eye_mask.h` (generated - the emitters in `tools/eye_mask.py` were
edited, not the header) is content-only and included solely by the fallback renderer
(`gem_anim.c`), `gem_frame.c` (for `gem_grid_from_mask`), sims and `test_frame.c`. Uploaded
packs were ALWAYS the primary path in `main.cpp`; the baked eye is only the fallback.
Verified: `tools/build_tests.bat` -> ALL HOST TESTS PASSED, including the cross-language
app/firmware byte tests (gem_app extracted to `C:\KiCadProjects\gem_app` to enable them).
Desktop `GEM_firmware.zip` regenerated (old copy in claude temp as .bak).

**GEM Bench** (artifact 6330ce69-8109-4894-9eea-90746418cd85): one page inlining the app's
shipped modules verbatim (eyeDesign/gemProtocol/gemUpload/gemPackage/gemSimBoard) - upload
with CRC + chunking, fault-injected gap -> full-pack retry, tone rule 3-tick switch, IMU
gaze pad, both 784-LED panels, gem_power_cfg power model with the 3110 mA cap visibly
binding (664 ch content -> 77% granted). Headless-QA'd clean via browser-automation skill.

**Traps for next time:**
- Bash-tool heredocs MANGLE double backslashes -> Python needles with `\n` become real
  newlines and silently fail to match. Write scripts with `chr(92)` or use the Write tool.
- `gemProtocol.parseReply` returns STRING types (`"asset"`), not `REPLY.ASSET` numerics.
- Both gemProtocol.js and gemSimBoard.js declare `REPLY_VERSION` - concatenating shared
  modules into one scope needs a dedup pass.
- The key power constants: rail 4.9765 V, eff 0.955, Iq 1568x0.35 mA, 5 mA/channel,
  cap 3110 mA as-built, eye = 1045 of 1568 (firmware) vs 768 (app circle r=11) - the two
  DISAGREE; app is authoritative going forward per owner.

**v2 (2026-08-29, same artifact URL): the custom eye studio + 4 bugs found by clicking.**
The bench now carries the app's drawing surface: 28x28 paint canvas, brush palette with
blend warnings, eraser, per-face artwork (`slot.custom`), a DIFFERENT right eye
(`slot.customR` -> package goes stereo, aflags bit 1, frames and chunks double), add
expression to the 14 ceiling, fill/ring/mirror/clear/revert, and a live cost meter using
the shipped `litChannels`/`CHANNEL_BUDGET`. `buildDesignPackage` already read all of that -
nothing in the app had to change.

Bugs the click-through found and I fixed:
1. **Dim LEDs rendered DARKER than unlit ones.** Duty was applied linearly to sRGB, so at
   5% a lit green (13) fell below the unlit swatch (#101315 = 19). An LED is linear in
   duty; the screen is not. Encode with `pow(q, 1/2.2)` and darken the unlit dot.
2. **Iris swatch appeared dead.** It only recoloured the base and sent CMD.IRIS_RGB - which
   steers the chip's BUILT-IN face, never uploaded artwork whose palette is baked. Now it
   re-encodes + re-sends, and NAMES the faces it could not recolour because they have their
   own art.
3. **ON AIR badge lagged one step.** It was drawn at click time, but the write is async and
   the tone rule / power-cycle move the expression with no click at all. Now driven from the
   render loop, so the microphone visibly moves the face.
4. **`slotFrame()` was rebuilt inside the 784x2 pixel loop** - hoisted per eye.

Verified by measurement, not by eye: stereo -> left mean (75,7,8) red vs right (6,7,77)
blue; iris green->red flips the panel's dominant channel; brightness 100/50/25/10/5 is
monotone in both mean colour and current (1.17 -> 0.58 A, floor = the 548.8 mA quiescent);
IMU drag moves the eye exactly +-3 dots both axes; 14-face ceiling removes the + tile.

**Browser-automation trap:** patchright's `page.evaluate` runs in an ISOLATED world, so
`el.onclick` / `window.$` read as null even though the handlers work. Never conclude
"handler missing" from evaluate - dispatch a real event instead. Also `page.mouse` uses
viewport coordinates with no auto-scroll: `scrollIntoViewIfNeeded()` first or the drag
lands on nothing and looks like a dead control.

**v3 (2026-08-30).** Bench now has a PACK SELECTOR (1S vs 2x2S), run-time-in-hours where
"granted brightness %" used to be, a BROWNOUT GUARD banner instead of a silent derate, and
tone training: pick any Hz on a slider, pick any face including one you just added, train it
through the shipped `computeToneBand()` (median +-2.5 semitones, refuses two tones inside
3 semitones), then click the Hz and watch the board switch. See [[project-gem-thermal-ceilings]].

Two more bench bugs found and fixed:
- The "auto-send when the artwork changes" checkbox only fired on an IRIS change. Artwork
  edits sat unsent, which is why the wire log did not match what the control promised. Now
  `markStale()` carries a 900 ms debounced auto-send for every edit path.
- The IMU pad reassigned `onpointermove` inside `pointerdown` and relied on
  `setPointerCapture` succeeding; if capture threw, the pad went dead silently. Now a flag
  plus window-level pointerup/pointercancel, and a d-pad (left/right/up/down/centre) that
  HOLDS the shift so it can be seen without dragging.

**Python trap that cost a file:** `io.open(P, "w", newline="\n")` raises ValueError for an
illegal newline value AFTER truncating the file - gem-bench.html went to 0 bytes. Use
`newline=chr(10)`, and write to `P + ".tmp"` then `os.replace()` so a patcher can never
truncate its own source.

**v4 (2026-08-30): AUDIT FIRST, THEN MODIFY — owner's rule.** "Everything should already
have been implemented here, and then start modifying." Auditing found the bench was running
only 6 of 31 firmware commands and 6 of 9 shared modules. Missing and now wired:
- `customMoods.js` - the eye-package LIBRARY (118 packages, new/duplicate/delete/rename),
  plus the app's real `sendToEyes` flow: upload to a FREE bank, verify, select, and only
  THEN erase the old one, so the board ends up holding exactly ONE design.
- `gemMorph.js` + `eyeTween.js` - expressions MORPH (gem_sdf.c signed-distance blend,
  150 ms opening / 300 ms relaxing). The bench had been cutting straight to the new frame,
  showing a motion the hardware does not perform.
- `gemService.js` - the other 25 commands (ORIENT, LED_BITS, LED_ORDER, LED_RESET_US,
  STAGGER_US, IMU_TUNE, MIC_SLOT, LIT_MODE, VBAT_TRIM, TESTPAT, FPS, SET_MODE,
  PANEL_POWER...). All were decoded by both the C and the twin; nothing was sending them.
- GET_SETTINGS / GET_SLOTS / GET_SLOT_INFO replies were parsed and then THROWN AWAY -
  the whole read-back half of the protocol had never been exercised. Now displayed.
- `CMD.REBOOT` instead of calling `board.powerCycle()` behind the protocol's back.
Coverage now 29/31 (NOP has nothing to drive). 28/28 checks pass.

**THE TRAP THAT KEEPS RECURRING: concatenating ES modules into one script scope.**
A duplicate top-level `const` is a SyntaxError that kills the ENTIRE inline script, and
patchright's isolated world reports ZERO console errors when it happens. Five collisions
in this round alone: `hexToRGB` (gemPackage vs gemMorph), and `pack`/`tlv`/`u16`/`clampU8`
(gemService vs the bench's own `pack`). The injector now diffs declared top-level names and
renames collisions with a module suffix. **Always run the extracted script through
`stub.cjs` (a Proxy-based DOM stub, in the scratchpad) before publishing** - it surfaces
both SyntaxErrors and first-throw runtime errors that the browser harness hides.
Also: a bad splice deleted `$`/`log`/`blip` and the page silently did nothing.

**Test-writing trap:** an assertion hardcoded to `true` "passes" and proves nothing - the
iris check did that. And waiting 900 ms for a 900 ms debounce races it; wait on the state
(`!upload.classList.contains('stale')`) instead of on a clock.

Related: [[project-gem-app-native]], [[project-gem-tier-execution]], [[reference-fusion-mcp-scripting]]
