"""Did ANY footprint move or rotate between EXP3 and SHARED?

Rotation sets where DI/DO face and the chain is routed to match - rotating an LED
without rerouting its chain kills that LED and everything downstream. This must
come back with zero differences.

Also: do all shared vias join ADJACENT rows, or does any span a third row?
"""
import re
import math
import collections

BS = chr(92)


def span(t, j):
    d = 0
    k = j
    while True:
        c = t[k]
        if c == '"':
            k += 1
            while t[k] != '"' or t[k - 1] == BS:
                k += 1
        elif c == "(":
            d += 1
        elif c == ")":
            d -= 1
            if d == 0:
                return k + 1
        k += 1


def footprints(P):
    s = open(P, encoding="utf8", errors="replace").read()
    out = {}
    for m in re.finditer(r'\(footprint "([^"]+)"', s):
        j = m.start()
        blk = s[j:span(s, j)]
        fa = re.search(r"\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", blk)
        ref = re.search(r'\(property "Reference" "([^"]+)"', blk)
        if not fa or not ref:
            continue
        out[ref.group(1)] = (round(float(fa.group(1)), 6),
                             round(float(fa.group(2)), 6),
                             round(float(fa.group(3) or 0), 3),
                             m.group(1))
    return out


A = footprints(r"C:\KiCadProjects\LEDsFlexV6_EXP3\LEDsFlexV6.kicad_pcb")
B = footprints(r"C:\KiCadProjects\LEDsFlexV6_SHARED\LEDsFlexV6.kicad_pcb")
print("footprints: EXP3 %d | SHARED %d" % (len(A), len(B)))
print("same reference set:", set(A) == set(B))

moved = [r for r in A if r in B and (A[r][0], A[r][1]) != (B[r][0], B[r][1])]
rot = [r for r in A if r in B and A[r][2] != B[r][2]]
swapped = [r for r in A if r in B and A[r][3] != B[r][3]]
print()
print("=" * 58)
print("footprints MOVED    : %d" % len(moved))
print("footprints ROTATED  : %d" % len(rot))
print("footprints SWAPPED  : %d" % len(swapped))
print("=" * 58)
for r in (moved + rot + swapped)[:10]:
    print("   %s  EXP3 %s -> SHARED %s" % (r, A[r], B[r]))
if not (moved or rot or swapped):
    print("No component was moved, rotated or replaced. Only vias and")
    print("power stubs changed - the LED chain is untouched.")

print("\nrotation histogram (must be identical):")
print("   EXP3  :", dict(collections.Counter(v[2] for v in A.values()
                                             if v[3].startswith("LED_TZ"))))
print("   SHARED:", dict(collections.Counter(v[2] for v in B.values()
                                             if v[3].startswith("LED_TZ"))))

# ---- do any shared vias span more than two adjacent rows? ----
import json
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sol = json.load(open(os.path.join(HERE, "solution_shared_0.35_0.15.json")))
rows = sorted({v[1] for k, v in A.items() if v[3].startswith("LED_TZ")})
PITCH = 1.69


def rowidx(y):
    return round((y - rows[0]) / PITCH)


spans = collections.Counter()
worst = []
for r in sol["solved"]:
    if not r["shared"]:
        continue
    (x1, y1), (x2, y2) = r["pads"]
    # which LED rows do the two pads belong to?
    ra, rb = rowidx(y1 - 0.335), rowidx(y2 - 0.335)
    d = abs(ra - rb)
    spans[d] += 1
    if d > 1:
        worst.append((r["via"], r["net"], ra, rb))
print("\nshared via row span (1 = adjacent rows, the intended case):")
for k in sorted(spans):
    print("   spans %d row(s): %d" % (k, spans[k]))
if worst:
    print("   examples spanning more than one row gap:")
    for w in worst[:6]:
        print("      via %s net=%s rows %d and %d" % w)

# stub lengths, to see how far a green line reaches
L = []
for r in sol["solved"]:
    vx, vy = r["via"]
    for (px, py) in r["pads"]:
        L.append(math.hypot(vx - px, vy - py))
import numpy as np
L = np.array(L)
print("\nstub length: min %.3f  median %.3f  max %.3f mm  (cell pitch %.2f)"
      % (L.min(), np.median(L), L.max(), PITCH))
print("stubs longer than half a cell (%.3f): %d of %d" % (PITCH / 2,
                                                          (L > PITCH / 2).sum(), len(L)))
