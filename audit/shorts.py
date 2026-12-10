# Provenance: written for this audit (Kehai Interim, 2026-12-10, MIT); reuses the parser in referee.py.
# Independent short check: segments of different nets on the same layer that intersect or come closer than
# (w1+w2)/2 (copper touching). Wires from SES (/10) + DSN fixed wiring. Grid-bucketed.
import sys, re, collections, math
exec(open(__import__('os').path.join(__import__('os').path.dirname(__file__), 'referee.py')).read().split("d = parse(DSN)")[0].replace("DSN, SES = sys.argv[1], sys.argv[2]","DSN, SES = sys.argv[1], sys.argv[2]"))
d = parse(sys.argv[1]); s = parse(sys.argv[2])
segs = []
for n in find(first(first(s, 'routes'), 'network_out'), 'net'):
    for w in find(n, 'wire'):
        p = first(w, 'path'); lay, wd = p[1], float(p[2]) / 10
        pts = [(float(p[i]) / 10, float(p[i+1]) / 10) for i in range(3, len(p) - 1, 2)]
        for a, b in zip(pts, pts[1:]): segs.append((n[1], lay, wd, a, b))
for w in find(first(d, 'wiring'), 'wire'):
    p = first(w, 'path'); nn = first(w, 'net')[1]; lay, wd = p[1], float(p[2])
    pts = [(float(p[i]), float(p[i+1])) for i in range(3, len(p) - 1, 2)]
    for a, b in zip(pts, pts[1:]): segs.append((nn, lay, wd, a, b))
def sd(a, b, c, e):   # distance between segments ab and ce
    def pd(p, a, b):
        dx, dy = b[0]-a[0], b[1]-a[1]; L = dx*dx+dy*dy
        t = 0 if L == 0 else max(0, min(1, ((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)); return math.hypot(p[0]-a[0]-t*dx, p[1]-a[1]-t*dy)
    def cr(o, p, q): return (p[0]-o[0])*(q[1]-o[1])-(p[1]-o[1])*(q[0]-o[0])
    if cr(a,b,c)*cr(a,b,e) < 0 and cr(c,e,a)*cr(c,e,b) < 0: return 0.0
    return min(pd(a,c,e), pd(b,c,e), pd(c,a,b), pd(e,a,b))
G = 2000.0; grid = collections.defaultdict(list)
for i, (n, l, w, a, b) in enumerate(segs):
    for gx in range(int(min(a[0],b[0])//G), int(max(a[0],b[0])//G)+1):
        for gy in range(int(min(a[1],b[1])//G), int(max(a[1],b[1])//G)+1): grid[(l,gx,gy)].append(i)
pairs = set(); netpairs = set()
for cell in grid.values():
    for x in range(len(cell)):
        for y in range(x+1, len(cell)):
            i, j = cell[x], cell[y]
            if (i, j) in pairs: continue
            n1, l1, w1, a1, b1 = segs[i]; n2, l2, w2, a2, b2 = segs[j]
            if n1 == n2: continue
            if sd(a1, b1, a2, b2) < (w1 + w2) / 2 - 1: pairs.add((i, j)); netpairs.add(tuple(sorted((n1, n2))))
print(f'segments {len(segs)}; copper-touching segment pairs of different nets: {len(pairs)}; distinct net pairs shorted: {len(netpairs)}')
