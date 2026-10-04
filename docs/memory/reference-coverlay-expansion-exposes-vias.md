---
name: reference-coverlay-expansion-exposes-vias
description: A flex board that declares ZERO mask expansion is checked against zero; the fab applies its own 0.1 mm coverlay expansion and opposite-net via rings appear inside pad openings
metadata:
  type: reference
---

**Moving a via off a pad is not finished until you check it against the fab's
coverlay expansion, not the board file's.**

Coverlay is a laminated polyimide film, not liquid mask, so its registration is
poor and fabs deliberately make openings LARGER than the pad. JLCPCB's published
FPC figure is **0.1 mm per side**, and their own companion rule is that a
coverlay opening must stay **>=0.15 mm from copper**. Neither number is in the
board file.

`solder_mask_to_copper_clearance = 0.0` in LEDsFlexV6 means KiCad checks the
openings at **pad size exactly**. At that expansion the board is clean, 0
intrusions, and `DRCE_SOLDERMASK_BRIDGE` reports nothing. Re-measure at the
fab's 0.1 mm and **649 LED pads per panel** have an opposite-net via ring inside
or 0.09 mm into their own opening -- +5V against GND, 1825 LEDs, both eyes.

The expansion sweep is the whole method:

| expansion | opposite-net rings in an opening | worst |
|---|---|---|
| 0.00 mm (file) | 0 | - |
| 0.05 mm | 649 | -0.024 mm |
| 0.10 mm (fab) | 649 | -0.092 mm |

**Which vias fail is counter-intuitive.** The 1175 SHARED vias are fine: each
sits at the midpoint of a 1.02 mm span between two same-net pads, 0.51 mm from
each centre, clearing by +0.05 mm. It is the 1300 SINGLE vias that fail -- each
sits one 0.15 mm stub from its own pad and therefore lands 0.09 mm from that
LED's **adjacent, opposite-net** pad. Fixing the headline defect (via-in-pad)
created a quieter one a third of a millimetre away.

Aggravating, and worth checking on any fine-pitch part on flex:

- JLCPCB needs **>=0.5 mm between pads** to hold a coverlay bridge. The LED's
  own four pads are **0.300 mm** apart, so all four merge into ONE window and
  the exposed ring shares that window with the pad it can bridge to. Between
  components the panel is clean at 0.650 mm.
- The via pad cannot shrink out of it: **pad >= hole + 0.2 mm**, so a 0.15 mm
  hole mandates 0.35 mm. The 0.10/0.30 extreme 2-layer tier buys 0.025 mm of
  radius, nowhere near enough.

**Measure opening-edge-to-via-COPPER, not to the drilled hole.** The earlier
coverlay-dam work used `drill_radius + mask_margin + dam` and measured to the
HOLE, which is the solder-wicking question. The bridging question is about the
annular ring, 0.1 mm further out. Two different numbers, both needed --
see [[reference-via-near-pad-coverlay-dam]].

Settle it by asking the fab what expansion they apply and then DECLARING it in
the board file, rather than shipping a file that says zero.

Related: [[project-gem-via-in-pad-study]], [[reference-kicad-silent-defects]],
[[reference-jlcpcb-flex-extreme-via]], [[reference-kicad-dru-travels-with-project]]
