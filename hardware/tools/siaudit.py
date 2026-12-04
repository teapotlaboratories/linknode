"""Signal-integrity audit of the fast nets (2026-12-03, owner: "all signal especially fast signal integrity ok?").
Per net of each fast group: track widths used (per layer, with length), vias, total copper, the reference plane under
every segment (F.Cu -> In1 fill, B.Cu -> In2 fill, In2 -> B.Cu fill; sampled every 0.2 mm on the saved zone fill:
run on a refilled board), and spacing to other signal copper on the same layer (GND excluded; pair partner excluded):
length where the edge gap is under 2W (the 3W centre rule) and the closest neighbour. Pairs: edge gap P-N along the run.
Usage: python3 siaudit.py <board.kicad_pcb> [--json out.json]"""
import sys, math, json, re, collections, pcbnew
sys.path.insert(0, __import__('os').path.dirname(__file__))
from geomlib import Geo, dist, CU
B = sys.argv[1]; b = pcbnew.LoadBoard(B); M = 1e6
eb = b.GetBoardEdgesBoundingBox(); g = Geo(b, (eb.GetLeft()/M, eb.GetTop()/M, eb.GetRight()/M, eb.GetBottom()/M))
F, I1, I2, BC = pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu
REF = {F: I1, BC: I2, I2: BC, I1: F}
fills = {L: [] for L in CU}
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for L in z.GetLayerSet().Seq():
        if L in fills: fills[L].append((z.GetAssignedPriority(), z.GetNetname(), z.GetFilledPolysList(L)))
for L in fills: fills[L].sort(key=lambda r: -r[0])
def refnet(L, x, y):
    v = pcbnew.VECTOR2I(int(x*M), int(y*M))
    for _, net, ps in fills[REF[L]]:
        if ps.Contains(v): return net
    return 'VOID'
GROUPS = [
    ('USB 2.0 HS (90 ohm diff)', r'^/SoC/USB_(SOC_)?D[PN]$|^/USB and Charger/USB_CONN_D[PN]$'),
    ('microSD (SD50)', r'^/SoC/SD_(CLK|CMD|D[0-3])$|SDMMC_CLK'),
    ('HaLow SDIO (SD50)', r'^/HaLow/HALOW_SDIO_|SDIO_CLK_M0'),
    ('ESP32-C5 SPI', r'C5_SPI_|SPI1_CLK|SPI1_C'),
    ('Ethernet (FPC A, 100 ohm diff)', r'^/Expansion/ETH_'),
    ('Expansion SPI0', r'^/Expansion/SPI0_'),
    ('RF (RF50)', r'^/Antenna/HALOW_ANT$|C901-Pad2|C903-Pad1|J901-In|J20-In'),
    ('Crystals', r'OSC_|XIN|XOUT'),
]
nets = sorted({n for n in b.GetNetsByName().keys() for _ in [0]} if False else {str(k) for k in b.GetNetsByName().keys()})
tracks = collections.defaultdict(list); vias = collections.Counter()
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA': vias[t.GetNetname()] += 1
    elif t.GetClass() == 'PCB_TRACK': tracks[t.GetNetname()].append(t)
    else:   # arc: treat as its chord for sampling (deskew bumps), length from KiCad
        tracks[t.GetNetname()].append(t)
def partner(n):
    for a, c in (('DP', 'DN'), ('DN', 'DP'), ('TXP', 'TXN'), ('TXN', 'TXP'), ('RXP', 'RXN'), ('RXN', 'RXP')):
        if n.endswith(a): return n[:-len(a)] + c
    return None
def audit(n):
    out = {'widths': collections.Counter(), 'len': 0.0, 'vias': vias[n], 'ref': collections.Counter(), 'near2w': 0.0,
           'closest': (9, ''), 'pairgap': collections.Counter()}
    pn = partner(n)
    for t in tracks[n]:
        L = t.GetLayer(); w = t.GetWidth()/M; a = (t.GetStart().x/M, t.GetStart().y/M); c = (t.GetEnd().x/M, t.GetEnd().y/M)
        Ls = b.GetLayerName(L); ln = t.GetLength()/M; out['widths'][(Ls, round(w, 3))] += ln; out['len'] += ln
        k = max(1, int(math.dist(a, c)/0.2))
        for i in range(k):
            s = (i + 0.5)/k; p = (a[0] + (c[0]-a[0])*s, a[1] + (c[1]-a[1])*s); step = ln/k
            out['ref'][(Ls, refnet(L, *p))] += step
            G = ('pt', p, w/2); best = (9, ''); gap = 9
            for r in g.near(L, (p[0], p[1], p[0], p[1]), 1.5):
                n2 = r[0]
                if n2 == n or n2 == '' or r[4] == 'keepout': continue
                d = dist(G, r[1])
                if n2 == pn: gap = min(gap, d); continue
                if n2 == 'GND': continue
                if d < best[0]: best = (d, n2)
            if best[0] < 2*w: out['near2w'] += step
            if best[0] < out['closest'][0]: out['closest'] = (round(best[0], 3), best[1])
            if pn and gap < 1.0: out['pairgap'][round(gap, 2)] += step
    return out
REP = {}
for title, rx in GROUPS:
    sel = [n for n in nets if re.search(rx, n) and tracks[n]]
    print('\n==', title, f'({len(sel)} nets)')
    for n in sel:
        o = audit(n); REP[n] = o
        ws = ', '.join(f'{L[0]}{w}:{l:.1f}' for (L, w), l in sorted(o['widths'].items(), key=lambda kv: -kv[1]))
        tot = sum(o['ref'].values()) or 1
        refs = ', '.join(f'{L[0]}/{rn}:{100*l/tot:.0f}%' for (L, rn), l in sorted(o['ref'].items(), key=lambda kv: -kv[1]))
        pg = ''
        if o['pairgap']:
            cl = sum(o['pairgap'].values()); main = max(o['pairgap'].items(), key=lambda kv: kv[1])
            pg = f' | pair gap {main[0]} mm over {main[1]:.1f} of {cl:.1f} mm coupled'
        print(f"{n}: {o['len']:.1f} mm, vias {o['vias']} | widths {ws} | ref {refs} | <2W to other signal {o['near2w']:.1f} mm, closest {o['closest'][0]} ({o['closest'][1][-22:]}){pg}")
if '--json' in sys.argv:
    json.dump({n: {'len': o['len'], 'vias': o['vias'], 'widths': {f'{k[0]} {k[1]}': v for k, v in o['widths'].items()},
                   'ref': {f'{k[0]} {k[1]}': v for k, v in o['ref'].items()}, 'near2w': o['near2w'], 'closest': o['closest']}
               for n, o in REP.items()}, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
