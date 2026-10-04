---
name: project-gem-continuous-run
description: "The GEM hardware masterplan at C:\\KiCadProjects\\_MASTERPLAN — six stages run continuously by Claude Desktop, with file-based state as the resume anchor"
metadata: 
  node_type: memory
  type: project
  originSessionId: 843c6d7b-688e-474b-b2f1-52612cd68b24
  modified: 2026-08-14T19:22:45.656Z
---

The GEM hardware project (LED panel + battery pack + controller + enclosures +
retail box) runs as ONE continuous plan out of `C:\KiCadProjects\_MASTERPLAN\`,
executed by **Claude Desktop** (not this Claude Code session), booted by
`tools/boot-desktop-claude.ps1`.

**The architecture, and why it is this way:** progress lives in `02-STATE.md`,
never in the conversation. The agent writes to it after every task. That is what
makes the run survive usage limits and restarts — worst case for any interruption
is losing one task. `RESUME` is the only resume command and is idempotent
(re-read state, continue from first `[ ]`). `tools/resume-watchdog.ps1` watches
that file's mtime and sends `RESUME` when it stops moving; usage limits need no
special detection because nudges sent while blocked simply do nothing.

**Stage order is a dependency chain, not a preference:** S1 LED panel → S2 battery
pack → S3 controller refine → S4 Blender enclosures → S5 fit → S6 retail box. You
cannot fit a case to a board that is still moving.

**As of 2026-08-14:** GEMv1 controller is built and clean. LEDsFlexV2 is routed but
NOT a working panel — no FPC tail, no decoupling caps, no DIN resistor, no bulk
cap. GEMPack1 is docs-only, no KiCad project exists.

**The frozen invariant:** the owner's rule is that the display keeps its exact
dimensions and every LED position; only surrounding structure changes. That is
enforced by `INVARIANTS-LED.json` (784 LEDs + outline, in nm) and
`tools/freeze_led_invariants.py check`, which exits non-zero on drift. Run it
after every panel edit. Promises erode across forty edits; a script does not.

Four owner-only questions live in `03-QUESTIONS.md`, each with a default the run
proceeds on. Q3 (which board keeps the charger — two chargers on one cell never
reach termination and hold the cell at 4.2 V) is the expensive one: S3 re-routes
the controller on the assumed answer.

See [[reference-windows-locked-automation]] for why booting it can fail.
