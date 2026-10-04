---
name: feedback-user-tests-i-fix
description: "User does the viewing/playtesting themselves; I should fix, measure numerically, and ask them to verify"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: c0823556-e876-4a6a-9283-000d87fcb7d0
  modified: 2026-08-07T07:17:24.168Z
---

On CityDefense the user normally playtests GAMEPLAY themselves and reports back — don't drive the game with simulated input or teleport their character.

**UPDATED 2026-08-07 — this does NOT apply to UI/layout work.** After three failed passes on the VS screen they overrode it directly: *"just spawn the panel every time you edit this, if its right ok.. if it not, redo it. always make sure to screenshot to verify."*

**Why:** numeric checks alone cannot catch a layout bug. I "verified" the VS screen with exact geometry maths three times and shipped a broken screen each time, because the maths assumed a Roblox behaviour that is false (see [[reference-roblox-rotated-clipping]]). One screenshot exposed it instantly.

**How to apply:** for any UI/layout change, edit in Edit mode → `start_stop_play(true)` → spawn the panel directly on the Client datamodel with synthetic data → `screen_capture` → look → iterate → `start_stop_play(false)`. Note `VsScreen` has a hard `task.delay(8, Dismiss)`, so re-`Show()` on a loop or the capture lands on an empty screen. For gameplay/behaviour, still measure numerically and hand them a checklist. Never teleport their character; the aura shop must be entered by walking to SHOP333 ([[project-citydefense-aura-system]]).

**Test-and-fix loop, 2026-08-30 — how to write a check that is worth anything.**
Owner: "make sure nothing's hardcoded pass as well... if you click something and there's
an error or nothing happens, that's a bug."

Three ways a check lies, all hit in one session:
1. **Hardcoded pass.** `ok('iris works', true, ...)` reports green and proves nothing.
2. **"Did anything change?" on a live page.** A sweep of 69 controls scored 69/69 - then a
   NO-OP probe also "changed" 4 times out of 4, because the panel repaints at 10 Hz and
   telemetry ticks at 4 Hz. ALWAYS measure the noise floor first; if doing nothing passes,
   the whole run is void. Demand a SPECIFIC named consequence instead.
3. **Racing a debounce.** Waiting 900 ms for a 900 ms debounce read the panel one cycle
   behind and reported the iris as off-by-one when it was fine. Wait on STATE, and wait for
   both edges: stale -> true, then stale -> false.

Also: `#strip .tile` counted the "+ add" chip, so every face index was off by one, and a
magenta-detector of `red>90 && blue>90` also matched the white glint. When a check fails,
suspect the check first - but never leave it at that.
