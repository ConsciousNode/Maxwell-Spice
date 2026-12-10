# Provenance: copied from ConsciousNode/Triton-card-computer kicad/ses_open_map.py (Kehai Interim, MIT), with one
# change for this audit: PLACE_FROM_DSN=1 reads placement from the .dsn, because MAXWELL-SPICE sessions carry no
# placement section. Checked: both modes give 399 unconnected on Memory-6U-placed2 + Freerouting pass 7.
# usage: python3 kicad/ses_open_map.py <board.dsn> <session.ses> x
# Independent connectivity check of a Freerouting session: DSN fixed copper + SES copper, planes from the DSN.
# Writes unrouted-x.json (per-net breaks, stranded pins). Agrees with KiCad (ses_kicad_count.py) on Memory pass 7: 399 vs 398.
# Map unrouted connections on the Memory card: DSN (library, nets, planes) + SES (placement, routed copper).
# Units: everything converted to um. Coordinates: Specctra (y up).
import re, sys, math, json, collections
DSN, SES = sys.argv[1], sys.argv[2]
MIRROR = sys.argv[3] if len(sys.argv) > 3 else 'x'   # how back-side images are mirrored (validated by pin hit rate)

def parse(path):
    toks = re.findall(r'\(|\)|"[^"]*"|[^\s()]+', open(path).read())
    stack = [[]]
    for t in toks:
        if t == '(': stack.append([])
        elif t == ')': x = stack.pop(); stack[-1].append(x)
        else: stack[-1].append(t.strip('"'))
    return stack[0][0]

def find(node, head):
    return [c for c in node if isinstance(c, list) and c and c[0] == head]

def first(node, head):
    r = find(node, head); return r[0] if r else None

d = parse(DSN); s = parse(SES)
LAYERS = ['F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu']
struct = first(d, 'structure')
planes = {p[1]: p[2][1] for p in find(struct, 'plane')}          # net -> layer

lib = first(d, 'library')
pad = {}   # padstack -> (layers set or 'T'/'A', halfw, halfh)
for ps in find(lib, 'padstack'):
    name = ps[1]; shapes = find(ps, 'shape'); lays = set(); hw = hh = 0
    for sh in shapes:
        g = sh[1]; lays.add(g[1])
        if g[0] == 'circle': hw = hh = max(hw, float(g[2]) / 2)
        elif g[0] == 'rect': hw = max(hw, (float(g[4]) - float(g[2])) / 2); hh = max(hh, (float(g[5]) - float(g[3])) / 2)
        elif g[0] == 'polygon':
            xs = [float(v) for v in g[3::2]]; ys = [float(v) for v in g[4::2]]
            hw = max(hw, (max(xs) - min(xs)) / 2); hh = max(hh, (max(ys) - min(ys)) / 2)
    pad[name] = (lays, hw, hh)

images = {}
for im in find(lib, 'image'):
    pins = {}
    for p in find(im, 'pin'):
        rest = p[1:]; ps = rest[0]; rest = rest[1:]; rot = 0.0
        if isinstance(rest[0], list): rot = float(rest[0][1]); rest = rest[1:]
        pins[rest[0]] = (ps, float(rest[1]), float(rest[2]), rot)
    images[im[1]] = pins

place = {}   # ref -> (image, x, y, side, rot)
res = 10.0
# (audit copy, 2026-12-10) PLACE_FROM_DSN=1: take placement from the DSN (um), for sessions with no placement section
import os
if os.environ.get('PLACE_FROM_DSN'):
    for comp in find(first(d, 'placement'), 'component'):
        for pl in find(comp, 'place'):
            place[pl[1]] = (comp[1] if isinstance(comp[1], str) else '', float(pl[2]), float(pl[3]), pl[4], float(pl[5]))
else:
    sp = first(s, 'placement')
    for comp in find(sp, 'component'):
        for pl in find(comp, 'place'):
            place[pl[1]] = (comp[1] if isinstance(comp[1], str) else '', float(pl[2]) / res, float(pl[3]) / res, pl[4], float(pl[5]))

def pin_geom(ref, pid):
    im, x, y, side, rot = place[ref]
    ps, px, py, prot = images[im][pid]
    lays, hw, hh = pad[ps]
    if side == 'back':
        if MIRROR == 'x': px = -px
        else: py = -py
        lays = {('B.Cu' if l == 'F.Cu' else 'F.Cu' if l == 'B.Cu' else l) for l in lays} if len(lays) < 6 else lays
    a = math.radians(rot); c, sn = math.cos(a), math.sin(a)
    gx, gy = x + px * c - py * sn, y + px * sn + py * c
    ang = (rot + prot) % 180
    if 45 < ang < 135: hw, hh = hh, hw
    return gx, gy, lays, hw, hh

nets = {}
for n in find(first(d, 'network'), 'net'):
    pins = first(n, 'pins'); nets[n[1]] = [tuple(p.rsplit('-', 1)) for p in pins[1:]] if pins else []

wires = collections.defaultdict(list); vias = collections.defaultdict(list)
for n in ([] if len(sys.argv) > 4 else find(first(first(s, 'routes'), 'network_out'), 'net')):
    for w in find(n, 'wire'):
        pth = first(w, 'path'); lay, wd = pth[1], float(pth[2]) / res
        pts = [(float(pth[i]) / res, float(pth[i + 1]) / res) for i in range(3, len(pth) - 1, 2)]
        for a, b in zip(pts, pts[1:]): wires[n[1]].append((lay, wd, a, b))
    for v in find(n, 'via'): vias[n[1]].append((float(v[2]) / res, float(v[3]) / res))

dw = first(d, 'wiring')
for w in find(dw, 'wire'):
    pth = first(w, 'path'); nn = first(w, 'net')[1]; lay, wd = pth[1], float(pth[2])
    pts = [(float(pth[i]), float(pth[i + 1])) for i in range(3, len(pth) - 1, 2)]
    for a, b in zip(pts, pts[1:]): wires[nn].append((lay, wd, a, b))
for v in find(dw, 'via'):
    nn = first(v, 'net')[1]; vias[nn].append((float(v[2]), float(v[3])))
class UF:
    def __init__(s): s.p = {}
    def f(s, x):
        s.p.setdefault(x, x)
        while s.p[x] != x: s.p[x] = s.p[s.p[x]]; x = s.p[x]
        return x
    def u(s, a, b): s.p[s.f(a)] = s.f(b)

def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p; dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

TOL = 2.0
hits = total_ends = 0
report = []; unrouted = 0; per_net = {}
for net, pins in nets.items():
    if len(pins) < 2 and net not in planes: continue
    uf = UF(); geo = {}
    for ref, pid in pins:
        if ref in place: geo[('p', ref, pid)] = pin_geom(ref, pid)
    W = wires.get(net, []); V = vias.get(net, [])
    for i, (lay, wd, a, b) in enumerate(W):
        uf.f(('w', i))
        for e in (a, b):
            total_ends += 1; hit = False
            for k, (gx, gy, lays, hw, hh) in geo.items():
                if lay in lays and abs(e[0] - gx) <= hw + TOL and abs(e[1] - gy) <= hh + TOL: uf.u(('w', i), k); hit = True
            for j, v in enumerate(V):
                if math.hypot(e[0] - v[0], e[1] - v[1]) <= 300: uf.u(('w', i), ('v', j)); hit = True
            for j, (l2, w2, a2, b2) in enumerate(W):
                if j != i and l2 == lay and seg_dist(e, a2, b2) <= w2 / 2 + TOL: uf.u(('w', i), ('w', j)); hit = True
            hits += hit
    for j, v in enumerate(V):
        uf.f(('v', j))
        for k, (gx, gy, lays, hw, hh) in geo.items():
            if abs(v[0] - gx) <= hw and abs(v[1] - gy) <= hh: uf.u(('v', j), k)
        if net in planes: uf.u(('v', j), 'plane')
    for k, (gx, gy, lays, hw, hh) in geo.items():
        uf.f(k)
        if net in planes and planes[net] in lays: uf.u(k, 'plane')
    groups = collections.defaultdict(list)
    for k in geo: groups[uf.f(k)].append(k)
    gl = sorted(groups.values(), key=len, reverse=True)
    if len(gl) > 1:
        unrouted += len(gl) - 1; per_net[net] = len(gl) - 1
        for g in gl[1:]:
            for k in g:
                gx, gy, lays, hw, hh = geo[k]; report.append((net, k[1], k[2], gx, gy, place[k[1]][3]))
print(f'mirror={MIRROR} wire ends touching something: {hits}/{total_ends} = {hits/max(1,total_ends):.4f}')
print('nets with breaks:', len(per_net), ' unrouted connections:', unrouted)
json.dump({'per_net': per_net, 'stranded_pins': report}, open(f'unrouted-{MIRROR}{"-base" if len(sys.argv) > 4 else ""}.json', 'w'))
