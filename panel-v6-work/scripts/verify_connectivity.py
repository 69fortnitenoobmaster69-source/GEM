"""Every LED power pad must still reach the back plane.

Each of the 3650 VDD/GND pads needs EITHER a via inside it (unchanged cell) OR a
stub segment starting on it that ends on a via (relocated cell). Counted from
the file, independent of DRC.
"""
import re
import math
import collections

P = r"C:\KiCadProjects\LEDsFlexV6_VIAFIX\LEDsFlexV6.kicad_pcb"
s = open(P, encoding="utf8", errors="replace").read()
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


power_pads = []
for m in re.finditer(r'\(footprint "([^"]+)"', s):
    if not m.group(1).startswith("LED_TZ"):
        continue
    j = m.start()
    blk = s[j:span(s, j)]
    fa = re.search(r"\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", blk)
    fx, fy = float(fa.group(1)), float(fa.group(2))
    th = math.radians(float(fa.group(3) or 0))
    for pm in re.finditer(r'\(pad "', blk):
        pj = pm.start()
        pb = blk[pj:span(blk, pj)]
        hd = re.match(r'\(pad "([^"]+)" \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+)[^)]*\)'
                      r"\s*\(size ([\d.]+) ([\d.]+)\)", pb)
        if not hd:
            continue
        pf = re.search(r'\(pinfunction "([^"]+)"', pb)
        if not pf or pf.group(1) not in ("VDD", "GND"):
            continue
        nt = re.search(r'\(net "([^"]*)"', pb)
        px, py = float(hd.group(2)), float(hd.group(3))
        w, h = float(hd.group(4)), float(hd.group(5))
        ax = fx + (px * math.cos(th) + py * math.sin(th))
        ay = fy + (-px * math.sin(th) + py * math.cos(th))
        if abs(math.sin(th)) > 0.5:
            w, h = h, w
        power_pads.append((ax, ay, w, h, nt.group(1) if nt else "", pf.group(1)))

print("LED power pads (VDD+GND): %d  (expect 3650)" % len(power_pads))

vias = {}
for mv in re.finditer(r'\(via\s*\(at ([-\d.]+) ([-\d.]+)\)\s*\(size ([\d.]+)\)'
                      r'\s*\(drill ([\d.]+)\)(.{0,200}?)\(net "([^"]*)"', s, re.S):
    vias[(round(float(mv.group(1)), 3), round(float(mv.group(2)), 3))] = mv.group(6)
print("vias: %d" % len(vias))

segs = []
for mm in re.finditer(r"\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*"
                      r"\(end ([-\d.]+) ([-\d.]+)\)\s*\(width ([\d.]+)\)"
                      r'(.{0,200}?)\(net "([^"]*)"', s, re.S):
    segs.append((float(mm.group(1)), float(mm.group(2)),
                 float(mm.group(3)), float(mm.group(4)), mm.group(7)))

seg_from = collections.defaultdict(list)
for x1, y1, x2, y2, n in segs:
    seg_from[(round(x1, 3), round(y1, 3))].append((x2, y2, n))
    seg_from[(round(x2, 3), round(y2, 3))].append((x1, y1, n))

via_pts = list(vias.keys())
res = collections.Counter()
orphans = []
for (ax, ay, w, h, net, pin) in power_pads:
    # a via inside the pad?
    inpad = any(abs(vx - ax) <= w / 2 and abs(vy - ay) <= h / 2 and vias[(vx, vy)] == net
                for (vx, vy) in via_pts
                if abs(vx - ax) <= w and abs(vy - ay) <= h)
    if inpad:
        res["via in pad"] += 1
        continue
    # a stub leaving this pad and landing on a via of the same net?
    ok = False
    for (ex, ey, n) in seg_from.get((round(ax, 3), round(ay, 3)), []):
        if n != net:
            continue
        if vias.get((round(ex, 3), round(ey, 3))) == net:
            ok = True
            break
    if ok:
        res["stub to via"] += 1
    else:
        res["NO CONNECTION"] += 1
        orphans.append((ax, ay, net, pin))

print()
print("=" * 58)
for k, v in res.most_common():
    print("  %-16s %d" % (k, v))
print("=" * 58)
print("total accounted: %d / %d" % (sum(res.values()), len(power_pads)))
if orphans:
    print("\nORPHANED POWER PADS (would be a dead LED):")
    for o in orphans[:15]:
        print("   (%.3f, %.3f) net=%s pin=%s" % o)
else:
    print("\nEvery LED power pad reaches a via. No orphans.")
