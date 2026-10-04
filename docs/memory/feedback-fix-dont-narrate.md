---
name: feedback-fix-dont-narrate
description: "Do not narrate problem-then-fix cycles; if it is fixable, fix it and report only the result"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 856dd879-5a4b-4102-aab5-c77236bdc770
  modified: 2026-08-28T18:10:23.859Z
---

The owner pushed back hard on a pattern: I kept announcing "I found a problem", then a
message later "I fixed it", repeatedly, through one task. Their words: *"When you tell me
there's a problem and then you tell me you fixed it... what's the point of it? Don't even
tell me."*

**Why:** they only need the outcome. A running commentary makes them read a story to get
to the ending, and it is worse when I also flip-flop mid-investigation (during the GEM
STEP work I twice reported a defect and then retracted it, because my own measurement
method was wrong). Each intermediate claim cost them attention and turned out not to be
the answer.

**How to apply:** if it is inside my scope and I can fix it, fix it and report the
finished result once. Do the investigation silently - including the wrong turns.

Still surface, because these are the owner's call and not mine:
- things I cannot do myself (e.g. choosing 2 oz copper on the JLCPCB order form)
- anything that changes their design (substituting a part, moving a connector, editing a
  footprint)
- genuine uncertainty where guessing is worse than asking

This sharpens [[feedback-direct-action-extend-existing]] (act directly) and pairs with
[[feedback-user-tests-i-fix]]. Related: [[feedback-economy-announce-first]] is the
exception where announcing FIRST is required - money-flow changes.

**Extension (2026-09-09), audit results:** the same rule applies to reporting a CLEAN
result. After a connectivity audit came back good I wrote several paragraphs restating
each thing that was fine, plus two "still open" items. Their words: *"if you have nothing
to say and everything's fine, just say it's fine. But don't add extra comments up about
stuff that's fine."* One of the two open items was something they already knew (use a
nylon screw near the antenna) - telling them was, in their words, a dumb question.

**How to apply:** when a check passes, say it passed and stop. Do not walk through the
sub-checks that passed, do not list what was verified, and do not append advisories they
already know. Raise something only if it is a real finding, is news to them, and needs a
decision. If a point IS worth raising, state it so it stands on its own - the FFC/cable
note was raised in a form they could not act on and had to ask what it meant.
