# Simulation — Elmer thermal and ngspice power

Both of these have produced confident, wrong numbers on this project. The traps
are listed with each one; they are not optional reading.

---

# 1. Elmer FEM — thermal

## The method that is trusted here

Model heat on the **real copper geometry**, not a slab:

| setting | value | note |
|---|---|---|
| ambient | 25 °C | 40 °C enclosed interior shifts every result **+15 °C** |
| air | still | |
| `h` (convection) | **10 W/m²K** | derived, not assumed — see below |
| emissivity | **0.70** | Kapton 0.78 hemispherical, ~25 % exposed ENIG at 0.15 |

### Where `h = 10` comes from

It is **not** a guess, and it already includes radiation. Derived:
natural convection alone is **6.02 W/m²K** (Churchill–Chu). Linearised radiation
adds **2.2–6.4**. Total **8.2–12.5**, which brackets 10.

> Do **not** add a separate radiation term on top of `h = 10`. That double-counts,
> and it was claimed once as "a free −20 °C" before being retracted.

For forced convection (a hall with people walking), blend properly:
`h = (h_nat³ + h_forced³)^⅓`. A plain forced-plate correlation **goes to zero as
velocity goes to zero** and invents an 85 °C spike below 0.3 m/s.

## Running it

```
ElmerGrid 14 2 mesh.msh -autoclean     # gmsh -> Elmer
ElmerSolver case.sif
```

Scripts: `C:\KiCadProjects\GEM_thermal_study` and `C:\temp\gem_v2`.

## Verification — both are mandatory

1. **Energy audit.** Power in must equal power out to about **98.5 %**.
2. **Two independent solvers.** Run a second, different model. On this project
   `run2.py` and `dense_thermal.py` agreed to **0.2 °C** — that agreement is what
   makes the number trustworthy, not either run alone.

## Traps

- **A phantom cold tail.** The meshed bounding box is ~9.9 % larger than the
  board. Minimum temperature was read from empty space. Mask to the real outline.
- **Mesh depth.** One layer of full-thickness hexes gives copper cells copper's
  density through the whole board — it holds ~1.64× too much heat and warms too
  slowly. **Steady-state is unaffected**; only warm-up time, and in the safe
  direction.
- **Steady state arrives in ~12 minutes.** A multi-hour session is 20–40× that,
  so the steady-state numbers *are* the long-run numbers. Nothing creeps.
- **The laminate is never the limit.** FR4 is good to ~130 °C, polyimide ~200 °C.
  Hunt the lowest-rated *component*: X5R ceramics 85 °C, and
  **ESP32-S3-WROOM-1-N16R8 is −40…+65 °C, not 85** — the octal-PSRAM parts carry
  a reduced range. **Enabling PSRAM ECC in firmware raises it to 85 °C** at a cost
  of ~0.5 MB. That is 20 °C of headroom for a config flag.

Full detail: `memory/reference-elmer-fem-traps.md`,
`memory/project-gem-thermal-ceilings.md`.

---

# 2. ngspice — power path

Driven headless through KiCad's bundled ngspice. The verified model library is
19/19 at `C:\KiCadProjects\TESTING9\spice` (`gem_models.lib`, `verify_models.py`).

## What to solve on this board

The LED is **constant current** — 5 mA per die, 15 mA per LED at full white. IR
drop does **not** change what it draws. The only question is whether VDD stays
inside the datasheet range:

> **VDD 3.5 – 5.5 V.** The rail is 5 V, so the whole drop budget is 1.5 V.

Per-eye worst case, from the firmware constants:

| | |
|---|---|
| one panel total | **1328.5 mA** |
| worst case through one shared via (2 LEDs full white) | 30.7 mA |
| added series resistance per LED from the via rework | stub ≈ 3.3 mΩ, via ≈ 0.2 mΩ |

## Traps

- **Track-graph solves lie on pours.** A graph of track segments does not model a
  plane. Use the real copper geometry.
- **Conjugate gradient stalls** on these meshes — use a direct solver.
- **A failed ngspice operating point silently becomes a transient.** Check that
  the `.op` actually converged; do not read numbers from a run that quietly
  changed analysis type.
- **Raster resistance is biased low.** `max()` coarsening and pixel-padded
  electrodes both drag R down. The gerber is the independent geometry check.

Full detail: `memory/reference-gem-spice-models.md`,
`memory/reference-gem-fd-resistance.md`,
`memory/reference-raster-resistance-bias.md`.

---

# 3. IPC-2221 — where it applies and where it does not

Use `calc_trace_width` for traces. **Do not use the trace curve for vias** — a
via is conduction-limited and the trace curve overstates its rise by ~600×.
See `memory/reference-ipc2221-not-for-vias.md`.
