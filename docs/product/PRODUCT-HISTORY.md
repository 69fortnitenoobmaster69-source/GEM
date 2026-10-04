# Product history

**This file is history only.** It records where the idea came from, what it is
meant to achieve, and how it was presented — not how the product works.

> **This is NOT the product specification.**
> The fab files are the product. Anything here that looks like a number — LED
> counts, pitch, cost, part choices — describes an **earlier prototype** and is
> almost certainly out of date. For what the product actually is, read
> `docs/system/` and `deliverables/`.

---

## The problem it exists to solve

**3 August 2025, Shanghai Disneyland.** A performer in a bear costume collapsed
from heat exhaustion. The park required performers to keep the head on at all
times; the head's own insulation did the rest.

That is not an isolated event. Mascot and cosplay heads are built from
**Styrofoam and EVA** because those are cheap, light and moisture-resistant —
properties that serve the manufacturer's cost and the costume's lifespan, not the
person inside. The same properties trap heat.

What wearers report:

- heatstroke, dizziness, nausea, vomiting
- throbbing headaches, cramps, no ability to sweat effectively
- **vision reduced to roughly 30 degrees** — forward only, not up, down, left or
  right
- neck strain from heads weighing 6–15 lb

The vision problem compounds the heat problem. Many performers see through the
forehead, the gap between the eyes, or the mouth — because the eye sockets are
occupied by bulky animatronic hardware.

**The founding judgement:** for minimum wage, that amount of heat and that little
vision is not worth it.

---

## The idea

If the head's material cannot change — and commercially it will not — then
change the part that blocks the eyes.

A **flat, semi-transparent LED display** that sits in the eye sockets. It is not
truly transparent. It uses the same optical trick as the perforated vinyl film
used on vehicle and shop windows: a field of holes you can see through, with the
LEDs living between the holes. From outside you see animated eyes; from inside
you see out, and air moves through.

What that buys:

- **vision through the eye sockets**, where 95 % of wearers expect to see from
- **airflow** where there was a solid block
- the weight and bulk of 3D animatronic eye mechanisms removed
- it **retrofits** — it attaches to a head that already exists, leaving the
  outer shell, fur and padding untouched

---

## Who it is for

Research and in-person surveys at the **Megaplex convention, 30 August 2025**
pointed at a market growing quickly and led by Gen Z:

- fursuit enthusiasts — the most engaged and the most willing to pay
- EDM performers
- anime and fantasy cosplayers
- professional mascot and theme-park performers

The consistent theme was **expression**. People wanted to show happy, sad and
angry on their own face-that-is-not-a-face. Animated eyes were seen as the
natural way to do it.

Two specific requests came out of those conversations:

- forward-facing light, to reduce eye strain
- a **DIY kit that snaps into an existing head** — people did not want to rebuild
  a head they already owned

---

## Competition, as understood at the time

Transparent LED film exists, but it is made for **shop-window advertising**:
larger, coarser pitch, and not built to be worn or to protect an eye.

Animated LED eyes exist, but without transparency — which forces the wearer back
to seeing through the mouth or forehead, the exact problem being solved.

Custom animatronic heads exist at around **$4000**.

Named at the time: XLED, LEDLightsWorld, Nova Vision, SRYLED, ClearLED, NexNovo,
Lunris. Similar in one dimension each, none in use, size and comparability
together.

---

## The science-fair iteration — "Phantom Eyes"

Presented by **Libano, Julian and Joseph**, Florida, Grade 12. Patent pending.

> **Historical record only. Every number below has since changed.**

That prototype was a 3.5 in² flexible PCB carrying **784 LEDs** of 1 mm² on a
**2.5 mm pitch**, GPIO-compatible so it could be driven from an Arduino or
Raspberry Pi, with a diffuser film over it to stop the LEDs reading as a dot
grid. Panels quoted around **$42**, PCBs **$12 for 5**, roughly **$45** to
manufacture, about **$90–100** all in.

Transparency was targeted at the community's **60/40** expectation — 40 %
open — which is what set the pitch.

### What went wrong, and what it taught

| problem | resolution |
|---|---|
| a NovaStar receiver card was bought that could not speak the required Colorlight LEDCAT UDP protocol | replaced with an Electrodragon Interstate 75, which speaks Colorlight natively and acts as both receiver and driver |
| nothing suitable existed off the shelf — everything was too big or too expensive | build the panel |
| the 4-pin 0.6 × 0.3 mm APA-104-1010 needed 4 traces across 2 layers, causing DRC violations and shorts | split to 0.2 mm traces, 0.1 mm stencil, specific solder paste, 0.25 % outside-LED clearance |
| the Raspberry Pi was too large and too power-hungry, cutting runtime | moved to a XIAO board; later, tone-driven expression instead of cameras |

The decision to drive expression from **sound rather than cameras** came from
here: it saved space, power and complexity at once.

---

## What it is meant to achieve

1. **Stop people collapsing.** Air and heat out of the eye sockets.
2. **Give the vision back.** See through the eyes, like a person.
3. **Make it retrofit.** Work with heads people already own.
4. **Keep it affordable.** Hundreds, against $4000 custom heads.
5. **Let people express themselves.** The feature the community actually asked
   for.

The stated funding model is to sell into the niche — EDM, furry and cosplay
communities who will pay a premium — in order to reach the low-paid performers
who need it most.

---

## Where the history ends

Everything above is **origin and intent**. The product that followed is a
different and much larger machine: two panels of **1825 LEDs each on a 1.69 mm
pitch**, an ESP32-S3 controller, a dedicated battery board, a phone app and
firmware with its own power governor.

For that, read:

| | |
|---|---|
| how the whole system fits together | `docs/system/SYSTEM-OVERVIEW.md` |
| the eye panels | `docs/system/LED-PANEL.md` |
| the controller | `docs/system/CONTROLLER-BOARD.md` |
| the battery board | `docs/system/BATTERY-BOARD.md` |
| the firmware | `docs/system/FIRMWARE.md` |
| the app | `docs/system/APP.md` |
| **the actual files that get manufactured** | **`deliverables/`** |
