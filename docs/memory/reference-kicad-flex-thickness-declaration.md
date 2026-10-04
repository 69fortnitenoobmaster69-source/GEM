---
name: reference-kicad-flex-thickness-declaration
description: A flex board left at KiCad's default 1.6 mm ships a gerber job file telling the fab it is 1.6 mm FR4 with 1 oz copper
metadata:
  type: reference
---

`(general (thickness 1.6))` is KiCad's DEFAULT and it is never questioned by ERC,
DRC, DFM or parity. A flex panel that nobody changed it on exports a `.gbrjob`
saying:

```
"BoardThickness": 1.6,
"MaterialStackup": [ ... "Thickness": 0.035, "Name": "F.Cu",
                         "Thickness": 1.51, "Material": "FR4", ... ]
```

So the fab package **contradicts the flex order** on two counts at once: substrate
(1.51 mm FR4 vs ~50 um polyimide) and copper weight (35 um vs the 18 um / 0.5 oz
the design actually specifies). JLCPCB mostly builds from the order form, but a
gbrjob that disagrees with the order is an engineering-hold risk, and anything
derived from board thickness - STEP export, enclosure fit, thermal models that
read the file - is wrong until it is fixed.

Both numbers people quote for flex are real and they are different things:
- **0.11 mm** = what KiCad should declare (50 um PI core + 2 x 18 um copper).
- **0.19-0.20 mm** = JLCPCB's FINISHED 2-layer 50 um-PI build, with 25/25 um
  coverlay both faces. That is the number on their order form.

Fix is one line in the board plus a real stackup; see [[project-gem-thermal-ceilings]]
for what the thickness is and is not worth thermally. Related:
[[reference-kicad-flex-step-export]], [[reference-kicad-silent-defects]].
