---
name: project-gem-fab-sep21
description: "Sep 21 2026: all three GEM boards taken to DRC/ERC/parity 0 and the FAB zip rebuilt in place; what each board needed, the two accepted DFM notes, and where the verifiers live"
metadata: 
  node_type: memory
  type: project
  originSessionId: 1fb3d946-566d-441a-adc4-5213159b4d46
  modified: 2026-09-21T07:53:41.778Z
---

Owner's brief: "fix all 3 including cosmetics ... think like a pcb design engineer. test
and see before submitting." Boards live in `C:\KiCadProjects\GEM_rev2\` (1-controller-GEMv1,
2-battery-GEMPack1, 3-panel-LEDsFlexV6); the deliverable is
`Downloads\CityDefense\optimized\segmented\dad\GEM-FAB-latest.zip` (backup in
`dad\_before-fab-fix\`). Snapshots of the projects before/after in
`C:\temp\gem_checks\snap\fab_0007` / `fab_done_0043`.

**Final: DRC 0 / unconnected 0 / parity 0 / ERC 0 on all three**, every severity on,
nothing muted. make_fab verify: GEMv1 28/28, GEMPack1 27/28, panel 23/28 (see accepted).

## What each board actually needed

**GEMv1** - the 24 track_width markers were fanouts/stubs bounded by 0.5 mm-pitch pads:
2 widened, 22 exempted by tight rule areas + `enclosedByArea` (rules proven to bite 5/5,
see [[reference-kicad-drc-rule-traps]]). One GND stitching via 0.153 mm from J2's
shield slot deleted - no legal spot within 1.5 mm, redundant beside 4 plated slots.

**GEMPack1** - the "unconnected GND zones" were ONE closed island pair (B.Cu#5 25.8 mm2 +
F.Cu#4 2.7 mm2) sharing only their own via; holes-aware `SHAPE_POLY_SET.Contains` + a
union-find over islands found it (adjacency-only `GetConnectedItems` and outer-contour
`PointInside` both lied). One via at (22.48,19.64). Also: Conn_01x02_Pin forked into
`gempack.kicad_sym` for J2/J3 filters; lib tables were ABSOLUTE paths into
`GEMPack1_green` (libs verified identical, repointed to `${KIPRJMOD}`); USB-C 3D path
pointed at a GEMv1 folder; FID1-3 excluded from pos so BOM==CPL.

**LEDsFlexV6** - 499 clearance errors were the missing `LEDsFlexV6.kicad_dru` (the
strip-script trap from [[project-gem-panel-v6-dense]]); restored from LEDsFlexV6_DENSE,
zero geometry change. 3655 FPIDs lacked lib prefixes (DRC showed 199 - marker cap).
J1 is a trimmed-courtyard variant of the stock JST part -> project lib `..._GEM`.
Firmware `verify_panel_map.py` still IDENTICAL, 1825.

## Accepted DFM notes (in 00-VERIFICATION.md inside the zip)
- GEMPack1: same-net GND via pair 0.281 mm wall-to-wall; JLC 0.5 is different-net.
- Panel: 3664 vias at 0.35/0.15, ring 0.10, pitch 0.20 - flex-process figures; the
  rigid table in make_fab fails them by design. Unchanged from the shipped gerbers.

## SPICE + thermal (the two steps after the 127 checks)
- Schematics point at `${KIPRJMOD}/../spice/gem_models.lib` which did NOT exist beside
  GEM_rev2 (copied from TESTING9). Installed `GEM_rev2/spice/` = the FIXED lib
  (sense-loop fix in TPS61088_AVG / TLV62569_AVG; the only functional diff vs TESTING9's,
  rest is comments) + verify_models.py + README: 19/19.
- Thermal must run with SYSTEM python (scipy) - KiCad's python has none. Pipeline:
  `raster_all.run(board, thm/<x>, 50)` + `raster.py board rast/<x> 25 "VBAT,VBAT_RAW,LX,
  +5V,+5VSW,GND"` + pads.json {ref,pad,x,y} + `thermal_final.py` (thermal_spice.py with
  THM/RAST swapped). Final controller: **+41.1 C above air at cap, +25.5 C realistic,
  ESP32 +32.3** - identical to pre-fix to 0.1 C, audit 100.00%.

## Tools left behind
- `GEMv1_fab/make_fab_any.py` - 2-layer-capable copy of make_fab.py (original untouched).
- `GEM_rev2/1-controller-GEMv1/tools_bite_test.py` - run after ANY .kicad_dru edit.
- `GEM_firmware/tools/verify_panel_map.py` - panel map vs board, needs KiCad python.
- Shipping gerbers = kicad-cli `--no-protel-ext --check-zones --precision 6` +
  drill `--excellon-separate-th ... --excellon-oval-format alternate`; file names must
  equal the previous package's (14 / 12 / 12).

Related: [[project-gem-delivered-zips-are-truth]], [[reference-kicad-drc-rule-traps]]
