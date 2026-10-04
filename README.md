<div align="center">

<img src="docs/assets/gem-banner.png" alt="GEM — wearable LED eye panels" width="100%">

<br>

![Source](https://img.shields.io/badge/SOURCE%201-THE%20PRODUCT-F0B429?style=for-the-badge&labelColor=1a1a1a)
![Boards](https://img.shields.io/badge/BOARDS-3-E2E8F0?style=for-the-badge&labelColor=1a1a1a)
![LEDs](https://img.shields.io/badge/LEDs-3650-F0B429?style=for-the-badge&labelColor=1a1a1a)
![Power](https://img.shields.io/badge/CEILING-15%20W-E2E8F0?style=for-the-badge&labelColor=1a1a1a)

![DRC](https://img.shields.io/badge/DRC-0-2ea043?style=flat-square&labelColor=1a1a1a)
![ERC](https://img.shields.io/badge/ERC-0-2ea043?style=flat-square&labelColor=1a1a1a)
![Parity](https://img.shields.io/badge/parity-0-2ea043?style=flat-square&labelColor=1a1a1a)
![Tests](https://img.shields.io/badge/host%20tests-14%2F14-2ea043?style=flat-square&labelColor=1a1a1a)
![Fab](https://img.shields.io/badge/fab-order--ready-2ea043?style=flat-square&labelColor=1a1a1a)
![Panel rework](https://img.shields.io/badge/panel%20rework-open-F0B429?style=flat-square&labelColor=1a1a1a)

**Two flexible LED panels, a controller, and a battery board — worn as a costume piece.**
<br>Each eye is **1825 RGB LEDs on a 1.69 mm pitch**, on 0.12 mm two-layer polyimide flex.

</div>

---

## 🧭 Which repo am I in?

There are **two**. This is the first.

<table>
<tr>
<td width="50%" valign="top">

### 👁 &nbsp;`GEM` &nbsp;— **you are here**

> **THE PRODUCT.**
> The boards, the firmware, the app, the fab files, the history.
> Amber banner.

</td>
<td width="50%" valign="top">

### 🛠 &nbsp;[`kicad-mcp-gem`](https://github.com/69fortnitenoobmaster69-source/kicad-mcp-gem)

> **THE TOOL.**
> The forked KiCad MCP server with the 23 extra tools this
> project's verification depends on.
> Cyan banner.

</td>
</tr>
</table>

> [!IMPORTANT]
> **If you are an AI assistant starting here, read [`docs/START-HERE.md`](docs/START-HERE.md) first.**
> It gives the read order and the mistakes already made, so you do not repeat them.

---

## 🔌 How it fits together

```mermaid
flowchart LR
    APP["📱 App<br/>Bluetooth LE"] --> FW
    subgraph CTRL["🧠 GEMv1 · controller · 76 × 53 mm · 4 layer"]
        FW["ESP32-S3-WROOM-1-N16R8<br/>firmware"] --> BUF["U5 · 74AHCT541<br/>octal buffer 3V3→5V"]
    end
    BUF -->|"4 lanes · J3"| P1["👁 LEDsFlexV6 — LEFT<br/>1825 LEDs"]
    BUF -->|"4 lanes · J4"| P2["👁 LEDsFlexV6 — RIGHT<br/>1825 LEDs"]
    BAT["🔋 GEMPack1 · battery · 48 × 30 mm<br/>protection + charge"] -->|XT30| CTRL
    CELL["10 Ah Li-ion cell"] --> BAT

    style CTRL fill:#161b22,stroke:#F0B429,color:#e6edf3
    style P1 fill:#1a1a1a,stroke:#F0B429,color:#e6edf3
    style P2 fill:#1a1a1a,stroke:#F0B429,color:#e6edf3
    style BAT fill:#1a1a1a,stroke:#58a6ff,color:#e6edf3
    style CELL fill:#1a1a1a,stroke:#8b949e,color:#e6edf3
    style APP fill:#1a1a1a,stroke:#8b949e,color:#e6edf3
```

| board | size | what it is |
|:--|:--|:--|
| 👁 **`LEDsFlexV6`** ×2 | 100.32 × 88.32 mm · 0.12 mm flex | the eye — **1825 LEDs**, 576 see-through openings, 4 data chains |
| 🧠 **`GEMv1`** | 76 × 53 mm · 4-layer FR4 | the controller — ESP32-S3, boost + buck, octal buffer |
| 🔋 **`GEMPack1`** | 48 × 30 mm · 2-layer FR4 | the battery board — protection, charging, power out |

Power ceiling is an owner decision: **15 W total**, which is **1328.5 mA per eye**.

---

## 📂 Repository layout

<details open>
<summary><b>📦 &nbsp;deliverables/ &nbsp;— the seven shipping files, the source of truth</b></summary>

```
00-SYSTEM-CHECK.md      the full engineering record - read this for any "why"
GEM-FAB-latest.zip      gerbers, drill, BOM, CPL, schematic PDFs - all 3 boards
GEM-FIRMWARE-latest.zip firmware source + prebuilt flash images
GEM-APP-latest.zip      app source, shared protocol, cross-language tests
GEM-STEP-latest.zip     3D models of all three boards
GEM_Cases.zip           printable enclosures
png/                    board renders, top and bottom
```
</details>

<details>
<summary><b>📘 &nbsp;docs/ &nbsp;— how to work on this</b></summary>

```
START-HERE.md           read order for a fresh assistant

product/
  PRODUCT-HISTORY.md    where the idea came from - HISTORY ONLY, never build from it
  sources/              logbook, both pitch decks, script, write-up, science-fair poster

system/                 what each thing actually IS
  SYSTEM-OVERVIEW.md    the three boards + firmware + app, the power path
  LED-PANEL.md          the eye panel, and the via-in-pad fix
  CONTROLLER-BOARD.md   GEMv1
  BATTERY-BOARD.md      GEMPack1
  FIRMWARE.md           the two rules that decide its shape
  APP.md                shared / web / tools, and the simulated board
  PROGRAM-MAP.md        EVERY file + the verified GPIO-to-LED trace

manufacturing/
  FLEX-MANUFACTURING.md flex fab limits, 5 fabs compared, open fab risks

CLAUDE.md               the PCB playbook: 12 steps, 130 checks, thermal method
KICAD_AI_GUIDE.md       which MCP tool to reach for, per task
SETUP.md                what to install, with download links
MCP-SETUP.md            every MCP server, with working config JSON
MCP-INSTALL-EXACT.md    exact clone/patch/build steps, verified against a real install
TOOLS.md                every program, MCP server, connector and skill
SIMULATION.md           Elmer thermal and ngspice, how to actually run them
VERIFICATION.md         the verification plan and the bite-test method
memory/                 94 notes: every trap already hit, and how it was caught
assets/                 the banner above, and the script that draws it
```
</details>

<details>
<summary><b>🚧 &nbsp;panel-v6-work/ &nbsp;— work in progress, NOT shipped</b></summary>

```
LEDsFlexV6.*            the reworked panel - vias moved off the pads
LEDsFlexV4.pretty/      project footprint library
scripts/                the solver, the board editor, and every verifier
```
</details>

<details>
<summary><b>⚙️ &nbsp;setup/ &nbsp;— get a new machine running</b></summary>

```
install-windows.ps1     downloads and installs the whole toolchain
mcp-config.json         drop-in Claude Desktop MCP config
kicad-mcp-patches/      the patch that adds the 23 tools to the KiCad server
```
</details>

---

## 📊 Current state

<table>
<tr><th align="left">✅ Shipped and verified</th></tr>
<tr><td>

The seven files in `deliverables/`. All three boards pass **DRC, ERC and parity at zero**;
the fab zip has been order-ready since 2026-10-02. Firmware: **14/14 host test groups pass**.

</td></tr>
</table>

<table>
<tr><th align="left">🚧 Open — <code>panel-v6-work/</code></th></tr>
<tr><td>

The panel's 3650 power vias sat **inside** the LED solder pads. JLCPCB cannot resin-fill
vias on flex, so solder wicks down the hole. The rework moves every via off its pad:

| | shipped panel | `panel-v6-work` |
|:--|:--|:--|
| vias | 3664, **3655 inside pads** | **2489, 0 inside pads** |
| topology | 2 dedicated per LED | 1175 shared (2 LEDs each) + 1300 single |
| coverlay dam, hole to opening | — | min **0.110 mm** |
| DRC / ERC / parity | 0 / 0 / 0 | **0 / 0 / 0** |
| chains | 4, continuous | **4, verified LED by LED** |
| components moved or rotated | — | **0** |

Fab regeneration and verification phases 2–6 are still to do — see [`docs/VERIFICATION.md`](docs/VERIFICATION.md).

</td></tr>
</table>

> [!WARNING]
> **One open manufacturing risk, found 2026-10-04 and not visible to any checker.**
> The board declares **zero** coverlay expansion, so KiCad checks the openings at exact pad
> size and reports nothing. JLCPCB publishes **0.1 mm** expansion per side for FPC. At 0.1 mm,
> **649 LED pads per panel** would expose an **opposite-net** via ring inside their own solder
> opening — +5 V against GND. Full numbers in
> [`docs/manufacturing/FLEX-MANUFACTURING.md` §5.1](docs/manufacturing/FLEX-MANUFACTURING.md).
> **Settle this with JLCPCB before ordering.**

---

## 🚀 Quick start on a new machine

Full guide: [`USING-ON-ANOTHER-MACHINE.md`](USING-ON-ANOTHER-MACHINE.md) ·
every tool: [`docs/TOOLS.md`](docs/TOOLS.md)

```powershell
# 1. install the toolchain (KiCad, Python, Node, Elmer, Freerouting, ...)
powershell -ExecutionPolicy Bypass -File setup\install-windows.ps1

# 2. wire up the MCP servers
copy setup\mcp-config.json "$env:APPDATA\Claude\claude_desktop_config.json"

# 3. restart Claude Desktop, point it at this repo, and say:
#    "read docs/START-HERE.md"
```

The KiCad MCP server needs the 23 extra tools — get them from
**[`kicad-mcp-gem`](https://github.com/69fortnitenoobmaster69-source/kicad-mcp-gem)**
or apply `setup/kicad-mcp-patches/`.

---

<div align="center">

### ⚠️ The one rule that matters most

**A checker reporting zero is not proof.**

Everything in `docs/memory/` exists because some tool returned a clean result on a broken
board. Before trusting any check, break the board on purpose and confirm the checker
notices — the method is in [`docs/VERIFICATION.md`](docs/VERIFICATION.md).

<br>

![Private](https://img.shields.io/badge/private-repository-8b949e?style=flat-square&labelColor=1a1a1a)
![Banner](https://img.shields.io/badge/banner-drawn%20from%20the%20real%20eye%20artwork-F0B429?style=flat-square&labelColor=1a1a1a)

</div>
