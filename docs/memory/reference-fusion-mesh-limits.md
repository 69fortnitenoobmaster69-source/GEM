---
name: reference-fusion-mesh-limits
description: "Editing the GEM cases in Fusion is blocked - no parametric original survives, prismatic mesh conversion is not licensed, and faceted booleans fail position-dependently"
metadata:
  node_type: memory
  type: reference
  originSessionId: 98a5dd30-6c35-4197-89ea-72426a09ec97
  modified: 2026-10-02T13:57:49.976Z
---

**Established 2026-10-02 growing the battery case in Fusion, and the conclusion REVERSED
part-way.** I first reported the job impossible. It is not: the whole thing runs through
Fusion's **mesh** features, which need no conversion and no entitlement, and it took
about 35 seconds. What is blocked is only the SOLID route. Read the last section first.

## There is no parametric original any more

Both cases lived in **unsaved `Untitled` Fusion documents**. Fusion has been restarted
since, and the `Desktop\GEM-case*backup\` folders [[project-gem-enclosures]] mentions are
gone (the owner keeps their Desktop clear). The only saved battery-case file,
`GEMPack1_Case` (`urn:adsk.wipprod:dm.lineage:c7rceUIuQLS2arIMQbY95w`), is the **abandoned
two-pack open-tray design**: measured `GEMPack1_Body` **197.40 x 53.00 x 18.00** plus a
`BATTERY_4S_91Wh_REF` 138 x 47 x 48 body. The shipped case is **153.40 x 67.10 x 18.92**.
So memory's warning was right and is now confirmed by measurement: editing that file is
editing the wrong thing.

**The only surviving original is the STL in `GEM_Cases.zip`.**

## What Fusion will and will not do with it

- **Import: exact.** `root.meshBodies.add(path, MeshUnits.MillimeterMeshUnit, baseFeature)`
  gives 55,272 triangles / 27,288 nodes and a bbox matching the STL to the micron. In a
  PARAMETRIC design the mesh must be added inside `baseFeatures.add()` +
  `startEdit()`/`finishEdit()` or the call fails.
- **Prismatic conversion: NOT LICENSED.** Setting
  `MeshConvertFeatureInput.meshConvertMethodType = PrismaticMeshConvertMethodType` throws
  **`RuntimeError: 3 : No rights for mesh conversion`**. That is the mode that would merge
  coplanar facets back into real faces and make the vents a pattern feature. Needs a Fusion
  extension this account does not have.
- **Faceted conversion: works, 13 s, and is nearly useless.** The default
  (`FacetedMeshConvertMethodType`) yields a valid solid (`isSolid=True`, right bbox) with
  **55,272 separate faces**, one per triangle.
- **`SplitBodyFeatures` always fails on it** - `SPLIT_TARGET_TOOL_NOT_INTERSECT` - with a
  construction plane, with a patch face, with anything. The plane provably passes through
  the body (verified by printing its geometry against the bbox). It is the face count, not
  the plane.
- **`CombineFeatures` works but POSITION-DEPENDENTLY.** Intersect with a box at x <= 100
  succeeded in 1.1 s; the same operation at x <= 143.875 threw
  **`ASM_INCONS_GRAPH_VERTEX`**. A sweep of 14 candidate positions, each on its own copy,
  ran Fusion to **1,729 s of CPU and 3.3 GB** and starved the machine (it also starved the
  firmware compiles happening alongside). **Do not batch booleans on a faceted body of this
  size.**

## Traps confirmed

- `root.name = ...` throws "root component name cannot be changed" (already in
  [[reference-fusion-mcp-scripting]]).
- **A script that raises rolls back everything it did**, including construction planes
  created earlier in the same run. Catch exceptions at the end if you want the setup to
  survive for inspection.
- `extrudeFeatures` with `isSolid=False` and a 0.0001 mm distance makes a **degenerate**
  surface: 4 faces, all ~0 area, no planar cap. Use `patchFeatures` for a real planar face.
- On an offset-YZ plane the sketch axes do NOT map to model (Y, Z) the obvious way - print
  the resulting body's bbox rather than assuming.
- `app.documents.item(i).close(False)` on several 55k-face documents takes minutes; the MCP
  call times out while it works. It does finish.

## The way to actually do it

Either get the prismatic-conversion entitlement, or rebuild the case as native parametric
geometry, or edit the mesh directly. For the mesh route the geometry is already measured:
insert **past x = 139** (where both vent rows are solid) and by a **multiple of 7.00 mm**
(the upper row's measured pitch) so the hole phase continues. See
[[project-gem-charging]] for the vent survey and why mid-bay insertion is wrong.

Related: [[project-gem-enclosures]], [[reference-fusion-mcp-scripting]],
[[reference-3d-model-seating]]


## THE ROUTE THAT WORKS - mesh features, no conversion at all

`dir(root.features)` lists far more than the API doc search returns. These exist and are
not in the documentation search results, which is what made me wrongly conclude the job
could not be done:

  meshPlaneCutFeatures   meshCombineFeatures      meshRepairFeatures
  meshRemoveFeatures     meshSeparateFeatures     meshShellFeatures
  meshReduceFeatures     meshRemeshFeatures       meshReverseNormalFeatures
  meshCombineFaceGroupsFeatures   meshGenerateFaceGroupsFeatures
  volumetricModelToMeshFeatures

**Probe `dir()` on the live object before believing an API doc search is complete.**

The whole battery-case growth, start to finish, ~35 s on a 55k-triangle mesh:

1. `meshPlaneCutFeatures` x4 - `TrimMeshPlaneCutType` with
   `MinimalMeshPlaneCutFillType` so each piece stays CLOSED. Three pieces: everything below
   the cut, a 56 mm slice taken from a vented region, and everything above.
2. `moveFeatures.createInput2([meshBody])` + `defineAsFreeMove(matrix)` translates a mesh
   body fine.
3. `meshCombineFeatures` with `JoinMeshCombineType` and
   `EnhancedMeshCombineAlgorithmType`, 24 s.
4. `meshRepairFeatures` with **`StitchAndRemoveMeshRepairType`**, 3 s. REQUIRED: the join
   returns `isOriented=False` and `volume=0.0`. Stitch fixes both (volume 32133.8 mm3) and
   preserves the geometry. **Never use `RebuildMeshRepairType` or `WrapMeshRepairType`
   here - they reconstruct the surface and would erase 1.75 mm vent holes.**

### Traps in this route

- **`isFlip` is inverted from the obvious reading**: `False` keeps the HIGH side of the
  plane, `True` keeps the LOW side. Check a bbox before trusting it.
- **`MeshCombineFeatures.createInput` wants a plain Python LIST**, not an
  `ObjectCollection`. An ObjectCollection raises a SWIG TypeError.
- **`MeshBodies` has no `itemByName`.** Walk the collection.
- **Exporting a mesh BODY writes nothing and returns `True`.** Export the COMPONENT:
  `em.createSTLExportOptions(root, path)`. Same for `createC3MFExportOptions`. This is the
  silent-success trap from [[reference-fusion-mcp-scripting]] in a new place.
- `app.activeDocument` has no setter - use `doc.activate()`.
- The stitch costs about **2 microns** on every dimension (209.399 not 209.400). Below any
  printer's resolution, but say so rather than rounding it away.

### Verifying the result, and two traps in the verification itself

Measure the EXPORTED file, never Fusion's report. Two of my own checks failed on good
geometry:

- **A ray at round coordinates grazes shared edges.** At exactly y = 10.000 a strict
  barycentric test rejects one of the two triangles sharing an edge and loses a crossing,
  which looks exactly like a hole. Offset the sample grid (x + 0.137, y + 0.211), and when
  a count still mismatches, jitter by 10 um and accept if it then agrees.
- **A stitch re-tessellates the WHOLE mesh**, so no region stays byte-identical and a
  triangle-identity test can only fail. Compare the SURFACE by ray casting instead - the
  board bay came out within 0.9 micron.
- Prove watertightness directly: every edge must be shared by exactly 2 triangles.
  **But do not let that retire a "there is a hole" reading - it cannot. See the next
  section: the lid WAS holed and scored 0 defects.**

Related: [[project-gem-charging]], [[project-gem-enclosures]],
[[reference-fusion-mcp-scripting]]


## A CUT PLANE THROUGH A FEATURE - the grow that passed every check and was still wrong

2026-10-02, the battery LID. Grown 151.4 -> 207.4 mm by the route above, and the cut plane
landed **inside a feature that was already there**: a recessed end panel, 17.50 x 27.00 mm,
plate 0.750 mm instead of 1.200 mm, carrying NO vent holes by design. Stretching the lid
stretched the recess with it:

    recess along the lid    original 17.50 mm -> shipped 73.50 mm   (17.50 + 56.00, exactly)

56 mm of lid thinner than designed and with no ventilation, right over the cell.

**Every check passed and every one was right** - size 207.398 x 65.264 x 2.125, seat in the
case unchanged, watertight (every edge shared by exactly 2), Fusion interference 0 across
5 bodies. **None of those describe the INSIDE of a part.** A stretched recess is perfectly
closed, correctly sized and interferes with nothing.

**THE RULE.** Before stretching a part, list its features and their extents; put the cut
plane in PLAIN material clear of all of them; then list the features again afterwards and
check the inventory is unchanged. Choosing the plane needs a measurement first - on this
lid the slots sit on ~3.1 mm pitch with 1.20 mm solid bands, so the plane went at the
centre of one (X 63.40 in the band 62.80-64.00) and the second at X 119.40, in a 9.40 mm
plain run and EXACTLY 56.00 from the first. The first attempt's two planes were not 56.00
apart and ran through the recess.

**THE CHECK THAT FINDS IT:** a profile map. Sample the TOP SURFACE HEIGHT on a grid and
PRINT THE GRID - full-height plate, lowered panel, and holes as three different glyphs.
Do not summarise.

## TWO WAYS I FOOLED MYSELF ON THE SAME PART - both worth avoiding

I twice reported this as "a 16 x 53 mm hole straight through the lid". There was no hole.

1. **A min/max summary read as a rectangle.** The scan collected cells with no material and
   printed min and max Y. Two open cells near Y = +/-26 (ordinary vent slots) print as
   "open -26.36 .. +26.14" and I read it as a 53 mm band. **Print the cells or a run-length,
   never the extremes.**
2. **A "wholly inside the window" triangle test.** Counting flat face triangles lying
   ENTIRELY inside the suspect window gave 0, against 1048 elsewhere - decisive-looking and
   false. A flat region is tessellated as a FEW LARGE triangles, every one of which crosses
   the window boundary and is excluded by the containment rule. **A containment filter
   silently deletes exactly the evidence you want in coarsely tessellated regions.**

Both errors pointed the same way, which is what made them convincing. What settled it was
the dullest possible probe - **ask what lies directly under ONE point**:

    point (136.000, 0.137): 2 triangles, Z = 15.998 and 16.750   -> material, 0.75 mm thick

**When a derived measurement says something surprising, go and look at one raw sample
before building on it.**

**THE TEST THAT PROVES A GROW IS CORRECT** - treat it as an identity, not a feature count:

    new(x, y) == orig(x, y)           for the part that stayed
    new(x, y) == orig(x - shift, y)   for the part that moved

by vertical ray, on a grid. 6624 probes, 0 differences. Note it tests PRESENCE only - pair
it with the top-surface profile map, which is what catches a thickness feature.

**MeshRepair with StitchAndRemove does not help here** - the mesh was already valid.
Re-grow from the original rather than patching a bad join. Keep the pre-grow originals:
`C:\temp\gem_case\Battery{Case,Door}_orig.stl`.
