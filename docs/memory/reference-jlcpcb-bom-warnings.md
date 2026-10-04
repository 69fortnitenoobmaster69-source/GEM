---
name: reference-jlcpcb-bom-warnings
description: "What JLCPCB's BOM-tool icons mean (warning triangle = same LCSC part on two lines; ? = minimum purchase qty; red shortfall = out of stock), and the Sep 21 2026 fixes"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 1fb3d946-566d-441a-adc4-5213159b4d46
  modified: 2026-09-21T14:20:06.814Z
---

Owner uploaded GEM-FAB-latest.zip to JLCPCB and screenshotted the icons. Decoded:

- **Orange warning triangle** on two rows that share an LCSC number = **the same part is on
  more than one BOM line.** JLC wants one line per part with every designator on it. It is
  caused by the KiCad *Value/Comment* differing while the LCSC field matches.
- **Grey `?` next to the quantity** = JLC's **minimum purchase quantity** tooltip (you need
  2 switches, it charges for 6). NOT an error, nothing to fix.
- **Red "N shortfall"** = JLC holds fewer than the quantity your order needs.

**The three duplicates found on 2026-09-21** (all real, all merged):
| board | lines | part |
|---|---|---|
| GEMv1 | "100k" R7,R14,R16 + "100k 1%" R18 | C25741 |
| GEMv1 | "RESET" SW1 + "BOOT" SW2 | C231329 |
| GEMPack1 | "CHARGING" D1 + "FULL" D2 | C2286 |

Fix is in the BOM GENERATOR, not the schematic: **group strictly by LCSC part number**, join
the differing Comments with " / " (e.g. "RESET / BOOT"). Never rename the schematic Value to
force a merge - RESET/BOOT is information. GEMv1 47->45 lines, GEMPack1 18->17, designator
count unchanged (103 / 27 / 3655) and BOM==CPL still holds.

**The shortfall: R11 24k 0402.** C25769 (Uniroyal 0402WGF2402TCE) short by 20.
Replaced with **C144775 (YAGEO AC0402FR-0724KL), 18,400 in stock**. Every published spec is
identical - 24k, +-1%, 62.5 mW, 50 V, +-100 ppm/C, -55..+155 C, 0402, thick film, Extended
(so no cost change). R11 is the TPS61088's compensation resistor (with C9 200pF, zero at
33.2 kHz), so the 1% grade had to be matched, not just the value.

**How to do a swap like this properly:**
1. `get_jlcpcb_database_stats` first - the live DB must show ~7.15M parts, not the 50 KB stub.
2. `search_jlcpcb_parts` for candidates, then **verify live** on jlcpcb.com/partdetail/<C..>
   and lcsc.com/product-detail/<C..>.html - the local DB's stock is a snapshot.
3. Edit LCSC **and** MPN in BOTH the .kicad_sch and the .kicad_pcb (they are footprint/symbol
   fields; a mismatch shows up as DRCE_SCHEMATIC_FIELDS_PARITY).
4. Re-run DRC with `--schematic-parity`, then **re-export the gerbers and diff them** against
   the shipped set filtering `CreationDate|Created by KiCad` - a field edit must move zero
   copper. (Filtering only "CreationDate" misses the `G04 Created by KiCad ... date` line and
   makes all 11 files look changed.)
5. Do NOT regenerate the CPL - positions did not move.

**Stock sweep**: all 58 distinct parts across the 3 boards were checked; the thinnest after
the fix are C1332316 (2.2uH, 3331) and C108585 (PPTC, 3652). Nothing else is near the edge.

Related: [[project-gem-fab-sep21]], [[project-gem-delivery-folder]],
[[reference-jlcpcb-cpl-pad-numbering]], [[project-gempack1-fab-scripts]]
