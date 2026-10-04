# App — what the user holds

Source: `deliverables/GEM-APP-latest.zip`.
Connects to the controller over **Bluetooth LE**.

---

## What it is for

Design an eye, preview it, send it to the board, and tune the board once it is on
a head. Everything a wearer or installer does that is not wearing the thing.

---

## Shape

```
shared/   the protocol, and a simulated board.  ONE copy.
web/      the browser app (Vite + React). Reaches shared/ via the @shared alias.
tools/    cross-language tests. Run by the FIRMWARE's test suite.
native/   the React Native app, WHEN BUILT - not in the deliverable yet.
```

> There used to be two app deliverables with four identical files hand-copied
> between them — *"which is not sharing, it is two files that happen to match
> until one of them does not."* One copy now.

**Nothing in `shared/` imports React, React Native or any Bluetooth library.**
That is deliberate: every byte-level mistake is catchable in plain Node, before a
phone or a board is involved.

---

## `shared/` — the wire format, once

| file | what |
|---|---|
| `gemProtocol.js` | command ids, payload layouts, **CRC-32**, reply decoding |
| `gemUpload.js` | chunked upload, retry, checksum. **No Bluetooth in it** |
| `gemPackage.js` | the package container |
| `gemService.js` | bench commands — orientation, colour order, LED timing, motion |
| `panelMap.js` | **generated.** Which of the 49×49 sites carry an LED (1825 do, 576 are holes), and the wire order of the four unequal chains |
| `eyeDesign.js` | the eye drawn on that panel, the expressions, the current model |
| `eyeTween.js`, `gemMorph.js` | motion between expressions |
| `gemToneTrain.js` | training which sound maps to which expression |
| `gemSimBoard.js` | **a GEM board in software** |

> `panelMap.js` is rebuilt with `node tools/gen_panel_map.mjs` from the board's
> `panel_chain_map.csv`. **Never hand-edit it.** The firmware's `panel_map.h` is
> the same data for the same reason.

---

## The simulated board

There is no hardware yet, so this is the only way to exercise the app at all. It
decodes the same bytes and returns the same replies — **and reproduces the
firmware's refusals, not just its successes**, because *"a demo that accepts what
a real board rejects teaches the app to do the wrong thing."*

It refuses exactly where the firmware refuses:

- `BEGIN` recomputes size from the declared shape and rejects a mismatch
- a chunk landing outside the package is rejected
- `END` verifies CRC-32 and refuses the whole package if it disagrees
- saving **refuses to overwrite** an occupied slot
- missing bytes report **how far it got**, not just "failed"

> It is **not** a timing model. Flash writes are instant and the LEDs draw no
> current. Do not use it to reason about speed or power.

---

## `web/` — the browser app

| page | what the user does |
|---|---|
| `pages/Connect.jsx` | find and pair a board |
| `pages/ExpressionStudio.jsx` | **the main screen (27 KB)** — design eyes and expressions |
| `pages/LiveView.jsx` | watch what the board is doing now |
| `pages/Service.jsx` | maintenance and diagnostics |

Studio panels:

| component | what |
|---|---|
| `EyeCanvas.jsx` | draw and preview the eye |
| `MoodGrid.jsx` | the expression set |
| `ColourPicker.jsx` | colour |
| `MotionTuning.jsx` | how the eyes move |
| `TimingPanel.jsx` | frame and animation timing |
| `ToneTraining.jsx` | **teach it which sound means which expression** |
| `BringUpPanel.jsx` | first-power-on checks against a new board |
| `BoardLibrary.jsx`, `PackageGrid.jsx` | stored artwork slots |
| `AdvancedPanel.jsx`, `StatusPanel.jsx` | the rest |

Plumbing: `lib/gemBLE.js` is the only file that knows about Bluetooth;
`lib/gemCommands.js` turns UI actions into protocol calls; `lib/customMoods.js`
holds user-made expressions.

---

## Tests — and why they are run by the firmware

`tools/` is executed from `GEM_firmware/tools/build_tests.bat`, **so the app and
the firmware cannot drift apart without something failing.**

| test | direction |
|---|---|
| `emit_stream.mjs` + firmware's `test_appstream.c` | app builds an upload → **firmware's C** decodes it |
| `check_replies.mjs` | firmware writes real replies → **app's JS** decodes them |
| `check_sim.mjs` | the whole customer journey against the simulated board |
| `check_panel.mjs` | the panel map matches the board |
| `check_power_split.mjs` | the per-eye power split matches the firmware's constants |
| `check_morph.mjs`, `check_tonetrain.mjs` | motion and tone training |

Two of those cross the language boundary in **opposite directions**. That is the
only thing that actually proves one protocol rather than two.

`tools/gem-bench.html` is a standalone bench page — app, firmware behaviour and
panel in one file, no install.

---

## How a design reaches the eyes

```
ExpressionStudio          draw it
  -> eyeDesign.js         into the panel's model
  -> gemPackage.js        into a package
  -> gemUpload.js         chunked, CRC-32
  -> gemBLE.js            over Bluetooth LE
  -> firmware gem_cmd.c   decoded
  -> gem_store_fmt.c      stored in flash
  -> gem_assetplay.c      played
  -> hal_led_rmt.c        out the 8 lanes
```

Every stage either verifies or refuses. The CRC is checked on the board, not just
by the sender.
