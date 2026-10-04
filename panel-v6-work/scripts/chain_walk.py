"""Walk all four LED chains from J1 and prove the sequencing.

J1 data pin -> LED DI -> that LED's DO -> next LED DI -> ... -> final LED.
Proves: every LED appears exactly once, across all four chains, with no missing,
duplicated, cross-connected or orphaned LED. DRC/ERC cannot prove this - they
check connections, not ORDER.

Read-only. Run against both EXP3 and SHARED so any difference is attributable.
"""
import re
import sys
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


def load(P):
    s = open(P, encoding="utf8", errors="replace").read()
    leds = {}        # ref -> {DI: net, DO: net, pos}
    j1 = {}          # pad number -> net
    res = {}         # series resistors sit between J1 and the first LED
    for m in re.finditer(r'\(footprint "', s):
        j = m.start()
        blk = s[j:span(s, j)]
        ref = re.search(r'\(property "Reference" "([^"]+)"', blk)
        if not ref:
            continue
        ref = ref.group(1)
        fa = re.search(r"\(at ([-\d.]+) ([-\d.]+)", blk)
        pads = {}
        for pm in re.finditer(r'\(pad "', blk):
            pj = pm.start()
            pb = blk[pj:span(blk, pj)]
            num = re.match(r'\(pad "([^"]+)"', pb).group(1)
            nt = re.search(r'\(net "([^"]*)"', pb)
            pf = re.search(r'\(pinfunction "([^"]+)"', pb)
            pads[pf.group(1) if pf else num] = nt.group(1) if nt else None
        if ref.startswith("LED"):
            leds[ref] = {"DI": pads.get("DI"), "DO": pads.get("DO"),
                         "pos": (float(fa.group(1)), float(fa.group(2)))}
        elif ref == "J1":
            j1 = pads
        elif ref.startswith("R"):
            res[ref] = pads
    return leds, j1, res


def walk(P, label):
    leds, j1, res = load(P)
    print("=" * 72)
    print("%s   LEDs %d" % (label, len(leds)))
    print("=" * 72)

    # which net does each LED's DI sit on?
    by_di = collections.defaultdict(list)
    by_do = collections.defaultdict(list)
    for r, d in leds.items():
        if d["DI"]:
            by_di[d["DI"]].append(r)
        if d["DO"]:
            by_do[d["DO"]].append(r)

    # a net driving a DI with no LED DO on it is a chain START (fed by J1)
    datapins = {k: v for k, v in j1.items() if v and v.startswith("DATA")}
    # hop through the series resistor: J1 DATAn -> Rx -> DIN_y
    through = {}
    for pad, net in datapins.items():
        for rref, rp in res.items():
            vals = list(rp.values())
            if net in vals:
                other = [v for v in vals if v != net]
                if other:
                    through[pad] = (net, rref, other[0])
    print("J1 data pads: %s" % datapins)
    print("via series resistors: %s"
          % {k: "%s -%s-> %s" % (v[0], v[1], v[2]) for k, v in sorted(through.items())})
    datapins = {k: v[2] for k, v in through.items()}

    seen = {}
    chains = {}
    problems = []
    for pad, net in sorted(datapins.items()):
        if net not in by_di:
            problems.append("J1 pad %s net %s drives no LED DI" % (pad, net))
            continue
        starts = by_di[net]
        if len(starts) != 1:
            problems.append("J1 pad %s net %s drives %d DIs: %s"
                            % (pad, net, len(starts), starts))
        cur = starts[0]
        order = []
        guard = 0
        while cur:
            guard += 1
            if guard > len(leds) + 10:
                problems.append("chain from J1 pad %s does not terminate (loop?)" % pad)
                break
            if cur in seen:
                problems.append("%s appears in BOTH chain %s and chain %s"
                                % (cur, seen[cur], pad))
                break
            seen[cur] = pad
            order.append(cur)
            donet = leds[cur]["DO"]
            if not donet:
                break                      # legitimate chain end
            nxt = by_di.get(donet, [])
            if len(nxt) == 0:
                problems.append("%s DO net %s reaches no DI - BREAK" % (cur, donet))
                break
            if len(nxt) > 1:
                problems.append("%s DO net %s drives %d DIs: %s"
                                % (cur, donet, len(nxt), nxt))
            cur = nxt[0]
        chains[pad] = order
        print("   J1 pad %-3s net %-10s -> %4d LEDs, %s ... %s, ends at %s (DO=%s)"
              % (pad, net, len(order), order[0], order[-1], order[-1],
                 leds[order[-1]]["DO"] or "<none>"))

    total = sum(len(v) for v in chains.values())
    missing = sorted(set(leds) - set(seen))
    dup = [r for r, c in collections.Counter(
        x for v in chains.values() for x in v).items() if c > 1]

    print()
    print("   LEDs reached by a chain : %d / %d" % (total, len(leds)))
    print("   LEDs never reached      : %d %s" % (len(missing), missing[:8]))
    print("   LEDs in more than once  : %d %s" % (len(dup), dup[:8]))
    print("   chain ends (DO unused)  : %s"
          % [v[-1] for v in chains.values()])
    if problems:
        print("   PROBLEMS:")
        for p in problems[:12]:
            print("      -", p)
    else:
        print("   no breaks, no duplicates, no cross-connections")
    print()
    return chains, problems, missing, dup


A = walk(r"C:\KiCadProjects\LEDsFlexV6_EXP3\LEDsFlexV6.kicad_pcb", "EXP3 (original)")
B = walk(r"C:\KiCadProjects\LEDsFlexV6_SHARED\LEDsFlexV6.kicad_pcb", "SHARED (new)")

print("=" * 72)
same = all(A[0].get(k) == B[0].get(k) for k in set(A[0]) | set(B[0]))
print("chain ORDER identical between EXP3 and SHARED:", same)
print("EXP3   problems: %d | missing %d | dup %d" % (len(A[1]), len(A[2]), len(A[3])))
print("SHARED problems: %d | missing %d | dup %d" % (len(B[1]), len(B[2]), len(B[3])))
print("=" * 72)
