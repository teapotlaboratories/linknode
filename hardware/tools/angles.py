"""Track angle check (requirement H-20, T91). Complements bend45.py, which only looks at bends inside chains of one
(net, layer, width) between pads/vias.

For every node where same-net tracks on one copper layer meet (track ends, and track ends landing on another track's
copper = T-junction, whose trunk counts as two directions), the directions leaving the node are sorted and:
  - any two closer than 90 deg            -> ACUTE   (Y-branch at 45 deg, overlap / doubling back at 0 deg)
  - exactly two, 90 deg apart, not at a pad/via -> CORNER90 (a 90 deg turn must be two 45 deg bends)
  - a segment not at 0/45/90 deg          -> DIR
  - a segment shorter than 0.02 mm        -> TINY
A leg whose whole copper lies inside one pad or via of the node is hidden and ignored. At a pad/via, 90 deg between two
legs is a branch from that pad/via (allowed). Arcs (smooth deskew bumps) are skipped.
Usage: angles.py board.kicad_pcb [--check] [--json out.json] [--box x0,y0,x1,y1]"""
import sys, math, json, collections, pcbnew

TOL = 0.02  # mm: ends closer than this are one node


def run(path, box=None):
    return run_board(pcbnew.LoadBoard(path), box)


def run_board(b, box=None, detail=False):
    M = 1e6
    segs, out = [], []
    for t in b.GetTracks():
        if t.GetClass() != 'PCB_TRACK':
            continue
        s, e = t.GetStart(), t.GetEnd()
        segs.append(dict(t=t, net=t.GetNetname(), L=t.GetLayer(), a=(s.x / M, s.y / M), c=(e.x / M, e.y / M),
                         w=t.GetWidth() / M, id=t.m_Uuid.AsString()))
    arcs_ends = set()
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_ARC':
            for p in (t.GetStart(), t.GetEnd()):
                arcs_ends.add((t.GetNetname(), t.GetLayer(), round(p.x / M / TOL), round(p.y / M / TOL)))
    pads = collections.defaultdict(list)
    for f in b.GetFootprints():
        for p in f.Pads():
            pads[p.GetNetname()].append(p)
    vias = collections.defaultdict(list)
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_VIA':
            q = t.GetPosition()
            vias[t.GetNetname()].append(((q.x / M, q.y / M), t.GetWidth(pcbnew.F_Cu) / 2 / M))

    def inbox(p):
        return box is None or (box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3])

    def V(p):
        return pcbnew.VECTOR2I(int(round(p[0] * M)), int(round(p[1] * M)))

    def holders(net, L, p):
        """pads/vias of the net whose copper contains point p on layer L"""
        h = []
        for pd in pads.get(net, ()):
            if pd.IsOnLayer(L) and pd.HitTest(V(p)):
                h.append(('pad', pd))
        for c, r in vias.get(net, ()):
            if math.dist(c, p) <= r + 1e-4:
                h.append(('via', (c, r)))
        return h

    def leg_hidden(sg, h):
        """whole copper of segment sg inside one holder"""
        a, c, w = sg['a'], sg['c'], sg['w']
        dx, dy = c[0] - a[0], c[1] - a[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L * w / 2, dx / L * w / 2
        ux, uy = dx / L * w / 2, dy / L * w / 2
        pts = [(a[0] + sx * nx - ux, a[1] + sx * ny - uy) for sx in (-1, 1)] + \
              [(c[0] + sx * nx + ux, c[1] + sx * ny + uy) for sx in (-1, 1)]
        for kind, o in h:
            if kind == 'pad':
                if all(o.HitTest(V(p)) for p in pts):
                    return True
            else:
                cc, r = o
                if all(math.dist(cc, p) <= r + 1e-4 for p in pts):
                    return True
        return False

    # DIR / TINY
    for sg in segs:
        dx, dy = sg['c'][0] - sg['a'][0], sg['c'][1] - sg['a'][1]
        ln = math.hypot(dx, dy)
        if not inbox(sg['a']):
            continue
        if ln < TOL:
            out.append(dict(kind='TINY', net=sg['net'], layer=b.GetLayerName(sg['L']), at=sg['a'], len=round(ln, 4), ids=[sg['id']]))
            continue
        ang = math.degrees(math.atan2(dy, dx)) % 45
        if min(ang, 45 - ang) > 0.05:
            out.append(dict(kind='DIR', net=sg['net'], layer=b.GetLayerName(sg['L']), at=sg['a'], ids=[sg['id']]))
    # nodes: cluster track ends
    G = collections.defaultdict(list)  # (net, L) -> segs
    for sg in segs:
        if math.dist(sg['a'], sg['c']) >= TOL:
            G[(sg['net'], sg['L'])].append(sg)
    for (net, L), lst in G.items():
        nodes = []  # [pt, [(sg, dir_from_node)]]
        for sg in lst:
            for p, q in ((sg['a'], sg['c']), (sg['c'], sg['a'])):
                d = math.atan2(q[1] - p[1], q[0] - p[0])
                for nd in nodes:
                    if math.dist(nd[0], p) < TOL:
                        nd[1].append((sg, d))
                        break
                else:
                    nodes.append([p, [(sg, d)]])
        # T-junctions: a node point on another segment's copper (not at its ends)
        for nd in nodes:
            p = nd[0]
            for sg in lst:
                if any(sg is x for x, _ in nd[1]):
                    continue
                a, c = sg['a'], sg['c']
                dx, dy = c[0] - a[0], c[1] - a[1]
                L2 = dx * dx + dy * dy
                u = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2
                if u <= 0 or u >= 1:
                    continue
                q = (a[0] + u * dx, a[1] + u * dy)
                if math.dist(p, q) > sg['w'] / 2 + 1e-4:
                    continue
                if math.dist(q, a) < TOL or math.dist(q, c) < TOL:
                    continue
                d = math.atan2(dy, dx)
                nd[1].append((sg, d))
                nd[1].append((sg, d + math.pi))
        for p, legs in nodes:
            if len(legs) < 2 or not inbox(p):
                continue
            if (net, L, round(p[0] / TOL), round(p[1] / TOL)) in arcs_ends:
                continue
            h = holders(net, L, p)
            vis = [(sg, d) for sg, d in legs if not (h and leg_hidden(sg, h))]
            if len(vis) < 2:
                continue
            angs = sorted(math.degrees(d) % 360 for _, d in vis)
            gaps = [(angs[(i + 1) % len(angs)] - angs[i]) % 360 for i in range(len(angs))]
            if len(angs) == 2:
                gaps = [min(gaps[0], 360 - gaps[0])]
            mg = min(gaps)
            ids = sorted({sg['id'] for sg, _ in vis})
            rec = dict(net=net, layer=b.GetLayerName(L), at=(round(p[0], 4), round(p[1], 4)), angle=round(mg, 1),
                       legs=len(vis), at_padvia=bool(h), ids=ids)
            if detail:
                rec['_legs'] = [(sg['t'], d) for sg, d in vis]; rec['_pt'] = p; rec['_L'] = L
            if mg < 89.5:
                out.append(dict(kind='ACUTE', **rec))
            elif len(vis) == 2 and mg < 134.5 and not h:
                out.append(dict(kind='CORNER90', **rec))
    return out


if __name__ == '__main__':
    args = sys.argv[1:]
    box = None
    if '--box' in args:
        i = args.index('--box'); box = [float(v) for v in args[i + 1].split(',')]; del args[i:i + 2]
    js = None
    if '--json' in args:
        i = args.index('--json'); js = args[i + 1]; del args[i:i + 2]
    check = '--check' in args
    args = [a for a in args if a != '--check']
    res = run(args[0], box)
    cnt = collections.Counter(r['kind'] for r in res)
    if js:
        json.dump(res, open(js, 'w'), indent=1)
    if check:
        print(json.dumps(dict(bad=len(res), **cnt)))
    else:
        for r in res:
            print(r['kind'], r['net'], r['layer'], r['at'], r.get('angle', r.get('len', '')), 'pad/via' if r.get('at_padvia') else '')
        print(dict(cnt), 'total', len(res))
    sys.exit(1 if (check and res) else 0)
