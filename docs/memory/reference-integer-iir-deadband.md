---
name: reference-integer-iir-deadband
description: "Why `state += (x - state) >> k` silently parks short of its target, and the three other integer-DSP traps found with it"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 856dd879-5a4b-4102-aab5-c77236bdc770
  modified: 2026-08-21T13:37:58.244Z
---

The one-line integer IIR everyone writes, `state += (x - state) >> k`, **stops correcting as
soon as the error is smaller than 2^k**. It does not converge slowly — it converges to
somewhere within 2^k of the target and stays there forever.

Concretely, in GEM's audio front end: a noise-floor tracker with `k = 11` and a target of
1709 computed `1709 >> 11 == 0` and never left zero. A DC blocker with `k = 8` parked ~248
counts from the true DC, so a silent room read as loud.

**Fix:** keep the filter state in Q8 (or better) and shift a Q8 error, so the smallest
correction is 1/256 of a count instead of a whole 2^k. Outputs convert back with `>> 8`.

Three traps found alongside it, all in the same family of "looks right, tests green":

- **Onset detection written as a level test re-fires.** `env > floor + margin` is true for as
  long as a sound lasts, so it fires once per refractory period — one clap read as four. An
  onset is an **edge**: arm/disarm with hysteresis (`re-arm below floor + margin/2`).
- **Smoothing rates written per-CALL silently retime when the caller changes.** GEM's audio
  shifts were tuned as "80 ms in, 500 ms out" assuming 16 ms blocks, and `dt_ms` was only
  used for a timeout. The ESP32 mic HAL feeds 32 ms blocks, so every reaction on real
  hardware was exactly 2x slower than the host tests certified — with nothing failing.
  **Fix:** advance the filter in fixed wall-clock sub-steps (`steps = dt_ms / STEP_MS`,
  clamped), which is bit-identical at the tuned block size so existing tests stay valid.
- **A fixed-rate loop never hits a round millisecond.** At 30 fps frames land every 33 ms, so
  `if (t == 10000)` is dead code. Schedule with an edge test against the previous tick.

**Why:** all three pass unit tests and produce plausible-looking numbers. They only surface
when something downstream visibly does nothing.

**How to apply:** when reviewing fixed-point filter code, check the shift against the
expected magnitude of the error — if `error >> k` can round to zero in normal operation, the
filter has a dead zone. See [[feedback-user-tests-i-fix]] for measuring numerically rather
than eyeballing, and [[project-gem-continuous-run]] for the project this came from.
