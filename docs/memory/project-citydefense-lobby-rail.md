---
name: project-citydefense-lobby-rail
description: The v79 lobby button rail - one Config layout table driving six buttons that live in five different ScreenGuis
metadata: 
  node_type: memory
  type: project
  originSessionId: 97a9f7fc-44b2-4185-a5dd-1d8e6d3990a9
  modified: 2026-08-02T18:53:56.476Z
---

The CityDefense lobby rail is **six buttons on the LEFT edge, built by five different scripts**, plus one DAILY gift alone on the right. Its geometry lives in `Config.UI.SideRail.Layout` and is read via `Config.RailSlot(i, isMobile)`.

**Why Config owns it:** the rail is not one ScreenGui. Slot ownership is:

| slot | button | script |
|---|---|---|
| 1 | STORE (wide) | `LobbyUI.buildSideMenu` |
| 2 | QUESTS (wide) | `LobbyQuests` |
| 3 | INDEX (cell) | `LobbyUI` |
| 4 | GUIDE (cell) | `LobbyUI` |
| 5 | SPIN (cell) | `SpinWheel` |
| 6 | HELP (cell) | `LobbyTutorial` |
| 7 | COINS (bar) | `LobbyRewards` — not a button, uses the slot for coordinates only |

Before this, each script hand-copied magic numbers out of the *comments* of the others. That is how SPIN ended up parked 106px inboard of a rail whose every other element sat flush at 0. **Never hardcode a rail coordinate in a client script** — add a Layout entry and read `Config.RailSlot`.

Layout is authored unscaled in a 145-wide column, origin top-left of the group; two `shape = "big"` pills (icon left, label right) over a 2x2 grid of `shape = "cell"` squares (icon top, label bottom). Buttons anchor at (0,0) so their UIScale grows down-and-right from the slot origin.

**Two traps that cost real debugging time here:**

1. **`GuiService:GetGuiInset()` returns 0 during startup**, before the topbar initialises. Reading it once at build time put the level bar underneath Roblox's own menu/chat buttons every session. `LobbyRewards` now calls its placer again via `task.defer` and stays subscribed to `TopbarInset`.
2. **Every rail ScreenGui must set `IgnoreGuiInset = true` and `ScreenInsets = None`.** `TutorialHelp` was the one that did not, so its `0.5` was the centre of the *inset-adjusted* area and HELP rendered ~29px (half the inset) below its grid row-mate.

Also note `AbsolutePosition.Y` on an `IgnoreGuiInset` GUI reads inset-relative — subtract/add `GetGuiInset().Y` before comparing against anything, or elements that are correctly placed will look 58px wrong in Studio.

**The level bar** (v81) is a thin strip under the troop tray, spanning it exactly: `Lv. <level>  [<n> Exp ▓▓░ <need>]  <level+1>`, with "Lv." **inline** with the number — stacking it made the bar 8px taller and the dead space along its top edge read as a gap between the tray and the track even at a 3px separation. Coins are a separate full-width strip in rail slot 7. It is built by `LobbyRewards` but mirrors `LobbyLoadout.Holder`, which is `AutomaticSize.X` — so its width is only known after layout runs. `syncLevelBar()` binds to the holder's `AbsoluteSize` changes, recovers the tray's UIScale as `AbsoluteSize.Y / 62` (the tray is authored 62 tall), and lifts the tray to make room. It deliberately lives in the `LobbyRewards` ScreenGui, not the tray's, so the XP orbs and the "+N XP" pop don't have to cross the inset boundary; its position is computed from the **viewport**, never from the tray's `AbsolutePosition`, because the same function moves the tray and that read would be a frame stale.

See [[reference-roblox-studio-mcp-quirks]] and [[feedback-user-tests-i-fix]].
