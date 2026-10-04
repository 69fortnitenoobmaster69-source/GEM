# Personal guidance (all sessions)

## KiCad / PCB work
When a task involves KiCad, PCB layout, schematics, footprints, routing/autorouting, DRC/ERC,
or fabrication files, FIRST read `C:\Users\Libano Perez Nicolas\kicad-mcp-servers\KICAD_AI_GUIDE.md`
and follow it. It maps the available MCP tools (server `kicad-mixelpixx` is primary) to each need —
see (`get_board_2d_view`), measure, route (Freerouting `autoroute`), validate (`run_drc`/`run_erc`),
and real parts (`search_jlcpcb_parts`, 7.15M-part local DB). Work the loop: build → render → check →
fix → route → DRC → repeat. Don't guess geometry — use the measuring/vision tools.

Critical rules (details + why in the guide):
- Assembly is **REFLOW** — choose SMD/reflow footprints; never sub hand-solder variants.
- Projects go in `C:\KiCadProjects\...` (space-free). `create_project` fails on the spaced home path / OneDrive Documents.
- **Freerouting needs Java 25** (jar is class-file v69). `check_freerouting` saying "ready" on Java 21 is a FALSE positive. It also needs `-Djdk.net.unixdomain.tmpdir=C:\Temp` to start.
- **Pour GND (and +5V) before routing**; strip the `(wiring …)` block from the DSN before each re-route; always pass Freerouting `-mt 1`.
- Don't hand-route near fine-pitch pads without a clearance check (straight lines between 0.5 mm-pitch pads short everything). `get_ratsnest` ignores existing traces — it is NOT a completeness check.
- Parts DB: the real 7.15M-part file is `jlcpcb_parts_full.db`; the live `jlcpcb_parts.db` is a 50 KB stub until swapped with all clients closed. Verify footprint swaps by MEASURING geometry, not by name. Verify part substitutions against the datasheet first.

### Custom tools we added to `kicad-mixelpixx` (full detail in the guide)
These are non-stock; prefer them over hand-rolling. Grouped by need:
- **See:** `get_board_2d_view` (has `region:[x1,y1,x2,y2]` mm crop/zoom) · `get_board_3d_view` (3D render — collisions/fit) · `highlight_net` (net geometry+bbox → feed bbox to a region render).
- **Measure / routing pre-flight (use BEFORE routing):** `check_route_path` (would this trace collide?) · `can_place_via` (clear of copper+holes?) · `get_free_space` (where a pad/via fits) · `get_unconnected_items` (TRUE completeness oracle — use instead of `get_ratsnest`) · `get_trace_length` / `match_lengths`.
- **Route / connect:** `autoroute` (Freerouting) · `chain_components` (LED-strip DOUT→DIN in one call) · `add_test_points` · `export_dsn(includeWiring:false)` (clean re-route).
- **Validate:** `run_drc` / `run_erc` (design rules) · `run_dfm` (JLCPCB fab limits) · `audit_decoupling` (IC power pins missing a nearby cap).
- **Electrical calc (AI is bad at these — always use):** `calc_trace_width` (IPC-2221) · `calc_impedance` (microstrip/stripline/diff) · `set_stackup`.
- **Place / cleanup:** `suggest_placement` (force-directed) · `place_component_array` (grid OR circular) · `autoplace_silkscreen` (refdes off pads) · `delete_zone` · `remove_layer`.
- **Parts / cost:** `search_jlcpcb_parts` (tiers Basic/Preferred/Extended are corrected) · `estimate_cost` (PCB+assembly+parts; needs LCSC fields on footprints).
- **Fab / import / review:** `import_gerber` (measure a fab folder → pads/holes/outline/pitch; geometry only, no nets) · `panelize_board` (KiKit; needs `~/.kicad-mcp/kikit-venv`) · `diff_boards` (revA vs revB).
- Both `import_gerber` and `panelize_board` subprocess dedicated venvs (`gerber-venv` / `kikit-venv`) — Python 3.13, separate from KiCad's 3.11. These tool edits are LOCAL to the cloned repo (lost on upstream `git pull`).

---

# Board-to-enclosure playbook

Everything below is the process itself. It attaches to the 12 steps in §A — the checks, trace
rules, thermal method, recovery map and Fusion handoff are not parallel lists, they are things
the steps point into.

**KiCad does not have 12–13 checks. It has 130** — 72 DRC and 58 ERC violation types, listed
verbatim in §B and §C from `pcbnew/drc/drc_item.cpp` and `eeschema/erc/erc_item.cpp`. The
"12–13" is the count of *severity categories* in Board Setup, not the checks.

## §A — The 12 steps

| # | Step | Key tools | Exit criteria |
|---|---|---|---|
| 1 | Requirements & power budget | `calc_trace_width` | Worst-case current **per branch**, not per net |
| 2 | Architecture / block diagram | — | Every component's Vcc and data protocol named |
| 3 | Part selection — real parts only | `search_jlcpcb_parts`, datasheet fetch | LCSC number per line; reflow footprints |
| 4 | Project + schematic capture | `create_project`, `create_schematic`, `batch_add_components`, `batch_connect` | Schematic complete |
| 5 | ERC until clean | `run_erc`, `get_erc_violations` | **Zero**, not "acceptable" |
| 6 | Footprints + vendor 3D models | `get_component_geometry`, `easyeda2kicad` | Verified by measurement **and pad number** |
| 7 | Outline, mechanical, mounting holes | `add_board_outline`, `set_board_size`, `add_mounting_hole` | Connector overhang rule (§G) satisfied |
| 8 | Placement | `suggest_placement`, `check_placement_clearance`, `get_board_2d_view` | Connectors on edges, heat sources spread |
| 9 | Stackup, netclasses, rules, copper weight | `set_stackup`, `create_netclass`, `assign_net_to_class`, `set_design_rules` | Copper weight chosen against a thermal number (§F) |
| 10 | Route — power first, then data | pour GND → `check_route_path` → `autoroute` → `import_ses` | `get_unconnected_items` empty **and** no necked trunks (§E) |
| 11 | Validate | `run_drc`, `run_dfm`, `audit_decoupling`, `get_unconnected_items` | All clean + §H audit + §E bottleneck pass |
| 12 | Fab output + 3D export → Fusion | `export_gerbers`, `export_drill`, `export_bom`, `export_pos`, `export_3d_cli` | STEP measures correctly in Fusion (§I) |

**Which checks gate which step**

| Step | Gated by |
|---|---|
| 5 | All 58 ERC (§B) |
| 6 | `DRCE_LIB_FOOTPRINT_ISSUES`, `DRCE_LIB_FOOTPRINT_MISMATCH`, `DRCE_SCHEMATIC_PARITY`, `DRCE_FOOTPRINT_FILTERS`, `DRCE_FOOTPRINT_TYPE_MISMATCH`, `DRCE_PAD_TH_WITH_NO_HOLE` |
| 7 | `DRCE_INVALID_OUTLINE`, `DRCE_EDGE_CLEARANCE`, `DRCE_TEXT_ON_EDGECUTS`, `DRCE_SILK_EDGE_CLEARANCE` |
| 8 | `DRCE_OVERLAPPING_FOOTPRINTS`, `DRCE_MISSING_COURTYARD`, `DRCE_MALFORMED_COURTYARD`, `DRCE_PTH_IN_COURTYARD`, `DRCE_NPTH_IN_COURTYARD` |
| 10 | `DRCE_UNCONNECTED_ITEMS`, `DRCE_SHORTING_ITEMS`, `DRCE_DANGLING_TRACK`, `DRCE_DANGLING_VIA`, `DRCE_TRACKS_CROSSING`, `DRCE_TRACK_WIDTH`, `DRCE_CONNECTION_WIDTH` |
| 11 | The full 72 (§C) + `run_dfm` + `audit_decoupling` + §H |
| 12 | BOM/CPL designator format (§D-4), `export_3d_cli` opens in Fusion |

Between every step: **render and measure.** That is how the AI stays honest about geometry.

## §B — All 58 ERC checks

Enum name + KiCad's own description string, so a violation can be looked up directly.
Source: `eeschema/erc/erc_item.cpp`. Severity is set in **Schematic Setup → Electrical Rules → Violation Severity**.

**Connectivity**
`ERCE_PIN_NOT_CONNECTED` Pin not connected · `ERCE_PIN_NOT_DRIVEN` Input pin not driven by any Output pins · `ERCE_POWERPIN_NOT_DRIVEN` Input Power pin not driven by any Output Power pins · `ERCE_NOCONNECT_CONNECTED` A pin with a "no connection" flag is connected · `ERCE_NOCONNECT_NOT_CONNECTED` Unconnected "no connection" flag · `ERCE_WIRE_DANGLING` Wires not connected to anything · `ERCE_UNCONNECTED_WIRE_ENDPOINT` Unconnected wire endpoint · `ERCE_ENDPOINT_OFF_GRID` Symbol pin or wire end off connection grid · `ERCE_FOUR_WAY_JUNCTION` Four connection points are joined together · `ERCE_GROUND_PIN_NOT_GROUND` Ground pin not connected to ground net

**Pin conflicts**
`ERCE_PIN_TO_PIN_WARNING` Conflict problem between pins · `ERCE_PIN_TO_PIN_ERROR` Conflict problem between pins · `ERCE_DUPLICATE_PIN_ERROR` Duplicate pins with different nets · `ERCE_STACKED_PIN_SYNTAX` Pin name resembles stacked pin

**Labels**
`ERCE_LABEL_NOT_CONNECTED` Label not connected · `ERCE_LABEL_SINGLE_PIN` Label connected to only one pin · `ERCE_LABEL_MULTIPLE_WIRES` Label connects more than one wire · `ERCE_SINGLE_GLOBAL_LABEL` Global label only appears once in the schematic · `ERCE_SIMILAR_LABELS` Labels are similar (lower/upper case difference only) · `ERCE_SIMILAR_POWER` Power pins are similar (case only) · `ERCE_SIMILAR_LABEL_AND_POWER` Power pin and label are similar (case only) · `ERCE_SAME_LOCAL_GLOBAL_LABEL` Local and global labels have same name · `ERCE_SAME_LOCAL_GLOBAL_POWER` Local and global power symbols have same name · `ERCE_EMPTY_LABEL_NAME` Label has an empty name

**Buses**
`ERCE_BUS_ALIAS_CONFLICT` Conflict between bus alias definitions across sheets · `ERCE_DRIVER_CONFLICT` More than one name given to this bus or net · `ERCE_BUS_ENTRY_CONFLICT` Net graphically connected to a bus but not a bus member · `ERCE_BUS_TO_BUS_CONFLICT` Buses graphically connected but share no members · `ERCE_BUS_TO_NET_CONFLICT` Invalid connection between bus and net items · `ERCE_BUS_ENTRY_NEEDED` Bus Entry needed

**Sheets & hierarchy**
`ERCE_DUPLICATE_SHEET_NAME` Duplicate sheet names within a given sheet · `ERCE_HIERACHICAL_LABEL` Mismatch between hierarchical labels and sheet pins

**Symbols & annotation**
`ERCE_UNANNOTATED` Symbol is not annotated · `ERCE_DUPLICATE_REFERENCE` Duplicate reference designators · `ERCE_MISSING_UNIT` Symbol has units that are not placed · `ERCE_EXTRA_UNITS` Symbol has more units than are defined · `ERCE_MISSING_INPUT_PIN` Symbol has input pins that are not placed · `ERCE_MISSING_BIDI_PIN` Symbol has bidirectional pins that are not placed · `ERCE_MISSING_POWER_INPUT_PIN` Symbol has power input pins that are not placed · `ERCE_DIFFERENT_UNIT_FP` Different footprint assigned in another unit · `ERCE_DIFFERENT_UNIT_NET` Different net assigned to a shared pin in another unit · `ERCE_DIFFERENT_UNIT_VALUE` Units of same symbol have different values

**Pin maps**
`ERCE_PIN_MAP_BAD_PAD` Pin map references a pad that does not exist on the footprint · `ERCE_PIN_MAP_UNMAPPED_PIN` Connected pin is not mapped to any footprint pad · `ERCE_PIN_MAP_DUPLICATE_PAD` Two symbol pins mapped to the same footprint pad · `ERCE_PIN_MAP_STALE_PIN` Pin map references a pin number that no longer exists

**Libraries, variants, misc**
`ERCE_LIB_SYMBOL_ISSUES` Library symbol issue · `ERCE_LIB_SYMBOL_MISMATCH` Symbol doesn't match copy in library · `ERCE_FOOTPRINT_LINK_ISSUES` Footprint link issue · `ERCE_FOOTPRINT_FILTERS` Assigned footprint doesn't match footprint filters · `ERCE_VARIANT_SYMBOL_INVALID` Variant symbol not found in libraries · `ERCE_VARIANT_SYMBOL_INCOMPATIBLE` Variant symbol is not pin-compatible · `ERCE_UNDEFINED_NETCLASS` Undefined netclass · `ERCE_UNRESOLVED_VARIABLE` Unresolved text variable · `ERCE_FIELD_NAME_WHITESPACE` Field name has leading or trailing whitespace · `ERCE_SIMULATION_MODEL` SPICE model issue · `ERCE_GENERIC_WARNING` Warning · `ERCE_GENERIC_ERROR` Error

## §C — All 71 DRC checks

Source: `pcbnew/drc/drc_item.cpp`. Severity is set in **Board Setup → Design Rules → Violation Severity**.

**Copper & clearance**
`DRCE_UNCONNECTED_ITEMS` Missing connection between items · `DRCE_SHORTING_ITEMS` Items shorting two nets · `DRCE_CLEARANCE` Clearance violation · `DRCE_CREEPAGE` Creepage violation · `DRCE_TRACKS_CROSSING` Tracks crossing · `DRCE_EDGE_CLEARANCE` Board edge clearance violation · `DRCE_ISOLATED_COPPER` Isolated copper fill · `DRCE_STARVED_THERMAL` Thermal relief connection to zone incomplete · `DRCE_COPPER_SLIVER` Copper sliver · `DRCE_NET_CONFLICT` Pad net doesn't match schematic · `DRCE_VIA_STITCH_OVERLAP` Via-stitching zones overlap for same net

**Tracks & width**
`DRCE_TRACK_WIDTH` Track width · `DRCE_CONNECTION_WIDTH` Copper connection too narrow · `DRCE_TRACK_ANGLE` Track angle · `DRCE_TRACK_SEGMENT_LENGTH` Track segment length · `DRCE_DANGLING_TRACK` Track has unconnected end · `DRCE_TRACK_ON_POST_MACHINED_LAYER` Track connected to post-machined or backdrilled layer · `DRCE_TRACK_NOT_CENTERED_ON_VIA` Track endpoint not centered on via

**Holes & vias**
`DRCE_VIA_DIAMETER` Via diameter · `DRCE_ANNULAR_WIDTH` Annular width · `DRCE_DRILL_OUT_OF_RANGE` Hole size out of range · `DRCE_MICROVIA_DRILL_OUT_OF_RANGE` Micro via hole size out of range · `DRCE_HOLE_CLEARANCE` Hole clearance violation · `DRCE_DRILLED_HOLES_TOO_CLOSE` Drilled hole too close to other hole · `DRCE_DRILLED_HOLES_COLOCATED` Drilled holes co-located · `DRCE_DANGLING_VIA` Via not connected, or connected on only one layer · `DRCE_PADSTACK` Padstack is questionable · `DRCE_PADSTACK_INVALID` Padstack is not valid · `DRCE_PAD_TH_WITH_NO_HOLE` Through hole pad has no hole

**Courtyards & footprints**
`DRCE_OVERLAPPING_FOOTPRINTS` Courtyards overlap · `DRCE_MISSING_COURTYARD` Footprint has no courtyard defined · `DRCE_MALFORMED_COURTYARD` Footprint has malformed courtyard · `DRCE_PTH_IN_COURTYARD` PTH inside courtyard · `DRCE_NPTH_IN_COURTYARD` NPTH inside courtyard · `DRCE_DUPLICATE_FOOTPRINT` Duplicate footprints · `DRCE_MISSING_FOOTPRINT` Missing footprint · `DRCE_EXTRA_FOOTPRINT` Extra footprint · `DRCE_FOOTPRINT` Footprint is not valid · `DRCE_FOOTPRINT_TYPE_MISMATCH` Footprint component type doesn't match footprint pads · `DRCE_FOOTPRINT_SCALED_WITH_PADS` Footprint with pads is scaled · `DRCE_FOOTPRINT_FILTERS` Footprint doesn't match symbol's footprint filters · `DRCE_LIB_FOOTPRINT_ISSUES` Footprint not found in libraries · `DRCE_LIB_FOOTPRINT_MISMATCH` Footprint doesn't match copy in library · `DRCE_SCHEMATIC_PARITY` Footprint attributes don't match symbol · `DRCE_SCHEMATIC_FIELDS_PARITY` Footprint field does not match symbol field

**Silkscreen & mask**
`DRCE_SILK_CLEARANCE` Silkscreen clearance · `DRCE_SILK_MASK_CLEARANCE` Silkscreen clipped by solder mask · `DRCE_SILK_EDGE_CLEARANCE` Silkscreen clipped by board edge · `DRCE_SOLDERMASK_BRIDGE` Solder mask aperture bridges items with different nets · `DRCE_TEXT_HEIGHT` Text height out of range · `DRCE_TEXT_THICKNESS` Text thickness out of range · `DRCE_MIRRORED_TEXT_ON_FRONT_LAYER` Mirrored text on front layer · `DRCE_UNMIRRORED_TEXT_ON_BACK_LAYER` Non-mirrored text on back layer

**Length, skew, differential pairs**
`DRCE_LENGTH_OUT_OF_RANGE` Track length out of range · `DRCE_SKEW_OUT_OF_RANGE` Skew between tracks out of range · `DRCE_VIA_COUNT_OUT_OF_RANGE` Too many or too few vias on a connection · `DRCE_DP_GAP_OUT_OF_RANGE` Differential pair gap out of range · `DRCE_DP_UNCOUPLED_LENGTH_TOO_LONG` Differential uncoupled length too long

**Net chains & tuning**
`DRCE_NET_CHAIN_STUB_TOO_LONG` Net chain stub length out of range · `DRCE_NET_CHAIN_RETURN_PATH_BREAK` Net chain routed without continuous copper on the required reference layer · `DRCE_NET_CHAIN_TUNING_PROFILES` Net chain nets do not have consistent tuning profile assignment · `DRCE_MISSING_TUNING_PROFILE` Missing tuning profile · `DRCE_TUNING_PROFILE_IMPLICIT_RULES` Tuning profile track geometries

**Board validity & generic**
`DRCE_INVALID_OUTLINE` Board has malformed outline · `DRCE_TEXT_ON_EDGECUTS` Text or graphic on Edge.Cuts layer · `DRCE_ALLOWED_ITEMS` Items not allowed · `DRCE_DISABLED_LAYER_ITEM` Item on a disabled copper layer · `DRCE_UNRESOLVED_VARIABLE` Unresolved text variable · `DRCE_ASSERTION_FAILURE` Assertion failure · `DRCE_GENERIC_WARNING` Warning · `DRCE_GENERIC_ERROR` Error

**A check that "only" fails on silkscreen still fails.** Fix it, or waive it deliberately with the
reason recorded. Never lower a severity to make a report go green.

## §D — DRC-clean is not correct-clean

Four defects that all passed DRC with **zero errors**:

1. **Self-authored 3D placeholder boxes hide mechanical errors.** A hand-made box has no mating
   face, so a connector pointing *into* the board looks fine. One XT30 opening faced an inductor
   1.4 mm away — the plug could never have been fitted. Always fetch vendor models:
   `python -m easyeda2kicad --lcsc_id=<C…> --3d --output <lib>`. Fetch the vendor **footprint**
   too and match pads **by pad number** — geometric matching alone is 180°-ambiguous on symmetric
   packages.
2. **KiCad's AMASS XT30 footprints are pad 1 = NEGATIVE, pad 2 = POSITIVE**, uniformly across all
   six variants (XT30PW-M/F, XT30U-M/F, XT30UPB-M/F). Male and female horizontal are mirrored in X
   but the pad→polarity mapping is identical. Wiring pin 1 to + reverses the battery. Check
   polarised parts against the footprint's own silk/fab markers, never by assumption.
3. **Freerouting silently necks traces below netclass width** — see §E.
4. **JLCPCB rejects hyphen designator ranges** (`C11-C14`); its importer does not expand them, so
   BOM and CPL counts disagree and the order goes on engineering hold. List every designator
   comma-separated, and drop do-not-fit parts from **both** files.

## §E — Traces, necking, and the bottleneck method

- **Widths**: signal 0.15–0.20 mm · data 0.20 mm with a series resistor, kept short, no stubs ·
  power sized by IPC-2221 via `calc_trace_width`, never by eye.
- **The necking trap.** Freerouting narrows traces to squeeze through gaps, and DRC accepts it
  because `min_track_width` is the only gate. The tell is odd widths in the histogram —
  0.5408, 0.5608, 0.6010, 1.0018, 1.1518. One boost switch node necked to **0.601 mm** and ran
  **124 °C** above ambient.
- **Counting wide segments proves nothing.** One narrow link in series sets the whole path.
  Measure the **widest-bottleneck path** between the two terminals that actually carry the
  current, and assign current **per branch** — an IC's HVDD pin is not the 4.5 A path, the
  inductor is.
- Distinguish legitimate **fanout necking** (<1.5 mm, starting on a pad — normal at 0.5 mm pitch)
  from a trunk quietly left at signal width. Stubs in **parallel** with a pour are exempt: a
  parallel path cannot reduce copper, only add.
- **Set an explicit minimum-width rule per netclass**, or DRC will never catch any of this.
- Pour GND (and the main positive rail) **before** routing. Strip the `(wiring …)` block from the
  DSN before each re-route.

## §F — Thermal method

- Model with **FEM on the real copper geometry** (Elmer) — ambient 25 °C, still air,
  h = 10 W/m²K. Verify by energy audit (~98.5 % closure) and an independent transient run.
- **The laminate is never the limit.** FR4 is good to ~130 °C continuous, polyimide flex to
  ~200 °C. Always hunt for the lowest-rated *component*: X5R ceramics at 85 °C, charger and
  protection ICs at 85 °C, and note that **ESP32-S3-WROOM-1-N16R8 is rated −40…+65 °C, not 85** —
  the octal-PSRAM parts carry a reduced range. **Enabling PSRAM ECC in firmware raises it to
  85 °C** at the cost of ~0.5 MB. That is 20 °C of headroom for a config flag.
- **Steady state arrives in ~12 minutes.** A multi-hour session is 20–40× that, so the
  steady-state numbers *are* the long-run numbers. Nothing creeps upward.
- **Ambient is the real exposure**, not the board. A 40 °C enclosed interior shifts every figure
  +15 °C — which is what pushes a 53 °C controller past a 65 °C part limit.
- Copper weight: doubling to 2 oz roughly halves trace resistance and the I²R with it. Raising
  pack voltage cuts current proportionally and heat by its **square** — a 4× voltage rise cuts
  I²R heat ~16–21×.
- Mesh caveat if re-running: one layer of full-thickness hexes gives copper cells copper's density
  through the whole board, holding ~1.64× too much heat and warming too slowly. Steady-state
  results are unaffected (they are independent of heat capacity) — only warm-up time, and in the
  safe direction.

## §G — Mechanical rules that make a board enclosable

- **A board-edge connector must sit flush with, or overhanging, the board edge — never recessed
  inside it.** A recessed connector cannot be rescued by any enclosure: the PCB itself blocks the
  mating plug. Verify at step 7 and again at step 8. This was missed once and shipped; the case
  could do nothing about it.
- Mounting holes ≥2 mm from the edge, clear of components. Record their exact coordinates — they
  are rarely a symmetric rectangle, because each gets nudged to clear parts.
- **No metal fastener within 15 mm of a chip antenna** (Espressif's own figure). Inside that
  radius, specify nylon. Nothing electrical will ever flag this.
- Prefer single-sided placement — it yields a flat-bottom case and simpler enclosure geometry.
- Keep tall parts off the edge where a case wall will land.
- Connector openings must clear the **mating plug**, not just the board-side connector. The two
  halves of a pair are similar in size, and the plug has to pass through the wall.

## §H — The cross-board audit (KiCad does not do this)

KiCad validates one board in isolation. Per component, then across every connector:

1. Does its supply rail exist, at the right voltage, inside the datasheet range?
2. Is there a decoupling cap within reach — `audit_decoupling`.
3. Is every data line connected end to end — `get_unconnected_items`, `get_net_connections`.
4. **Across boards:** does pin N on board A carry the same net as pin N on board B? Do the logic
   levels match, and is a level shifter present where they do not?
5. Can the connector **and** the trace carry worst-case current — `calc_trace_width`.

Per-net flood-fill **including zone fills** is the real completeness oracle. `get_ratsnest`
ignores existing traces and is not a completeness check.

## §I — Fusion 360 handoff

**Measure by walking `allOccurrences` and unioning `bRepBodies` bounding boxes.** Never regex
`CARTESIAN_POINT` out of a STEP file — component geometry is stored in untransformed local
coordinates and produced 15–130 % errors. Substrate-level features (outline, holes, thickness)
parsed from the B-rep *are* reliable.

- Fusion's internal unit is **cm** — multiply by 10 for mm.
- `BoundingBox3D.combine()` returns a **bool**, not the box. `ob = ob.combine(x) or ob` silently
  sets `ob = True`.
- `occurrence.transform2` **does not persist in a parametric design.** Follow it with
  `des.snapshots.add()`, or work in Direct mode. Skipping this put a board *inside* the case floor
  while the interference check reported "FITS".
- `moveFeatures.createInput2()` rejects occurrences — pass bodies.
- **Exporting a hidden body writes an empty file and does not error** (1302 bytes for a lid).
  Make bodies visible first, then check file size.
- `Design.userParameters` throws in Direct mode. The root component cannot be renamed.
  Fillet **after** shell, never before.
- An open dialog in Fusion blocks every script *and* every screenshot.
- Size connector openings from the **silhouette at the wall plane**, not the bounding box — the
  box is inflated by mounting flanges and solder pins and was 3.7 mm too wide, 2.3 mm too tall.
- An opening must not extend below the board's **top surface**, or the PCB edge shows through.
- At clearance `G`, the largest corner radius that still clears a **square** corner is
  `G·√2/(√2−1)` ≈ **3.4·G**. At 0.1 mm that is 0.34 mm. Tight gaps and large radii fight.
- **The interference check is the oracle.** Run it after every placement and read the entity
  names — an overlap between two unnamed imported bodies is internal to the supplier's model,
  not yours.

## §J — Recovery: going back a step

- `snapshot_project` before every risky step, named for the step number.
- When a check fails, identify **which step introduced it** and return there. Do not patch forward.

| Symptom | Go back to |
|---|---|
| ERC violation | 4 |
| DRC clearance / width | 9, then 10 |
| Necked power trunk | 9 (set min-width rule), then 10 |
| Unroutable / not enough layers | 8 |
| **Case does not fit** | **7 or 8 — never the case** |
| Connector unreachable by its plug | 7 |
| Over thermal limit | 9; or 1 if the power architecture is wrong |

Going back to step 1 is a legitimate outcome. A wrong power architecture cannot be routed around,
and no amount of copper fixes a boost converter fed a voltage above its output.

## §K — Freerouting operational notes

- **`-mp 100` is what fills the inner layers.** Inner-layer routing happens in the *later* passes;
  a run that stops early looks exactly like "the inner layers are dead". A re-route at `-mp 100`
  took one board from In2.Cu 0.0 % to 34.4 % of routed length.
- The **"dedicated power plane" log line is noise, not a cause.** Boards logging it still routed
  28–29 % of track length on those layers. The >50 % figure is computed on the zone *outline*.
- `(autoroute_settings … (layer_rule …))` inside `(structure …)` **silently does nothing** — no
  error, exit code 0, and a near-empty board "routed" in 11 seconds.
- **DSN and SES do not use the same units** despite both declaring `(resolution um 10)`. KiCad
  writes plain micrometres; Freerouting writes tenths. Ten times. Calibrate from the session's own
  `(place REF x y)` records and assert it.
- Grep the log for the unrouted-item count **as the run starts** — those lines print once at load.
- If you drop a net from the DSN, delete its `(plane …)` declarations too.
- `import_ses` needs `open_project` immediately before it, or it writes a stale cached board.

## §L — Tool-to-step index

| Step | Tools |
|---|---|
| 1 | `calc_trace_width`, `calc_impedance` |
| 2 | — |
| 3 | `search_jlcpcb_parts`, `search_parts_registry`, `get_datasheet_url`, `estimate_cost` |
| 4 | `create_project`, `create_schematic`, `batch_add_components`, `batch_connect`, `annotate_schematic` |
| 5 | `run_erc`, `get_erc_violations` |
| 6 | `get_component_geometry`, `get_footprint_info`, `easyeda2kicad`, `sync_schematic_to_board` |
| 7 | `add_board_outline`, `set_board_size`, `add_mounting_hole`, `get_board_extents` |
| 8 | `suggest_placement`, `hierarchical_place`, `check_placement_clearance`, `get_board_2d_view`, `autoplace_silkscreen` |
| 9 | `set_stackup`, `create_netclass`, `assign_net_to_class`, `set_design_rules`, `calc_trace_width` |
| 10 | `add_copper_pour`, `refill_zones`, `export_dsn`, `check_freerouting`, `autoroute`, `import_ses`, `check_route_path`, `can_place_via`, `chain_components` |
| 11 | `run_drc`, `get_drc_violations`, `run_dfm`, `audit_decoupling`, `get_unconnected_items`, `get_trace_length`, `match_lengths` |
| 12 | `export_gerbers`, `export_drill`, `export_bom`, `export_pos`, `export_3d_cli`, `panelize_board` |

Easy to forget: **`get_unconnected_items`, not `get_ratsnest`**, is the completeness oracle ·
`run_dfm` before fab · `audit_decoupling` before sign-off · `estimate_cost` whenever parts change ·
`diff_boards` when comparing revisions.
