# Complete tool inventory

Every program, MCP server, connector and skill available on the original
machine — what it is, whether this project needs it, and how to get it back.

**Legend** — **[GEM]** used on this hardware project · **[other]** belongs to a
different project · **[host]** built into Claude, nothing to install.

---

# 1. Desktop programs

| program | version | why | download |
|---|---|---|---|
| **KiCad** **[GEM]** | **10.0** | boards are `(version 20260206)`; older KiCad cannot open them | <https://www.kicad.org/download/> |
| **Elmer FEM** **[GEM]** | 9.0 / 26.1 | thermal FEM on real copper | <https://www.elmerfem.org/blog/binaries/> |
| **Gmsh** **[GEM]** | 4.x | meshing for Elmer | <https://gmsh.info/> |
| **ngspice** **[GEM]** | bundled | power-path IR drop — already inside KiCad | — |
| **Freerouting** **[GEM]** | 1.9+ | autorouter — **never on the LED panel** | <https://github.com/freerouting/freerouting/releases> |
| **Java** **[GEM]** | **25 exactly** | Freerouting jar is class-file v69 | <https://jdk.java.net/25/> |
| **Autodesk Fusion 360** **[GEM]** | current | every enclosure in `GEM_Cases.zip` | <https://www.autodesk.com/products/fusion-360> |
| **Blender** **[GEM]** | 4.x | 3D visualisation, renders | <https://www.blender.org/download/> |
| **Python** **[GEM]** | 3.11+ | all solvers and verifiers | <https://www.python.org/downloads/> |
| **Node.js** **[GEM]** | 20 LTS | the KiCad MCP servers | <https://nodejs.org/> |
| **Git + GitHub CLI** | any | this repo | <https://git-scm.com/> · <https://cli.github.com/> |
| **Roblox Studio** **[other]** | current | the CityDefense game project | <https://create.roblox.com/> |

`setup/install-windows.ps1` installs everything except Elmer, Gmsh, Fusion and
Roblox Studio (no winget packages — links above).

---

# 2. Local MCP servers

Configured in `%APPDATA%\Claude\claude_desktop_config.json`.
Template: `setup/mcp-config.json` → install with `setup/fix-mcp-paths.py --write`.

| server | for | source |
|---|---|---|
| **kicad-mixelpixx** **[GEM]** | **PRIMARY.** All PCB work | **fork: <https://github.com/69fortnitenoobmaster69-source/kicad-mcp-gem>** (upstream: mixelpixx/KiCAD-MCP-Server) |
| **kicad-mjp** **[GEM]** | second KiCad server | <https://github.com/MJP-Sys/kicad-mcp-server> |
| **kicad** (Seeed) **[GEM]** | netlist/schematic analysis, pin conflicts | <https://github.com/Seeed-Studio/kicad-mcp-server> |
| **blender** **[GEM]** | 3D via `uvx blender-mcp` + Blender add-on | <https://github.com/ahujasid/blender-mcp> |
| **windows-mcp** | desktop automation | <https://github.com/CursorTouch/Windows-MCP> |
| **Roblox_Studio** **[other]** | CityDefense | launcher bat in `~/.mcp-launchers/` |
| **Autodesk Fusion** **[GEM]** | enclosures | add-in, see below |

> **Exact install steps for all of this: [`MCP-INSTALL-EXACT.md`](MCP-INSTALL-EXACT.md)**
>
> **SOLVED — the fork at <https://github.com/69fortnitenoobmaster69-source/kicad-mcp-gem> contains all 23 tools.** Clone that, not upstream.
>
> **kicad-mixelpixx carries LOCAL MODIFICATIONS.** A fresh clone does **not**
> have `get_board_2d_view` region crop, `check_route_path`, `can_place_via`,
> `get_free_space`, `get_unconnected_items`, `run_dfm`, `audit_decoupling`,
> `calc_trace_width`, `calc_impedance`, `chain_components`, `import_gerber`,
> `panelize_board`, `diff_boards`, `estimate_cost`, `autoplace_silkscreen`…
> These did real work here and are **lost on an upstream `git pull`**.
> Full list in `KICAD_AI_GUIDE.md`. **Push that server as its own repo** if you
> want it to survive moving machines.

### Autodesk Fusion — special handling

Not auto-installable. Steps:

1. Install Fusion 360
2. Install the Fusion MCP add-in, enable it under **Utilities → Add-Ins**
3. **Fusion must already be RUNNING before Claude starts**, or the server will
   not connect — it disconnected mid-session while this repo was being built
4. Add its entry to `claude_desktop_config.json`

Traps (full detail in `memory/reference-fusion-mcp-scripting.md`):
internal unit is **cm**, multiply by 10 for mm · `BoundingBox3D.combine()`
returns a **bool** · `occurrence.transform2` does not persist without
`des.snapshots.add()` · **exporting a hidden body writes an empty file and does
not error** · an open dialog blocks every script and every screenshot.

---

# 3. Built into Claude — nothing to install **[host]**

| tool | what |
|---|---|
| **Claude Browser** | browser pane inside the desktop app — research, docs, previews |
| **Claude in Chrome** | drives your real Chrome with your logged-in sessions (extension) |
| **computer-use** | screenshots and control of the desktop; the only way to drive Fusion's GUI |
| **terminal** | reads and runs in your terminal tabs |
| **visualize** | inline SVG/HTML widgets |
| **mcp-registry** | search for more MCP servers |
| **scheduled-tasks** | cron-style recurring agents |

These follow the Claude install, not this repo.

---

# 4. Connectors needing OAuth

**An assistant cannot authorise these.** You sign in — via claude.ai connector
settings, or `/mcp` in Claude Code.

| category | connectors |
|---|---|
| **engineering** | GitHub, Linear, Asana, Datadog, PagerDuty |
| **marketing** | Semrush, Ahrefs, Canva, Figma, HubSpot, Klaviyo, Notion, Similarweb, Slack, Supermetrics |
| **data** | BigQuery, Amplitude (+EU), Atlassian, Hex, Definite |
| **design** | Intercom |
| **Google** | Gmail, Docs, Google Workspace |

**GitHub** is the only one this repo needs:

```bash
gh auth login --hostname github.com --git-protocol https --web
```

> At the "Where do you use GitHub?" prompt choose **GitHub.com**. Choosing
> **Other** asks for an enterprise *server hostname* — typing a username there
> produces `error connecting to <name>`.

**Known broken:** `plugin:data:definite` fails with `ENDPOINT_NOT_FOUND` at
`https://api.definite.app` — a bad URL in the config, not a missing capability.

---

# 5. Skills

Installed skill bundles, invoked as `/name`. None are required for the hardware
work; listed so nothing is a surprise.

- **anthropic-skills** — docx, pdf, pptx, xlsx, canvas-design, brand-guidelines,
  mcp-builder, skill-creator, web-artifacts-builder, …
- **engineering** — code-review, debug, architecture, system-design,
  incident-response, tech-debt, testing-strategy, deploy-checklist
- **design** — design-system, design-critique, accessibility-review, ux-copy,
  user-research, research-synthesis, design-handoff
- **marketing** — campaign-plan, seo-audit, competitive-brief, email-sequence,
  content-creation, brand-review, performance-report
- **data** — analyze, build-dashboard, create-viz, explore-data, sql-queries,
  statistical-analysis, validate-data, write-query
- **hyperframes** — video/animation authoring family
- **dataviz**, **artifact-design**, **artifact-capabilities**, **code-review**,
  **security-review**, **loop**, **schedule**

---

# 6. What this project actually needs

Minimum to continue the GEM hardware work:

1. **KiCad 10** + **Python** + **Node**
2. **kicad-mixelpixx** (ideally your modified fork)
3. **Elmer + Gmsh** for thermal, **ngspice** comes with KiCad
4. **Java 25** only if routing — and never route the panel
5. **Fusion** only for enclosures
6. **GitHub auth** to push

Everything else is other projects or convenience.
