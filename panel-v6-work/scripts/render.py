"""Layer-aware renderer so the routing can actually be inspected.

Colour key:
  front copper pads  red          back copper pads   blue
  data traces        grey         power stubs        bright green
  vias               yellow ring with a dark hole    shared vias get a halo
  relief openings    hollow black circles
"""
import re
import os
import sys
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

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
    pads, vias, segs, circles = [], [], [], []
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
            nt = re.search(r'\(net "([^"]*)"', pb)
            pf = re.search(r'\(pinfunction "([^"]+)"', pb)
            lm = re.search(r"\(layers ([^)]*)\)", pb)
            lt = lm.group(1) if lm else ""
            side = "B" if '"B.Cu"' in lt else "F"
            ax = fx + (px * math.cos(th) + py * math.sin(th))
            ay = fy + (-px * math.sin(th) + py * math.cos(th))
            if abs(math.sin(th)) > 0.5:
                w, h = h, w
            pads.append((ax, ay, w, h, nt.group(1) if nt else "",
                         pf.group(1) if pf else "", side))
    for mv in re.finditer(r'\(via\s*\(at ([-\d.]+) ([-\d.]+)\)\s*\(size ([\d.]+)\)'
                          r'\s*\(drill ([\d.]+)\)(.{0,200}?)\(net "([^"]*)"', s, re.S):
        vias.append((float(mv.group(1)), float(mv.group(2)), float(mv.group(3)),
                     float(mv.group(4)), mv.group(6)))
    for mm in re.finditer(r"\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*"
                          r"\(end ([-\d.]+) ([-\d.]+)\)\s*\(width ([\d.]+)\)"
                          r'(.{0,200}?)\(layer "([^"]+)"\)(.{0,200}?)\(net "([^"]*)"',
                          s, re.S):
        segs.append((float(mm.group(1)), float(mm.group(2)), float(mm.group(3)),
                     float(mm.group(4)), float(mm.group(5)), mm.group(7), mm.group(9)))
    for m in re.finditer(r"\(gr_circle\s*\(center ([-\d.]+) ([-\d.]+)\)\s*"
                         r"\(end ([-\d.]+) ([-\d.]+)\)(.{0,300}?)"
                         r'\(layer "([^"]+)"\)', s, re.S):
        if m.group(6) != "Edge.Cuts":
            continue
        cx, cy = float(m.group(1)), float(m.group(2))
        circles.append((cx, cy, math.hypot(float(m.group(3)) - cx,
                                           float(m.group(4)) - cy)))
    return pads, vias, segs, circles


def draw(P, x0, y0, x1, y1, title, out, show_back=True, show_front=True):
    pads, vias, segs, circles = load(P)
    fig, ax = plt.subplots(figsize=(11, 11), dpi=130)
    ax.set_facecolor("#10131a")

    for (cx, cy, r) in circles:
        if x0 - 2 < cx < x1 + 2 and y0 - 2 < cy < y1 + 2:
            ax.add_patch(Circle((cx, cy), r, facecolor="#10131a",
                                edgecolor="#5a6070", lw=1.4, zorder=1))

    for (x1s, y1s, x2s, y2s, w, lay, net) in segs:
        if not (x0 - 2 < x1s < x1 + 2 and y0 - 2 < y1s < y1 + 2):
            continue
        if lay == "B.Cu" and not show_back:
            continue
        if not show_front and lay == "F.Cu":
            continue
        if net in ("+5V", "GND"):
            col, z, a = "#39ff6a", 5, 0.95          # our new power stubs
        else:
            col, z, a = "#9aa3b2", 3, 0.75          # data
        ax.plot([x1s, x2s], [y1s, y2s], color=col, lw=w * 26, solid_capstyle="round",
                zorder=z, alpha=a)

    for (px, py, w, h, net, pin, side) in pads:
        if not (x0 - 1 < px < x1 + 1 and y0 - 1 < py < y1 + 1):
            continue
        if side == "B":
            if not show_back:
                continue
            if show_front:
                # back pads as an OUTLINE only - filling them hid the front pad
                # the stub actually lands on (half of them sit 0.035 mm away)
                ax.add_patch(Rectangle((px - w / 2, py - h / 2), w, h,
                                       facecolor="none", edgecolor="#5b8dd9",
                                       lw=1.1, ls="--", zorder=2))
                continue
            fc, ec, z = "#2f6ee0", "#78a6ff", 6
        else:
            if not show_front:
                continue
            fc, ec, z = "#d94b4b", "#ff9a9a", 4
        ax.add_patch(Rectangle((px - w / 2, py - h / 2), w, h, facecolor=fc,
                               edgecolor=ec, lw=0.8, zorder=z, alpha=0.95))
        if pin in ("VDD", "GND") and (x0 < px < x1 and y0 < py < y1):
            ax.text(px, py, "V" if pin == "VDD" else "G", color="white",
                    ha="center", va="center", fontsize=7, zorder=9)

    vx_in = [v for v in vias if x0 - 1 < v[0] < x1 + 1 and y0 - 1 < v[1] < y1 + 1]
    for (vx, vy, dia, drl, net) in vx_in:
        ax.add_patch(Circle((vx, vy), dia / 2, facecolor="#ffd24a",
                            edgecolor="#fff3c4", lw=0.9, zorder=7))
        ax.add_patch(Circle((vx, vy), drl / 2, facecolor="#2a2418",
                            edgecolor="none", zorder=8))

    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)            # KiCad Y is down
    ax.set_aspect("equal")
    ax.set_title(title, color="white", fontsize=13, pad=12)
    ax.tick_params(colors="#8892a4", labelsize=8)
    for sp in ax.spines.values():
        sp.set_color("#39405a")
    ax.grid(color="#262c3d", lw=0.5)
    fig.patch.set_facecolor("#10131a")
    fig.tight_layout()
    fig.savefig(out, facecolor="#10131a")
    plt.close(fig)
    print("wrote %s  (%d vias in view)" % (os.path.basename(out), len(vx_in)))


if __name__ == "__main__":
    HERE = os.path.dirname(os.path.abspath(__file__))
    OLD = r"C:\KiCadProjects\LEDsFlexV6_EXP3\LEDsFlexV6.kicad_pcb"
    NEW = r"C:\KiCadProjects\LEDsFlexV6_SHARED\LEDsFlexV6.kicad_pcb"
    draw(OLD, 42.2, 42.2, 46.2, 46.2,
         "BEFORE  -  EXP3: every via sits INSIDE a solder pad",
         os.path.join(HERE, "r1_before_zoom.png"))
    draw(NEW, 42.2, 42.2, 46.2, 46.2,
         "AFTER  -  SHARED: vias moved off the pads, green = new power stubs",
         os.path.join(HERE, "r2_after_zoom.png"))
    draw(NEW, 41.0, 41.0, 49.4, 49.4,
         "AFTER  -  wider view, 5x5 cells (shared vias between pad pairs)",
         os.path.join(HERE, "r3_after_wide.png"))
    draw(NEW, 42.2, 42.2, 46.2, 46.2,
         "AFTER  -  FRONT LAYER ONLY (back caps and planes hidden)",
         os.path.join(HERE, "r4_after_front.png"), show_back=False)
    draw(NEW, 2.0, 2.0, 12.0, 12.0,
         "AFTER  -  board corner, where the unpaired 'single' vias live",
         os.path.join(HERE, "r5_after_corner.png"))
    draw(NEW, 42.2, 42.2, 46.2, 46.2,
         "AFTER  -  BACK LAYER ONLY: blue = 0201 decoupling caps, yellow = vias",
         os.path.join(HERE, "r6_after_back.png"), show_front=False)
    draw(OLD, 42.2, 42.2, 46.2, 46.2,
         "BEFORE  -  BACK LAYER ONLY (same area, original board)",
         os.path.join(HERE, "r7_before_back.png"), show_front=False)
