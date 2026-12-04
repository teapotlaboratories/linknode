"""T92b (2026-12-02): replace router staircases with straight octilinear runs (H-20, 45-degree rule, "no jagged route").
For each given net, every track chain on one layer (ends at pads, vias, T-junctions, width changes) is rebuilt greedily:
from point i, the farthest later point j that can be reached by a 1- or 2-segment path (straight/45-degree leg plus a
45-degree or straight leg) whose turns, including the joins to the neighbouring kept segments, are all 0 or 45 degrees,
and which clears all other-net copper on that layer (KiCad's effective shapes, clearance CLR, or USBKEEP to the USB nets
for the HDG 20 mil rule). Arcs are left alone. Usage: destair.py in.kicad_pcb out.kicad_pcb NET[,NET...] [--clr 0.15] [--usbkeep 0.5]"""
import sys, math, collections, pcbnew

IN, OUT, NETS = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
opt = {sys.argv[i]: sys.argv[i + 1] for i in range(4, len(sys.argv) - 1) if sys.argv[i].startswith('--')}
CLR = float(opt.get('--clr', 0.15)); USBK = float(opt.get('--usbkeep', 0.5))
USB = {'/SoC/USB_DP', '/SoC/USB_DN', '/SoC/USB_SOC_DP', '/SoC/USB_SOC_DN', '/USB and Charger/USB_CONN_DP', '/USB and Charger/USB_CONN_DN'}
M = 1e6
b = pcbnew.LoadBoard(IN); KEEP = []
V = lambda p: pcbnew.VECTOR2I(int(round(p[0] * M)), int(round(p[1] * M)))
P = lambda v: (round(v.x / M, 4), round(v.y / M, 4))


def obstacles(L, net):
    out = []
    for t in b.GetTracks():
        if t.GetNetname() == net or not t.IsOnLayer(L): continue
        out.append((t.GetBoundingBox(), t.GetEffectiveShape(L), t.GetNetname()))
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname() == net or not p.IsOnLayer(L): continue
            out.append((p.GetBoundingBox(), p.GetEffectiveShape(L), p.GetNetname()))
    return out


def clear(a, c, w, L, obs):
    t = pcbnew.PCB_TRACK(b); t.SetStart(V(a)); t.SetEnd(V(c)); t.SetWidth(w); t.SetLayer(L)
    sh = t.GetEffectiveShape(L); bb = t.GetBoundingBox(); bb.Inflate(int(USBK * M))
    for obb, osh, on in obs:
        if not bb.Intersects(obb): continue
        if sh.Collide(osh, int((USBK if on in USB else CLR) * M) - 1): return False
    return True


def ang(u, v):
    a = math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]))
    return abs(a)


def octo(d):
    if math.hypot(*d) < 1e-6: return True
    a = math.degrees(math.atan2(d[1], d[0])) % 45
    return min(a, 45 - a) < 0.05


def paths(a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    if octo((dx, dy)): return [[a, c]]
    m = min(abs(dx), abs(dy)); sx = math.copysign(1, dx); sy = math.copysign(1, dy)
    k1 = (round(a[0] + sx * m, 4), round(a[1] + sy * m, 4))              # diagonal first
    k2 = (round(c[0] - sx * m, 4), round(c[1] - sy * m, 4))              # straight first
    return [[a, k1, c], [a, k2, c]]


def turns_ok(pts, before, after):
    seq = ([before] if before else []) + pts + ([after] if after else [])
    for p0, p1, p2 in zip(seq, seq[1:], seq[2:]):
        u = (p1[0] - p0[0], p1[1] - p0[1]); v = (p2[0] - p1[0], p2[1] - p1[1])
        if math.hypot(*u) < 1e-6 or math.hypot(*v) < 1e-6: continue
        if ang(u, v) not in (0,) and abs(ang(u, v) - 45) > 0.05 and ang(u, v) > 0.05: return False
    return all(octo((q[0] - p[0], q[1] - p[1])) for p, q in zip(pts, pts[1:]))


stats = collections.Counter()
for net in NETS:
    for L in (pcbnew.F_Cu, pcbnew.B_Cu):
        segs = [t for t in b.GetTracks() if t.GetNetname() == net and t.GetClass() == 'PCB_TRACK' and t.GetLayer() == L]
        if not segs: continue
        deg = collections.Counter()
        for t in segs: deg[P(t.GetStart())] += 1; deg[P(t.GetEnd())] += 1
        stops = {k for k, n in deg.items() if n != 2}
        for t in b.GetTracks():
            if t.GetNetname() == net and t.GetClass() == 'PCB_VIA': stops.add(P(t.GetPosition()))
        for f in b.GetFootprints():
            for p in f.Pads():
                if p.GetNetname() != net or not p.IsOnLayer(L): continue
                for k in list(deg):
                    if p.HitTest(V(k)): stops.add(k)
        adj = collections.defaultdict(list)
        for t in segs: adj[P(t.GetStart())].append(t); adj[P(t.GetEnd())].append(t)
        used = set(); obs = obstacles(L, net)
        for s0 in sorted(stops):
            for t0 in adj[s0]:
                if t0.m_Uuid.AsString() in used: continue
                chain = [t0]; pts = [s0]; cur = s0; t = t0; widths = {t0.GetWidth()}
                while True:
                    used.add(t.m_Uuid.AsString())
                    nxt = P(t.GetEnd()) if P(t.GetStart()) == cur else P(t.GetStart())
                    pts.append(nxt); cur = nxt
                    if cur in stops: break
                    cand = [x for x in adj[cur] if x.m_Uuid.AsString() not in used]
                    if not cand: break
                    t = cand[0]; chain.append(t); widths.add(t.GetWidth())
                if len(chain) < 3 or len(widths) > 1: continue
                w = widths.pop(); new = [pts[0]]; i = 0
                while i < len(pts) - 1:
                    best = None
                    for j in range(len(pts) - 1, i, -1):
                        before = new[-2] if len(new) > 1 else None
                        after = pts[j + 1] if j + 1 < len(pts) else None
                        for pth in paths(pts[i], pts[j]):
                            if turns_ok(pth, before, after) and all(clear(a, c, w, L, obs) for a, c in zip(pth, pth[1:])):
                                best = (j, pth); break
                        if best: break
                    if not best: best = (i + 1, [pts[i], pts[i + 1]])
                    new += best[1][1:]; i = best[0]
                if len(new) - 1 >= len(chain): continue
                for x in chain: b.Remove(x); KEEP.append(x)
                for a, c in zip(new, new[1:]):
                    if math.dist(a, c) < 1e-4: continue
                    n = pcbnew.PCB_TRACK(b); n.SetStart(V(a)); n.SetEnd(V(c)); n.SetWidth(w); n.SetLayer(L); n.SetNet(b.FindNet(net)); b.Add(n)
                stats[net] += len(chain) - (len(new) - 1)
b.Save(OUT); print(dict(stats))
