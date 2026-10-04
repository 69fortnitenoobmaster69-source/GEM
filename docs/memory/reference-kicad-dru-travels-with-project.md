---
name: reference-kicad-dru-travels-with-project
description: A project copied without its .kicad_dru fails DRC with hundreds of phantom violations; GEM panel's DRU relaxes data clearance to 0.1016 and keeps power at 0.2
metadata:
  type: reference
---

Custom DRC rules live in `<project>.kicad_dru`, a **separate file** next to the
.kicad_pcb. Copy the board, the .kicad_pro and the .kicad_sch to a new folder and
leave that file behind, and DRC reports **hundreds of clearance violations on a
board that is actually clean**. On LEDsFlexV6_EXP3 that was **499 violations on a
byte-identical copy** — I was one step from reporting the shipping board as broken.

**The tell:** the original passes and an exact copy does not. Board content cannot
explain that; the project directory can. `ls` the source folder and compare.

Copy with the board: `.kicad_dru`, `.kicad_pro`, `.kicad_prl`, `fp-lib-table`,
`sym-lib-table`, and the `.pretty` / `.3dshapes` folders.

**The GEM panel's rules are load-bearing, not cosmetic.** LEDsFlexV6.kicad_dru:

```
(rule "data net clearance"
    (condition "A.NetClass == 'DATA' || B.NetClass == 'DATA'")
    (constraint clearance (min 0.1016mm)))
```

So clearance is **per pair**, not global:
- power <-> data  = **0.1016 mm** (either net in class DATA; pattern is `D*`)
- power <-> power = **0.2 mm** (Default netclass)
- board edge      = 0.2 mm

Its own comment carries the derivation: at a 0.360 mm LED gap the data channel is
`1.690 - 0.731 - 0.520 = 0.439 mm`; `0.10 + 0.1016 + 0.20 = 0.4016` fits with
0.037 mm spare, `0.10 + 0.20 + 0.20 = 0.50` does not. **Do not "simplify" this to a
single clearance** — see [[feedback-dont-strip-proven-design]].

**Why it matters for analysis:** `min_clearance` in the .kicad_pro is the FLOOR the
rule system will not go below, not what is enforced. Enforcement is the netclass
value, overridden by any .kicad_dru rule. Using 0.1016 for everything, or 0.2 for
everything, both give wrong answers — on the via-relocation study they produced
68.4% and 34.9% where the true figure was 41.6%.

Related: [[reference-kicad-drc-rule-traps]], [[reference-kicad-file-parsing]],
[[project-gem-via-in-pad-study]]
