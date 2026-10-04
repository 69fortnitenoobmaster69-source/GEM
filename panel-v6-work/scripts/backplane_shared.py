"""Does every via on the BUILT board land on its own net's back plane?

Reads LEDsFlexV6_SHARED's own vias and its own REFILLED zone fills - so this
tests the result, not the plan. This is the check that caught 60 dead vias last
round; DRC's dangling test agreeing with it is the cross-check.

Control: the same test on EXP3's vias must come back ~100%, or the test is wrong.
"""
import re
import math
import numpy as np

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


def load(P):
    s = open(P, encoding="utf8", errors="replace").read()
    fills = {}
    for m in re.finditer(r"\(zone\b", s):
        j = m.start()
        blk = s[j:span(s, j)]
        net = re.search(r'\(net "([^"]*)"', blk)
        lay = re.search(r'\(layer "([^"]+)"\)', blk)
        if not net or not lay or lay.group(1) != "B.Cu":
            continue
        polys = []
        for fp in re.finditer(r"\(filled_polygon\b", blk):
            fj = fp.start()
            fblk = blk[fj:span(blk, fj)]
            pts = [(float(a), float(b)) for a, b in
                   re.findall(r"\(xy ([-\d.]+) ([-\d.]+)\)", fblk)]
            if len(pts) >= 3:
                polys.append(np.array(pts))
        fills[net.group(1)] = polys
    vias = []
    for mv in re.finditer(r'\(via\s*\(at ([-\d.]+) ([-\d.]+)\)\s*\(size ([\d.]+)\)'
                          r'\s*\(drill ([\d.]+)\)(.{0,200}?)\(net "([^"]*)"', s, re.S):
        vias.append((float(mv.group(1)), float(mv.group(2)), mv.group(6)))
    return fills, vias


def inside_any(polys, X, Y):
    res = np.zeros(len(X), bool)
    for poly in polys:
        px, py = poly[:, 0], poly[:, 1]
        qx, qy = np.roll(px, -1), np.roll(py, -1)
        acc = np.zeros(len(X), np.int32)
        CH = 2000
        for a in range(0, len(px), CH):
            b = min(a + CH, len(px))
            pxs, pys = px[a:b][None, :], py[a:b][None, :]
            qxs, qys = qx[a:b][None, :], qy[a:b][None, :]
            Yc, Xc = Y[:, None], X[:, None]
            cond = (pys > Yc) != (qys > Yc)
            den = np.where(qys - pys == 0, 1e-18, qys - pys)
            xint = pxs + (Yc - pys) * (qxs - pxs) / den
            acc += np.sum(cond & (Xc < xint), axis=1).astype(np.int32)
        res |= (acc % 2 == 1)
    return res


for lbl, P in (("CONTROL  EXP3", r"C:\KiCadProjects\LEDsFlexV6_EXP3\LEDsFlexV6.kicad_pcb"),
               ("BUILT  SHARED", r"C:\KiCadProjects\LEDsFlexV6_SHARED\LEDsFlexV6.kicad_pcb")):
    fills, vias = load(P)
    print("\n%s" % lbl)
    print("   B.Cu fills:", {k: sum(len(p) for p in v) for k, v in fills.items()},
          "vertices")
    sel = [v for v in vias if v[2] in ("+5V", "GND")]
    X = np.array([v[0] for v in sel])
    Y = np.array([v[1] for v in sel])
    nets = np.array([v[2] for v in sel])
    in5 = inside_any(fills.get("+5V", []), X, Y)
    ing = inside_any(fills.get("GND", []), X, Y)
    for net in ("+5V", "GND"):
        m = nets == net
        if not m.any():
            continue
        own = in5 if net == "+5V" else ing
        oth = ing if net == "+5V" else in5
        good = (own & ~oth & m).sum()
        print("   %-4s n=%-5d on its own plane %5d (%6.2f %%) | wrong plane %4d | neither %4d"
              % (net, m.sum(), good, 100.0 * good / m.sum(),
                 (oth & ~own & m).sum(), (~own & ~oth & m).sum()))
