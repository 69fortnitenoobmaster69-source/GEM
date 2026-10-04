---
name: reference-roblox-rotated-clipping
description: "How Roblox ClipsDescendants actually behaves with Rotation, measured in game"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 97a9f7fc-44b2-4185-a5dd-1d8e6d3990a9
  modified: 2026-08-07T07:17:40.031Z
---

Measured live in CityDefense (the VS-screen parallelogram work), because the creator-docs pages
for `GuiObject.ClipsDescendants` and `GuiObject.Rotation` say nothing about their interaction:

- A **rotated** Frame with `ClipsDescendants = true` **DOES clip its own descendants**, along its
  own rotated axes. This is what makes slanted/parallelogram UI possible at all.
- A rotated Frame is **NOT clipped by an axis-aligned ancestor's** `ClipsDescendants`. It escapes
  completely. Wrapping a rotated clipper in an upright clipping parent to get flat top/bottom
  edges does nothing — the child renders at full size across the screen.

**Therefore, to build a parallelogram (slanted sides, flat top and bottom) nest it this way:**

```
clip   Rotation = +θ, ClipsDescendants  -> the two SLANTED SIDE cuts
 holder Rotation = -θ                    -> net rotation 0, axes screen-aligned again,
                                            offsets inside are plain pixels.
                                            MUST sit at Position (0.5,0.5) of `clip`:
                                            any offset here is applied in clip's ROTATED
                                            space and comes out skewed.
  flat  Rotation = 0, ClipsDescendants   -> the flat TOP and BOTTOM. Still side-cut by
                                            `clip` because it is a descendant of it.
```

Put all content (background plate, images, text bands) inside `flat`, or whichever piece is left
outside will keep its square corners.

Second gotcha, independent of clipping: a rotated clipper pivots about **its own centre**, so
every cut line through it is offset unless all cutters share one pivot height. Make dividers, the
centre slash, the coloured halves and every cell's clip pivot on the SAME line, and give any
content whose centre is not on that line a lean correction of `(pivotY − contentY) * tan(θ)` —
otherwise it sits off-centre in its own slot. See [[project-citydefense-vs-screen]].
