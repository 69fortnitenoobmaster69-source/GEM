---
name: reference-via-near-pad-coverlay-dam
description: What limits how close an off-pad via may sit to its own solder pad is the coverlay dam to the DRILLED HOLE, not copper clearance - same-net copper may merge
metadata:
  type: reference
---

When moving a via OFF a solder pad to stop solder wicking, the binding constraint
is **not** copper-to-copper clearance. The via and the pad are the **same net**,
so their copper is allowed to merge. What must hold is the **solder-mask /
coverlay dam between the pad's mask opening and the drilled hole** - if that dam
is too thin the openings bridge, solder reaches the hole, and the wicking you
moved the via to avoid comes straight back.

With `d` = via centre to the pad's copper edge:

```
hole edge to pad edge = d - drill_radius
pad mask opening      = pad edge + solder_mask_margin
coverlay dam          = d - drill_radius - solder_mask_margin
=> d >= drill_radius + solder_mask_margin + dam
```

GEM panel, 0.37 mm pads, `solder_mask_margin 0.03`, 0.10 mm dam:

| via | required d | why |
|---|---|---|
| 0.35 / 0.15 | **0.205 mm** | |
| 0.55 / 0.30 | **0.280 mm** | a bigger DRILL eats the dam, so a bigger via needs MORE room |

**Three wrong numbers were tried before this one:**
- `d >= 0.10` (mask web from the pad edge) - gives a **0.030 mm** dam. 100%
  coverage and would very likely have bridged. This shipped into a board that
  passed DRC, ERC, the back-plane check and a full flood fill.
- `d >= via_radius + 0.10` = 0.275 - enforces COPPER clearance that same-net
  copper does not need, and cost 16% of the coverage (100% -> 84%).
- `d >= drill_radius + mask_margin + dam` = 0.205 - correct, and gives 100%
  coverage with a 0.110 mm minimum dam.

**How to apply:** derive this from the failure mode (solder reaching the hole),
not from a clearance table. **No standard checker tests it** - DRC compares
copper to copper and never compares a mask aperture to a drill. Measure the dam
explicitly after placing off-pad vias.

Note also: a via is a through-hole, so it must clear pads on BOTH layers - but a
single-layer stub must only clear pads on ITS layer. Blocking a front-layer stub
with a back-layer pad silently over-constrains the search.

Related: [[project-gem-via-in-pad-study]], [[reference-jlcpcb-flex-extreme-via]],
[[reference-kicad-silent-defects]]
