---
name: reference-kicad-dangling-tracks
description: "DRCE_DANGLING_TRACK usually means a carrying track with a stray tail, not a spur - snap or trim it, deleting it breaks the net"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 1fb3d946-566d-441a-adc4-5213159b4d46
  modified: 2026-09-20T23:00:17.759Z
---

**A track KiCad calls dangling is usually still carrying current.** On GEMv1
rev2, removing the first three "dangling" tracks broke connectivity every time
(0 -> 1 unconnected each). They are not spurs. Treat the flag in this order:

1. **Snap the free end.** The end is a fraction off the pad/via/track it lands
   on. Look for same-net copper on the same layer within ~0.6 mm and move the
   endpoint onto it. Fixed 9 of 24 here.
2. **Trim the tail.** The track joins its net part-way along its BODY, not at an
   endpoint, so step 1 finds nothing and deletion takes the carrying part with
   it. Walk in from the free end until the track first touches same-net copper
   (pads, vias, other tracks **and filled zones**) and move the endpoint there.
   Fixed 4 more, leaving 1 of the original 24.
3. **Only then delete**, one item per process, with DRC as the gate.

`rev2_stubs.py` and the old `rev2_snapvia.py` both fail at this.
`rev2_snapvia.py` snaps EVERY endpoint near a via - 163 of them for 10
violations - and produced 26 clearance violations and 3 crossings. Fix only what
DRC names: `snapvia2.py`, `dangle_fix.py`, `dangle_trim.py` in
`C:\temp\gem_checks`.

**Removal needs one process per item.** `pcbnew`'s `Remove()` poisons the
iterators in the calling process - the next `GetTracks()` walk returns uncast
`SwigPyObject`s and `p.x` raises `AttributeError`. `dangle_rm.py` removes exactly
one item and exits; `dangle_loop.sh` drives it with a DRC gate and a skip list.

**Match the DRC item by position AND length AND layer.** Two +3V3 tracks shared
the anchor (44.9275, 11.8685) - a 3.874 mm one and a 1.041 mm one. Matching on
position alone made both the trimmer and the remover operate on whichever came
first, so "removing it broke connectivity" was measured on the wrong track and
the conclusion was false. DRC puts the length in the description; use it.

**A graze is not a junction.** The last one held out because my supported() test
counted a **5.6 micron** tangential touch between two round line-ends as a
connection, and stopped the trim there. KiCad was right; the track was a spur and
deleting it was correct. Any "contact" in the single-digit microns is inside etch
tolerance and is not a connection.

**Do not write your own connectivity oracle to decide what is safe to delete.**
Mine unioned two track endpoints whenever they were within `hw + hw2 + tol`
(0.26 mm for 0.2 mm track), which made chains of short collinear segments look
redundant; it declared 277 tracks removable and took unconnected from 6 to 29.
KiCad's connectivity already counts a pour as a conductor. Use DRC.

Chasing this to the end found a real defect - see
[[reference-kicad-thin-copper-necks]].

Related: [[reference-kicad-pcbnew-swig-traps]],
[[reference-pcb-router-geometry-traps]], [[project-gemv1-rev2]]
