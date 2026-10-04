"""PHASE 1-2: find a REPEATING via pattern.

Every cell uses the same offset (expressed in the LED's own rotated frame), so
vias in neighbouring cells land 1.69 mm apart and cannot interfere - the mutual
blocking that collapsed the greedy solver disappears by construction.

Scored against the real per-pair clearance:
    power <-> data  0.1016    power <-> power 0.2    edge 0.2
Obstacles: all LED pads (front), all cap pads (BACK - a via pierces both layers),
every data trace, the 576 relief openings, and the OTHER cells' pattern vias.
"""
import re
import math
import sys
import collections
import numpy as np

P = r"C:\KiCadProjects\LEDsFlexV6_EXP3\LEDsFlexV6.kicad_pcb"
s = open(P, encoding="utf8", errors="replace").read()
BS = chr(92)

VIA_DIA, VIA_DRL = 0.35, 0.15
TRK = float(sys.argv[1]) if len(sys.argv) > 1 else 0.15
CLR_P, CLR_D, EDGE, H2H = 0.2, 0.1016, 0.2, 0.2
MASK_WEB = 0.10        # minimum coverlay dam
MASK_MARGIN = 0.03     # pad's solder_mask_margin, from the footprint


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


def is_data(n):
    return bool(n) and n.startswith("D")


def clr(n):
    return CLR_D if is_data(n) else CLR_P


leds = []
pads = []
caps = []
for m in re.finditer(r'\(footprint "([^"]+)"', s):
    j = m.start()
    blk = s[j:span(s, j)]
    fa = re.search(r"\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", blk)
    if not fa:
        continue
    fx, fy = float(fa.group(1)), float(fa.group(2))
    rot = float(fa.group(3) or 0)
    th = math.radians(rot)
    ps = []
    for pm in re.finditer(r'\(pad "', blk):
        pj = pm.start()
        pb = blk[pj:span(blk, pj)]
        hd = re.match(r'\(pad "([^"]+)" \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+)[^)]*\)'
                      r"\s*\(size ([\d.]+) ([\d.]+)\)", pb)
        if not hd:
            continue
        px, py = float(hd.group(2)), float(hd.group(3))
        w, h = float(hd.group(4)), float(hd.group(5))
        nt = re.search(r'\(net "([^"]*)"', pb)
        pf = re.search(r'\(pinfunction "([^"]+)"', pb)
        ax = fx + (px * math.cos(th) + py * math.sin(th))
        ay = fy + (-px * math.sin(th) + py * math.cos(th))
        if abs(math.sin(th)) > 0.5:
            w, h = h, w
        lm = re.search(r"\(layers ([^)]*)\)", pb)
        lt = lm.group(1) if lm else ""
        side = "B" if '"B.Cu"' in lt else "F"
        rec = (ax, ay, w, h, nt.group(1) if nt else "",
               pf.group(1) if pf else "", side)
        ps.append(rec)
        pads.append(rec)
    if m.group(1).startswith("LED_TZ"):
        leds.append((fx, fy, rot, ps))
    elif m.group(1).startswith("C_0201"):
        caps.append((fx, fy, rot, ps))

segs = []
for mm in re.finditer(r"\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*"
                      r"\(end ([-\d.]+) ([-\d.]+)\)\s*\(width ([\d.]+)\)"
                      r'(.{0,200}?)\(layer "([^"]+)"\)(.{0,200}?)\(net "([^"]*)"', s, re.S):
    if mm.group(7) != "F.Cu":
        continue
    segs.append((float(mm.group(1)), float(mm.group(2)), float(mm.group(3)),
                 float(mm.group(4)), float(mm.group(5)), mm.group(9)))

circles = []
for m in re.finditer(r"\(gr_circle\s*\(center ([-\d.]+) ([-\d.]+)\)\s*"
                     r"\(end ([-\d.]+) ([-\d.]+)\)(.{0,300}?)"
                     r'\(layer "([^"]+)"\)', s, re.S):
    if m.group(6) != "Edge.Cuts":
        continue
    ox, oy = float(m.group(1)), float(m.group(2))
    circles.append((ox, oy, math.hypot(float(m.group(3)) - ox,
                                       float(m.group(4)) - oy)))

print("leds %d | pads %d | caps %d | F.Cu segs %d | openings %d"
      % (len(leds), len(pads), len(caps), len(segs), len(circles)))
print("stub width %.2f mm" % TRK)

PA = np.array([(p[0], p[1], p[2], p[3]) for p in pads])
PN = [p[4] for p in pads]
SA = np.array([(q[0], q[1], q[2], q[3], q[4]) for q in segs])
SN = [q[5] for q in segs]
CA = np.array(circles)

CELL = 2.0


def bucket(xy):
    d = collections.defaultdict(list)
    for i, (x, y) in enumerate(xy):
        d[(int(x // CELL), int(y // CELL))].append(i)
    return d


BP = bucket([(p[0], p[1]) for p in pads])
BC = bucket([(c[0], c[1]) for c in circles])
BS_ = collections.defaultdict(list)
for i, q in enumerate(segs):
    for t in np.linspace(0, 1, 4):
        BS_[(int((q[0] + t * (q[2] - q[0])) // CELL),
             int((q[1] + t * (q[3] - q[1])) // CELL))].append(i)


def nearby(b, x, y, r=1):
    out = []
    gx, gy = int(x // CELL), int(y // CELL)
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            out.extend(b.get((gx + dx, gy + dy), ()))
    return out


def via_ok(vx, vy, own_pad_xy, own_net):
    assert own_net, 'via_ok needs the net to apply same-net exemption'
    """is a via at (vx,vy) legal, ignoring other pattern vias?"""
    for i in nearby(BP, vx, vy):
        px, py, w, h = PA[i]
        dx = max(abs(vx - px) - w / 2, 0.0)
        dy = max(abs(vy - py) - h / 2, 0.0)
        d = math.hypot(dx, dy)
        if (round(px, 4), round(py, 4)) == own_pad_xy or PN[i] == own_net:
            # same net: no ELECTRICAL clearance, but the via's copper must still
            # stay off the solder pad, or the mask dam between the pad opening
            # and the via gets too thin to hold.
            # Same net, so the COPPER may merge - no electrical clearance.
            # What must hold is the coverlay dam between this pad's solder-mask
            # opening and the drilled hole, or solder bridges to the hole and we
            # are back to wicking:
            #     dam = d - drill_radius - mask_margin  >=  MASK_WEB
            if d < VIA_DRL / 2 + MASK_MARGIN + MASK_WEB:
                return False
            continue
        lim = VIA_DIA / 2 + (CLR_D if is_data(PN[i]) else CLR_P)
        if d < lim:
            return False
    for i in nearby(BS_, vx, vy):
        x1, y1, x2, y2, w = SA[i]
        ddx, ddy = x2 - x1, y2 - y1
        L2 = ddx * ddx + ddy * ddy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((vx - x1) * ddx + (vy - y1) * ddy) / L2))
        if SN[i] == own_net:
            continue
        d = math.hypot(vx - (x1 + t * ddx), vy - (y1 + t * ddy))
        if d < VIA_DIA / 2 + w / 2 + (CLR_D if is_data(SN[i]) else CLR_P):
            return False
    for i in nearby(BC, vx, vy):
        cx, cy, r = CA[i]
        if math.hypot(vx - cx, vy - cy) < r + VIA_DIA / 2 + EDGE:
            return False
    return True


def stub_ok(px, py, vx, vy, own_net, own_pad_xy):
    ts = np.linspace(0, 1, 14)
    sx = px + ts * (vx - px)
    sy = py + ts * (vy - py)
    for i in nearby(BP, (px + vx) / 2, (py + vy) / 2, 2):
        qx, qy, w, h = PA[i]
        if (round(qx, 4), round(qy, 4)) == own_pad_xy:
            continue
        if PN[i] == own_net:
            continue
        if pads[i][6] != "F":
            continue          # back-layer pad: not on the stub's layer
        dx = np.maximum(np.abs(sx - qx) - w / 2, 0)
        dy = np.maximum(np.abs(sy - qy) - h / 2, 0)
        lim = TRK / 2 + (CLR_D if is_data(PN[i]) else CLR_P)
        if ((dx * dx + dy * dy) < lim * lim).any():
            return False
    for i in nearby(BS_, (px + vx) / 2, (py + vy) / 2, 2):
        if SN[i] == own_net:
            continue
        x1, y1, x2, y2, w = SA[i]
        ddx, ddy = x2 - x1, y2 - y1
        L2 = ddx * ddx + ddy * ddy
        tt = np.zeros_like(sx) if L2 == 0 else np.clip(
            ((sx - x1) * ddx + (sy - y1) * ddy) / L2, 0, 1)
        lim = TRK / 2 + w / 2 + (CLR_D if is_data(SN[i]) else CLR_P)
        if (((sx - (x1 + tt * ddx)) ** 2 + (sy - (y1 + tt * ddy)) ** 2) < lim * lim).any():
            return False
    for i in nearby(BC, (px + vx) / 2, (py + vy) / 2, 2):
        cx, cy, r = CA[i]
        lim = r + TRK / 2 + EDGE
        if (((sx - cx) ** 2 + (sy - cy) ** 2) < lim * lim).any():
            return False
    return True


# ---- candidate offsets, in the LED's OWN rotated frame ----
offsets = []
for ang in range(0, 360, 15):
    for dist in (0.47, 0.51, 0.56, 0.62, 0.68, 0.75, 0.85):
        offsets.append((dist * math.cos(math.radians(ang)),
                        dist * math.sin(math.radians(ang))))
print("candidate offsets: %d" % len(offsets))

results = {}
for pin in ("VDD", "GND"):
    best = []
    for (ox, oy) in offsets:
        good = 0
        for (fx, fy, rot, ps) in leds:
            tp = [p for p in ps if p[5] == pin][0]
            th = math.radians(rot)
            # rotate the offset into board frame the same way pads rotate
            vx = tp[0] + (ox * math.cos(th) + oy * math.sin(th))
            vy = tp[1] + (-ox * math.sin(th) + oy * math.cos(th))
            key = (round(tp[0], 4), round(tp[1], 4))
            if via_ok(vx, vy, key, tp[4]) and stub_ok(tp[0], tp[1], vx, vy, tp[4], key):
                good += 1
        best.append((good, ox, oy))
    best.sort(reverse=True)
    results[pin] = best
    print("\n%s - top offsets (cells served, before via-via checks):" % pin)
    for g, ox, oy in best[:8]:
        print("   offset (%+.3f, %+.3f)  |d|=%.3f  ->  %d / %d  (%.1f %%)"
              % (ox, oy, math.hypot(ox, oy), g, len(leds), 100.0 * g / len(leds)))

import json
import os
out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "pattern_scores_t%g.json" % TRK)
json.dump({p: results[p][:40] for p in results}, open(out, "w"), indent=0)
print("\nwrote", os.path.basename(out))
