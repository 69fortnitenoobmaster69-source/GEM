---
name: reference-gem-tone-band-spacing
description: How GEM tone bands space themselves, why pitch tops out near 7 faces, and who owns the sensors
metadata:
  type: reference
---

**Bands are planned as a SET, not one at a time.** `computeToneBand()` only narrowed the
band being trained; the ones already on the board kept their ±2.5 semitone edges and now
overlapped it. New `replanToneBands(entries)` in `shared/gemToneTrain.js` gives each tone
the pitches nearer to itself than to its neighbour - the boundary is the geometric mean,
which IS the semitone midpoint - capped at ±2.5 st. Overlap becomes impossible at any
spacing, and every band is re-sent whenever one moves.

**Closeness grades reliability, it does not gate acceptance.** `SEPARATION_GRADES`:
>=3 st clear, >=2 tight, >=1 risky, <1 unusable. Only <1 st is refused, because that is
inside the spread of an untrained voice repeating a remembered pitch. Then
`suggestTone(entries, lo, hi)` names the widest remaining gap so the app says "hum about
141 Hz" instead of "try a deeper voice" - the wearer never knows their own frequency.

**Reason in SEMITONES, never Hz.** 10 Hz apart is 1.5 st at 110 Hz and 0.4 st at 440 Hz.
Anything that thresholds on Hz gets one of those two cases wrong.

**The capacity ceiling (owner should know):** `planToneLadder(lo, hi, n)`. A typical
110-330 Hz range at 3 st spacing holds **7** faces; 90-400 Hz holds 9; a narrow 150-240 Hz
holds 3. **Pitch alone cannot address 14 expressions.** The better method is to measure the
wearer's range once and ASSIGN the tones across it, rather than asking them to invent one.

**Firmware already resolved overlap correctly** (`gem_tone.c band_of()` = nearest centre);
`gemSimBoard.js` used first-match and therefore disagreed with the C the moment two bands
touched. Fixed to nearest-centre.

**Who owns the sensors:** the IMU (LSM6DS3TR-C) and the microphone are read BY THE FIRMWARE.
No BLE command sets gaze or expression from the app side - the eyes must keep moving with
the phone in a pocket. So a simulated sensor must enter through `SimBoard.head(x,y)` /
`SimBoard.speak(hz)` and leave through the 4 Hz telemetry packet; the renderer reads gaze
ONLY from telemetry. The bench used to shortcut the drag straight into the renderer, which
drew the right picture for the wrong reason.

**The package format has no "left only" field.** `custom` is used for BOTH eyes until a
slot has `customR`, at which point `custom` becomes the left. So editing `custom` on a mono
package changes both panels. "Left only" has to pin `customR` to what the right eye shows
first, which necessarily makes the package stereo - there is no other way to express it.

Related: [[project-gem-fw-panelmap-bench]], [[project-gem-thermal-ceilings]]

**AN EXPRESSION IS A REACTION, NOT A MODE (2026-08-30).** New `lib/gem_core/gem_expr_hold.c`:
a source (tone, phone command) REQUESTS an expression; the request is adopted and starts a
clock; re-requesting restarts it, so a sustained hum holds the face; with nothing asking,
the face relaxes to neutral after `expr_hold_ms` (default 1500). `0` = never relax, which
is exactly the old behaviour, so the change is one setting away from being undone. New
`GEM_CMD_EXPR_HOLD = 0x12`, and `expr_hold_ms` is APPENDED to the settings reply (49 -> 51
bytes) so older parsers, which check a MINIMUM length, still read it unchanged.

**ONE resting face, one name: NEUTRAL.** `GEM_POSE_REST` in gem_pose.c was byte-identical
to `GEM_POSE[GEM_EXPR_NEUTRAL]` and referenced by nothing - deleted. In the app the
separate "base eye" tile is gone: tile 0 IS neutral and drawing on it draws the base.

Traps hit while doing it:
- `static` state declared below the function that uses it compiles fine in the host tests
  (they never build main.cpp) and fails only in the real PlatformIO build. Build the
  FIRMWARE too, not just the host suite.
- The twin has to grow the reply at the same moment the firmware does. Updating
  gem_reply.c and gemProtocol's parser but not `SimBoard._replySettings()` left the bench
  reading "n/a" while the real board was fine.
- `tools/check_bringup_doc.py` gates every new command on being documented in
  HW_BRINGUP.md. Good gate - it caught the missing table row immediately.
