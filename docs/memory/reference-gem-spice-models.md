---
name: reference-gem-spice-models
description: GEM has a working headless SPICE setup - KiCad's own ngspice.dll driven from Python - plus a verified model library at TESTING9/spice
metadata:
  type: reference
---

**No install needed.** KiCad 10 ships `ngspice.dll` (7.5 MB, `C:\Program Files\KiCad\10.0\bin`)
plus its code models in `lib/ngspice`, and it exports the full shared-library API
(`ngSpice_Init`, `ngSpice_Circ`, `ngSpice_Command`, `ngGet_Vec_Info`, ...). Drive it from
Python with ctypes - `os.add_dll_directory` on KiCad's bin first, then `ctypes.CDLL`.
Proven against a closed-form RC charge to 5.8e-7. Four analyses: op, dc, ac, tran.

**The library lives at `C:\KiCadProjects\TESTING9\spice\`:**
- `gem_models.lib` - every active part on all three boards
- `verify_models.py` - runs each model, compares to its datasheet figure. **19/19 pass.**
- `label_schematics.py` - writes Sim.Library/Sim.Name/Sim.Device/Sim.Pins onto 17 symbols

**Build models from the LCSC part, never the part NAME.** Several differ from the
name-brand original and the difference is not cosmetic:
- AO4407A `C2841482` is **UMW's**, Vgs(th) 1.8 V, 9.5 mOhm@10 V / 14.7 mOhm@4.5 V
- FS8205A `C908265` is **FUXINSEMI's at 18 mOhm@4.5 V**, not Fortune Semi's 25 mOhm.
  The thermal model's 0.047 W per FET came from the 25 mOhm figure, so it is
  conservative by ~28 %.
`get_jlcpcb_part <lcsc>` on the mixelpixx server returns Vgs(th), Rds(on), Ciss/Coss/Crss
and Qg directly - faster and more authoritative than web searching a part name.

**BUG FOUND 2026-09-20: both converter models draw ZERO input current.** The
boost and the buck each wire their sense source into a closed loop back onto
their own output node:

```
Vsense vout vo2 0
Rload  vo2 vout 1u        <- loop from vout back to vout, so I(Vsense) == 0
Bin vin gnd I = (V(vout) * I(Vsense)) / (0.955 * max(V(vin),0.5)) + 1u
```

There is no EMF in that loop, so `I(Vsense)` is always zero and the input
current collapses to the 1 uA term. **The current limit never fires either**,
since `Blim` is built on the same vector. `verify_models.py` passes it because
it only checks the output VOLTAGE, which is correct.

Fix: put the sense source in SERIES with the output port so the load current
has to flow through it -
`Rout sw vo2 30m` / `Vsense vo2 vout 0`. Corrected copy at
`C:	emp\gem_checks\gem_models_fixed.lib`. After the fix the boost solves at
16.00 W in -> 15.28 W out, exactly its 95.5%.

**Anything that used these models for POWER or efficiency was wrong.** Voltage
results are unaffected.

**Verify a converter model by its INPUT current, not only its output voltage.**

**Design constants read off the controller schematic (verified in simulation):**
- boost TPS61088: R8 47k / R9 15k -> `1.204*(1+47/15)` = **4.977 V**; C32 47 nF on SS with
  5 uA -> **11.3 ms soft start** (this is the inrush answer); R27 124k on ILIM ->
  **9.6 A** peak limit (11.9 A at the datasheet's 100 k, scaled); UVLO 2.1 V falling
- buck TLV62569: R17 453k / R18 100k -> `0.6*(1+453/100)` = **3.318 V**; EN tied to VBAT
- DW01A: over-charge 4.3 V, over-discharge 2.5 V

**What SPICE cannot do here:** thermal (that is Elmer, see [[project-gem-thermal-ceilings]])
and digital timing. **What it is FOR:** the panel jumping black->white in one frame - does
VBAT sag until the 3.3 V buck drops out and resets the ESP32. That is the mechanism behind
the 3110 mA cap in [[project-gem-thermal-ceilings]], and it was decided on paper, never
simulated. The buck model reproduces dropout (3.15 V in -> 3.12 V out), so the study is
now buildable.

**TI publishes UNENCRYPTED PSpice models for the TPS61088 and TLV62569** - worth pulling in
for ripple/EMI work. Most TI models are `$CDNENCSTART`-encrypted and ngspice cannot read
those. The Chinese parts (TP4056, IP2312U, DW01A) publish nothing, so behavioural is the
only route and that is what the library uses.

Two test-circuit mistakes to avoid repeating: a `.tran` starts from the DC operating point
with the soft-start cap ALREADY charged, so start-up needs `uic`; and the protection FETs
sit between BAT- and PACK-, so a load wired ground-to-ground carries no current and the
part looks dead.
