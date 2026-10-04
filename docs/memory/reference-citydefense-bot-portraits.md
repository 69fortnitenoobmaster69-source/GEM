---
name: reference-citydefense-bot-portraits
description: "Why bot avatars can't be thumbnailed, and the v126 viewport-bust pipeline that renders them"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 97a9f7fc-44b2-4185-a5dd-1d8e6d3990a9
  modified: 2026-08-09T03:52:05.459Z
---

A CityDefense bot's look is a **runtime-composed HumanoidDescription** (bundle body via
`GetHumanoidDescriptionFromOutfitId`, then overwritten with random catalog Shirt/Pants/
HairAccessory + randomised scales and skin tones). Three facts that cost two wrong guesses:

1. **No `rbxthumb` type can render it.** Every type keys off an id that already exists on
   Roblox's servers (userId, bundleId, outfitId). A look invented at runtime has none.
   `BundleThumbnail` shows only the bare body package — no hair, shirt or accessories —
   which is why bots read as "default no-Robux avatars". `AvatarCreationService:PromptCreateAvatarAsync`
   is the only API that mints a real bundle id, and it charges Robux + needs an ID-verified
   Premium creator token + a real Player. Unusable for NPCs.
2. **`CreateHumanoidModelFromDescriptionAsync` does NOT place accessory handles** for a model
   that never enters Workspace. The `AccessoryWeld` exists but is never applied because nothing
   steps the joint solver. Measured Handle→Head: hair **1.59**, hat **7.38**, face item **13.17**
   studs. A manual attachment-pair resolve pass fixes it (→ 0.20 / 0.83 / 0.71). Skipping it
   renders bald heads with hats floating off-screen. These rigs contain **zero Motor6D**
   (AnimationConstraint/BallSocketConstraint instead) — a Motor6D relaxation pass is a silent no-op.
3. **Frame the camera per-rig off `HatAttachment`→`NeckRigAttachment`**, never `Head.Size.Y`
   (1.20–2.04 across bundles), `GetBoundingBox` or `HipHeight`. Both attachments scale exactly
   `0.6 × HeadScale`. With `H_F=0.52, V_F=0.52, FOV=16` vertical the head lands at
   0.2600/0.5200/0.7800/0.5000 of a square box — matching the players' `type=Avatar` 420×420
   render cropped to `(145,40)/(130,130)`.

**Posing a bot needs RigAttachments, not Motor6D.** Live census of a bot rig: `AnimationConstraint 15`,
`BallSocketConstraint 14`, `NoCollisionConstraint 19`, **`Motor6D 0`**, `Attachment 56` (30 named
`*RigAttachment`). Any code that poses by iterating `Motor6D` silently does NOTHING on a bot — that is
why `VictoryScreen` posed the whole team in the default A-pose. Drive the R15 chain off the
RigAttachment pairs instead; a pair carries exactly the C0/C1 a Motor6D would:
`child.CFrame = parent.CFrame * parentAtt.CFrame * pose * childAtt.CFrame:Inverse()`, walked
root-outward. Real player Characters DO have Motor6D, so keep both paths. And because every part is
anchored, welds will not drag accessories along — re-seat each Handle from its attachment pair after
posing or the hair and hats stay behind.

**Clothing needs a Humanoid.** `Shirt`/`Pants` composite onto a rig ONLY while they are siblings of a
`Humanoid` — destroying it strips a rig back to a bare body (hair and hats survive, since accessories
are welded MeshParts rather than clothing textures). `VictoryScreen.prepClone` did exactly that and
posed every winner naked; the fix is to KEEP the Humanoid and neuter it (`EvaluateStateMachine=false`,
drop the Animator). Inside a `ViewportFrame` a `WorldModel` is required on top of that.

**v126 pipeline:** `BotService.PrepareMatch` → `BotPortrait.Publish` composes + trims a 61-instance
bust into `ReplicatedStorage.BotPortraits/<userId>` during the map-vote headroom (~85–200ms each);
`VsScreen` clones it into a `ViewportFrame` (+`WorldModel`, required or the Shirt never composites).
Kill switch: `Config.Bots.Portraits.Enabled`. Ladder: bust → bundle thumbnail → flat plate.

Also removed here: `faceId = math.random(1, 2000000000)` fed into `rbxthumb AvatarHeadShot`, which
rendered a **random real stranger's face** for bots. See [[project-citydefense-npc-bots]].
