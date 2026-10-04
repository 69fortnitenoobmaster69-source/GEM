---
name: reference-raster-resistance-bias
description: Why two raster resolutions disagreed by 27% on the same copper, and the gerber check that fixed it
metadata:
  type: reference
---

A finite-difference resistance solve on a rasterised board disagreed 6-27 % between
25 um and 50 um on five nets. It was not solver error. Two bugs, both pushing the same
way, which is the tell: **the coarse answer was lower every single time.**

1. `resolve.py` coarsens with `.max()` - a block is copper if ANY sub-cell is. That
   dilates every trace as the raster coarsens, so resistance falls. Use the block MEAN
   with a 0.5 threshold: copper when at least half the block is copper. Area-preserving.
2. The terminal electrode was padded by a fixed PIXEL count (`+2`). That is 50 um of
   extra electrode at 25 um and 200 um at 100 um, so the coarse solve got a bigger
   electrode and less spreading resistance. Pad by a fixed DISTANCE in mm.

Until both are fixed, "solve at h and 2h and require 5 % agreement" measures the
rasteriser's bias, not the discretisation error, and can never pass on fine features.

**The real check is two independent geometry sources at the same resolution**, not one
source at two resolutions. The shipped gerbers are that second source and they are the
manufactured copper: render them with `gerbonara` + Pillow (4x supersample, 50 %
threshold), flood-fill each layer into islands, join islands across layers at the plated
holes from the board's own Excellon file, then name each group after whichever KiCad pad
centre lands in it. Without the drill-file join every inner-layer pour reads as unnamed,
because an SMD pad only exists on F.Cu - that looks exactly like missing copper and is not.

GEM result: both rigid boards agreed with the pcbnew raster within 2 % per net per layer,
and every hop then converged within 3.6 %. Corrected values were 17-45 % HIGHER than the
biased ones - eye panel +5V went 74.5 -> 107.7 mOhm. See [[reference-gem-fd-resistance]],
[[reference-kicad-thin-copper-necks]], [[project-gem-batp-bottleneck]].
