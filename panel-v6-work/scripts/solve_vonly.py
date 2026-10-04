"""THE SHARED-VIA SOLUTION.

1750 shared vias at same-net pad-pair midpoints serve 2959 of the 3650 power
pads. The remaining 691 get their own via. Every via is checked against the
board AND against every other via placed, so there is no optimism left in it.

Output: solution_shared.json - the complete relocation plan.
"""
import os
import sys
import json
import math
import collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_argv = list(sys.argv)
_DIA = float(_argv[1]) if len(_argv) > 1 else 0.35
_DRL = float(_argv[2]) if len(_argv) > 2 else 0.15
_STUB = float(_argv[3]) if len(_argv) > 3 else 0.15
sys.argv = ["x", str(_STUB)]
exec(open(os.path.join(HERE, "pattern_search.py"), encoding="utf8")
     .read().split("# ---- candidate offsets")[0])
VIA_DIA, VIA_DRL = _DIA, _DRL      # override after the exec
print("VIA GEOMETRY UNDER TEST: %.3f dia / %.3f drill, stub %.2f"
      % (VIA_DIA, VIA_DRL, TRK))

VV_DIFF = VIA_DIA + CLR_P      # different-net via<->via
VV_HOLE = VIA_DRL + H2H        # hole-to-hole, always

powpads = []
for li, (fx, fy, rot, ps) in enumerate(leds):
    for p in ps:
        if p[5] in ("VDD", "GND"):
            powpads.append({"x": p[0], "y": p[1], "net": p[4], "pin": p[5],
                            "led": (fx, fy), "li": li})
print("power pads: %d" % len(powpads))

g = collections.defaultdict(list)
for i, q in enumerate(powpads):
    g[(int(q["x"] // 1.0), int(q["y"] // 1.0))].append(i)

# --- greedy maximum matching of same-net pad pairs ---
cand = []
for i, a in enumerate(powpads):
    gx, gy = int(a["x"] // 1.0), int(a["y"] // 1.0)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for j in g.get((gx + dx, gy + dy), ()):
                if j <= i:
                    continue
                b = powpads[j]
                if b["net"] != a["net"] or b["li"] == a["li"]:
                    continue
                d = math.hypot(a["x"] - b["x"], a["y"] - b["y"])
                if d < 1.35:
                    cand.append((d, i, j))
# PREFER VERTICAL pairs: same count, far more regular pattern (owner's call).
# A pad consumed by a sideways pair can orphan the one above it.
def _kind(i, j):
    if abs(powpads[i]["x"] - powpads[j]["x"]) < 1e-6:
        return 0            # vertical  -> first choice
    if abs(powpads[i]["y"] - powpads[j]["y"]) < 1e-6:
        return 2            # horizontal -> last
    return 1                # diagonal
# STRICT: vertical pairs only. The 34 horizontal shares broke the pattern
# (owner spotted them); those pads become singles instead.
cand = [t for t in cand if _kind(t[1], t[2]) == 0]
cand.sort(key=lambda t: t[0])
used = set()
matched = []
for d, i, j in cand:
    if i in used or j in used:
        continue
    used.add(i)
    used.add(j)
    matched.append((i, j, d))
import collections as _c
print("matching direction mix:",
      dict(_c.Counter({0:"vertical",1:"diagonal",2:"horizontal"}[_kind(i, j)]
                      for i, j, _ in matched)))
print("matched pairs: %d  (covers %d pads)" % (len(matched), 2 * len(matched)))
singles = [i for i in range(len(powpads)) if i not in used]
print("unmatched pads needing their own via: %d" % len(singles))

placed = []          # (x, y, net)
pg = collections.defaultdict(list)


def via_clear_of_placed(x, y, net):
    gx, gy = int(x // CELL), int(y // CELL)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for k in pg.get((gx + dx, gy + dy), ()):
                px, py, pnet = placed[k]
                d = math.hypot(x - px, y - py)
                lim = VV_HOLE if pnet == net else max(VV_DIFF, VV_HOLE)
                if d < lim:
                    return False
    return True


def commit(x, y, net):
    placed.append((x, y, net))
    pg[(int(x // CELL), int(y // CELL))].append(len(placed) - 1)


SOL = []
FAIL = []

# --- 1. the shared vias ---
nshared = 0
for (i, j, d) in matched:
    a, b = powpads[i], powpads[j]
    mx, my = (a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2
    ka = (round(a["x"], 4), round(a["y"], 4))
    kb = (round(b["x"], 4), round(b["y"], 4))
    if (via_clear_of_placed(mx, my, a["net"])
            and via_ok(mx, my, ka, a["net"]) and via_ok(mx, my, kb, b["net"])
            and stub_ok(a["x"], a["y"], mx, my, a["net"], ka)
            and stub_ok(b["x"], b["y"], mx, my, b["net"], kb)):
        commit(mx, my, a["net"])
        nshared += 1
        SOL.append({"via": [round(mx, 6), round(my, 6)], "net": a["net"],
                    "shared": True,
                    "pads": [[round(a["x"], 6), round(a["y"], 6)],
                             [round(b["x"], 6), round(b["y"], 6)]],
                    "pins": [a["pin"], b["pin"]],
                    "leds": [list(a["led"]), list(b["led"])]})
    else:
        singles.extend([i, j])
print("shared vias placed: %d" % nshared)
print("pads pushed back to singles: %d" % (len(singles),))

# --- 2. individual vias for whatever is left ---
RES = 0.04
REACH = 1.00
offs = np.arange(-REACH, REACH + 1e-9, RES)
GX, GY = np.meshgrid(offs, offs)
GX = GX.ravel()
GY = GY.ravel()
order = np.argsort(np.hypot(GX, GY))
GX, GY = GX[order], GY[order]

nsingle = 0
for i in singles:
    a = powpads[i]
    ka = (round(a["x"], 4), round(a["y"], 4))
    done = False
    for dx, dy in zip(GX, GY):
        r = math.hypot(dx, dy)
        if r < VIA_DIA / 2 + MASK_WEB:
            continue
        vx, vy = a["x"] + dx, a["y"] + dy
        if not via_clear_of_placed(vx, vy, a["net"]):
            continue
        if not via_ok(vx, vy, ka, a["net"]):
            continue
        if not stub_ok(a["x"], a["y"], vx, vy, a["net"], ka):
            continue
        commit(vx, vy, a["net"])
        nsingle += 1
        SOL.append({"via": [round(vx, 6), round(vy, 6)], "net": a["net"],
                    "shared": False,
                    "pads": [[round(a["x"], 6), round(a["y"], 6)]],
                    "pins": [a["pin"]], "leds": [list(a["led"])]})
        done = True
        break
    if not done:
        FAIL.append({"pad": [round(a["x"], 6), round(a["y"], 6)],
                     "net": a["net"], "pin": a["pin"], "led": list(a["led"])})

print("individual vias placed: %d" % nsingle)
print("power pads with NO solution: %d" % len(FAIL))

served = sum(len(r["pads"]) for r in SOL)
cells = collections.defaultdict(int)
for r in SOL:
    for L in r["leds"]:
        cells[tuple(L)] += 1
full_cells = sum(1 for k in cells if cells[k] == 2)

print()
print("=" * 64)
print("power pads served        : %d / %d  (%.2f %%)" % (served, len(powpads),
                                                         100.0 * served / len(powpads)))
print("LEDs with BOTH pads done : %d / %d  (%.2f %%)" % (full_cells, len(leds),
                                                         100.0 * full_cells / len(leds)))
print("total vias              : %d   (board has 3664 today)" % len(placed))
print("  shared (2 pads each)  : %d" % nshared)
print("  individual            : %d" % nsingle)
print("=" * 64)

json.dump({"stub": TRK, "via_dia": VIA_DIA, "via_drill": VIA_DRL,
           "solved": SOL, "failed": FAIL},
          open(os.path.join(HERE, "solution_vonly_%g_%g.json" % (VIA_DIA, VIA_DRL)), "w"), indent=0)
print("wrote solution_shared_%g_%g.json" % (VIA_DIA, VIA_DRL))
