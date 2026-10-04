---
name: reference-citydefense-figma-boards
description: "The two live CityDefense FigJam boards (AI economy rules, analytics build map) and how to update them in place"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 97a9f7fc-44b2-4185-a5dd-1d8e6d3990a9
  modified: 2026-08-02T02:44:55.281Z
---

Two FigJam boards hold the CityDefense design maps. **Both are living documents — update the existing board, never spin up a new one for the same topic.**

**1. AI economy + match rules** — `https://www.figma.com/board/IAgz0Dvs4ahkzO9tEy3RIZ`
Latest frame: "CityDefense AI rules - v76n (income cap + hoard drain)". Covers seats/bots, flat income + the 8-minute ramp cap, the leaver penalty, AIShare with the 75% cap, the three-band late game (normal / Stage 1 heavy upgrade / Stage 2 massive swarm), the three AI actions, and the 44%-strength-at-full-price rule. Superseded frames from earlier sessions are still in the file; the newest one wins.

**2. Ads & analytics build map** — `https://www.figma.com/board/XDHasBHpOEpDX5jdXDxaq5`
Two frames: "Analytics Build Map (the 7 gaps + dev panel)" and "Heat Map Viewer (GUI spec)". Derived from `CityDefense_Ads_Analytics_Manual.pdf` (in Downloads) plus a 7-agent research pass. Contains the corrections to that manual — the 400k/week estimate is 3-12x too low, LaunchData is 200 BYTES decoded and user-forgeable, progression events render in no Roblox chart, the undocumented 8,000 custom-field-combination ceiling.

**How to update:** `generate_diagram` with `fileKey` set to the board id **adds a frame to that file**; omitting `fileKey` mints a brand new board. Always pass the fileKey for these two.

**Access caveat:** the tool creates boards under its own Figma account, and the owner has hit "request access" on board 2. I cannot grant permissions. When that happens, ship a standalone copy instead — `C:\Users\Libano Perez Nicolas\Downloads\CityDefense_Analytics_Build_Map.html` is the pattern: mermaid via CDN for the diagram plus the full content written out below it, so it reads fine offline.

**The owner's own framing, worth respecting:** "the map is just the programming in map format to make things look simple." It is a readable view of the code, not a separate artifact — so it only earns its keep while it matches what is actually built. See [[project-citydefense-ai-economy-v64]].
