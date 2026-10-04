"""List EVERY obstacle that blocks a shared via at a pair midpoint.

The cap sweep scored 0 everywhere, so the cap is not the only constraint. This
enumerates all of them with required vs actual, instead of stopping at the first.
"""
import os
import sys
import math
import collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["x", "0.15"]
exec(open(os.path.join(HERE, "pattern_search.py"), encoding="utf8")
     .read().split("# ---- candidate offsets")[0])

powpads = []
for (fx, fy, rot, ps) in leds:
    for p in ps:
        if p[5] in ("VDD", "GND"):
            powpads.append((p[0], p[1], p[4], p[5], fx, fy, rot))
g = collections.defaultdict(list)
for i, q in enumerate(powpads):
    g[(int(q[0] // 1.0), int(q[1] // 1.0))].append(i)
pairs = []
for i, (x, y, net, pin, lx, ly, rot) in enumerate(powpads):
    gx, gy = int(x // 1.0), int(y // 1.0)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for j in g.get((gx + dx, gy + dy), ()):
                if j <= i:
                    continue
                q = powpads[j]
                if q[2] != net or (q[4], q[5]) == (lx, ly):
                    continue
                if math.hypot(x - q[0], y - q[1]) < 1.35:
                    pairs.append((i, j))

cap_pads = set()
for (cx, cy, crot, cps) in caps:
    for p in cps:
        cap_pads.add((round(p[0], 4), round(p[1], 4)))

print("pairs: %d\n" % len(pairs))

blame = collections.Counter()
worst = collections.defaultdict(list)

for n, (i, j) in enumerate(pairs):
    p1, p2 = powpads[i], powpads[j]
    mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
    net = p1[2]
    own = {(round(p1[0], 4), round(p1[1], 4)), (round(p2[0], 4), round(p2[1], 4))}
    hits = []
    for k in nearby(BP, mx, my, 2):
        px, py, w, h = PA[k]
        key = (round(px, 4), round(py, 4))
        dx = max(abs(mx - px) - w / 2, 0.0)
        dy = max(abs(my - py) - h / 2, 0.0)
        d = math.hypot(dx, dy)
        if key in own:
            need = MASK_WEB
            tag = "own pad"
        else:
            need = VIA_DIA / 2 + (CLR_D if is_data(PN[k]) else CLR_P)
            tag = ("CAP pad" if key in cap_pads else "LED pad") + " net=%s" % PN[k]
        if d < need:
            hits.append((need - d, tag, d, need))
    for k in nearby(BS_, mx, my, 2):
        x1, y1, x2, y2, w = SA[k]
        ddx, ddy = x2 - x1, y2 - y1
        L2 = ddx * ddx + ddy * ddy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((mx - x1) * ddx + (my - y1) * ddy) / L2))
        d = math.hypot(mx - (x1 + t * ddx), my - (y1 + t * ddy))
        need = VIA_DIA / 2 + w / 2 + (CLR_D if is_data(SN[k]) else CLR_P)
        if d < need:
            hits.append((need - d, "TRACE net=%s w=%.2f" % (SN[k], w), d, need))
    for k in nearby(BC, mx, my, 2):
        cx, cy, r = CA[k]
        d = math.hypot(mx - cx, my - cy) - r
        need = VIA_DIA / 2 + EDGE
        if d < need:
            hits.append((need - d, "OPENING", d, need))
    if not hits:
        blame["(no blocker - via itself is fine)"] += 1
        continue
    hits.sort(reverse=True)
    for sh, tag, d, need in hits:
        blame[tag.split(" net=")[0]] += 1
    if n < 3:
        print("midpoint (%.3f, %.3f) net=%s  -- %d blockers" % (mx, my, net, len(hits)))
        for sh, tag, d, need in hits:
            print("    short by %.4f : %-28s actual %.4f, need %.4f"
                  % (sh, tag, d, need))
        print()

print("blocker frequency across all %d midpoints:" % len(pairs))
for k, c in blame.most_common():
    print("   %-34s %d" % (k, c))
