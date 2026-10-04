---
name: reference-xt30-easyeda-numbering
description: "EasyEDA numbers the FEMALE XT30 (C2913282, XT30PW-F) pins opposite to KiCad, so a pad-number overlay lands its housing 10 mm into the board while 'matching'; unnumbered mounting pads must take part in any CPL alignment"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 1fb3d946-566d-441a-adc4-5213159b4d46
  modified: 2026-09-21T15:21:00.515Z
---

Caught by the owner on 2026-09-21 after the first CPL correction: every part on both rigid
boards sat right in JLCPCB's preview except the battery board's XT30 (J2, C2913282,
AMASS XT30PW-F), which needed another 180 degrees.

**Why the overlay missed it.** `jlc_align.py` matched pads BY NUMBER and skipped pads with
no number. The XT30 has two numbered pins and two unnumbered mounting pegs. EasyEDA numbers
the FEMALE part's pins the opposite way round to KiCad, so pin-1-on-pin-1 gave rotation 0
with a perfect 0.00 mm pin residual - and the housing (the pegs) 10.00 mm into the board.
At 180 the pins "swap" (their 1 on our 2) and the pegs coincide to 0.00 mm. The MALE
XT30PW-M (C431092, controller J1) does not have the quirk: pins and pegs both agree at 180.

**The physical fact that decides it:** a keyed connector can only go one way; the housing
side (pegs / mounting pads / body outline) is the truth, and the pin LABELS are only labels.
Our pad polarity was already verified against the physical part (KiCad AMASS XT30: pad 1 =
NEGATIVE, pad 2 = POSITIVE - see [[reference-connector-mating-direction]]), so placing the
housing correctly places the polarity correctly whatever EasyEDA calls the pins.

**Rule now built into the solver:** every one of OUR unnumbered pads is paired with the
nearest EasyEDA pad that is not a numbered pin, after each candidate transform, and that
distance counts in the rms. Re-running on all 58 parts changed only this one.

Corrected battery J2 row: rotation 180, Mid X/Y = anchor + Rk((+2.5, -2.5), theta).

Related: [[reference-jlcpcb-cpl-alignment]], [[reference-connector-mating-direction]],
[[reference-jlcpcb-cpl-pad-numbering]], [[project-gem-connector-fixes-aug23]]
