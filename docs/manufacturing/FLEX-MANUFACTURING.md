# Flex PCB manufacturing — what we can buy, from whom, and where the walls are

Researched 2026-10-04 from fab capability pages, not recalled. Every number is
attributed. Our panel (`LEDsFlexV6`, 100.32 × 88.32 mm, 0.12 mm 2-layer
polyimide, 1825 LEDs) is checked against each limit at the end.

**The headline: one open manufacturing risk was found while writing this, and it
is quantified in §5.1. It is not in any checker's output.**

---

## 1. What a flex PCB actually is

A flex board is not a thin FR4 board. Four things are genuinely different, and
each one has its own menu of choices.

### 1.1 The base film

| material | thicknesses offered | note |
|---|---|---|
| **Polyimide (PI, Kapton)** | 12.5 / 25 / 50 / 75 / 125 µm | the default. Good to ~200 °C |
| **PET** | 36 µm (JLCPCB) | cheaper, **low temperature** — not for reflow-heavy boards |
| **LCP** | — | microwave work, specialist houses only |

JLCPCB offers 25 µm and 50 µm PI, plus transparent PET.
Hemeixin lists the full 12.5–125 µm range.

**Adhesiveless vs adhesive-based laminate** is a real choice. Adhesiveless
(cast or sputtered copper) is thinner, survives more bend cycles and has better
thermal behaviour. Adhesive-based is cheaper. Multi-CB sells both explicitly.

### 1.2 The copper — and this one is often missed

| type | behaviour |
|---|---|
| **RA — rolled annealed** | grain runs along the sheet. **The flexible one.** Required for anything that bends repeatedly |
| **ED — electrodeposited** | columnar grain, cheaper, **more brittle**. Fine for a board that is bent once on assembly and then left alone |

Weights available (Hemeixin's range is the widest):
1/8 oz (5 µm) · 1/4 oz (9 µm) · 1/3 oz (12 µm) · **1/2 oz (18 µm)** · 1 oz (35 µm)
· 2 oz (71 µm) · 3 oz (107 µm).

JLCPCB offers 12 / 18 / 35 µm on double-sided flex. **Copper weight is coupled
to minimum trace width** — see §2.

### 1.3 Coverlay, not solder mask — the defining difference

A rigid board gets liquid photoimageable mask, patterned optically, registered to
~25 µm. A flex board gets **coverlay**: a sheet of polyimide with adhesive,
drilled or routed and then laminated on. That means:

- **registration is worse**, so openings are made *bigger* than the pad.
  JLCPCB's figure is **0.1 mm expansion per side**.
- the minimum **web ("bridge") between two openings is larger**: JLCPCB
  **0.5 mm**, Multi-CB **≥350 µm**, PCBWay **8 mil (0.203 mm)**.
- **via tenting is the default** — coverlay laid straight over vias to stop
  oxidation and to keep copper from cracking at the hole when bent.

> **The alternative:** *flexible solder-stop* — a liquid mask qualified for flex.
> Multi-CB offers it and its minimum bridge drops to **≥100 µm**, 3.5× finer
> than their coverlay. If a design is bridge-limited, this is the lever.

Coverlay colours: **yellow, black, white, transparent** (JLCPCB).

### 1.4 Stiffeners — rigidity added back locally

| type | JLCPCB | Multi-CB | Sierra |
|---|---|---|---|
| polyimide | 0.1 – 0.25 mm | 0.025 – 0.225 mm | 0.002″–0.010″ Kapton |
| FR4 | 0.1 – 1.6 mm | 0.075 – 3.20 mm | 0.008″–0.059″ |
| stainless steel | 0.1 – 0.3 mm | — | — |

Plus pressure-sensitive adhesive tapes (3M9077 0.05 mm, 3M468 0.13 mm,
tesa8854 0.1 mm) and **18 µm black EMI shielding film**.

JLCPCB's rule: **the stiffener must extend ≥1.0 mm beyond the pad** it supports.

### 1.5 Surface finish

**ENIG is effectively the only choice** — JLCPCB offers ENIG only, at 1 or 2 µ″
gold. HASL's thermal shock and uneven surface do not suit thin polyimide.
PCBWay additionally lists ENEPIG, soft/hard gold, immersion silver, OSP and
immersion tin.

### 1.6 Bending — the mechanical limit

| | minimum bend radius |
|---|---|
| static (bent once, then left) | **6 – 10 ×** total thickness |
| dynamic (flexes in service) | **10 – 20 ×** total thickness |
| PCBWay, single layer | 3 – 6 × thickness |
| PCBWay, double layer | **7 – 10 × thickness** |
| PCBWay, multilayer | 10 – 15 × thickness |

At our 0.12 mm, PCBWay's double-layer figure gives a minimum radius of
**0.84 – 1.2 mm**. That is not a constraint for an eye socket.

Failure modes when it is exceeded: copper work-hardens and **cracks**;
coverlay **lifts**; plated holes suffer **barrel cracking or pad lifting**,
because a plated hole is a rigid 3D structure in a flexible sheet. The highest-
risk location is always a **stiffness transition** — the edge of a stiffener, or
a rigid-flex join.

---

## 2. The limits, side by side

| | **JLCPCB** | **PCBWay** | **Multi-CB** | **Hemeixin** | **Sierra Circuits** |
|---|---|---|---|---|---|
| layers (flex) | 1, 2, 4 | 1–12 | 1–10 | 1–16 | up to 12 in flex |
| rigid-flex | **not offered** | yes, to 16 | yes | yes | yes |
| min trace/space | 3/3 mil @12 µm · **3.5/3.5 mil @18 µm** · 4/4 mil @35 µm | 2/2 mil | 100 µm conductor | 50 µm (25 µm with LDI) | 4 mil @1 oz |
| min via, regular | **0.30 mm hole / 0.55 mm pad** | — | 0.2 mm | — | 6 mil in flex |
| min via, extreme | **2-layer 0.10/0.30** · **4-layer 0.15/0.35** (extra cost) | 4 mil hole | 0.15 mm | 75 µm microvia, 50 µm finished | laser **not allowed** in flex |
| pad-to-hole rule | pad ≥ hole **+ 0.2 mm** | — | annular ≥100 µm | pad = via + 150 µm | pad = D + 0.014″ |
| min annular ring | 0.25 mm recommended, **0.18 mm limit** | — | 100 µm | — | — |
| coverlay bridge | **≥0.5 mm** | 8 mil | ≥350 µm coverlay, **≥100 µm solder-stop** | — | — |
| max board | 234 × 490 mm (250 × 600 limit) | 8.668″ × 27.5″ | 250 × 450 mm | — | — |
| surface finish | ENIG only | 8 options | chem gold, ENEPIG, chem silver | — | — |
| **via fill on flex** | **NO — none, any layer count** | resin plugging offered (confirm for flex) | not published | **copper fill** | **not recommended** on multilayer flex; *OK from the bottom on 2-layer* |

### Thickness, JLCPCB 2-layer on 25 µm PI
**0.11 / 0.12 / 0.20 mm.** 0.11 mm is paired with 1/3 oz copper only; **0.5 oz
requires 0.12 mm.** That is why our panel is 0.12 and not 0.11.

### Tolerances (JLCPCB)
thickness ±0.05 mm (≤0.3 mm boards) · trace width **±20 %** ·
hole ±0.08 mm · laser outline ±0.1 mm (±0.05 on request).

> **Trace width ±20 % is the number to remember.** A 0.10 mm trace can arrive at
> 0.08 mm. Any current calculation on a thin flex trace must use the low end.

---

## 3. Who we can actually use

### Tier 1 — order online today, low cost

| fab | why | why not |
|---|---|---|
| **JLCPCB** *(current)* | cheapest by a wide margin; flex **and** assembly under one order; 0201 placement; 234 × 490 mm panel | **no via fill on flex**, no rigid-flex, ENIG only, 1/2/4 layers only |
| **PCBWay** | 1–12 layer flex, rigid-flex, 8 surface finishes, **has vacuum resin plugging equipment**, 2/2 mil | flex capability page does not publish copper weights, stiffener list or **whether plugging extends to flex** — must ask |
| **NextPCB**, **Elecrow**, **Seeed Fusion**, **ALLPCB** | same Shenzhen pool, DFM-led | flex specs not published to the same depth |

### Tier 2 — European, documented, higher cost

| fab | why |
|---|---|
| **Multi-CB** (Germany) | the most *honest* published flex spec: 1–10 layers, 25/50 µm PI, 0.15 mm via, adhesive **and** adhesiveless, PI/FR4 stiffeners by thickness, and **flexible solder-stop at 100 µm bridges** |
| **Eurocircuits** (Belgium) | pooled prototype/small series, European fab |

### Tier 3 — specialists, for what Tier 1 refuses

| fab | the thing they have |
|---|---|
| **Flex Plus** | states plainly that **resin via filling is "suitable for via-in-pad structures"** on flex, and that ink plugging and coverlay tenting are **not** |
| **Hemeixin** | **copper-filled** vias on flex, bottom-up plated to a flat top; 1–16 layer flex; 25 µm LDI |
| **PCBONLINE** | HDI polyimide and rigid-flex with via-in-pad |
| **Sierra Circuits** (US) | 24-hour 2-layer flex prototypes; says via-in-pad **is** viable on a two-sided board **from the bottom**, without disturbing the top pads |
| **PICA** (NH, US) | roll-to-roll, FPCs up to **3000 mm** long |
| **Epec** (MA, US) | 70 years, military/medical rigid-flex |
| **Amphenol Trackwise** (UK) | roll-to-roll panels up to **100 m × 630 mm**, 8 copper layers |

> **The answer to "can a fab fill flex vias?" is yes — just not JLCPCB.**
> Flex Plus and Hemeixin both do it. JLCPCB's refusal is a house limit, not
> physics. It would mean leaving the cheap pooled fab and the one-stop assembly,
> which is why moving the vias off the pads was the better trade.

---

## 4. Assembly on flex — the part that is easy to underestimate

Flex cannot go through a pick-and-place or a reflow oven on its own. It is
**bonded to a rigid carrier pallet (a jig/fixture)** for the whole SMT process.

**JLCPCB's fixture count scales with quantity, and doubles for two-sided:**

| order qty | single-sided | double-sided |
|---|---|---|
| 1–29 | 2 | **4** |
| 30–99 | 3 | 6 |
| 100–199 | 5 | 10 |
| 200–349 | 10 | 20 |
| 350–499 | 15 | 30 |
| 500+ | 20 | 40 |

At **$23.57 per fixture**, our double-sided panel at prototype quantity is
**4 × $23.57 ≈ $94 of tooling before a single component is placed** — per
design, not per board.

Other constraints that bite:

- **0201 is JLCPCB's smallest package, and only on the Standard PCBA tier.**
  Our 1825 decoupling caps are 0201, so Standard is mandatory.
- **Minimum assembly quantity is 5 boards.**
- Even on a carrier, flex is **not as flat as rigid** — nozzle drop height and
  blow pressure have to be retuned, so first-article yield is worse.
- Nitrogen reflow (JLCPCB uses it) genuinely helps joint quality here.
- Double-sided flex assembly must **protect the first side's components** while
  the second side reflows — that is what the extra fixtures are for.

---

## 5. The problems — ours, named

### 5.1 OPEN: coverlay expansion would expose 649 opposite-net via rings

**This is the finding of this research and it is not in any tool's output.**

The board declares **zero** solder-mask/coverlay expansion
(`solder_mask_to_copper_clearance = 0.0`, no per-pad margin). JLCPCB's published
FPC figure is **0.1 mm expansion per side**, and their own rule is that a
**coverlay opening must stay ≥0.15 mm from copper**.

Measured on the reworked panel — nearest via copper edge to an LED pad's
coverlay opening edge:

| assumed expansion | opposite-net via rings inside a pad's opening | worst case |
|---|---|---|
| **0.00 mm** (what the file says) | **0** | — |
| 0.05 mm | 649 | −0.024 mm |
| **0.10 mm** (what JLCPCB publishes) | **649** | **−0.092 mm** |

At 0.10 mm, 649 LED pads per panel would have an **opposite-net** via ring
exposed inside, or 0.09 mm into, their own solder opening. +5V against GND.

**It is the 1300 single vias, not the 1175 shared ones.** A shared via sits at
the midpoint of a 1.02 mm span — 0.51 mm from each pad centre, which clears
(+0.05 mm). A single via sits one stub-length from its own pad and lands
**0.09 mm from that LED's adjacent, opposite-net pad**.

Two aggravating facts:

- Each LED's **four pads are 0.300 mm apart**, below JLCPCB's 0.5 mm
  coverlay-bridge minimum, so the four will be merged into **one window**. The
  exposed ring then shares a window with the pad it could bridge to.
- Via pad cannot simply shrink: JLCPCB requires **pad ≥ hole + 0.2 mm**, so a
  0.15 mm hole mandates a 0.35 mm pad. Dropping to the 0.10/0.30 extreme
  2-layer tier buys only 0.025 mm of radius.

Reassuring, by contrast: **between** components the closest front pad-to-pad gap
is **0.650 mm**, comfortably over the 0.5 mm bridge minimum, with zero
violations.

**What has to happen before ordering:** ask JLCPCB, in the production-file
review, what coverlay expansion they apply to this board, and declare it
explicitly in the board file rather than leaving it at zero. If the answer is
0.1 mm, the 1300 single vias need roughly 0.1–0.25 mm more clearance from the
adjacent pad.

### 5.2 CLOSED: no via filling on flex at JLCPCB

JLCPCB, in their own flex design guidelines: *"Flex PCBs cannot be resin
plugged, which can result in solder wicking."* This holds at **any** layer count
and any via size on their flex process — and POFV, their rigid via-fill service,
needs a 0.20–0.50 mm hole against our 0.15 mm anyway.

Resolved by moving all 3650 vias out of the pads (2489 vias, 0 in pads). The
alternative — Flex Plus or Hemeixin, who do fill flex vias — remains the
fallback if §5.1 cannot be closed geometrically.

### 5.3 Our via tier is between JLCPCB's two published tiers

| | hole / pad |
|---|---|
| JLCPCB regular, 2-layer | 0.30 / 0.55 mm |
| **ours** | **0.15 / 0.35 mm** |
| JLCPCB extreme, 2-layer | 0.10 / 0.30 mm (extra cost) |
| JLCPCB extreme, 4-layer | 0.15 / 0.35 mm (extra cost) |

Ours is finer than regular and coarser than extreme, so it is inside their
extreme-tier capability. **It is not an option on the order form** — JLCPCB
prices it from the gerbers during the file audit. Regular-tier 0.30/0.55 vias
were tested and reach only 68 % of LEDs, so the surcharge is unavoidable.

### 5.4 Trace width tolerance is ±20 %

Our data traces are 0.10 mm. They may arrive at **0.08 mm**. They carry 800 kbps
signals, not current, so this is noted rather than a problem — but no current
calculation on this board may assume the nominal width.

### 5.5 Single-source risk

Only JLCPCB does cheap flex **and** 0201 assembly **and** a 234 × 490 mm panel in
one order. Everything in §3 Tier 3 is a quote-and-wait relationship. If the
panel has to move, expect weeks and a different cost class, not a different
checkout button.

---

## 6. Our panel against JLCPCB's flex limits

| spec | ours | JLCPCB limit | |
|---|---|---|---|
| layers | 2 | 1, 2, 4 | OK |
| base film | 25 µm PI | 25 / 50 µm PI | OK |
| total thickness | 0.12 mm | 0.11 / 0.12 / 0.20 | OK — 0.12 is the one that allows 0.5 oz |
| copper | 18 µm (0.5 oz) | 12 / 18 / 35 µm | OK |
| min trace | 0.10 mm | 0.0889 mm @18 µm | OK, 0.011 mm spare |
| min space | 0.1016 mm | 0.0889 mm @18 µm | OK, 0.013 mm spare |
| via hole / pad | 0.15 / 0.35 mm | extreme tier; pad ≥ hole + 0.2 | OK, exactly at the pad rule |
| annular ring | 0.10 mm | 0.18 mm limit, 0.25 recommended | **below the stated limit — raise in the file audit** |
| copper to outline | 0.20 mm | ≥0.2 mm | OK, exactly at it |
| coverlay bridge, between parts | 0.650 mm | ≥0.5 mm | OK |
| coverlay bridge, within an LED | 0.300 mm | ≥0.5 mm | merged window — expected, see §5.1 |
| coverlay opening to copper | **−0.092 mm at 0.1 mm expansion** | **≥0.15 mm** | **OPEN — §5.1** |
| board size | 100.32 × 88.32 mm | 234 × 490 mm | OK |
| stiffener | PI 0.2 mm under J1 | PI 0.1–0.25 mm | OK |
| stiffener beyond pad | — | ≥1.0 mm | **verify** |
| coverlay colour | black both sides | yellow/black/white/clear | OK |
| finish | ENIG 1 µ″ | ENIG 1 or 2 µ″ | OK |
| bend radius | static, socket-formed | 7–10 × 0.12 = 0.84–1.2 mm | OK |

**Two items to settle in the production-file review, not by assumption:** the
0.10 mm annular ring against their 0.18 mm stated limit, and the coverlay
expansion of §5.1.

---

## 7. What to click, and what to ask

When ordering the panel at JLCPCB:

- Base Material: **Flex**
- Layers: **2**
- Material: **Polyimide, 25 µm**
- Thickness: **0.12 mm**
- Copper Weight: **0.5 oz (18 µm)**
- Coverlay Colour: **Black**
- Coverlay Type: **via tenting** (the default — do not select via opening)
- Surface Finish: **ENIG 1 µ″**
- Stiffener: **PI 0.2 mm**, under J1 only
- **Confirm Production File: YES** — this is what gets a say before it is built
- Do **not** look for a via-covering option. There is none on flex.

Three questions to send with the order:

1. **What coverlay expansion will you apply to the LED pads?** If 0.1 mm per
   side, 649 pads per panel will expose an opposite-net via ring — see §5.1.
2. The vias are **0.15 mm hole / 0.35 mm pad**, giving a **0.10 mm annular
   ring** against your stated 0.18 mm limit. Confirm, and quote the tier.
3. For assembly: confirm **4 fixtures** for double-sided at prototype quantity,
   and that **0201 on Standard PCBA** covers 1825 placements per side.

---

## Sources

- [JLCPCB — Flex PCB capabilities](https://jlcpcb.com/capabilities/flex-pcb-capabilities)
- [JLCPCB — 7 Essential Design Guidelines for Flex PCBs](https://jlcpcb.com/blog/essential-flex-pcb-design-guidelines)
- [JLCPCB — FPC design clearance guide](https://jlcpcb.com/help/article/fpc-design-clearance)
- [JLCPCB — PCB assembly fixtures](https://jlcpcb.com/help/article/pcb-assembly-fixtures)
- [JLCPCB — Via filling and via-in-pad guide](https://jlcpcb.com/blog/via-filling-guide)
- [PCBWay — Flex PCB](https://www.pcbway.com/fpc-rigid-flex-pcb/flex-pcb.html)
- [PCBWay — FPC laminated structure](https://www.pcbway.com/pcb-products/FPC.html)
- [PCBWay — Flex bending area design guidelines](https://www.pcbway.com/blog/PCB_Design_Layout/Flex_PCB_Bending_Area_Design_Guidelines_How_to_Prevent_Trace_Cracking_and_Failu_c5658260.html)
- [Multi Circuit Boards — Flexible PCBs](https://www.multi-circuit-boards.eu/en/products/printed-circuit-boards/flexible-pcb.html)
- [Hemeixin — HDI flex PCB](https://www.hemeixinpcb.com/rigid-flex-pcb/hdi-flex-pcb.html)
- [Flex Plus — Flex PCB via filling and via plugging process](https://www.flexplusfpc.com/post/flex-pcb-via-filling-and-via-plugging-process)
- [Flex Plus — Why flexible PCB cracks after bending](https://www.flexplusfpc.com/post/why-flexible-pcb-cracks-after-bending-a-manufacturer-s-perspective-on-causes-and-solutions)
- [Sierra Circuits — Flex PCB prototype FAQ](https://www.protoexpress.com/faq/flex-pcb-prototypes/)
- [Sierra Circuits — Flex PCB design guidelines](https://www.protoexpress.com/blog/flex-pcb-design-guidelines-for-manufacturing/)
- [Epec — How to avoid fracturing traces in a flexible PCB design](https://blog.epectec.com/how-to-avoid-fracturing-traces-in-a-flexible-pcb-design)
- [PICA Manufacturing — Flexible circuit boards](https://picamfg.com/products/flexible-circuit-boards/)
- [PICA Manufacturing — Rigid-flex failure modes](https://picamfg.com/top-challenges-and-failure-modes-in-rigid-flex-pcb-design/)
- [Eurocircuits](https://www.eurocircuits.com/)
