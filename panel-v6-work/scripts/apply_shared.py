"""Build LEDsFlexV6_SHARED: every power via off its pad, shared where possible.

Deletes every via that sits inside a pad, then writes the 2441 planned vias and
one 0.15 mm stub per pad served. EXP3 is never touched.
"""
import io
import os
import re
import json
import math
import shutil
import uuid
import numpy as np

SRC = r"C:\KiCadProjects\LEDsFlexV6_EXP3"
DST = r"C:\KiCadProjects\LEDsFlexV6_SHARED"
HERE = os.path.dirname(os.path.abspath(__file__))
BS = chr(92)
TRK = 0.15
VIA_DIA, VIA_DRL = 0.35, 0.15

if os.path.exists(DST):
    shutil.rmtree(DST)
os.makedirs(DST)
for f in os.listdir(SRC):
    sp = os.path.join(SRC, f)
    if os.path.isfile(sp) and f.endswith((".kicad_pcb", ".kicad_pro", ".kicad_sch",
                                          ".kicad_dru", ".kicad_prl")):
        shutil.copy2(sp, os.path.join(DST, f))
    elif os.path.isdir(sp) and f.endswith((".3dshapes", ".pretty")):
        shutil.copytree(sp, os.path.join(DST, f))
print("copy:", sorted(os.listdir(DST)))
assert any(f.endswith(".kicad_dru") for f in os.listdir(DST)), "DRU missing!"

PCB = os.path.join(DST, "LEDsFlexV6.kicad_pcb")
s = io.open(PCB, encoding="utf8", errors="replace").read()
n0 = len(re.findall(r"\n\t\(via\n", s))
m0 = len(re.findall(r"\n\t\(segment\n", s))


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


# every pad rectangle, to decide which vias are "in a pad"
pads = []
for m in re.finditer(r'\(footprint "([^"]+)"', s):
    j = m.start()
    blk = s[j:span(s, j)]
    fa = re.search(r"\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", blk)
    if not fa:
        continue
    fx, fy = float(fa.group(1)), float(fa.group(2))
    th = math.radians(float(fa.group(3) or 0))
    for pm in re.finditer(r'\(pad "', blk):
        pj = pm.start()
        pb = blk[pj:span(blk, pj)]
        hd = re.match(r'\(pad "([^"]+)" \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+)[^)]*\)'
                      r"\s*\(size ([\d.]+) ([\d.]+)\)", pb)
        if not hd:
            continue
        px, py = float(hd.group(2)), float(hd.group(3))
        w, h = float(hd.group(4)), float(hd.group(5))
        ax = fx + (px * math.cos(th) + py * math.sin(th))
        ay = fy + (-px * math.sin(th) + py * math.cos(th))
        if abs(math.sin(th)) > 0.5:
            w, h = h, w
        pads.append((ax, ay, w, h))
PA = np.array(pads)
print("pads: %d" % len(pads))

sol = json.load(open(os.path.join(HERE, "solution_vonly_0.35_0.15.json")))
plan = sol["solved"]
assert not sol["failed"], "plan has %d unsolved pads" % len(sol["failed"])
covered = {(round(p[0], 3), round(p[1], 3)) for r in plan for p in r['pads']}
print('pads the plan replaces: %d' % len(covered))

out = []
i = 0
deleted = kept = 0
for m in re.finditer(r"\n\t\(via\n", s):
    j = m.start() + 1
    k = span(s, j)
    blk = s[j:k]
    at = re.search(r"\(at ([-\d.]+) ([-\d.]+)\)", blk)
    vx, vy = float(at.group(1)), float(at.group(2))
    # Only remove a via whose pad the PLAN actually replaces. Deleting every
    # in-pad via orphaned J1's five GND pads - the connector's ground went
    # floating and DRC's separate unconnected_items section was the only thing
    # that saw it.
    if (round(vx, 3), round(vy, 3)) in covered:
        out.append(s[i:j])
        deleted += 1
        i = k
    else:
        kept += 1
out.append(s[i:])
s = "".join(out)
print("vias deleted (were in a pad): %d | kept: %d" % (deleted, kept))


chunks = []
nv = ns = 0
for r in plan:
    vx, vy = r["via"]
    chunks.append(
        '\t(via\n\t\t(at %.6f %.6f)\n\t\t(size %.3f)\n\t\t(drill %.3f)\n'
        '\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n'
        % (vx, vy, VIA_DIA, VIA_DRL, r["net"], uuid.uuid4()))
    nv += 1
    for (px, py) in r["pads"]:
        if math.hypot(vx - px, vy - py) < 1e-6:
            continue
        chunks.append(
            '\t(segment\n\t\t(start %.6f %.6f)\n\t\t(end %.6f %.6f)\n'
            '\t\t(width %.2f)\n\t\t(layer "F.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n'
            % (px, py, vx, vy, TRK, r["net"], uuid.uuid4()))
        ns += 1

tail = "\t(embedded_fonts no)\n)\n"
assert s.endswith(tail)
s = s[: -len(tail)] + "".join(chunks) + tail
io.open(PCB, "w", encoding="utf8", newline="").write(s)

chk = io.open(PCB, encoding="utf8", errors="replace").read()
nv2 = len(re.findall(r"\n\t\(via\n", chk))
ns2 = len(re.findall(r"\n\t\(segment\n", chk))
print("added %d vias, %d stubs" % (nv, ns))
print("vias     %d -> %d  (expect %d)" % (n0, nv2, n0 - deleted + nv))
print("segments %d -> %d  (expect %d)" % (m0, ns2, m0 + ns))
print("parens balanced:", chk.count("(") == chk.count(")"))
assert nv2 == n0 - deleted + nv and ns2 == m0 + ns
assert chk.count("(") == chk.count(")")
print("\nbuilt", DST)
