---
name: reference-3d-model-seating
description: How to prove a 3D model sits on its pads - measure the leads, never the bounding box - plus the STEP control-point trap and the official-library cross-check
metadata:
  type: reference
---

Verifying a footprint's 3D model is placed correctly. Three things that each
looked authoritative and were wrong.

**A bounding box cannot align a connector.** The box is inflated by the housing
flange and mounting ears, so centring the model box on the F.Fab outline is
meaningless — it "aligned" a battery XT30-F that was 6.45 mm out of place, and
it scored a correct controller J1 as a 2 mm miss.

**The leads can.** A through-hole part's leads are the geometry below the
seating plane (z < 0 in the model file). Cluster those vertices in XY and each
cluster is a lead; push them through KiCad's own placement chain and every one
must land inside its hole:

    rotate by m_Rotation.z -> add m_Offset -> negate Y (3D up vs board down)
    -> rotate by -footprint orientation -> add footprint position

Correct looks like 0.000 mm, not "close". The lead pitch also calibrates the
file's units with no assumption: XT30 tabs are 11.00 mm apart, and 4.3307
file-units x 2.54 = 11.000 exactly.

Two bugs to avoid in the checker itself: mounting-tab pads have an **empty pad
number**, so counting hits keyed on the number merges them and every board
looks short a hole; and filter lead clusters by width (0.6-1.8 mm) or body
detail below the seating plane pollutes the fit.

**A STEP bounding box is not the part.** B-spline control points sit outside
the surface they define — raw CARTESIAN_POINT extents made a 7 mm connector
measure 15 mm tall and reported .step and .wrl as disagreeing when they match
to 0.001 mm. Read `CYLINDRICAL_SURFACE` entities instead: filter to vertical
axes and lead-sized radii, and the axis placement gives the lead centre
exactly. Points are labelled `'NONE'`, not `''`. KiCad renders the .wrl but
hands Fusion the .step, so both must agree.

**KiCad's own libraries are an independent authority.** `Connector_AMASS` is
drawn from the AMASS datasheet, so it settles whether an EasyEDA-derived
footprint is right — the battery J2 matched it on all four holes. Two
footprints that look mirrored may only be drawn 180 degrees apart in their own
files; rotate one and compare the sets before calling it a mirror. Polarity:
KiCad's XT30 draws `-` at pad 1 and `+` at pad 2, and its male and female
mate + to + when each is faced to its own plug.

See also [[reference-connector-mating-direction]],
[[reference-kicad-flex-step-export]], [[reference-jlcpcb-cpl-pad-numbering]],
[[reference-kicad-silent-defects]].
