---
name: feedback-economy-announce-first
description: "Owner rule after the mirror-pot incident: describe any economy/money-flow design choice in plain words and get approval BEFORE implementing"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: c0823556-e876-4a6a-9283-000d87fcb7d0
  modified: 2026-07-30T06:37:13.536Z
---

After the v64 mirror-pot incident (friendly AI spawning units paid by invisible minted money — the owner: "that breaks all code... always tell me before you fuck up the game again. this was the worst mistake you did ever"):

**Why:** the game's economy has one law — nothing spawns unless the team paid real money — and my "protect the player's wallet" interpretation silently violated it. Telling the owner after the fact (in a report) is not telling them.

**How to apply:** whenever a task involves how money is created, credited, spent, or capped in CityDefense, write the intended money flow in 2-3 plain sentences (who pays, from which account, what changes on screen) and get the owner's yes BEFORE writing code. Interpretations of ambiguous economy wording ("uses 75% of it") always go to the owner as a question, never a silent design call. Also: the owner sometimes runs their messages through an AI reformatter that can warp intent (the "route 1 only" order was such an artifact) — when an instruction contradicts an earlier standing wish, confirm which one is real. Related: [[project-citydefense-ai-economy-v64]], [[feedback-direct-action-extend-existing]].
