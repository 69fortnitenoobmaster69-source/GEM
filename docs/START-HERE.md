# START HERE — for an AI assistant with no memory of this project

You are picking up a two-year hardware project. The owner has spent real money
and will spend more. **Nothing here is a toy.**

## Read in this order

1. **`../README.md`** — what the project is and where everything lives.
2. **`CLAUDE.md`** — the PCB playbook. 12 steps with exit criteria, all 58 ERC
   and 71 DRC check names, the thermal method, the mechanical rules. This is the
   process, not background reading.
3. **`KICAD_AI_GUIDE.md`** — which MCP tool does what. Prefer these over
   hand-rolling geometry.
4. **`memory/MEMORY.md`** — the index of 94 hard-won notes. Skim the index, then
   read any note whose title touches what you are about to do.
5. **`system/SYSTEM-OVERVIEW.md`** — how the three boards, the firmware and the
   app fit together. Then the file for whatever you are touching:
   `LED-PANEL.md`, `CONTROLLER-BOARD.md`, `BATTERY-BOARD.md`, `FIRMWARE.md`,
   `APP.md`. **`system/PROGRAM-MAP.md`** is every file in the firmware and the
   app, what it does, and what it connects to — including the pin-by-pin trace
   from a GPIO constant to an LED on the flex.
6. **`manufacturing/FLEX-MANUFACTURING.md`** — what a flex PCB can be made
   of, the limits of five fabs side by side, and our panel checked against every
   one. **Read §5.1 before any flex board is ordered.**
7. **`../deliverables/00-SYSTEM-CHECK.md`** — the engineering record. Any
   question starting "why is it like this" is answered in here.

**`product/PRODUCT-HISTORY.md` is history, not specification.** It explains why
this product exists. Its numbers describe an earlier prototype and are obsolete
on purpose — never build from it.

## The five notes to read before touching anything

| note | why |
|---|---|
| `memory/reference-kicad-silent-defects.md` | four defects that pass DRC clean |
| `memory/reference-kicad-dru-travels-with-project.md` | copy a project without its `.kicad_dru` and you get 499 phantom violations |
| `memory/reference-via-near-pad-coverlay-dam.md` | no checker tests this, and it nearly shipped |
| `memory/reference-kicad-cli-check-liveness.md` | some checks are dead and report zero forever |
| `memory/project-gem-via-in-pad-study.md` | the current open work, start to finish |

## How the owner works

- They **test the hardware**; you measure, fix, and hand them a checklist.
- They read the pictures. **They have caught defects the automated checks could
  not** — an irregular via pattern, a stub that looked unconnected. Render things
  and show them.
- Lead with plain words, numbers after.
- Fix it and report once. Do not narrate problem-then-fix.
- Fab-form answers are bullet points of what to click, nothing else.
- Deliverables are **updated in place** in the seven files. Never create
  `-v2`, never leave working files on their Desktop.

## Rules that have been paid for

**Verify the checker before trusting the check.** Break the board deliberately
and confirm the tool notices. `docs/VERIFICATION.md` has the method and the eight
faults to inject.

**A degenerate result is a bug, not a finding.** 0 %, 100 %, or two different
models producing an identical number — every one of those in this project was a
parser or model error, never a real answer.

**Copy the whole project directory.** `.kicad_pcb` alone is not a KiCad project.
Missing `.kicad_dru` → 499 phantom DRC violations. Missing `fp-lib-table` /
`sym-lib-table` → 5476 phantom ERC warnings. Both happened.

**Never run Freerouting on the panel.** It strips the existing wiring and
re-routes from scratch, destroying hand-verified work. All routing in
`panel-v6-work/` is deterministic scripted placement from measured coordinates.

**Never rotate or move an LED.** Rotation sets which way DI and DO face, and the
chain is routed to match. Rotate one without rerouting its chain and that LED —
and everything downstream of it — goes dark. ERC, DRC and parity are all blind to
this.

**Same-net copper needs no clearance.** It needs a solder-mask web. Confusing the
two capped a solution at 38 % when the real answer was 100 %.

## What is open right now

`panel-v6-work/` — vias moved off the pads, DRC 0, ERC 0, chains verified.
Still to do, in order, per `VERIFICATION.md`:

- Phase 2 — full DRC/ERC by type, plus bite-testing the custom `.kicad_dru` rules
- Phase 3 — the checks KiCad does not do (coverlay dam, bottleneck per branch,
  cross-board pin audit)
- Phase 4 — ngspice: IR drop to the worst LED, must stay above **3.5 V**
- Phase 5 — Elmer thermal on the new copper, two-solver cross-check
- Phase 6 — regenerate fab outputs, rebuild the seven zips in place

- An open **manufacturing** item, independent of the above:
  `manufacturing/FLEX-MANUFACTURING.md` §5.1 — the board declares zero coverlay
  expansion, JLCPCB publishes 0.1 mm, and at 0.1 mm **649 LED pads per panel**
  expose an opposite-net via ring inside their own opening. No checker sees this.

Nothing in `deliverables/` has been changed by this work.
