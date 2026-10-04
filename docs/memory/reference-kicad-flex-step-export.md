---
name: reference-kicad-flex-step-export
description: KiCad's flex STEP export models the substrate far thinner than nominal while placing parts at the correct datum
metadata:
  type: reference
---

When KiCad exports a **flex** PCB to STEP, the substrate solid and the component datum disagree.

On `GEM-panel-LEDsFlexV4-flex0.11mm.step`: the substrate body measures **0.020 mm** thick (Z 0.000–0.020, verified in Fusion), but every LED sits with its underside at **Z = 0.105 mm**. So there is an 0.085 mm air gap between the modeled substrate top and the parts resting on it.

**Why:** the placement transforms got the 0.11 mm board thickness; the extruded substrate body did not.

**How to apply:** trust the **component datum (0.105)** as the real board top surface, not the substrate solid. Use 0.11 mm nominal for any stack-up or case math. Don't "fix" the model by thickening the body downward without re-checking which face parts are referenced to.

**The artefact is per-export, not inherent — a declared stackup DOES propagate.** Measured on
LEDsFlexV6_EXP3 when the core went 0.054 -> 0.064 mm: the substrate solid moved 0 -> +0.0540
to 0 -> +0.0640, and every part datum above it rose by exactly 0.010 mm (LED seating plane
+0.1220 -> +0.1320). So do not assume a thickness edit was ignored; measure the substrate
plane before and after.

Related trap: two exports of the same board differing only in thickness have **identical bounding boxes**, because component height dominates Z — both were -0.150 .. 2.960 mm across a 0.01 mm change. Diff the substrate z-values (`grep` for the plane constant), not the bbox, to tell a rigid export from a flex one, and not the file size either (those two exports were 29 bytes apart).

**`export_3d_cli` to STEP fails on VRML-only models** — exit 2, "Cannot use VRML models when
exporting to non-mesh formats", and it still writes a plausible-looking truncated file
(1.3 MB against the correct 4.6 MB). Pass `substModels: true`. Check the success flag AND the
size; a written file is not a successful export.

See [[reference-kicad-file-parsing]] and [[reference-fusion-mcp-scripting]].
