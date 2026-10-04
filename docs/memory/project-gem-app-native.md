---
name: project-gem-app-native
description: "GEM app must go native for iOS+Android (owner decision, Aug 2026), and the three-piece work list to make eyes upload and persist"
metadata: 
  node_type: memory
  type: project
  originSessionId: 856dd879-5a4b-4102-aab5-c77236bdc770
  modified: 2026-08-22T23:00:40.097Z
---

**Owner decision (2026-08-22): the GEM app goes NATIVE, shipped on BOTH the Apple App
Store and Google Play.** Not a web app. The reason is commercial, not technical: the product
is sold to furries, a large share of whom are on iPhone, and Safari does not support Web
Bluetooth — a web app would lock those customers out entirely. The intended customer flow is
a QR code on the packaging → store listing → app → Bluetooth → eyes on the board. Owner
called the desktop-browser alternative "barbaric" and "not professional". Do not re-propose
a web app.

**The three-piece work list** (verified against the firmware, not assumed):

1. **STILL OPEN — App: no artwork upload exists at all.** Zero references to asset/chunk/CRC
   or opcodes 0x40-0x43 anywhere in the app. It can set colour, brightness and mood; it
   cannot send a drawn eye. The board's receive path is built and tested (CRC-gated, fuzzed).
   This is the ONLY remaining break in board -> firmware -> app.
2. **DONE 2026-08-22 — artwork now persists to flash.** New `gem_store_fmt.[ch]` (portable
   layout + validation) and `hal_store_flash.c` (raw `esp_partition` access, no filesystem).
   Saved on the RISING EDGE of `g_asset.complete` — a level test there would rewrite flash on
   every following command. Data written first, header last, so a power cut yields an empty
   slot rather than corrupt eyes.
3. **DONE 2026-08-22 — loads at boot.** `asset_storage_init()` calls `gem_store_load()` for
   `g_cfg.asset_slot` (which already persisted via NVS) and presents it as a finished upload,
   so playback needs no separate "came from flash" path. Verified by `test/test_store.c`:
   all 384 header bits flipped one at a time, 0 corrupt headers accepted.

**Flash layout now in use:** partition `gemdata, data, spiffs, 0x810000, 0x7E0000` = 8.25 MB.
Slot stride 69632 bytes (4 KB header sector + 16 data sectors), 4 slots = 278528 bytes.
`GEM_ASSET_SLOTS 4`, `GEM_ASSET_MAX_BYTES 65535`; a five-face set is ~32 kB. Settings persist
separately through NVS (`hal_nvs.c`).

**App must expose all FOUR slots (owner request, 2026-08-22).** The board holds
`GEM_ASSET_SLOTS 4` eye packages, so the app has to let a customer save four looks and switch
between them — not just upload one and overwrite it. Switching is `ASSET_SELECT 0x43` plus a
`SAVE 0x31` so `g_cfg.asset_slot` persists and the board reboots into the same look. Slot
switching needs NO re-upload and no Bluetooth transfer, so it is instant; only a genuinely new
design costs an upload. The app should show which slots are filled — the firmware already has
`gem_store_present_mask()` for exactly this, but it is not yet surfaced over BLE, so a new
status field or command is needed to report it.

**v2 feature wave (owner list, 2026-08-23) - ALL BUILT AND VERIFIED LIVE:** colour tap
recolours the whole eye (brush only while drawing); "+ add expression" grows a package to 14;
customizing paints the whole 28x28 panel; the preview morphs with a JS port of gem_sdf
(check_morph.mjs holds it to the C numbers); **The morph operates on the FILLED SILHOUETTE**
(flood-fill interior holes from the border before the chamfer transform, in BOTH
shared/gemMorph.js and lib/gem_core/gem_sdf.c): raw-mask fields let a ring eye's pupil
"outside" eat through the iris and the eye visibly SPLIT into two blobs mid-morph (owner:
"the happy expression is very distorted"). Holes still render - the colour pass paints dark
where both endpoints are dark. Fences: check_morph.mjs + test_reaction.c ring->arc tests
assert one connected component at 17 weights and a visible pupil (both sides measure the
same 49 dark px - exact parity); **Gaze reaches uploaded artwork (owner audit,
2026-08-23):** the package path in main.cpp used to return before gaze applied, so the
IMU/idle wander only moved the PROCEDURAL eyes - custom packs (what customers actually
wear) sat still. Fixed with gem_grid_shift() in gem_frame.c (whole-picture shift, +x
right +y down, both panels same offset, edges clip dark) applied to g_eyeL/R just before
gem_frame_from_grids in the g_play.valid branch - works mid-morph too; test in
test_frame.c. **Live tab** (/live, LiveView.jsx, Radio button in the studio header):
mirrors the board's cur_expr with the same 150 ms morph; artwork resolved from the pack
recorded at send time (localStorage gem_worn_package_v1, written in sendToEyes on ok).
Verified end to end in the running demo: speak(120) in a trained band -> 3rd tick flips
neutral->angry, 15 distinct morph frames on the Live canvas, silence and out-of-band
pitch steer nothing. NOTE: gemSimBoard drives on setInterval(250ms) - a background pane
throttles it to ~1/min, so deterministic tests call gem.sim._pushStatus() directly. both-eyes view with independent right-eye art;
voice-tone training. Wire: ASSET_BEGIN gained a backward-compatible TRAILER after the label
(moods u8, aflags u8 bit0=stereo; absent = 7/mono); stereo packages interleave L/R frame
pairs (physical 2k = left of logical k); store header carries moods@37 aflags@38 (zeros =
legacy); EXPRESSION accepts 0..31 (package INDEX when a package plays - the app sends the
index once activeSlot_ is set, chipId only for the procedural fallback); TONE_SET 0x10 /
TONE_CLEAR 0x11; telemetry appends pitch_hz u16 @32 + cur_expr u8 @34 (still version 1,
old readers read 32 bytes); SLOT_INFO payload 28->30 (+moods,+aflags).

**Storage model changed again (owner, 2026-08-23): the board wears ONE design.** The app
is the library (localStorage packs); "Send to my eyes" atomically REPLACES what the board
wears: upload to the spare of GEM_ASSET_SLOTS=2 banks, verify, ASSET_SELECT, **SAVE**, then
erase the old bank. Do not re-propose an on-board multi-slot library. The SAVE after select
is load-bearing: without it the package survives power-off but the board boots pointing at
the EMPTY bank - blank eyes. The simulated board's power-cycle test caught exactly this;
check_sim test 12 is the fence.

**Mic pitch = integer YIN** (research workflow verdict: ~3x fewer octave errors than
MPM/AMDF on voice): ring 1024, window 512 @16 kHz, lags 40..320, first dip where
CMNDF<0.10 via the division-free 10*tau*d < cumsum, RMS gate 80, median-of-3 reset on
unvoiced. Verified 110/220/330 Hz within 1.5% WITH 2nd-harmonic bait; noise/silence refused.
gem_tone: median-of-15 voiced window, band match, 4-stable switch, silence never steers.
Training maths in shared/gemToneTrain.js (band = median x/÷ 1.1555, 3-st spacing coached,
overlap clamped at geometric midpoint) - reps are SAMPLE-COUNTED (12 voiced samples x3),
not wall-clock, per the enrollment research.

**Two traps that cost time:** (1) a long-lived vite dev server serves STALE @shared modules
- files outside the web root don't always HMR; restart vite after editing shared/. (2) a
hidden browser pane throttles rAF to zero and chained timers to ~1/min - the morph now
snaps when document.hidden, and sample-counted training is immune. Drive React one update
per MACROTASK via MessageChannel when injecting telemetry (bursts batch into one render).
Figma map: https://www.figma.com/board/sHBag5QR4uLK8A0Kbzp6pg - spec: gem_app/docs/SPEC-v2.md.

**What ports to React Native unchanged** (all plain JS, no DOM): `eyeDesign.js`,
`eyeTween.js`, `gemCommands.js`. What must be rewritten: `gemBLE.js` (Web Bluetooth API →
`react-native-ble-plx`) and the JSX screens. BLE MTU is set to 185 in
`hal_ble_nimble.cpp`.

**Why:** the owner cannot test any of this until boards exist, so everything checkable in
software must be correct first — see [[feedback-user-tests-i-fix]]. Boards are already
verified clean and are not the blocker; the app is.

**How to apply:** treat the upload path as the top app priority; it is the app's entire
purpose and the only truly missing link in board→firmware→app. See
[[project-citydefense-ai-economy-v64]] style rule about announcing money/scope changes
first — store fees ($99/yr Apple, $25 once Google) were accepted by the owner.
