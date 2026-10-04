---
name: reference-roblox-emote-playback
description: "Why UGC emotes can't be played in-experience, and how CityDefense animates anchored no-Motor6D rigs in a ViewportFrame"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 97a9f7fc-44b2-4185-a5dd-1d8e6d3990a9
  modified: 2026-08-09T21:08:46.731Z
---

**An experience may only play animations authored by Roblox or by the place owner.** Not *owned* —
**authored**. Buying a UGC emote does not help. Verified live by resolving catalog `EmoteAnimation`
ids down to the `Animation` asset they wrap and checking that asset's creator:

```
Point2      catalog=3576823880        anim=10714395441      madeBy=Roblox          OK
Godlike     catalog=3823158750        anim=10714347256      madeBy=Roblox          OK
griddy      catalog=129149402922241   anim=121966805049108  madeBy=whosdatfox      BLOCKED
Take the L  catalog=122624487269599   anim=96799166513367   madeBy=钱m3 Studio's   BLOCKED
```

So **every genuinely toxic emote (Griddy, Take the L, Evil Laugh) is off the table** — they are all
third-party UGC. The lawful alternatives are the ~80 Roblox-authored emotes, or custom animations
authored in Studio and published under the group.

**Roblox-authored emotes are FREE to us regardless of shop price.** The price gates a *player wearing
it on their avatar*; animating a rig inside our own experience needs no purchase and no ownership.
`Godlike` (R$80) costs us exactly what `Shrug` (R$0) does. Resolve a catalog id to its real animation
id once with `InsertService:LoadAsset` and bake the number into Config — do not resolve at runtime.

**Test with `GetKeyframeSequenceAsync`, not `GetProductInfo`.** That call is what actually consumes
the id and it *rejects* container ids (the Ninja package trap). All 16 baked ids were checked through
it for keyframe count, duration, and that they pose all 15 joints of `R15_CHAIN`.

**Playing an animation on the victory-screen rigs: only ONE mechanism works.**
An `Animator` will not do it — measured: every part is `Anchored`, the Animator is deliberately
destroyed in `prepClone`, there is no `WorldModel`, `AnimationConstraint` is *force-based*
(MaxForce/MaxTorque) so it needs a physics solver a ViewportFrame does not run, and
**`Animator:StepAnimation` does not exist** in this API surface.

What works is sampling the clip by hand: keep every keyframe from
`KeyframeSequenceProvider:GetKeyframeSequenceAsync`, `CFrame:Lerp` the two bracketing poses, and feed
the result to the existing `applyPose` — which already drives both rig kinds (Motor6D for real
players, `R15_CHAIN` RigAttachments for bots, which carry **zero Motor6D**). Verified on live bot rigs
with `Motor6D=0`: 116.8° of peak arm rotation. Two gotchas: `Pose` names match `R15_CHAIN` 1:1 so no
remapping is needed, `HumanoidRootPart`'s pose has `Weight 0` so root motion is inert (rigs animate in
place), and the head look-at **must** run inside the per-frame loop because `applyPose` overwrites
`Head.CFrame` every frame. Run it at ~30 Hz on `Heartbeat`; source clips are ~24 fps so
`RenderStepped` is wasted work. See [[project-citydefense-bot-portraits]].
