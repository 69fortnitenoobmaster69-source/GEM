# MCP servers — what each one is for, and the exact config

`setup/mcp-config.json` is a drop-in replacement for
`%APPDATA%\Claude\claude_desktop_config.json`. Paths assume the install script's
defaults; if your username differs, run `setup/fix-mcp-paths.py` to rewrite them.

---

## The ones this project actually uses

### `kicad-mixelpixx` — PRIMARY

Everything PCB. Board edits, DRC/ERC, rendering, measurement, routing, fab
output. **Reach for this first.** Full tool-to-task mapping is in
`KICAD_AI_GUIDE.md`.

```json
"kicad-mixelpixx": {
  "command": "C:\\Program Files\\nodejs\\node.exe",
  "args": ["C:\\Users\\<YOU>\\kicad-mcp-servers\\mixelpixx__KiCAD-MCP-Server\\dist\\index.js"],
  "env": {
    "KICAD_PYTHON": "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe",
    "JAVA_TOOL_OPTIONS": "-Djdk.net.unixdomain.tmpdir=C:\\Temp"
  }
}
```

Source: <https://github.com/mixelpixx/KiCAD-MCP-Server>

> This install carries **local modifications** — custom tools not in upstream
> (`get_board_2d_view` with a region crop, `check_route_path`, `can_place_via`,
> `get_unconnected_items`, `run_dfm`, `audit_decoupling`, `calc_trace_width`,
> `import_gerber`, `panelize_board`, `diff_boards`, …). **They are lost on an
> upstream `git pull`.** `KICAD_AI_GUIDE.md` lists them all.

### `kicad-mjp` — secondary

A second KiCad server. Occasionally has a tool the primary lacks.
Source: <https://github.com/MJP-Sys/kicad-mcp-server>

### `kicad` (Seeed-Studio) — analysis only

Netlist/schematic analysis, pin-conflict detection, device-tree extraction.
Python, not Node. Source: <https://github.com/Seeed-Studio/kicad-mcp-server>

### `blender` — 3D

Enclosure visualisation and renders. `uvx blender-mcp`, plus the Blender add-on.
Source: <https://github.com/ahujasid/blender-mcp>

### `windows-mcp` — desktop automation

Driving GUI apps when there is no API. Source: <https://github.com/CursorTouch/Windows-MCP>

---

## Autodesk Fusion — the enclosures

**Not in the config above, and it needs attention.** Fusion was used for every
enclosure in `GEM_Cases.zip`, through a Fusion MCP add-in. In the session that
produced this repo the Fusion MCP server **disconnected mid-project**, so its
tools became unavailable.

To restore it:

1. Install Fusion 360 — <https://www.autodesk.com/products/fusion-360>
2. Install the Fusion MCP add-in and enable it in Fusion
   (Utilities → Add-Ins → Scripts and Add-Ins)
3. **Fusion must be running** before Claude starts, or the server will not connect
4. Add the server to `claude_desktop_config.json`

Traps already recorded in `memory/reference-fusion-mcp-scripting.md`:

- Fusion's internal unit is **cm** — multiply by 10 for mm
- `BoundingBox3D.combine()` returns a **bool**, not the box
- `occurrence.transform2` does **not** persist in a parametric design — follow it
  with `des.snapshots.add()` or work in Direct mode
- **Exporting a hidden body writes an empty file and does not error**
- An open dialog in Fusion blocks every script *and* every screenshot

---

## Servers that need you to log in

These cannot be authorised by an assistant — the OAuth flow is yours to run.

| server | how |
|---|---|
| **GitHub** | `gh auth login`, or authorise the connector in claude.ai settings |
| Figma, Notion, Slack, Linear, Asana, … | claude.ai connector settings |

Until then their tools are unavailable, and an assistant should say so rather
than work around it.

---

## After editing the config

Restart Claude Desktop. Then confirm the servers are live by asking for
something only they can do — for example `get_board_info` on a board in
`panel-v6-work/`. **A server that is listed but not responding looks identical to
one that is working until you call it.**
