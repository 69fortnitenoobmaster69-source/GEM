---
name: feedback-bullets-for-order-settings
description: "For fab/order form settings, answer with plain bullet points of what to click - no artifact, no tables, no rationale essays"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 959135ee-2eb5-48a8-be0e-96cc657ce195
  modified: 2026-08-31T09:02:44.240Z
---

When the owner asks what to put into an order form (JLCPCB PCB/PCBA settings, and anything of
that shape), reply with **plain bullet points naming the setting and the value to pick**. Nothing
else by default.

**Why:** after the GEMv1 controller pass I delivered a published order-sheet artifact plus tables
plus a "things I checked that were fine" section. They said: *"For now on, all you just gotta do
is just give me bullet points when it comes to this type of stuff... Like, what buttons to
click?"* They are sitting in front of the form and want to click, not read.

**How to apply:**
- One bullet per setting: `**Field** → value`. Add a short clause only where the value is
  surprising and the number justifies it (e.g. "0.2 mm — 24 vias drill under 0.3").
- **List ONLY what changes.** Do not enumerate settings that are already correct, not even as a
  short "leave the rest" line, and do not add a "things I checked that were fine" section. They
  said: *"please do not mention anything that stays the same. your just adding things for no
  reason."* The exception is a setting that is correct here but differs from a sibling board they
  just ordered - name that one so they do not copy the wrong value across.
- Still do the full measurement work behind the scenes - the brevity is in the OUTPUT, not the
  verification. Never guess a value to keep the list short.
- No artifact, no big tables, no "things I checked that were fine" section unless asked.
- If something genuinely blocks the order (a part the chosen assembly tier cannot place), that
  gets its own bullet stated plainly - do not bury or drop it for brevity.

Applies to the remaining GEM boards (LED flex panel, battery board) and any future fab order.
Related: [[feedback-fix-dont-narrate]], [[feedback-update-in-place]].
