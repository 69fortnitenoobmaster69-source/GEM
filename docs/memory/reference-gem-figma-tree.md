---
name: reference-gem-figma-tree
description: "The GEM 5 A tree chart on FigJam (volts cell-to-LED, one-LED and one-eye brightness math, the four limits) plus its offline HTML twin; where the numbers come from"
metadata:
  type: reference
---

Made 2026-10-01 after the owner said the text answers were not landing and asked for a tree
chart on Figma. Board: `https://www.figma.com/board/HCeFP2zLg5nnBAGY4KYs3Y` (made with
`generate_diagram`, plan `team::1656376695696386159`, graph TD). Offline twin with the
arithmetic under it: `C:\Users\Libano Perez Nicolas\Downloads\GEM_5A_Tree.html` (mermaid
via CDN - the same fallback pattern as the CityDefense boards, because the Figma tool
makes boards under its own account and the owner may hit "request access").

Numbers: `C:\temp\gem_checks\tree_numbers.py` (one LED: 5 mA sinks, 256-level pulse
width, sheet light 200/800/300 mcd at 20 mA scaled to 5 mA, Lambertian 120 deg -> white
1.02 lm; one eye at 1.555 A: idle 0.639 A, light budget 0.916 A = 183 colours at full,
all-white 3.3 % / 62 lm / 2500 nits, typical picture 38 % / 115 lm; chain at 89 mOhm:
3.700 -> 3.620 -> 3.355 -> 3.249 -> 3.228 measured -> 3.104 into the boost -> 4.882 rail
-> 4.776 connector -> 4.690 farthest LED). Chain rows: `chain_89.py`, `chain_89_dim.py`.

**The four limits as the owner now holds them:** 5.0 A at the battery = the firmware cap
(nothing in hardware limits it; held exactly only by the dimming); 3.10 V at the controller
= the ESP32 line (keep; 3.35 was a current-limit stand-in that wastes 40-60 % of a
high-resistance pack); 3.5 V at an LED pin (we have 4.69); 8 A battery board / 15 A our
DW01A, never reached. The LED sheet gives TYPICAL light only, no bins: LED-to-LED spread
needs a photo of a real panel. To update the board, pass its fileKey to `generate_diagram`.

**Tree 2 (same board, same day):** every component with part, rating, loss at 5 A and
simulated temperature, watts on the arrows (`power_transfer_89.py`: cell 19.65 W -> pack
wires 17.10 W -> XT30 17.33 W -> boost in 16.08 / out 15.36 W, 95.5 % -> eyes 14.83 W ->
light 0.65 W; the battery's own protection board loses 1.41 W, the biggest single loss).
Mermaid source `var/tree2.mmd`; the HTML twin carries both trees.

**v2 frame (2026-10-01):** owner fixed the copper decision - battery board 2 oz, controller 1 oz,
nothing else; the eyes are JLCPCB's 18 um flex copper. Tree 2 was regenerated as a v2 frame
(the older tree-2 frame is still in the file; the newest frame wins). The same bullets went
into the FAB zip's 00-VERIFICATION.md under 'Order settings - copper weight'.

**v3/v4 frames (2026-10-01):** owner wanted the tree to FOLLOW THE CURRENT in physical order
("WAGO first, XT30 last, no one-off connector boxes"), then one BOX per board (Mermaid
subgraphs - generate_diagram accepts them) and the room at exactly 24 C (his room is 18-24;
he said "choose 24 only"). v4 is the current frame: subgraphs PACK / BAT / CTRL / EYES, dotted
edges for off-path parts (DW01A, charger, buck+ESP32, buffer, data resistors), watts on the
cross-board arrows. Source `var/tree4.mmd`; HTML twin shows v4 as 'Tree 2 (v4)'.

**Tree 3 v2 (2026-10-01, owner: "not assumption but from each component's datasheet. I will be
checking"):** component-by-component tree, R + loss per box with a source tag (DS/MEAS/LIST).
Lives in `Downloads\GEM_5A_Tree_readable.html` (the owner's own file - someone added a Tree 3 there
with the four FETs drawn IN SERIES; corrected to parallel) and as a FigJam frame. Numbers:
`C:	emp\gem_checks	ree3_numbers.py` -> `var/tree3_numbers.txt`. Datasheet values collected:
FS8205A FUXINSEMI 18 typ at Vgs 4.5 / 23 at 2.5 (two in series per package); TPS61088 HS 13 / LS 11
typ, IQ 3 uA, TSD 150, ~93.5 % at 3 A 3.6 V in (Fig. 2); TLV62569 HS 100 / LS 60, IQ 35 uA, 100 %
duty VIN(min)=VOUT+I(RDS+RL); L2 Murata DFE201610P-2R2M 168 mOhm; L1 Bourns 15 mOhm max; AO4407A UMW
14.7 at -4.5 V; JST SH 20 mOhm max per contact, 1 A; XT30PW 1.2 mOhm per contact (LCSC listing);
WAGO 2060 publishes NO contact R (IEC 60947-7-1 3.2 mV/9 A bound); 74AHCT541 ICC 40 uA, CPD 12 pF;
DW01A 3 uA; IP2312 standby 40 uA; TZ-H1010 p4 IDD 0.35 mA, IOUT 5 mA, knee 0.6 V; cell <=15 mOhm
AC; PCB-Li3.7V8A <=50 mOhm. **Two placeholders of mine fell out:** U5 buffer is 2 mW not 0.1 W, the
3.3 V buck 5 mW not 53 mW (the chain model's i5v=20 mA and TLV62569_AVG were guesses). With the
wire/connector/FET datasheet values the worst-case chain is 94 mOhm, 5.42 A at 3.70 V.

Related: [[reference-citydefense-figma-boards]], [[project-gem-thermal-ceilings]],
[[feedback-plain-english-first]]
