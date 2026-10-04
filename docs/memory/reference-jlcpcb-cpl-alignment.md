---
name: reference-jlcpcb-cpl-alignment
description: "Why a DRC-clean KiCad board lands rotated/shifted at JLCPCB, the deterministic fix (overlay EasyEDA's footprint by pad number), the 5 traps hit building it, and the Sep 21 2026 results for all 3 GEM boards"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 1fb3d946-566d-441a-adc4-5213159b4d46
  modified: 2026-09-21T15:07:57.752Z
---

**The mechanism.** The CPL carries only X/Y/rotation. JLCPCB places ITS copy of the part -
the EasyEDA footprint for that LCSC number - at that pose. Wherever EasyEDA draws the part
rotated relative to the KiCad footprint, or with its origin somewhere else, the part lands
rotated/shifted by exactly that difference. Gerbers, DRC, ERC, parity: all blind to it.
Published offset tables are unreliable (three disagreed on SOT-23); the offset belongs to
the LCSC part, and EasyEDA-drawn footprints need NO correction.

**The fix that works** (`C:\temp\gem_checks\jlc_align.py` + `jlc_prove.py`):
1. `python -m easyeda2kicad --lcsc_id C... --footprint --output <dir>/<lcsc>` per part.
   The API rate-limits into HTTP 403 after ~60 rapid calls; it clears in minutes.
2. Our pads in the LIBRARY frame from `pad.GetFPRelativePosition()` - never hand-un-rotate
   board positions (I got the sign wrong and it flipped every +-90 part by 180).
   For a flipped footprint KiCad reports FP-relative Y MIRRORED - un-mirror it.
3. Match BY PAD NUMBER, only names with the same piece count on both sides (an exposed pad
   drawn as 9 pieces vs 1 drags the centroid), nearest-neighbour pairing (two pads sharing
   an X sort arbitrarily -> a fake 9.26 mm error on the cell connector). Pads named G/S/D
   (AO4407A) need an explicit physical-pin map.
4. Rotate in KiCad's on-screen sense (x cos + y sin, -x sin + y cos) so R adds directly.
5. CPL: top phi = theta + R; bottom phi = 180 - theta + R (Bouni's rule; at +-90 the two
   bottom conventions coincide, which is why the panel's 1826 bottom parts were never at
   risk). Mid X/Y = anchor + Rk(T, theta), Y negated.
6. PROVE it: simulate JLC's placement for the shipped and corrected CPL and measure every
   pad's residual. Anything left must be a land-pattern size difference (<0.5 mm) or a
   multi-piece exposed pad.

**easyeda2kicad's origin** = EasyEDA's footprint anchor (`bbox.x/y`), which for these parts
sits at the pad-bbox centre. JLCPCB's preview confirmed it twice: the ESP32 rendered 3.6 mm
toward its antenna, the XT30 bodies away from their silk outlines.

**Results 2026-09-21** (as shipped -> corrected, parts >0.25 mm off their pads):
- GEMv1 13 -> 0 real: J1 XT30 +180 & 5.6 mm; U1 ESP32 3.6 mm; J2 USB-C 1.6 mm; U5 TSSOP-20
  +270; Q1 AO4407A +270; U6 SOT-23-6(BL) +270; U4 SOT-23-5(BR) +180; Q2 SOT-23(BR) +180.
- GEMPack1 11 -> 0 real: U1 IP2312U SOP-8 +270; Q1-Q4 FS8205A SOT-23-6(BR) +180; U2 DW01-A
  (BR) +180; D1/D2 LEDs +180 (polarised - would have been backwards); L1 +180; J2 XT30 3.5 mm.
- LEDsFlexV6 0 -> 0: the LED footprint was drawn to EasyEDA's convention (its description
  says so), caps/resistors are symmetric, J1 sits at 90 where conventions agree.
- The battery cell connector J3 matches as-is; the displaced body in JLC's preview is its
  3D model, not the placement - pads coincide to 0.000 mm.
- EasyEDA SOT-23 "BL" and "BR" suffixes are pin-1 corners and need DIFFERENT corrections.

The shipped `GEM-FAB-latest.zip` CPLs are the corrected ones; `CPL_<board>_asexported.csv`
sit beside them in `C:\temp\gem_checks\ship\`. **Never regenerate a CPL with plain
`kicad-cli pcb export pos` again** - run jlc_prove.py, it writes CPL_<board>_corrected.csv.

Related: [[reference-jlcpcb-cpl-pad-numbering]], [[reference-jlcpcb-bom-warnings]],
[[project-gem-fab-sep21]], [[reference-kicad-silent-defects]]
