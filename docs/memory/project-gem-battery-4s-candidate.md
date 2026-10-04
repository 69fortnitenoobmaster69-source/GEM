---
name: project-gem-battery-4s-candidate
description: Owner is considering a 4S 14.8V RC LiPo instead of the single-cell pack, which would invert the GEM power architecture
metadata:
  type: project
---

On 2026-08-28 the owner raised a candidate cell for GEM: a **HOOVO-type 4S 14.8 V 80C
6200 mAh RC LiPo with an EC5 connector**, ~91.8 Wh (14.8 x 6.2). They like it for the
energy in a similar physical size and accept roughly 5x the price for the runtime. They
asked me to look at it and at comparable packs AFTER the thermal work, and explicitly
said they "may agree to this type of battery" - it is not yet approved.

**Why this is not a drop-in.** GEMPack1 and GEMv1 are built around a SINGLE cell
(3.0-4.2 V) feeding a TPS61088 **boost** converter up to 5 V. A 14.8 V pack is ABOVE the
5 V rail, so the boost topology is backwards - it would need a buck instead, and the
TPS61088, the IP2312U charger, the DW01A protection and the 4x FS8205A FET bank are all
single-cell parts. Adopting this pack is a power-section redesign of two boards, not a
connector swap.

**What it would buy.** At the audited ~12.4 W system draw, ~91.8 Wh is roughly 7 hours
against well under 1 hour today. That is the real argument for it.

**What to check before recommending it**: pack dimensions against the head cavity, mass
(4S RC packs are ~300-450 g, worn on the head), whether an off-the-shelf 14.8->5 V buck
at 3 A can replace the boost section, 4S balance charging (the current board charges one
cell), and EC5 vs the existing XT30.

Related: [[project-gem-continuous-run]], [[feedback-economy-announce-first]] - describe
the change and get approval BEFORE coding it.
