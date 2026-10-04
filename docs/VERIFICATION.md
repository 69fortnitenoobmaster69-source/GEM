# Verification — the plan, and the method that makes it mean something

## The premise

**A checker reporting zero is not proof.** Every defect found late in this
project passed a green check first. So the first phase does not check the board —
it checks the checkers.

---

## Phase 1 — liveness (bite test)

Inject a known fault into a throwaway copy, confirm the checker reports it,
discard. A check that cannot be made to fail is not a check.

`panel-v6-work/scripts/phase1_bite.py` runs this. Result on the current panel:
**8 of 8 alive.**

| inject | must be caught by |
|---|---|
| delete one power stub | `unconnected_items` |
| via 0.05 mm from a data pad | `clearance` |
| a 0.20 mm via | `via_diameter`, `annular_width` |
| a 0.05 mm drill | `drill_out_of_range` |
| a 0.05 mm track | `track_width` |
| two vias 0.10 mm apart | `hole_to_hole` |
| a via connected to nothing | `via_dangling` |
| a track bridging +5 V to a data pad | `shorting_items` |

### Two things this phase proved the hard way

- **The baseline must be taken on the modified board.** Phase 1's baseline run
  found **5 unconnected items** that every earlier check had missed: J1's ground
  pads had been orphaned. The connector's ground was floating. The panel would
  not have worked.
- **Two tools disagree.** The MCP's `run_drc` reported `0 violations` on that
  same board, because `unconnected_items` lives in a **separate section** of the
  report it does not count. Always run `kicad-cli pcb drc --format json
  --severity-all --refill-zones` and read **all** sections.

### Known-dead checks

`kicad-cli` skips `unannotated` and `duplicate_reference` entirely. They report
zero forever. Test them through the GUI or declare them unverified — never count
them as passing.

---

## Phase 2 — full DRC / ERC, by type

Report **per violation type**, not as a total, so a zero is attributable. Also
bite-test the custom `.kicad_dru` rules: multi-line conditions are dropped
**silently**, so a custom rule can be dead with no error at all.

```bash
kicad-cli pcb drc --format json --severity-all --refill-zones \
                  --schematic-parity -o drc.json board.kicad_pcb
kicad-cli sch erc --format json --severity-all -o erc.json board.kicad_sch
```

Current state of `panel-v6-work`:

```
violations        : NONE
unconnected_items : 0
schematic_parity  : 4 net_conflict  (the four chain ends - see below)
ERC               : 0
```

---

## Phase 3 — the checks KiCad does not do

These found every real defect. DRC found none of them.

| check | why no tool does it |
|---|---|
| **coverlay dam** — hole to pad mask opening ≥ 0.10 mm | DRC compares copper to copper; it never compares a mask aperture to a drill |
| **vias inside pads** | legal geometry, fatal for soldering on flex |
| **bottleneck per branch** | one narrow link sets the whole path; counting wide segments proves nothing |
| **chain continuity and ORDER** | DRC checks connections, not sequence |
| **cross-board pin audit** | KiCad validates one board in isolation |
| **BOM/CPL designators** | JLCPCB rejects hyphen ranges; its importer does not expand them |

### The chain walk

`scripts/chain_walk.py` walks all four chains from J1 through every DI→DO and
proves each LED appears **exactly once, in order**:

```
J1 pad 10 -> DATA4 -R2-> DIN_A ->  444 LEDs, ends LED12
J1 pad  8 -> DATA3 -R4-> DIN_B ->  444 LEDs, ends LED24
J1 pad  6 -> DATA2 -R3-> DIN_C ->  444 LEDs, ends LED36
J1 pad  4 -> DATA1 -R1-> DIN_D ->  493 LEDs, ends LED1825
                                  1825 total, 0 missing, 0 duplicated
```

**The data path passes through the four 330 Ω series resistors** between J1 and
the first LED. A walker that goes straight from J1 to an LED DI finds nothing and
reports every chain broken — that happened, and the board was fine.

The four `net_conflict` parity items are the four **chain ends**. The last LED's
data-out legitimately goes nowhere. The schematic marks them with KiCad's
no-connect flag and the board pads carry the matching
`unconnected-(<REF>-DOUT-Pad1)` net, so both files describe the same topology.

---

## Phase 4 — ngspice

IR drop to the worst-case LED. **VDD must stay above 3.5 V.** See `SIMULATION.md`.

## Phase 5 — Elmer

Thermal on the new copper, energy audit, two-solver cross-check, every part
against its own limit. See `SIMULATION.md`.

## Phase 6 — fab output

Gerbers, drill, BOM, CPL, STEP. `diff_boards` against the shipped revision.
Silkscreen flash count must be **0** — stray pad flashes on the Legend layer have
appeared on all three boards before. Then rebuild the seven zips **in place**.

---

## Comparing two boards

Never by file hash. KiCad's save **reorders** board items, so a re-export differs
line for line while the geometry is identical. Compare by **coordinate multiset**:
aperture definitions plus a `Counter` of `(aperture, X, Y, D01/D02/D03)`, and for
drills a `Counter` of `(tool diameter, X, Y)`.
See `memory/reference-kicad-swig-save-reorders.md`.
