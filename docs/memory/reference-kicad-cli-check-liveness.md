---
name: reference-kicad-cli-check-liveness
description: "What kicad-cli's DRC/ERC actually runs, proven by injection - two ERC checks it skips entirely, and how to bite-test the rest"
metadata:
  node_type: memory
  type: reference
  originSessionId: 98a5dd30-6c35-4197-89ea-72426a09ec97
  modified: 2026-10-02T05:48:27.593Z
---

"Configured and not ignored" is not proof a check runs. Proven on GEM, 2026-10-02:

**kicad-cli DOES honour the project's severities** — both `erc.rule_severities` and
`board.design_settings.rule_severities`. The decisive test: take a check that demonstrably
fires, force it to `error` (the report's severity changes), then set it to `ignore` (it
disappears). If neither changes anything, the key is being dropped and the check is running
on a built-in default.

**kicad-cli does NOT run `unannotated` or `duplicate_reference`.** Proven three ways on a
schematic whose exported netlist resolves a reference as `R?`: ERC reports nothing; still
nothing with the severity forced to `error`; still nothing with the `(instances)` block
deleted. These are annotation-time checks the command line never reaches. **Cover them
yourself** — reference not ending in `?`, no duplicate reference+unit (units matter: a
multi-unit symbol legitimately repeats its reference), and the `Reference` property agreeing
with the `(reference ...)` inside `(instances)`. Changing only the property is not a fault:
KiCad reads the instance path.

**`pth_inside_courtyard` is about through-hole PADS, not vias.** It cannot be provoked with
a via, and vias under courtyards are routine — GEM has 93 / 62 / 5481 of them across its
three boards and KiCad reports zero. A check for "holes under a component" that counts vias
returns thousands of false findings.

**Bite-test harness traps**
- The throwaway copy must keep the real folder shape. Copy `GEM_rev2/<proj>` alone and
  `${KIPRJMOD}/../spice` breaks, so every symbol reports `simulation_model_issue` and your
  baseline is not clean. Copy the sibling `spice/` too.
- An injection that lands on existing copper fires `clearance` first and never reaches the
  check you wanted. For `via_dangling`, find a spot with nothing within 2 mm first.
- Deleting "a track" proves nothing if the track was redundant beside a pour. Delete the
  only segment on a net that has exactly one.
- A zone added as text is not copper until the filler runs — `isolated_copper` stays silent
  otherwise.
- Count what fired, not just what you predicted: types that appear alongside your expected
  one get lost if you record only the intersection.

On GEM this reached **20 distinct ERC and 36 distinct DRC types seen firing**. The rest are
accounted for by the design having no buses, no hierarchical sheets, no multi-unit symbols,
no diff-pair/length/skew/via-count/tuning rules and no microvias — check those conditions
before claiming a check "passed".

See also [[reference-kicad-drc-rule-traps]], [[reference-kicad-silent-defects]],
[[reference-layer-blind-measuring-tools]].
