"""Silkscreen text to board edge check (requirement H-21, owner 2026-12-02).
Every visible text on F/B.Silkscreen (board texts, text boxes, footprint reference/value/fields/texts) must keep at
least MIN mm between its drawn strokes and the board outline (Edge.Cuts, holes and cut-outs included).
Distance is measured on KiCad's own silk polygon of the text (TransformShapeToPolygon: the strokes, or for knockout
text the filled box around them), by bisection on SHAPE_POLY_SET.Collide against every outline segment.
Usage: silkedge.py board.kicad_pcb [--min 1.0] [--check] [--all]   (--all prints every text, not only violations)"""
import sys, pcbnew

M = 1e6


def texts(b):
    silk = (pcbnew.F_SilkS, pcbnew.B_SilkS)
    for d in b.GetDrawings():
        if isinstance(d, (pcbnew.PCB_TEXT, pcbnew.PCB_TEXTBOX)) and d.GetLayer() in silk and d.IsVisible():
            yield 'board', d
    for f in b.GetFootprints():
        items = list(f.GetFields()) + [x for x in f.GraphicalItems() if isinstance(x, (pcbnew.PCB_TEXT, pcbnew.PCB_TEXTBOX))]
        for t in items:
            if t.GetLayer() in silk and t.IsVisible() and t.GetText().strip():
                yield f.GetReference(), t


def edge_segs(b):
    ps = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(ps, False)
    segs = []
    for i in range(ps.OutlineCount()):
        chains = [ps.Outline(i)] + [ps.Hole(i, h) for h in range(ps.HoleCount(i))]
        for ch in chains:
            for k in range(ch.SegmentCount()):
                segs.append(ch.CSegment(k))
    return segs


def dist(shape, segs, hi=5.0):
    """smallest clearance (mm) at which the shape touches any outline segment, capped at hi"""
    def hit(c):
        return any(shape.Collide(s, int(c * M)) for s in segs)
    if not hit(hi):
        return hi
    lo = 0.0
    if hit(0):
        return 0.0
    for _ in range(14):
        mid = (lo + hi) / 2
        if hit(mid): hi = mid
        else: lo = mid
    return round(hi, 3)


def run(path, mn=1.0):
    b = pcbnew.LoadBoard(path)
    segs = edge_segs(b)
    out = []
    for owner, t in texts(b):
        L = t.GetLayer()
        ps = pcbnew.SHAPE_POLY_SET()
        t.TransformShapeToPolygon(ps, L, 0, int(0.005 * M), pcbnew.ERROR_INSIDE)
        d = dist(ps, segs)
        p = t.GetPosition()
        out.append(dict(owner=owner, text=t.GetShownText(True) if hasattr(t, 'GetShownText') else t.GetText(),
                        layer=b.GetLayerName(L), at=(round(p.x / M, 3), round(p.y / M, 3)), dist=d, ok=d >= mn - 1e-3,
                        uuid=t.m_Uuid.AsString(), knockout=bool(t.IsKnockout())))
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    mn = float(a[a.index('--min') + 1]) if '--min' in a else 1.0
    res = run(a[0], mn)
    bad = [r for r in res if not r['ok']]
    for r in sorted(res if '--all' in a else bad, key=lambda r: r['dist']):
        print(('OK  ' if r['ok'] else 'BAD ') + f"{r['dist']:5.2f} mm  {r['layer']:13s} {r['owner']:6s} {r['text']!r:24s} at {r['at']}" + (' knockout' if r['knockout'] else ''))
    print(f'silk texts {len(res)}, closer than {mn} mm to the edge: {len(bad)}')
    sys.exit(1 if ('--check' in a and bad) else 0)
