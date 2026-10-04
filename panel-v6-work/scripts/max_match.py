"""Maximum matching of same-net power pads.

Greedy-by-distance found 1209 pairs out of a possible ~1479. Every extra pair
removes one individual via, which is what the 0.55/0.30 regular-tier geometry
needs. If the pairing graph is bipartite, scipy gives the exact maximum.
"""
import os
import sys
import math
import json
import collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["x", "0.15"]
exec(open(os.path.join(HERE, "pattern_search.py"), encoding="utf8")
     .read().split("# ---- candidate offsets")[0])

powpads = []
for li, (fx, fy, rot, ps) in enumerate(leds):
    for p in ps:
        if p[5] in ("VDD", "GND"):
            powpads.append({"x": p[0], "y": p[1], "net": p[4], "pin": p[5],
                            "led": (fx, fy), "li": li})
N = len(powpads)
print("power pads: %d" % N)

g = collections.defaultdict(list)
for i, q in enumerate(powpads):
    g[(int(q["x"] // 1.0), int(q["y"] // 1.0))].append(i)

RADIUS = float(sys.argv[2]) if len(sys.argv) > 2 else 1.35
adj = collections.defaultdict(set)
for i, a in enumerate(powpads):
    gx, gy = int(a["x"] // 1.0), int(a["y"] // 1.0)
    for dx in (-2, -1, 0, 1, 2):
        for dy in (-2, -1, 0, 1, 2):
            for j in g.get((gx + dx, gy + dy), ()):
                if j <= i:
                    continue
                b = powpads[j]
                if b["net"] != a["net"] or b["li"] == a["li"]:
                    continue
                if math.hypot(a["x"] - b["x"], a["y"] - b["y"]) <= RADIUS:
                    adj[i].add(j)
                    adj[j].add(i)
edges = sum(len(v) for v in adj.values()) // 2
print("pairing graph: %d vertices with an edge, %d edges (radius %.2f)"
      % (len(adj), edges, RADIUS))
print("upper bound on pairs: %d" % (len(adj) // 2))

# ---- 2-colour test ----
colour = {}
bip = True
for s0 in adj:
    if s0 in colour:
        continue
    colour[s0] = 0
    dq = collections.deque([s0])
    while dq:
        u = dq.popleft()
        for v in adj[u]:
            if v not in colour:
                colour[v] = 1 - colour[u]
                dq.append(v)
            elif colour[v] == colour[u]:
                bip = False
print("graph is bipartite:", bip)

if bip:
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import maximum_bipartite_matching
    left = sorted([v for v in adj if colour[v] == 0])
    right = sorted([v for v in adj if colour[v] == 1])
    li = {v: k for k, v in enumerate(left)}
    ri = {v: k for k, v in enumerate(right)}
    rows, cols = [], []
    for u in left:
        for v in adj[u]:
            rows.append(li[u])
            cols.append(ri[v])
    M = csr_matrix((np.ones(len(rows), np.int8), (rows, cols)),
                   shape=(len(left), len(right)))
    match = maximum_bipartite_matching(M, perm_type="column")
    pairs = []
    for k, m in enumerate(match):
        if m >= 0:
            pairs.append((left[k], right[m]))
    print("MAXIMUM matching: %d pairs (covers %d pads)" % (len(pairs), 2 * len(pairs)))
else:
    # greedy by ascending degree, then try to improve
    deg = {v: len(adj[v]) for v in adj}
    used = set()
    pairs = []
    for u in sorted(adj, key=lambda v: deg[v]):
        if u in used:
            continue
        cand = [v for v in adj[u] if v not in used]
        if not cand:
            continue
        v = min(cand, key=lambda w: deg[w])
        used.add(u)
        used.add(v)
        pairs.append((u, v))
    print("greedy-by-degree matching: %d pairs (covers %d pads)"
          % (len(pairs), 2 * len(pairs)))

singles = [i for i in range(N) if i not in {x for p in pairs for x in p}]
print("\nresult: %d pairs + %d singles = %d vias (greedy gave 1209 + 1232 = 2441)"
      % (len(pairs), len(singles), len(pairs) + len(singles)))
json.dump({"pairs": [[int(a), int(b)] for a, b in pairs],
           "singles": [int(x) for x in singles],
           "radius": RADIUS},
          open(os.path.join(HERE, "maxmatch.json"), "w"))
print("wrote maxmatch.json")
