---
name: reference-fusion-mcp-scripting
description: The Fusion 360 MCP is arbitrary Python against the full Fusion API; the direct-vs-parametric trap and how to measure an imported STEP assembly
metadata: 
  node_type: memory
  type: reference
  originSessionId: 856dd879-5a4b-4102-aab5-c77236bdc770
  modified: 2026-08-29T15:52:57.517Z
---

`mcp__Autodesk_Fusion__fusion_mcp_execute` with `featureType:"script"` runs **arbitrary Python against the whole Fusion API** (`def run(_context):`, prints come back as tool output). This is the real interface — the other Fusion tools (read/update) are thin by comparison. Fusion 2703.1.11 on this machine.

**Traps:**
- `Design.userParameters` raises `RuntimeError: this is not a parametric design` when `designType == DirectDesignType`. Import STEP fast in Direct mode, but flip to `ParametricDesignType` before any parametric case work.
- `BoundingBox3D.combine()` returns a **bool**, not the box. `ob = ob.combine(x) or ob` silently sets `ob = True`. Assign then combine as separate statements.
- Fusion internal length unit is **cm**. Multiply by 10 for mm.
- A freshly opened Fusion doc may be an `EcadDesign` (Electronics), where `Design.cast(activeProduct)` returns None. Create a `FusionDesignDocumentType` first.
- The MCP can time out on the first call while Fusion is warming up — just retry, it is not a broken connector.

**Bulk-editing a parametric timeline: park the marker, or it melts down.** Every sketch
edit re-runs the whole downstream timeline. Deleting ~535 vent circles in a 117-feature
design is ~60,000 feature recomputes: Fusion went to **13.7 GB and became permanently
unresponsive** and had to be killed. The same work took **20 seconds** done this way:

- Set `timeline.markerPosition = <sketch index> + 1` — after the sketch, *before* its
  consuming extrude. The edit then recomputes nothing. Parking one step later (index+2,
  i.e. after the extrude) still costs ~0.7 s per delete, because a 200-hole cut re-runs
  each time. The difference between index+1 and index+2 is 20 s versus a crash.
- Then `markerPosition = timeline.count` once at the end — one full recompute, ~3 s.
- Sketches and construction planes **created after the marker do not exist** while rolled
  back: `root.constructionPlanes` comes back empty and loops over it silently do nothing.
  `timeline.item(i)` and `isSuppressed` still work, because timeline items exist regardless.
  So do parameter/plane edits *after* rolling forward, geometry edits *before*.
- Give any bulk script an internal `time.time()` budget (~40 s). The MCP request times out
  around 60 s, and a timed-out call leaves Fusion still computing — poll
  `Get-Process Fusion360 | Responding` and watch memory to tell "still working" from
  "runaway". Climbing memory with `Responding=False` is a runaway; kill it.
- Make bulk edits **idempotent** so a half-finished pass can just be re-run: hard-code the
  ORIGINAL extents in the filter rather than recomputing them from the surviving geometry,
  and gate coordinate moves on a sentinel (a known original coordinate). `fx(x) = x-31.2`
  applied twice is silently wrong.
- Moving a rectangle: capture `(point, target)` for every point FIRST, then move each by
  `target - current`. Shared corner objects then no-op on the second visit. Moving as you
  iterate double-moves shared corners.
- **`FeatureOperations` is Join=0, Cut=1, Intersect=2, NewBody=3, NewComponent=4.** Guessing
  `new=0` mislabels every extrude in a recipe dump.
- An exception anywhere in a script **rolls back the whole script's transaction** — a rename
  that printed "renamed ->" was silently reverted by a later `AttributeError`. Check, don't
  assume it stuck.
- `ConstructionPlane` visibility is `isLightBulbOn`; it has no `isVisible` setter.
- `Products.itemByProductType('DesignProductType')` **raises** on an Electronics document
  rather than returning None. Wrap it.
- Before any of this, `exportManager.createFusionArchiveExportOptions()` an f3d backup to
  disk. That backup is the only reason the GEM battery case survived the meltdown.

**Measuring an imported STEP assembly:** components carry no bodies at the top level; walk `root.allOccurrences` and union `occ.bRepBodies[].boundingBox`. Do NOT bbox a STEP file by regexing `CARTESIAN_POINT` — those are untransformed component-local coords and gave numbers ~15% to 130% wrong on the GEM boards.

Useful for case work: `measureManager.measureMinimumDistance` (real clearance numbers), `getOrientedBoundingBox`, `adsk.fusion.InterferenceInput` (collision check), export to STL/3MF/STEP/USD. See [[project-gem-case-planning]].

**Catching misplaced 3D models — the method that found four on GEM.** Eyeballing a render
does not work: a connector body legitimately overhangs the board edge, so "floating" and
"correct" look identical. Do this instead, all inside ONE script (the MCP's active
document changes between calls, which silently measures the wrong doc):

1. Parse the `.kicad_pcb` in the same script for every footprint's pad centres (board
   coords). **KiCad Y = -Fusion Y.**
2. Import the STEP, collect every `occ.bRepBodies[].boundingBox`, discard the board body.
3. A part is misplaced if any of its pad centres has no body over it.
4. To get the exact correction, find the model's own pins: for THROUGH-HOLE, faces whose
   `boundingBox.maxPoint.z <= 0` (they poke out the bottom); for SMD, faces in the lowest
   Z band. Cluster in XY - those centres should equal the pad centres, and the difference
   IS the fix. All pins of one part agree, so a spread means the method is wrong.
5. Apply to the footprint's `(offset (xyz ...))`, re-export, re-measure. KiCad places a
   model at `R(-footprint_angle) . (offset_x, -offset_y)`, but **verify the sign with one
   test edit** rather than trusting that.

Found on GEM: battery XT30 off 6.45 mm, controller XT30 off 3.46 mm, and the SAME
`CONN-TH_SM08B-SRSS-TB` model off 3.50 mm in three places across two boards. Also fix the
`.kicad_mod` in the project library or "update footprints from library" reverts it - on
GEM the library and board had already drifted apart, which is likely how it started.

**Assembly, placement and joint traps (measured on 2703.1.11, robot-arm build).**
Every one of these produced a model that reported `ok` on every step and
still counted 11 components / 15 occurrences / 5 joints correctly:

- **`Matrix3D.transformBy(B)` computes `self = B . self`.** So building a
  translation matrix and then `transformBy(rotation)` rotates the
  **translation vector**: a 180 deg yaw at x=-22 came back at x=+22. For
  "rotate about the part's own origin, then translate" (build123d's
  `Pos(...) * Rot(...)`), start with the rotation and `transformBy` the
  translation. This put both gripper jaws in one place facing the same way.
- **Occurrence transforms are PENDING in a parametric design.** Any
  recompute discards them — and creating a joint triggers one. 15
  occurrences placed correctly all snapped back to (0,0,0) the moment the
  joints were added. `design.snapshots.add()` (Capture Position) commits
  them. Order must be **place -> snapshot -> joints**. Snapshotting *after*
  the joints captures the joint-solved position instead, i.e. the collapse.
- **A point-to-point joint is a coincident constraint, not a stack.**
  `JointGeometry.createByPoint(childOrigin)` to
  `createByPoint(parentOrigin)` collapses the assembly onto one point.
  Put the offset in the mate geometry, and derive it from the same table
  the placement uses so the two cannot drift apart.
- **`ConstructionPointInput.setByPoint(Point3D)` raises
  `RuntimeError: 3 : Environment is not supported`.** It wants a point
  *entity*, not a coordinate — use a sketch point on an offset plane.
  Joints themselves work fine after a snapshot; that error is only the
  construction point.
- **The XZ construction plane's sketch-local +Y maps to world -Z.** A
  revolve profile drawn to +215 built the part from z=0 down to z=-215.
  Derive the sign at runtime from `sketch.sketchToModelSpace` rather than
  assuming.
- **`app.documents.item(i)` returns a NEW wrapper each call**, so
  `doc is keeper` never matches and a "close everything except the keeper"
  loop closes the keeper too (then `keeper.activate()` raises
  `4 : An API Object refers to a deleted Object`). Close leftovers *first*,
  create the keeper last.
- **User Parameters created with `ValueInput.createByReal(cm(v))` and unit
  `"mm"` come out correct** (260 mm reads 260.00 mm). But a feature built
  from `createByReal` is a **literal** — it does not reference the
  parameter. A file can publish 33 perfect parameters that drive nothing;
  editing `upper_len` 260 -> 320 left the part 260 mm long. Making them
  drive also needs dimensional constraints on the sketches, so half-doing
  it rebuilds into a *wrong* model.
- Viewport: mutate `cam` then **reassign `vp.camera = cam`**; `cam.isFitView
  = True` fits; `vp.saveAsImageFile(path, w, h)` writes a PNG.

**The transferable lesson: a build report is not verification.** The script
printed "all counts as expected, no split bodies" over a heap of
interpenetrating parts at the origin with a backwards forearm. Walking
`occurrence.bRepBodies[].boundingBox` in world space and asserting relative
positions (nothing but the base at the origin; N instances in N places; the
column continuous with no gap or overlap; paired parts straddling the axis
with their features pointing inward) found 12 faults on that same document.
Write the negative control too — run the new check against the old code and
confirm it fails, or the check is decoration. See [[reference-3d-model-seating]].

**Making parameters actually drive geometry (robot-arm build, 2703.1.11).**
Publishing User Parameters is the easy tenth of it. A feature built from
`ValueInput.createByReal(...)` is a **literal** and does not reference the
parameter at all, so a file can carry 46 perfect parameters that drive nothing.
Three things are all required:

1. **Expressions** — `createByString("upper_len")`, `"(fillet) / 2"`,
   `"-((base_thk) + (2 mm))"`. Always put units on literals inside an
   expression. Negative offsets are fine for plane offsets and cut depths.
2. **Constrained sketches** — a dimension only drives geometry pinned to it.
   Draw each primitive at its nominal size, then add exactly as many
   dimensions as it has DOF (a centred rect = 4, a free polyline corner = 2).
   **Fusion auto-infers horizontal/vertical constraints on axis-aligned
   geometry the API draws**, so the full set is then rejected as
   `VCS_SKETCH_OVER_CONSTRAINTS` — which fails the whole part. Gate on
   `sketch.isFullyConstrained` and wrap each dimension in try/except; a
   skipped redundant dimension is still driven through the inferred one.
3. **A jointed assembly** — otherwise parts rebuild and stay at their old
   absolute transforms (an elbow yoke buried inside a longer upper arm). Joint
   *everything* non-grounded: revolute for the DOF, rigid for the rest, with
   every mate offset an expression.

**More API traps, all of which built cleanly and were wrong:**
- **`Joint.angle` is the mate offset, not the drive.** Setting it moves
  nothing. `joint.jointMotion.rotationValue` drives — but that is a
  *position*, so any parameter edit unfolds the model. `design.snapshots.add()`
  **after** posing makes the pose a timeline entry, and it does NOT pin the
  assembly: the joints still re-solve on a parameter change.
- **On the YZ plane, local X carries model Z** (on XZ it is local -Y).
  Assuming local Y is always "up" put a bearing boss at Y=260 instead of
  Z=260 and cut pockets into empty space. Probe both axes with
  `sketchToModelSpace` and map (model_y, model_z) -> local.
- **`addDiameterDimension` with the text point on the circle's own centre**
  raises `3 : Some input argument is invalid` — nine of eleven parts at once.
- A rim that holes have bitten into is **Arc3D, not Circle3D**; an edge
  selector requiring a full circle silently finds nothing and drops the fillet.
- **`analyzeInterference`: `entityOne.assemblyContext` is None** and every body
  is named "Body1", so keying pairs by body name collapses 11 interferences
  into 1 and the check stops discriminating. Use `entity.parentComponent.name`.
- `measureManager` is on **Application**, not Design.
- A rigid joint from point geometry aligns the child's +Z with the parent
  plane's normal; `isFlipped=True` reverses it. Unflipped, each actuator
  mounted the right distance out and extended the wrong way.

**Sweep the joints before believing the design.** An interference analysis at
every pose of a joint sweep found the real limits of this arm (J3 fouls the
upper arm past ~110 deg, a gripper jaw hits its own wrist yoke past ~40 deg)
that no static check could. Subtract the home-pose interferences first —
spigots and register bosses are *designed* to overlap, and without that
baseline every pose reports the same 11 collisions and the real ones are
invisible.


**The worst one: a cut with no `participantBodies` eats every other part in
the document.** When parts are each built at the origin inside their own
component (normal for a parametric part library), an extrude with
`CutFeatureOperation` defaults to *every body it passes through*, across
component boundaries. Nothing errors, nothing warns, counts stay correct,
and the render looks right because the damage is inside the parts. On the
robot arm it took 10-25 % out of most parts (worst 24.97 %, arm mass 24 %
light); a 104 mm column cut in a second script hollowed the turret, the
shoulder yoke and the wrist housing into zero-thickness slivers. Fix:

```python
modifies = (adsk.fusion.FeatureOperations.CutFeatureOperation,
            adsk.fusion.FeatureOperations.JoinFeatureOperation,
            adsk.fusion.FeatureOperations.IntersectFeatureOperation)
if operation in modifies and comp.bRepBodies.count:
    own = [comp.bRepBodies.item(i) for i in range(comp.bRepBodies.count)]
    try: inp.participantBodies = own
    except Exception: pass
```

Set it on **every** cut/join/intersect, in every script that builds into a
shared document. The oracle that catches it is **mass**, compared against an
independent model of the same part (build123d/OpenCascade): shape checks and
bounding boxes both pass on a part that has been eaten from the inside.

**Two independent models is the only check that cannot go stale.** A
hardcoded expected TCP in a test is a number that silently stops matching the
design. Computing the same quantity two ways — Fusion joints vs. a separate
kinematic chain, Fusion mass vs. build123d mass — fails loudly the moment
either side moves, and needs no maintenance.
