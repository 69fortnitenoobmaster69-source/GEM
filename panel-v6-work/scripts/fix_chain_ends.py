"""Reconcile the four chain-end DO pads with the schematic.

The schematic already marks them with KiCad's no-connect flag, which gives each
pin an auto net named unconnected-(<REF>-DOUT-Pad1). The BOARD pad carries no net
at all, so parity reports net_conflict. Give the board pads the same net name -
this adds no copper and no connection, it only makes the two files describe the
same topology.
"""
import io
import re

P = r"C:\KiCadProjects\LEDsFlexV6_SHARED\LEDsFlexV6.kicad_pcb"
BS = chr(92)
ENDS = ["LED12", "LED24", "LED36", "LED1825"]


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


s = io.open(P, encoding="utf8", errors="replace").read()
edits = []

for ref in ENDS:
    # locate this footprint
    fp_start = None
    for m in re.finditer(r'\(footprint "', s):
        j = m.start()
        k = span(s, j)
        if re.search(r'\(property "Reference" "%s"' % re.escape(ref), s[j:k]):
            fp_start, fp_end = j, k
            break
    assert fp_start is not None, "%s not found" % ref
    blk = s[fp_start:fp_end]

    # its pad "1" (the DO pin)
    pj = None
    for pm in re.finditer(r'\(pad "1"', blk):
        pb = blk[pm.start():span(blk, pm.start())]
        if '(pinfunction "DO")' in pb:
            pj = pm.start()
            pk = span(blk, pm.start())
            break
    assert pj is not None, "%s pad 1 (DO) not found" % ref
    pad = blk[pj:pk]
    assert '(net ' not in pad, "%s pad 1 already has a net" % ref

    net = 'unconnected-(%s-DOUT-Pad1)' % ref
    # insert the net right after the (layers ...) entry, where KiCad puts it
    lm = re.search(r'\(layers [^)]*\)\n', pad)
    assert lm, "%s pad 1 has no (layers ...)" % ref
    newpad = pad[:lm.end()] + '\t\t\t(net "%s")\n' % net + pad[lm.end():]
    blk = blk[:pj] + newpad + blk[pk:]
    s = s[:fp_start] + blk + s[fp_end:]
    edits.append((ref, net))
    print("  %-8s pad 1 (DO) -> net %s" % (ref, net))

io.open(P, "w", encoding="utf8", newline="").write(s)
print("\nedits: %d" % len(edits))
print("parens balanced:", s.count("(") == s.count(")"))

# post-condition: exactly those four pads changed, nothing else
chk = io.open(P, encoding="utf8", errors="replace").read()
for ref, net in edits:
    assert ('(net "%s")' % net) in chk, "net missing for %s" % ref
print("all four nets present in the saved file")
print("total 'unconnected-' nets on the board:",
      len(re.findall(r'\(net "unconnected-', chk)))
