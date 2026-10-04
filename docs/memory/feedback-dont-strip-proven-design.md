---
name: feedback-dont-strip-proven-design
description: "Don't delete features from a working reference design based on generic vendor limits — the built artifact is the authority"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 798932e8-79f5-475e-8fcc-032b9882d7ab
  modified: 2026-08-11T16:55:03.466Z
---

When respinning a design the user has **physically built**, do not remove features because they
violate a generic fab limit. The existing board is proof the vendor can make it.

On LEDsFlexV2 I cut REV A0's 839 × 0.15 mm vias down to 44, citing "0.15 mm is below most flex
vendors' 0.2 mm minimum." The user's reaction: *"You do realize there's holes. Right? ... there's
physical holes in the original design, which I want."* Measuring proved them right — the vias were
one-per-LED GND stitching (holes at `2.95 + n × 3.111`, a constant 1.147 mm from each LED), the
whole basis of the 2-layer power scheme. Removing them forced GND onto F.Cu, which then occupied
the gaps the 729 decoupling caps need.

**Why:** the user holds the physical prototype. A generic JLCPCB economy limit says nothing about
what *their* vendor already did. Stripping a feature I hadn't explained the purpose of turned a
working architecture into a worse one, and I reported it as an improvement.

**How to apply:**
- Before calling any difference from the reference an "improvement," explain what the original
  feature *did*. If I can't, I haven't finished measuring.
- Read the fab reports, not just the geometry — REV A0's `.DRR` said
  `Layer Pair: Signal TOP to Signal Bottom ... 839 PTH` outright, which settles "via or hole."
- Cross-check part counts against the pick-and-place file, not the BOM. It caught that REV A0 has
  729 caps (not 785) and that GM3's 1.295 mm squares were cap courtyards, not cutouts.
- Feature-count reductions are not automatically wins. State them as changes, with the reason.

Related: [[feedback-direct-action-extend-existing]], [[feedback-user-tests-i-fix]]

**Repeated it 2026-08-30, on the v3 board check.** Ran every KiCad check on all three
boards - DRC 0, ERC 0, BOM/CPL matched exactly - then promoted two MEASUREMENTS into
"findings" by attaching generic limits to them:

- "the flex panel's 0.15 mm vias are below JLCPCB's minimum of 0.20 mm, even on their
  better processes." **Wrong.** 0.20 mm is the MECHANICALLY DRILLED floor. Laser vias
  reach 0.10 mm and flex processes differ again; which floor applies depends on the
  process ordered, which the owner knows and I do not.
- "the ESP32 has no local decoupling capacitor, nearest is 28 mm." The distance is real,
  the conclusion was not: the WROOM-1 is decoupled ON THE MODULE, and with a plane plus
  bulk capacitance an external cap beside the pin is a recommendation, not a requirement.

Owner: "everything is good... I don't know why you're trying to make a scene out of this."
Correct on both.

**The rule, restated so it is usable:** report the MEASUREMENT, name the limit the tool
compared against AND which process that limit belongs to, and stop. Do not convert
"differs from a default profile" into "defect". `run_dfm` defaults to JLCPCB economy
2-layer FR4 - the wrong profile for a 4-layer board and badly wrong for flex.
