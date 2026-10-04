---
name: reference-gem-fd-resistance
description: "How to measure real board resistance on GEM: track-graph methods lie on poured nets, CG never converges, ngspice needs .end and a transient - the four traps and the working recipe"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 1fb3d946-566d-441a-adc4-5213159b4d46
  modified: 2026-09-21T12:46:55.056Z
---

Four traps hit in one session (2026-09-21) measuring copper across all three GEM boards.
Every one produced a confident wrong number.

1. **A track-graph solve ignores pours.** `rail_R.py`/`measure_all.py` build nodes from
   TRACK ENDPOINTS and then short zone cells to those nodes - so a pad that reaches the
   board only through a pour has no node in the pour and the current is forced down
   whatever thin stub it has. GEMPack1 BATP came out **145 mOhm** that way vs **34.5** from
   the field solve. Those scripts are fine on the controller (routed nets), wrong on the
   battery board (poured nets). Use `resolve.Solver` on a raster instead.

2. **CG does not converge on a million-node pour.** `resolve.resistance()` called
   `cg(rtol=1e-10, maxiter=20000)` and a 615k-node GND pour ran past 300 s with nothing.
   Patched to **spsolve (sparse LU) first**, Jacobi-preconditioned CG only as a fallback:
   the same net then solves in seconds. On a 2-D grid Laplacian LU is the right tool.

3. **A point-to-point resistance is the wrong question for a panel.** 1825 LEDs each draw
   their own share, so J1 -> farthest LED reads 56.3 mOhm while the real worst-LED drop is
   **5.6 mV on +5V** at 1.555 A. Inject at every load pad and sink at the connector
   (`panel_drop.py`), then read the worst node. Sign trap: with current injected AT the
   loads, the worst LED is the one with the LARGEST positive (v_led - v_feed), not the
   smallest. Panel GND is 14x worse than +5V (80.8 mV vs 5.6) - still fine at 5 V.

4. **A connector pin can be several pads.** GEMPack1 J3 has TWO pads named "1". A
   `{ref.pad: pad}` dict silently keeps one and overstates R. Gather all matches and use
   them as one terminal (`fd_measure.py` supports `Q1.3+Q2.3+Q3.3+Q4.3`).

5. **A plated through-hole PAD is not a via, and `resolve.py` only models vias.** Built
   from `GetClass()=='PCB_VIA'`, `vias.json` misses every THT pad, so an XT30's 1.9 mm pad
   has its top and bottom copper SEPARATE in the model. That invented 25 of a claimed
   34.5 mOhm. `fd_pads.py` now appends every multi-layer drilled pad to vias.json.

6. **`Solver.node()` probes +-4 px at the pad centre - which on a drilled pad is the HOLE.**
   Use the pad's real size (`term_nodes()`), and prefer the annulus for a THT pad.

7. **Never apply the IPC-2221 trace curve to a via or barrel** - `bottleneck_ml.py` reports
   a via's DRILL as its "width", so a board full of 0.30 mm vias reads as a 0.30 mm neck.
   See [[reference-ipc2221-not-for-vias]].

**The check that would have caught 5-7 in one minute:** probe the pour a millimetre from the
terminal. If R(source -> pour beside the pad) is 8.9 mOhm and R(source -> the pad) is
25.9 mOhm, the last millimetre is not 17 mOhm of copper - the model is wrong.

**ngspice, driven by ctypes:**
- The netlist array MUST end with `.end` or you get "Error: .end statement is missing" and
  then "there aren't any circuits loaded" - and `one()` returns None for every node, which
  reads exactly like non-convergence. Also call `remcirc` before each load.
- **A DC `op` that fails falls back to a "transient op" WITHOUT SAYING SO in the result.**
  Four parallel DW01A_PROT switches killed the op; the fallback left the TPS61088's 47 nF
  soft-start node at 1 mV, so the boost output read **-0.09 V** and the whole chain looked
  dead. Fix: run an explicit `tran 50u 80m` (past the 11.3 ms soft-start) and CHECK IT
  SETTLED - 40/80/160 ms gave v5 = 4.8822 identically.
- Ground the deck at the node everything downstream references. Making the CELL negative
  node 0 while also tying the pack output negative to 0 shorts the whole return path.

**Validation before trusting any of it:** the FD solver was run on the controller's five
already-known nets and agreed within 5% (VBAT 9.13 vs 9.22, LX 1.87 vs 1.59, SW_J3 10.22
vs 10.77, SW_J4 20.29 vs 20.11 mOhm). Do that first, every time.

Related: [[project-gem-batp-bottleneck]], [[reference-kicad-thin-copper-necks]],
[[reference-gem-spice-models]], [[reference-elmer-fem-traps]]
