# GEM — wearable LED eye panels, controller, battery board

Everything needed to pick this project up on **any machine**, including a fresh
Claude with no memory of it.

**If you are an AI assistant starting here: read [`docs/START-HERE.md`](docs/START-HERE.md) first.**
It tells you what to read, in what order, and which mistakes have already been
made so you do not repeat them.

---

## What this project is

Two flexible LED panels (one per eye), a controller board, and a battery board,
worn as a costume piece. Each panel is **1825 RGB LEDs on a 1.69 mm pitch**, on
0.12 mm two-layer polyimide flex.

| board | what it is |
|---|---|
| `LEDsFlexV6` | the eye panel — 1825 LEDs, 4 data chains, 100.32 × 88.32 mm flex |
| `GEMv1` | the controller — ESP32-S3, 70 × 47 mm |
| `GEMPack1` | the battery board — 48.1 × 30.1 mm |

Power ceiling is an owner decision: **15 W total**, which is **1328.5 mA per eye**.

---

## Repository layout

```
deliverables/     THE SEVEN SHIPPING FILES - treat as the source of truth
  00-SYSTEM-CHECK.md    the full engineering record, read this for any "why"
  GEM-FAB-latest.zip    gerbers, drill, BOM, CPL, schematic PDFs - all 3 boards
  GEM-FIRMWARE-latest.zip
  GEM-APP-latest.zip
  GEM-STEP-latest.zip   3D models of all three boards
  GEM_Cases.zip         printable enclosures
  png/                  board renders, top and bottom

panel-v6-work/    WORK IN PROGRESS - the via-in-pad fix. NOT shipped yet.
  LEDsFlexV6.*          the reworked panel (vias moved off the pads)
  scripts/              the solver, the board editor, and every verifier

docs/             how to work on this
  START-HERE.md         read order for a fresh assistant
  product/              PRODUCT-HISTORY.md - where the idea came from (history ONLY)
  system/               what each board, the firmware and the app actually do
  manufacturing/        flex fab limits, who can build it, open fab risks
                        PROGRAM-MAP.md - every file + the GPIO-to-LED trace
  CLAUDE.md             the PCB playbook: 12 steps, 130 checks, thermal method
  KICAD_AI_GUIDE.md     which MCP tool to reach for, per task
  SETUP.md              what to install, with download links
  MCP-SETUP.md          every MCP server, with working config JSON
  MCP-INSTALL-EXACT.md  EXACT clone/patch/build steps, verified against the real install
  TOOLS.md              EVERY program, MCP server, connector and skill
  SIMULATION.md         Elmer thermal and ngspice, how to actually run them
  VERIFICATION.md       the verification plan and the bite-test method
  memory/               94 notes: every trap already hit, and how it was caught

setup/
  install-windows.ps1   downloads and installs the whole toolchain
  mcp-config.json       drop-in Claude Desktop MCP config
```

---

## Current state

**Shipped and verified** — the seven files in `deliverables/`. All three boards
pass DRC, ERC and parity; the fab zip has been ordered-ready since 2026-10-02.

**Open** — `panel-v6-work/`. The panel's 3650 power vias sat **inside** the LED
solder pads (via-in-pad). JLCPCB cannot resin-fill vias on flex, so solder wicks
down the hole. The rework moves every via off its pad:

| | shipped panel | `panel-v6-work` |
|---|---|---|
| vias | 3664, **3655 inside pads** | 2489, **0 inside pads** |
| topology | 2 dedicated vias per LED | 1175 shared (2 LEDs each) + 1300 single |
| coverlay dam, hole to pad opening | n/a | min **0.110 mm** |
| DRC / ERC | 0 / 0 | **0 / 0** |
| chains | 4, all continuous | **4, verified LED by LED** |

It is **not finished**: fab regeneration and the remaining verification phases
are still to do. See `docs/VERIFICATION.md`.

---

## Quick start on a new machine

**Full step-by-step: [`USING-ON-ANOTHER-MACHINE.md`](USING-ON-ANOTHER-MACHINE.md)**
**Every program, MCP and connector: [`docs/TOOLS.md`](docs/TOOLS.md)**


```powershell
# 1. install the toolchain (KiCad, Python, Node, Elmer, Freerouting, ...)
powershell -ExecutionPolicy Bypass -File setup\install-windows.ps1

# 2. wire up the MCP servers
copy setup\mcp-config.json "$env:APPDATA\Claude\claude_desktop_config.json"

# 3. restart Claude Desktop, then point it at this repo and say:
#    "read docs/START-HERE.md"
```

---

## The one rule that matters most

**A checker reporting zero is not proof.** Everything in `docs/memory/` exists
because some tool returned a clean result on a broken board. Before trusting any
check, break the board on purpose and confirm the checker notices — the method is
in `docs/VERIFICATION.md`.
