---
name: project-gem-15w-limit
description: The agreed 15.0 W ceiling - what sets it, the constants, and the LED/brightness rules the owner approved
metadata:
  type: project
---

Owner-agreed 2026-10-01. **The controller's ceiling is 15.0 W**, held as a LIMIT the
firmware never exceeds, not a trip threshold. Set by the eye panel reaching 70 C (the top
of the TZ-H1010's specified range), with the controller input at 3.153 V.

**IN THE CODE AND FENCED, 2026-10-02** (before that date both files still said 3110 -
the decision had reached a memo and nothing else, and every test kept passing because
nothing compared them):
`PANEL_CAP_MA = 2657` (app, shared/eyeDesign.js) and
`GEM_I_PANEL_CAP_AS_BUILT_UA = 2657000u` (firmware, lib/gem_core/gem_power_cfg.h).
**New `4-firmware/tools/check_power_constants.py`, run by build_tests.bat, fails the build
if the firmware, test_power.py and the app ever disagree again.** That fence is the real
fix; the number was only the symptom.
That is the 15.0 W ceiling LESS a **1.00 W electronics reserve** the owner agreed (they
measure 0.483 W; the spare half watt absorbs an ESP32 radio burst). Board then draws
14.63 W, eye 68.6 C.
**`GEM_VSENSE_FLOOR_MV` STAYS AT 3100** - owner decision, do not lower it.

**NEVER LEAD WITH A LAMP COUNT.** The owner corrected this twice. The budget is 1379.5 mA
of ARTWORK; every pixel the drawing asks for IS LIT and BRIGHTNESS is what adjusts. Say it
that way. The whole eye in red = 1706 lamps at 16 %; the premade green eye 1572 at 17 %;
happy 274 at 100 %. Every design spends the full budget and runs ~2.6 h, so drawing more
of the eye costs brightness, NOT run time. '275 lamps' is only the full-brightness unit of
account inside allowedBrightness() - never show it to the user as a limit.

**How it is enforced.** `led_scale_for_frame_split()` runs per frame: count the lit lamps,
return the brightness scale that lands exactly on the cap. Under `GEM_BRIGHT_POLICY_CAP`
the slider IS the cap. No artwork can exceed it.
**PER-EYE SINCE 2026-10-02.** Each eye gets half the ARTWORK budget (the quiescent floor is
not divisible) and the tighter of the two scales is applied to BOTH, so the eyes never
differ in brightness and one eye can no longer take the whole allowance while the other is
dark - that case measured 118-133 C against a 70 C part. Mono designs are unaffected: they
already spent half each. The clamp also honours the per-panel CONNECTOR limit
(`GEM_I_PANEL_CONNECTOR_UA`, JST SH 3 x 1 A derated to 2.5 A), which both host simulators
had modelled since the V6 port while the firmware did not; at today's cap the half-budget
is much tighter so it never fires.
**The gap this closed was invisible for weeks:** both sims ran the per-eye clamp and
`sim_main.c` called it "the power governor, exactly as the ESP32 build will run it". It
was not. If a sim claims parity with the firmware, check it.
**The gap:** a fixed cap holds the 70 C (temperature depends on panel current alone) but
CANNOT hold V_ctrl off 3.100 V, because V_ctrl falls with the cell at any current - at 290
lamps the board cuts at cell 3.66 V. To fix, make the cap a function of measured V_sense:
2732 mA to cell 3.80, then 2718 / 2222 / 1722 mA at 3.70 / 3.60 / 3.50. The mechanism
exists - `led_scale_for_frame()` takes cap_ua; only main.cpp passes a constant.

**The 3.100 V cutoff does NOT protect the LEDs** (owner believed it did). The LEDs run off
the boost's regulated 5 V rail, which holds 4.977 V down to cell 3.30 V - the far LED gets
4.52 V against a 3.5 V minimum, flat. 3.100 V protects the ESP32: its rail is VBAT-0.04 V,
so at the cutoff the rail is 3.063 V, 63 mV over the ESP32 minimum. **Therefore the U4 fix
(VIN to +5V) is optional while 3.100 stays** - it buys 63 mV -> 318 mV of margin, not a
rescue. See [[project-gem-full-resim-oct1]] for the measurement chain.

**F1 IS DELETED, 2026-10-02** - PCB, BOM, CPL and the FAB zip. It was the gate: at 66.3 C
its hold current derated to ~3.06 A against a 4.618 A draw, 151 %, dead on arrival.
Nothing replaced it; the loop is bounded by the pack's own 8 A protection board and the
boost's 8.00 A switch limit.

`ExpressionStudio.jsx` no longer says 366 lamps - rewritten to lead with brightness, as the
rule above requires, and it now prices BOTH eyes (`allowedBrightness(shown, shownR)`), which
matters for stereo slots where the right eye is a different drawing.

`GEM_R_PACK_RUNTIME_MOHM` **stays at 96** and the 115 figure was NOT adopted - it predates
the F1 removal. Measured 2026-10-02, the board half is pack copper 8.69 + FET bank 9.00 +
XT30 ~2 + controller VBAT copper up to 11.95 = **20-32 mOhm**, and **the cell decides the
rest and has never been bought**. Configuring LESS than the real resistance moves the error
to the unbounded side, so 96 is kept until a cell exists; the header now carries the
measured breakdown instead of the old "~60 Cu + ~30 FETs + ~6 cell" guess. The sentence
"the 5 A PPTC binds first" was deleted from that comment - there is no PPTC now.

**Both zips rebuilt and repacked in place 2026-10-02** - app `web/dist/` and firmware
`flash/` (normal + noleds), with the binaries read back to prove 2657 is present and 3110
is gone rather than trusting the build. ALL HOST TESTS PASSED, including two new
cross-checks: `check_power_constants.py` (the three files agree) and
`check_power_split.mjs` (the app promises the brightness the board delivers).

Also corrected in `gem_power_seq.h`, all four wrong and none of them a logic error:
BOOST_EN described as having no pull resistor (R36, 10k to GND); the data lines as 33R
(100R on the controller + 330R on the panel); U5 as a 74AHCT125 with four ~OE pins (it is
a 74AHCT541 with two); and black pixels as 0.549 A (that is the 1568-LED panel; this one
idles at 1.2775 A).
