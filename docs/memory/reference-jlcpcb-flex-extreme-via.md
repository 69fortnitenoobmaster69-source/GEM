---
name: reference-jlcpcb-flex-extreme-via
description: JLCPCB flex has a second via tier (0.10/0.30 extreme) far below the 0.3/0.55 "regular" one, and via-in-pad risk scales with board thickness
metadata:
  type: reference
---

JLCPCB's flex capability page lists **two** via rows, and reading only the first one
caused a whole unnecessary redesign:

| Min. Via hole size/diameter | |
|---|---|
| Regular | 0.3 mm / 0.55 mm |
| **Extreme for 2-layer** | **0.10 mm / 0.3 mm (extra cost required)** |
| Extreme for 4-layer | 0.15 mm / 0.35 mm (extra cost required) |

The numbers are **hole / diameter**, in that order. Companion rule: "via diameter
must be at least 0.2 mm larger than via hole size, 0.25 mm or above is better."

The GEM panel's 0.15 mm hole / 0.35 mm pad sits *inside* the 2-layer extreme tier
with 50% margin on the hole, and meets the +0.2 mm diameter rule exactly. Measuring
it against 0.3/0.55 produced 10,984 phantom violations and nearly triggered a
4-layer upgrade plus relocating 3650 vias.

**Why:** capability pages publish a cheap default tier and a paid extreme tier.
Quoting the default as "the minimum" is the same class of error as running DFM with
your own numbers as the limits — it reads as rigour and is just a wrong baseline.

**How to apply:** before concluding a board exceeds a fab limit, find *every* tier
for that process, and confirm which column applies to the exact stack being
ordered. The flex page lists no via fill / plug / resin row at all — JLCPCB's
via-in-pad (POFV) process is rigid-only as published, so flex vias ship **open**,
and their "keep coverlay over vias" advice cannot apply to a via inside a pad that
must be solderable.

**Via-in-pad severity scales with board thickness**, which inverts the usual advice.
Barrel volume as a share of the paste on a 0.37 mm pad at 0.1 mm stencil:
0.15 mm hole on 0.12 mm flex = **15.5%**; the same via on 1.6 mm rigid = **207%**.
Thin flex is 13x more forgiving. Enlarging the hole is the wrong direction: 0.30 mm
on the same flex = 62% loss and leaves 0.035 mm of pad. DRC models none of this.

Related: [[reference-kicad-silent-defects]], [[reference-jlcpcb-cpl-pad-numbering]],
[[project-gem-panel-v6-dense]], [[reference-dont-strip-proven-design]]
