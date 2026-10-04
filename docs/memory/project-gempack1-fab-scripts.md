---
name: project-gempack1-fab-scripts
description: "GEMPack1 fab outputs must come from pack_cpl.py/pack_bom.py, not pf_98_packout.py, which silently drops LCSC numbers and JLC rotation corrections"
metadata: 
  node_type: memory
  type: project
  originSessionId: 856dd879-5a4b-4102-aab5-c77236bdc770
  modified: 2026-08-19T16:38:35.186Z
---

Regenerating the GEMPack1 (battery board) fab set: use `pack_cpl.py` and `pack_bom.py`
in `C:\KiCadProjects\GEMv1_workfiles\`. Do NOT use `pf_98_packout.py` — it looks like it
does the same job and its output is wrong in two ways that no error message reveals:

- **LCSC numbers vanish.** It reads LCSC from *board footprint* fields, where only J3
  has one. The real numbers live in the schematic symbols (`pack_bom.py` exports from
  the schematic) and in a hardcoded `VEND` table in `pack_cpl.py`.
- **Rotations come out raw.** JLC places parts in the orientation of *its own* EasyEDA
  footprint, not KiCad's. `pack_cpl.py` fits JLC's pads onto ours to derive the real
  angle and the body-centre offset. 11 of 27 parts need correcting — ten by 180°, U1 by
  90° — and J1/J2 also need a position offset. Raw KiCad angles would have every SOT-23
  and both LEDs assembled backwards.

`pack_cpl.py` also carries the `SKIP` set (TP2, FID1-3, MH1-3), which is why 34
footprints produce 27 CPL rows.

Both scripts are hard-wired to `C:\KiCadProjects\GEMPack1` (the original that must stay
untouched). `pf_106_realfab.py` runs them with their path constants rewritten to
`GEMPack1_TEST` and a scratch output dir, and refuses to run if a path still points at
the original.

**Why:** a plausible-looking regenerated BOM/CPL nearly went into the delivery zip. It
would have passed every check that looks at the *board* — the defect only shows up by
diffing against the previously shipped file.

**How to apply:** after any GEMPack1 change, regenerate with `pf_106_realfab.py` and
expect BOM and CPL to be **byte-identical** unless a component actually moved. If they
differ, find out why before shipping. Related: [[reference-kicad-silent-defects]],
[[reference-jlcpcb-cpl-pad-numbering]].
