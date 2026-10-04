---
name: reference-led-easyeda-pin-names
description: "EasyEDA LED footprints do not agree with KiCad on which pad is the cathode (C2286 red 0603: pad 1 = ANODE); a pad-NUMBER overlay silently rotates the LED backwards - match polarised 2-pin parts by pin NAME from the EasyEDA symbol"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 1fb3d946-566d-441a-adc4-5213159b4d46
  modified: 2026-09-21T15:27:44.803Z
---

Caught 2026-09-21 during the owner's "check every part one by one" pass, AFTER I had already
"corrected" the CPL. My pad-number overlay rotated the battery board's D1/D2 (C2286,
KT-0603R red 0603) by +180 to put EasyEDA pin 1 on our pad 1. EasyEDA's symbol for C2286
says **pin 1 = A, pin 2 = K**; KiCad's LED_0603 (and our netlist pinfunctions) are
**pad 1 = K, pad 2 = A**. So the "corrected" file would have soldered both LEDs backwards,
and the as-exported file had been right by construction.

The green LED C965804 (XL-1608UGC-04) is 1 = K, 2 = A like KiCad - so the SAME footprint
family, two different parts, opposite numbering. There is no way to know from geometry:
the pads are symmetric and the silk bracket is drawn at the cathode in one and near pin 2
in the other. **Only the symbol's pin names decide.**

**How to get them:** `python -m easyeda2kicad --lcsc_id C2286 --symbol --output <dir>/C2286`
then parse `(pin ... (name "K") ... (number "2")` from the .kicad_sym. Names seen:
C2286 A/K, C965804 K/A, XT30PW-M C431092 "-"/"+" (pad 1 = -, matching KiCad's AMASS
footprints), XT30PW-F C2913282 plain "1".."4", 2060-452 and B3U-1000P plain numbers.

**Rule now in `jlc_align.py`:** `EZ_NAMES` maps LCSC -> {number: name} and `OUR_NAMES`
= {'1':'K','2':'A'}; polarised 2-pin parts are renumbered by NAME before the overlay.
Any new diode/LED on a GEM board must get an EZ_NAMES entry from its EasyEDA symbol.

Related: [[reference-jlcpcb-cpl-alignment]], [[reference-xt30-easyeda-numbering]],
[[reference-jlcpcb-cpl-pad-numbering]]
