---
name: feedback-update-in-place
description: "Update the delivered file in place - never hand back new/extra files, and never scatter working files on the Desktop"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 959135ee-2eb5-48a8-be0e-96cc657ce195
  modified: 2026-08-31T04:25:56.546Z
---

When the owner says "update the ZIP" (or any delivered artifact), **overwrite that exact
file at that exact path**. Do not produce a differently-named copy, and do not leave
renders, exports, backups or `*_BACKUP.zip` siblings next to it.

**Why:** on the GEM cases they ended up with several near-identical archives and said
*"I don't even know whether the correct files anymore because I have tried so many of
them... I can't keep track anymore."* They then deleted the whole `Desktop\GEM-case`
working folder themselves. Extra files are not a safety net to them - they are the
problem, because every one of them is a candidate for "which is the real one?"

**How to apply:**
- Exactly one file changes on their disk: the one they named. Everything else -
  intermediate STL/3MF exports, f3d snapshots, renders, verification images - goes in the
  session scratchpad, never Desktop/Downloads.
- Keep a pre-change backup only in the scratchpad, and say in one line that it is there.
  Do not put a `.bak` beside the real file.
- Never let the delivered file go stale: if a fix lands after packing, **re-pack before
  replying**. Their zip sat a full revision behind once, which is what triggered this.
- Verify by reading back out of the delivered file itself (hash the entries, measure the
  packed mesh), not from the loose exports.
- Note that scratchpad files can vanish between sessions - if a source genuinely must
  survive, ask where they want it rather than picking a spot on their Desktop.

Related: [[feedback-fix-dont-narrate]], [[project-gem-enclosures]].
