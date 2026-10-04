"""PHASE 1 - LIVENESS. Prove each DRC check actually fires.

A check that cannot be made to fail is not a check, and its "0 violations"
means nothing. For every check this board's verification relies on, inject the
matching fault into a throwaway copy, run DRC, and confirm it is reported.

Baseline must be clean first, or a "detected" result could be pre-existing.
"""
import io
import os
import re
import json
import shutil
import subprocess
import uuid

CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
SRC = r"C:\KiCadProjects\LEDsFlexV6_SHARED"
WORK = r"C:\KiCadProjects\_bite"
HERE = os.path.dirname(os.path.abspath(__file__))
TAIL = "\t(embedded_fonts no)\n)\n"


def fresh():
    if os.path.exists(WORK):
        shutil.rmtree(WORK)
    shutil.copytree(SRC, WORK)
    return os.path.join(WORK, "LEDsFlexV6.kicad_pcb")


def drc(pcb, parity=False):
    out = os.path.join(WORK, "drc.json")
    cmd = [CLI, "pcb", "drc", "--format", "json", "--severity-all",
           "--refill-zones", "-o", out, pcb]
    if parity:
        cmd.insert(3, "--schematic-parity")
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    if not os.path.exists(out):
        return None, r.stdout + r.stderr
    d = json.load(open(out, encoding="utf8"))
    kinds = {}
    for v in d.get("violations", []):
        kinds[v.get("type", "?")] = kinds.get(v.get("type", "?"), 0) + 1
    for v in d.get("unconnected_items", []):
        kinds["unconnected_items"] = kinds.get("unconnected_items", 0) + 1
    for v in d.get("schematic_parity", []):
        kinds[v.get("type", "parity")] = kinds.get(v.get("type", "parity"), 0) + 1
    return kinds, None


def via(x, y, size=0.35, drill=0.15, net="+5V"):
    return ('\t(via\n\t\t(at %.4f %.4f)\n\t\t(size %.3f)\n\t\t(drill %.3f)\n'
            '\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n'
            % (x, y, size, drill, net, uuid.uuid4()))


def seg(x1, y1, x2, y2, w=0.15, net="+5V", layer="F.Cu"):
    return ('\t(segment\n\t\t(start %.4f %.4f)\n\t\t(end %.4f %.4f)\n'
            '\t\t(width %.3f)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n'
            % (x1, y1, x2, y2, w, layer, net, uuid.uuid4()))


def inject(pcb, text):
    s = io.open(pcb, encoding="utf8", errors="replace").read()
    assert s.endswith(TAIL)
    io.open(pcb, "w", encoding="utf8", newline="").write(
        s[:-len(TAIL)] + text + TAIL)


def drop_first_power_stub(pcb):
    """delete one 0.15 mm power stub -> must become an unconnected pad"""
    s = io.open(pcb, encoding="utf8", errors="replace").read()
    m = re.search(r'\n\t\(segment\n\t\t\(start [-\d.]+ [-\d.]+\)\n\t\t'
                  r'\(end [-\d.]+ [-\d.]+\)\n\t\t\(width 0\.15\)\n\t\t'
                  r'\(layer "F\.Cu"\)\n\t\t\(net "(\+5V|GND)"\)\n\t\t'
                  r'\(uuid "[^"]+"\)\n\t\)', s)
    assert m, "no power stub found to delete"
    io.open(pcb, "w", encoding="utf8", newline="").write(s[:m.start()] + s[m.end():])
    return m.group(0)[:60]


# a quiet spot found earlier, and a known pad/via location
FREE = (44.16, 44.16)          # LED centre - between its four pads
PAD = (42.805, 10.025)         # a real LED pad (DO, data net)

TESTS = [
    ("unconnected_items", "delete one power stub",
     lambda p: drop_first_power_stub(p)),
    ("clearance", "via 0.05 mm from a DATA pad",
     lambda p: inject(p, via(PAD[0] + 0.23, PAD[1], net="+5V"))),
    ("via_diameter", "a 0.20 mm via (min is 0.35)",
     lambda p: inject(p, via(FREE[0], FREE[1], size=0.20, drill=0.10))),
    ("drill_out_of_range", "a 0.05 mm drill",
     lambda p: inject(p, via(FREE[0], FREE[1], size=0.35, drill=0.05))),
    ("track_width", "a 0.05 mm track (min is 0.10)",
     lambda p: inject(p, seg(FREE[0], FREE[1], FREE[0] + 0.4, FREE[1], w=0.05))),
    ("drilled_holes_too_close", "two vias 0.10 mm apart",
     lambda p: inject(p, via(FREE[0], FREE[1]) + via(FREE[0] + 0.10, FREE[1]))),
    ("via_dangling", "a via connected to nothing",
     lambda p: inject(p, via(FREE[0], FREE[1], net="GND"))),
    ("shorting_items", "a track bridging +5V to a data pad",
     lambda p: inject(p, seg(PAD[0], PAD[1], PAD[0] + 1.0, PAD[1], net="+5V"))),
]

print("=" * 70)
print("PHASE 1 - DRC LIVENESS (bite test)")
print("=" * 70)

pcb = fresh()
base, err = drc(pcb)
if base is None:
    print("BASELINE FAILED TO RUN:", err[:400])
    raise SystemExit(1)
print("baseline on the unmodified board: %s"
      % ("CLEAN" if not base else base))
print()

results = []
for kind, desc, fn in TESTS:
    pcb = fresh()
    try:
        fn(pcb)
    except AssertionError as e:
        results.append((kind, desc, "COULD NOT INJECT", str(e)))
        continue
    got, err = drc(pcb)
    if got is None:
        results.append((kind, desc, "DRC ERROR", (err or "")[:80]))
        continue
    new = {k: v - base.get(k, 0) for k, v in got.items() if v - base.get(k, 0) > 0}
    hit = kind in new
    results.append((kind, desc, "DETECTED" if hit else "*** NOT DETECTED ***",
                    ", ".join("%s+%d" % (k, v) for k, v in sorted(new.items())) or "nothing"))
    print("  %-26s %-34s %s" % (kind, desc, results[-1][2]))
    print("       reported: %s" % results[-1][3])

print()
print("=" * 70)
alive = sum(1 for r in results if r[2] == "DETECTED")
print("checks proven ALIVE: %d / %d" % (alive, len(results)))
for r in results:
    if r[2] != "DETECTED":
        print("   UNVERIFIED: %-24s (%s)" % (r[0], r[2]))
print("=" * 70)
json.dump([{"check": r[0], "fault": r[1], "result": r[2], "reported": r[3]}
           for r in results], open(os.path.join(HERE, "phase1.json"), "w"), indent=1)
if os.path.exists(WORK):
    shutil.rmtree(WORK)
print("throwaway copy removed; SHARED untouched")
