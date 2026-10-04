---
name: project-gem-full-resim-oct1
description: The Oct 1 2026 from-zero re-simulation - 15.1 W answer, the U4-from-VBAT defect, and where the scripts live
metadata:
  type: project
---

Full re-simulation of the GEM power chain from zero, 2026-10-01, all ten steps passed.
Scripts and results: `C:\temp\gem_v2\` (step1..step10, `out/*.json`, `gres/` gerber
rasters, `elmer/`). Plan: `.claude/plans/okay-listen-okay-listen-immutable-origami.md`.

**The answer.** The controller takes **15.1 W** = 3.145 V x 4.815 A at cell 3.70 V, 24 C.
That is the most with every part inside its own datasheet. Binding limit is the LED's
specified temperature range (70 C) on the eye panel; runner-up is the 3.3 V rail at 97 %
of the ESP32's 3.0 V floor. **The firmware's current cap (366 lit colour-channels,
3.110 A panel) gives 17.3 W and is ~12 % too high** - LED panel 75.6 C and the 3.3 V rail
sitting exactly on 3.001 V. Nothing is near DESTRUCTION: hottest junction 70 %, boost peak
current 68 %, pack 60 %. These are spec lines, not damage lines.

**The real defect: U4's VIN is on VBAT (netlist pin 4 -> VBAT), not +5V.** At 100 % duty
the buck makes only VBAT - 0.04 V, so the 3.3 V rail follows the battery down and the
ESP32 leaves spec at a cell voltage of ~3.60 V, with the pack still two-thirds full. 0.6 V
is lost cell-to-controller at 5 A and **45 % of it is the pack's own 50 mOhm protection
board** - a vendor ceiling, not a measurement; at <=40 mOhm the ESP32 stays in spec at
3.60 V. Fix is one net: tap U4 from **+5V** (Q1's source, so it survives the LED switch),
costing ~0.02 W. NOT APPLIED - reported to the owner, their call.

**The battery is not the constraint.** 4.8 A of an 8 A pack at the safe setting, 5.7 A at
the firmware's. The pack never trips anywhere in the discharge. See [[project-gem-battery-4s-candidate]].

Corrected resistances (24 C, gerber copper) that replace the old biased ones: eye +5V
108.4 mOhm (was 74.5), eye GND 129.6, ctrl +5V 17.4 (was 14.1), ctrl VBAT 10.1, pack BATP
4.84. Why the old ones were low: [[reference-raster-resistance-bias]].

Verification: Elmer FEM on a different mesh agreed within 1.3 K on all three boards;
energy balance 0.001 %; thermal audit 100.00 %; four independent hand-checks within 0.6 %.
Supersedes the figures in [[project-gem-thermal-ceilings]].
