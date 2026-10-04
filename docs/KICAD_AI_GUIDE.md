# KiCad AI Tooling — Operating Guide

A cheat-sheet for doing PCB design through the KiCad MCP servers. Read this first
when a task involves schematics, PCBs, footprints, routing, or fabrication files.

---

## 0. The one principle

An LLM is weak at **seeing**, **measuring**, and **routing**. Every tool below exists to
**offload those to a deterministic engine** so you never guess geometry. The workflow is a
**loop**, not a straight line:

> **build → SEE (render) → MEASURE (check) → fix → route → VALIDATE (DRC/ERC) → repeat**

Never place a part "by eye" and move on. Place it, render the board, check clearances,
adjust. Route, run DRC, read violations, fix. The engines are the ground truth.

---

## 1. What's installed

| Piece | What it is | Gives the AI |
|---|---|---|
| **`kicad-mixelpixx`** (primary) | ~153 tools, drives KiCad's `pcbnew` **headless** (no GUI needed — it edits the `.kicad_pcb`/`.kicad_sch` files directly) | Full authoring: schematic, place, route, DRC, export, vision, parts |
| **`kicad`** (Seeed) | Read-only-ish analysis + test-code generation (parses files with `kicad-skip`) | Fast inspection, net tracing, pin/power extraction, ERC/DRC reports |
| **`kicad-mjp`** | Near-duplicate of mixelpixx (older) | Redundant — ignore unless mixelpixx misbehaves |
| **Freerouting v2.3.0** | Java autorouter (`~/.kicad-mcp/freerouting.jar`) + Java 21 | **Automatic trace routing** — the thing you can't do by hand |
| **Vision (pymupdf)** | PNG rasterizer for the render tools | Real **inline images** of the board/schematic to look at |
| **JLCPCB parts DB** | Local SQLite, **7.15M parts** + full-text search | **Real, orderable parts** with correct footprints — no hallucinating |

**Default to `kicad-mixelpixx`** for anything that changes a design. Use `kicad` (Seeed)
for a quick read of an existing project.

> Key fact: mixelpixx works on **files** via headless `pcbnew`. KiCad does **not** need to be
> open. Point tools at absolute `.kicad_pcb` / `.kicad_sch` paths (or rely on the loaded project).

---

## 2. The capability map — reach for these

### 👁️ SEE (beat spatial blindness — use constantly)
- `get_board_2d_view` — render the PCB to an **inline PNG** you can actually look at.
  Filter layers, e.g. `["F.Cu","B.Cu","Edge.Cuts"]`. Use `responseMode:"file"` for big boards.
- `get_schematic_view` / `get_schematic_view_region` — see the schematic.
- **Habit:** render after every placement/routing change and *look* before continuing.

### 📏 MEASURE (never guess coordinates)
- `get_component_geometry`, `get_pad_position`, `get_board_extents`, `get_board_origin`
- `check_clearance`, `check_placement_clearance`, `check_courtyard_overlaps` — collision/spacing
- `get_ratsnest`, `estimate_airwire_lengths` — what's unconnected + how far (drives placement)
- `get_elements_in_region`, `get_net_at_point`, `find_overlapping_elements`

### 🧩 PLACE (let the engine arrange)
- `suggest_placement` — **force-directed**: pulls connected parts together (decoupling caps hug
  their IC), weights power nets short, auto-rotates 0/90/180/270 to face partners. **Dry-run by
  default** → returns `{ref:[x,y,rot]}` + HPWL before/after; pass `apply=true` to commit. Use this
  for the first pass instead of hand-placing.
- `check_courtyard_overlaps` accepts a **`positions` dict of hypothetical placements** — validate a
  proposed move BEFORE committing it (the validate-before-commit pattern).
- `hierarchical_place`, `place_component`, `move_component`, `rotate_component`, `place_component_array`
- `align_components`, `snap_to_grid` — clean up positions deterministically

### 🛣️ ROUTE (the marquee — Freerouting)
- `check_freerouting` — **run first**; confirms Java 21 + jar are ready
- `autoroute` — full-board automatic routing (exports DSN → Freerouting → imports SES)
- Manual/targeted: `route_pad_to_pad`, `route_trace`, `route_differential_pair`,
  `route_arc_trace`, `add_via`, `add_gnd_stitching_vias`
- `add_copper_pour` / `add_zone` / `refill_zones` — ground/power planes

### ✅ VALIDATE (the safety net — run after changes)
- `run_drc` + `get_drc_violations` — physical rule checks (clearance, width, shorts)
- `run_erc` + `get_erc_violations` — electrical checks (unconnected, conflicts)
- `check_clearance`, `lint_offgrid` — targeted checks
- **Loop:** route → `run_drc` → read violations → fix → re-run until clean.

### 🔩 REAL PARTS (don't invent components)
- `search_jlcpcb_parts` — search 7.15M real parts by MPN, description, or params
- `get_jlcpcb_part` — full details (footprint, stock, price, basic/extended)
- `suggest_jlcpcb_alternatives` — swaps for out-of-stock/expensive parts
- `search_parts_registry` / `download_registry_part` — PartReel: pull real footprint+symbol+3D
- `search_symbols` / `search_footprints` / `list_library_symbols` — KiCad's own libs

### 📦 EXPORT (fabrication + docs)
- `export_gerbers` + `export_drill` — board house files
- `export_bom` / `export_sch_bom` — bill of materials
- `export_pos` / `export_position_file` — pick-and-place
- `export_pcb_pdf` / `export_schematic_pdf` / `export_3d` — docs & 3D
- `export_ipc2581`, `export_odb` — modern fab formats

### 🏗️ PROJECT / SCHEMATIC authoring
- `create_project` (⚠️ the parent directory must already exist), `open_project`, `save_project`
- `create_schematic`, `add_schematic_component`, `add_schematic_wire`, `add_schematic_net_label`
- `batch_add_components`, `batch_connect`, `batch_add_and_connect` — do many at once (efficient)
- `create_board_from_schematic`, `sync_schematic_to_board` — push schematic → PCB
- `add_board_outline`, `set_board_size`, `add_mounting_hole`, `add_layer`

> Discovery: `list_tool_categories` then `get_category_tools` / `search_tools` to find a tool by need.

---

## 3. Canonical workflow (a board from scratch)

1. **Parts first** — `search_jlcpcb_parts` / `search_parts_registry` to pick *real* components.
2. **Project** — `create_project` (make the folder first), then `create_schematic`.
3. **Schematic** — `batch_add_components` + `batch_connect` (or add+wire individually);
   `run_erc` → fix until clean.
4. **Board** — `create_board_from_schematic`; `add_board_outline` + `set_board_size` + mounting holes.
5. **Place** — `suggest_placement` / `hierarchical_place`, then `get_board_2d_view` and adjust;
   `check_placement_clearance` to catch overlaps.
6. **Route** — `check_freerouting` → `autoroute`; add planes with `add_copper_pour`/`refill_zones`.
7. **Validate** — `run_drc` → `get_drc_violations` → fix → repeat until 0.
8. **See it** — `get_board_2d_view` (copper + edge). Sanity-check visually.
9. **Export** — `export_gerbers` + `export_drill` + `export_bom` + `export_pos`.

Between every step: **render and measure.** That's how the AI stays honest about geometry.

---

## 4. Prerequisites & gotchas

- **KiCad GUI not required** — mixelpixx edits files via headless `pcbnew`. Just pass file paths.
- **Freerouting** activates only after a **client restart** (server needs Java 21 on its PATH).
  Always `check_freerouting` before `autoroute`; if `ready:false`, restart the client.
- **JLCPCB DB** lives at `~/.kicad-mcp/data/jlcpcb_parts.db` (~3.5 GB, 7.15M parts). If searches
  return nothing, the DB may not be installed yet — check its size (48 KB = empty stub).
  Refresh later with `download_jlcpcb_database source=yaqwsx` (7-Zip is wired in via `SEVEN_ZIP`).
- **`create_project`** does **not** create the parent directory — make the folder first.
- **Vision** returns inline PNG (pymupdf installed). If you ever see raw SVG text, the rasterizer
  is missing on that server.
- **Autoroute is not magic** — for dense/HF boards, place well first, set net classes
  (`create_netclass`, `assign_net_to_class`) and design rules (`set_design_rules`) before routing.
- Prefer the **`batch_*`** tools when adding/connecting many things — far fewer round-trips.

---

## 5. Quick "which tool?" index

| I need to… | Use |
|---|---|
| Look at the board | `get_board_2d_view` |
| Find a real part | `search_jlcpcb_parts` |
| Know what's unrouted | `get_ratsnest` |
| Auto-route everything | `check_freerouting` → `autoroute` |
| Check it's manufacturable | `run_drc` → `get_drc_violations` |
| Check the schematic is valid | `run_erc` → `get_erc_violations` |
| Measure a gap / position | `check_clearance` / `get_pad_position` |
| Arrange parts | `suggest_placement` |
| Make fab files | `export_gerbers` + `export_drill` |
| Find a tool I don't know | `search_tools` / `list_tool_categories` |

---

## 6. Hard-won lessons (from the NanoV1 build — read before routing)

### Assembly is REFLOW
Parts and footprints must be **reflow/SMD-appropriate**. Do **not** substitute hand-solder
variants (e.g. THT or HC-49 through-hole crystals) for "easier soldering" — pick SMD parts
with standard reflow footprints. Reflow is the assembly method; optimize for it.

### Environment prerequisites — verify BEFORE routing
- **Freerouting 2.3.0 needs Java 25** (VERIFIED: the jar's `app.freerouting.*` classes are
  class-file **major 69**; manifest `Created-By: 25.0.4`). Java 21 will **not** load it.
  ⚠️ `check_freerouting` returns `ready:true` on Java 21 — a **false positive** (it checks
  Java ≥ 21, not the jar's class version). Install Temurin 25 and put it first on PATH.
- **Freerouting AF_UNIX startup fix:** run it with `-Djdk.net.unixdomain.tmpdir=C:\Temp`.
  Without it `Selector.open()` can't bind an AF_UNIX socket under the 8.3 short path
  (`C:\Users\LIBANO~1\...`) and Freerouting dies at startup. Best set as a server/env flag.
  `autoroute` can't pass JVM flags today → drive the Freerouting CLI directly when you need this.
- **Parts DB is a 50 KB stub** at `~/.kicad-mcp/data/jlcpcb_parts.db`; the real 3.52 GB /
  7.15 M-part DB sits beside it as `jlcpcb_parts_full.db`. The server holds the stub open, so
  it can't be swapped while a client runs. Swap (rename full→parts) with **all Claude clients
  closed**. Until swapped, `search_jlcpcb_parts` returns nothing — read the full DB file directly.
- **Project root MUST be space-free** — `create_project` fails on `C:\Users\<name with spaces>\`.
  Use `C:\KiCadProjects\...`. (Also avoid OneDrive-redirected `Documents`.)
- **Sandboxed Bash/PowerShell writes don't persist** between calls (copy-on-write overlay that's
  discarded). Use `dangerouslyDisableSandbox: true` for real FS work; use the `Write` tool for files.
- **`Read` can't open PDFs** (no poppler). Render PDF→PNG with pymupdf, then Read the PNG.

### Routing workflow (the loop, refined)
- **Pour GND before routing.** Zones export to DSN as `(plane NET)`, dropping GND out of the
  routing problem entirely (120 nets → 85 on NanoV1). This is what let the hard nets route.
- **Pour +5V too on congested boards** — turns power connections into via drops, off the signal layer.
- **Strip the `(wiring ...)` block from the DSN before every re-route.** Re-routing *with* existing
  wiring is worse — an incremental pass went 4→17 unrouted (it rips up good routing).
- **Always pass `-mt 1` to Freerouting.** Its multithreaded optimizer is broken and creates
  clearance violations.
- **After ANY board regeneration** (`create_board_from_schematic`): re-apply netclasses AND design
  rules, then confirm they appear in the DSN export before routing — they get silently wiped.
- **Freerouting's unrouted set is stochastic** between runs. A net that fails EVERY run at high pass
  counts is **structural** (placement/topology) — fix it, don't just re-run.

### Don't guess geometry — these cost real time
- **Never hand-route near a fine-pitch connector without a clearance check.** Straight lines between
  paired pads on a 0.5 mm row **short everything between them** (~19 shorts, hit 3× in one session).
  On 0.5 mm pitch a 0.6 mm via won't fit between pads, so the layer-hop must happen just below the
  pad row — **keep that B.Cu fanout zone clear of parts.**
- **Before concluding "needs more layers," confirm the existing second layer is free at that spot.**
  A crossing needs a *second conductor*, not a *new* one — a 2-layer board already has B.Cu; the fix
  is usually a via, not a stackup change.
- **Verify a footprint swap by MEASURING** (`get_component_geometry`), never by name. `edit_component`
  changes the footprint *name* but not *geometry* (the "Y1 trap"). To truly swap: delete footprint →
  `sync_schematic_to_board`.
- **`get_ratsnest` ignores existing traces** — it is NOT a completeness check. Use the router's own
  unrouted list for "what's left."
- **`check_placement_clearance` is not layer-aware** — F.Cu-vs-B.Cu "violations" are false positives;
  only same-layer pad clearance and THT-vs-anything are real.
- **Verify any part substitution against the datasheet first** (internally-bridged USB-C pads, pin
  counts, etc.): parts DB → datasheet URL → WebFetch / pymupdf render → Read.

### Routing oracles ADDED to this server (2026-08-10) — USE THESE
Built into `kicad-mixelpixx` (need the rebuilt server / a client restart):
- **`check_route_path`** {start,end,layer,width,net?,clearance?} → `collides` + offenders +
  `nearestGapMm` (negative = overlap). Pre-flight EVERY trace near fine-pitch copper before `route_trace`.
- **`can_place_via`** {x,y,diameter,net?,clearance?} → `canPlace` + blockers. Checks all copper layers
  AND holes (PTH/NPTH pegs block regardless of net — the VBUS-via trap).
- **`get_unconnected_items`** {detail?} → `unconnectedCount` + `fullyRouted` (zone-aware pcbnew
  connectivity) + per-pad list (kicad-cli DRC). The REAL completeness oracle — use it, not `get_ratsnest`.
- **`export_dsn`** gained **`includeWiring:false`** → strips the `(wiring)` block for a clean re-route.
- **`delete_zone`** {id|index|net|all} and **`remove_layer`** {copperLayerCount} → no more hand-editing
  the `.kicad_pcb` / layer table.

### More tools ADDED (2026-08-11)
- **`place_component_array`** — FIXED (was a schema/impl mismatch that failed instantly). Step-and-repeat
  grid (rows×columns, count defaults to rows×columns) OR circular/arc (center, radius, angleStep).
- **`chain_components`** {refs, fromPad, toPad, netPrefix?} — chains N parts `refs[i].fromPad → refs[i+1].toPad`,
  one net per link. Collapses thousands of `batch_connect` entries (LED strips: pass refs in serpentine
  order, fromPad='DOUT', toPad='DIN').
- **`get_free_space`** {region, layer, gridMm, probeDiameter, net?} — keepout-aware free-space map: grid
  points where a pad/via fits clear of other-net copper AND holes. Place power-injection pads without probing.
- **`get_board_2d_view`** gained **`region:[x1,y1,x2,y2]` (mm)** — crop+zoom to a pad cluster at full
  resolution (no more PDF→pymupdf hand-cropping).
- **`import_gerber`** {gerberDir} — measure a Gerber+drill folder into geometry JSON (pad centers/sizes,
  hole positions/diameters, outline, measured min pad spacing) in mm. Rebuild from fab outputs with the
  REAL pitch. Runs gerbonara in `~/.kicad-mcp/gerber-venv` (Python 3.13). ⚠️ Gerbers have no
  refdes/values/footprints/nets — measured geometry only, NOT a netlisted editable board.

### Big capability round ADDED (2026-08-11) — 14 tools across 3 tiers
**Tier 1 (analysis/estimation):**
- **`get_board_3d_view`** {side,rotate,quality,...} — 3D PNG via `kicad-cli pcb render` (collisions/mechanical fit).
- **`calc_trace_width`** {current,tempRise,copperOz,layer} — IPC-2221 min width (mm & mils).
- **`calc_impedance`** {type,traceWidth,dielectricHeight,er,spacing?} — microstrip/stripline Zo + diff.
- **`estimate_cost`** {quantity,…} — PCB + assembly + parts (prices from JLCPCB DB tiers). Needs LCSC fields on footprints.
- **`run_dfm`** — manufacturability vs JLCPCB economy limits (trace/drill/via/annular/hole-to-hole/edge). Complements `run_drc`.

**Tier 2 (production/integrity):**
- **`get_trace_length`** {nets?} / **`match_lengths`** {nets,targetMm?,toleranceMm?} — routed lengths + match report (report-only).
- **`add_test_points`** {nets,…} — places a test via per net (run_drc after).
- **`audit_decoupling`** {maxDistanceMm?} — heuristic: IC power nets without a nearby cap-to-GND.
- **`panelize_board`** {rows,cols,cut,framing,fiducials,tooling,…} — KiKit panel (rails, mouse-bites/V-cuts). Runs in `~/.kicad-mcp/kikit-venv`.

**Tier 3 (review/polish):**
- **`set_stackup`** {boardThicknessMm?,copperLayerCount?} — read/set thickness + layers; reports outer dielectric height (feeds calc_impedance). Detailed dielectric stackup = GUI only.
- **`highlight_net`** {net} — net copper geometry + bbox + length; pass bbox to `get_board_2d_view(region=bbox)`.
- **`autoplace_silkscreen`** {gapMm?,textHeightMm?,refs?} — moves refdes above each part (silk-over-pad fix).
- **`diff_boards`** {boardA,boardB} — added/removed/moved/changed footprints + counts between two revisions.

Still missing: `get_keepout_map` as merged rectangles (get_free_space returns points), clearance halos on
renders, and a true colored net highlight (highlight_net returns geometry, not a colored image).

### Reusable assets worth pre-making
JLCPCB economy 2-layer DRC preset (0.127 mm trace/space, 0.2 mm drill) as JSON · Power/USB/Default
netclass presets that survive regeneration · verified footprint↔symbol pairings (USB-C 16P, CH340C,
AMS1117, ATmega328P-AU, 0805 passives) · a DSN wiring-strip script · an Arduino-Nano-compatible
starter project (0.6″ rows, ICSP, A0–A5→PC0–PC5) · a solved "USB-C 2.0 device" reference block
(connector + CC pulldowns + D±/VBUS bridge topology).

---
*Setup notes and the "why" behind each piece are in Claude's memory (`env-mcp-setup`).*
