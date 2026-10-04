---
name: reference-kicad-silent-defects
description: "Four classes of PCB defect that pass KiCad DRC clean, and the measurement that catches each"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 856dd879-5a4b-4102-aab5-c77236bdc770
  modified: 2026-08-12T18:14:12.673Z
---

DRC-clean is not correct-clean. Four defects found on GEMv1 (`C:\KiCadProjects\GEMv1`) that
all passed DRC with 0 errors:

1. **Self-authored 3D placeholder boxes hide mechanical errors.** A hand-made box has no
   mating face, so a connector pointing into the board looks fine. Swapping in the real
   AMASS model exposed that J1's XT30 opening faced the inductor 1.4 mm away — the plug
   could never have been fitted. **Always fetch vendor models**:
   `python -m easyeda2kicad --lcsc_id=C431092 --3d --output <lib>`. Fetch the vendor
   *footprint* too and match pads **by pad number** to derive the model's rotation/offset —
   geometric matching alone is 180°-ambiguous on symmetric packages.
   Decode a model's orientation from its own materials (`tools/wrl_parts.py`): per-shape
   colour + bbox tells you which end the contacts exit (the tails) versus stop short of
   (the recessed mating bullet).

2. **KiCad's AMASS XT30 footprints are pad 1 = NEGATIVE, pad 2 = POSITIVE** — uniformly
   across all six (`XT30PW-M/F`, `XT30U-M/F`, `XT30UPB-M/F`). Male and female horizontal
   are mirrored in X but the pad→polarity mapping is identical. Wiring pin 1 to + reverses
   the battery. Check polarised parts by comparing the footprint's own silk/fab markers to
   the netlist, not by assuming.

3. **Freerouting silently necks traces below their netclass width** to squeeze through
   gaps, and DRC accepts it because `min_track_width` (0.15 mm) is the only gate. The tell
   is odd widths in the histogram: 0.5408, 0.5608, 0.6010, 1.0018, 1.1518. The boost
   switch node had necked to 0.601 mm — 124 °C rise. **Counting 1.2 mm segments proves
   nothing**; one narrow link in series sets the whole path. Measure the widest-bottleneck
   path between the two terminals that actually carry the current (`tools/bottleneck.py`),
   and assign current per branch — an IC's HVDD pin is not the 4.5 A path, the inductor is.

4. **JLCPCB rejects BOMs with hyphen designator ranges** (`C11-C14`); its importer does not
   expand them, so the BOM/CPL counts disagree and the order goes on engineering hold.
   List every designator comma-separated, and drop do-not-fit parts from *both* files.

Verification that actually works lives in `tools/` in the deliverable: per-net flood-fill
cluster analysis including zone fills (the real completeness oracle — `get_ratsnest` is
not), bottleneck-path ampacity, and a polarity audit. See [[feedback-user-tests-i-fix]].
