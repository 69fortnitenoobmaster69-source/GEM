---
name: feedback-dont-stop-and-ask
description: "Don't break long work into check-in chunks — run the whole job, decide the small stuff yourself"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 856dd879-5a4b-4102-aab5-c77236bdc770
  modified: 2026-08-13T12:13:48.547Z
---

The user does not want to babysit. Stated directly: *"I need you to stop stopping... you can do this on your own. You've ran programs for over an hour to almost two hours. I don't need you to do five minute little decisions."*

**Why:** they hand over a large objective (e.g. "do the rev 3 with the synchronous boost") and expect it delivered, not sliced into progress reports that each end in a question. Pausing to confirm routine engineering choices — a resistor value, which free GPIO to use, whether to keep a snubber — reads as stalling, not diligence.

**How to apply:**
- Run the entire job end to end. Multi-hour tool sequences are fine and expected.
- Decide ordinary technical calls yourself and state what you chose in the final write-up.
- Only stop for genuinely irreversible or scope-changing forks — a missing hardware requirement that changes what the board *is* (the microphone), money, or destructive actions. The rev-3 scope question was worth asking; "which inductor" was not.
- Verification still applies in full — see [[reference-kicad-silent-defects]]. Working without interruption is not permission to skip measuring.
- Report once, at the end, with what changed and what was verified.

Related: [[feedback-direct-action-extend-existing]], [[feedback-user-tests-i-fix]].
