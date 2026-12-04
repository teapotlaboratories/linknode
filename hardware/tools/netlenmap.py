"""Longest nets (owner 2026-12-03: "what's the longest net? ... highlight some of the longest net with different colours").
Net length = total routed track length per net, all copper layers, every branch (KiCad Net Inspector "track length",
via barrels not counted). Longest pad-to-pad path is also computed (shortest copper path between two pads of the net,
max over pad pairs; zones ignored).
Draws a whole-board map: all other copper light grey, the chosen nets in the reference categorical palette
(dataviz palette.md, light: blue, orange, aqua, yellow, magenta, green, violet, red), legend with lengths.
Usage: python3 netlenmap.py board out.png [--signals] [--n 8] [--csv out.csv]
  default: longest nets except GND (its tracks are stubs into the pour); --signals: only nets outside the Power and SoCPower classes"""
import sys, math, heapq, collections, csv, pcbnew
from PIL import Image, ImageDraw, ImageFont
a=sys.argv[1:]; B,OUT=a[0],a[1]; SIG='--signals' in a; N=int(a[a.index('--n')+1]) if '--n' in a else 8
M=1e6; b=pcbnew.LoadBoard(B)
L=collections.defaultdict(float); VI=collections.Counter(); segs=collections.defaultdict(list)
for t in b.GetTracks():
    n=t.GetNetname()
    if t.GetClass()=='PCB_VIA': VI[n]+=1; segs[n].append(('v',t))
    else: L[n]+=t.GetLength()/M; segs[n].append(('t',t))
cls={n: b.FindNet(n).GetNetClassName() for n in L}
pads=collections.defaultdict(list)
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetNetname(): pads[p.GetNetname()].append(p)
def p2p(n):
    """longest shortest path between two pads along tracks (graph on rounded track ends, 0.001 mm)"""
    G=collections.defaultdict(list); key=lambda v:(round(v.x/1000),round(v.y/1000))
    tr=[t for k,t in segs[n] if k=='t']; vs=[t for k,t in segs[n] if k=='v']
    nodes=set()
    for t in tr:
        u,v=key(t.GetStart()),key(t.GetEnd()); w=t.GetLength()/M; G[u].append((v,w)); G[v].append((u,w)); nodes|={u,v}
    # copper that touches without shared end points (KiCad connects by overlap): ends closer than 0.2 mm, and an end on
    # another segment's centre line (T junction) -> join with the true distance
    nl=list(nodes)
    for i in range(len(nl)):
        for j in range(i+1,len(nl)):
            dd=math.dist(nl[i],nl[j])/1000
            if dd<0.2: G[nl[i]].append((nl[j],dd)); G[nl[j]].append((nl[i],dd))
    for t in tr:
        s0,e0=key(t.GetStart()),key(t.GetEnd()); hw=t.GetWidth()/2/M
        for nd in nl:
            if nd in (s0,e0): continue
            ax,ay=s0; bx,by=e0; dx,dy=bx-ax,by-ay; L2=dx*dx+dy*dy
            if not L2: continue
            u=((nd[0]-ax)*dx+(nd[1]-ay)*dy)/L2
            if 0<u<1 and math.hypot(nd[0]-ax-u*dx, nd[1]-ay-u*dy)/1000<=hw:
                ln=t.GetLength()/M; G[nd]+= [(s0,u*ln),(e0,(1-u)*ln)]; G[s0].append((nd,u*ln)); G[e0].append((nd,(1-u)*ln))
    # vias join every track end within their pad; pads join every track end inside the pad shape
    def join(name, shape_hit):
        for nd in nodes:
            if shape_hit(pcbnew.VECTOR2I(nd[0]*1000,nd[1]*1000)): G[name].append((nd,0)); G[nd].append((name,0))
    for i,v in enumerate(vs): join(('via',i), lambda p,v=v: v.HitTest(p, 0))
    pn=[]
    for i,p in enumerate(pads[n]): join(('pad',i), lambda q,p=p: p.HitTest(q, 0)); pn.append(('pad',i))
    best=0
    for s in pn:
        dist={s:0}; h=[(0,0,s)]; cnt=0
        while h:
            d,_,u=heapq.heappop(h)
            if d>dist.get(u,1e9): continue
            for v,w in G[u]:
                if d+w<dist.get(v,1e9): dist[v]=d+w; cnt+=1; heapq.heappush(h,(d+w,cnt,v))
        for q in pn:
            if q!=s and q in dist: best=max(best,dist[q])
    return best
rank=[n for n,_ in sorted(L.items(), key=lambda kv:-kv[1]) if n!='GND' and (not SIG or 'Power' not in cls[n])]
top=rank[:N]
rows=[(n, L[n], p2p(n), VI[n], len(pads[n]), cls[n]) for n in rank[:max(N,20)]]
for r in rows: print(f'{r[1]:7.1f} mm total | {r[2]:6.1f} mm longest pad-to-pad | vias {r[3]:3d} pads {r[4]:3d} | {r[5]:8s} | {r[0]}')
if '--csv' in a:
    with open(a[a.index('--csv')+1],'w',newline='') as f:
        w=csv.writer(f); w.writerow(['net','total_mm','longest_pad_to_pad_mm','vias','pads','netclass']); [w.writerow([r[0],round(r[1],2),round(r[2],2),r[3],r[4],r[5]]) for r in rows]
PAL=['#257de0','#f47230','#00b894','#f2a600','#ee7fac','#008a17','#6a4ce2','#ec4647']
eb=b.GetBoardEdgesBoundingBox(); X0,Y0,X1,Y1=eb.GetLeft()/M,eb.GetTop()/M,eb.GetRight()/M,eb.GetBottom()/M
PX=24; LEG=560; W=int((X1-X0)*PX)+40+LEG; H=int((Y1-Y0)*PX)+40
im=Image.new('RGB',(W,H),'#ffffff'); d=ImageDraw.Draw(im)
T=lambda x,y:(20+(x-X0)*PX, 20+(y-Y0)*PX)
# board outline
for dr in b.GetDrawings():
    if dr.GetLayer()==pcbnew.Edge_Cuts:
        ps=pcbnew.SHAPE_POLY_SET(); dr.TransformShapeToPolygon(ps, pcbnew.Edge_Cuts, 0, 5000, pcbnew.ERROR_INSIDE)
        for k in range(ps.OutlineCount()):
            o=ps.Outline(k); d.line([T(o.CPoint(i).x/M,o.CPoint(i).y/M) for i in range(o.PointCount())]+[T(o.CPoint(0).x/M,o.CPoint(0).y/M)], fill='#c2c2c2', width=2)
GREY='#dedede'; PADG='#cfcfcf'
for f in b.GetFootprints():
    for p in f.Pads():
        ps=pcbnew.SHAPE_POLY_SET(); L0=pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu; p.TransformShapeToPolygon(ps, L0, 0, 5000, pcbnew.ERROR_INSIDE)
        for k in range(ps.OutlineCount()):
            o=ps.Outline(k); pts=[T(o.CPoint(i).x/M,o.CPoint(i).y/M) for i in range(o.PointCount())]
            if len(pts)>2: d.polygon(pts, fill=PADG)
def drawt(t, col, extra=0):
    if t.GetClass()=='PCB_VIA':
        x,y=T(t.GetPosition().x/M,t.GetPosition().y/M); r=max(2,0.25*PX)+extra; d.ellipse([x-r,y-r,x+r,y+r], fill=col)
    else:
        w=max(1,int(t.GetWidth()/M*PX))+extra; d.line([T(t.GetStart().x/M,t.GetStart().y/M),T(t.GetEnd().x/M,t.GetEnd().y/M)], fill=col, width=w)
        if extra:
            for q in (t.GetStart(),t.GetEnd()):
                x,y=T(q.x/M,q.y/M); r=w/2; d.ellipse([x-r,y-r,x+r,y+r], fill=col)
for t in b.GetTracks():
    if t.GetNetname() not in top: drawt(t, GREY)
for i,n in enumerate(top):
    for k,t in segs[n]: drawt(t, '#ffffff', 6)        # 2 px surface ring so crossings stay readable
    for k,t in segs[n]: drawt(t, PAL[i], 3)
    for p in pads[n]:
        x,y=T(p.GetPosition().x/M,p.GetPosition().y/M); d.ellipse([x-6,y-6,x+6,y+6], fill=PAL[i], outline='#ffffff', width=2)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22); FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
lx=int((X1-X0)*PX)+60; y=30
d.text((lx,y), 'Longest signal nets' if SIG else 'Longest nets (GND excluded)', fill='#191919', font=FB); y+=40
d.text((lx,y), 'routed track length, all layers', fill='#666666', font=F); y+=46
for i,n in enumerate(top):
    d.rounded_rectangle([lx,y+4,lx+34,y+22], radius=4, fill=PAL[i])
    nm=n.split('/')[-1]
    if nm.startswith('Net-('): nm='QON ('+nm[5:].split('-')[0]+', PWR button)' if 'QON' in nm else nm
    d.text((lx+48,y), f'{nm}', fill='#191919', font=FB)
    d.text((lx+48,y+30), f'{L[n]:.1f} mm, {len(pads[n])} pads, {VI[n]} vias', fill='#666666', font=F); y+=76
d.text((lx,y+10), 'other copper: grey', fill='#666666', font=F)
im.save(OUT); print('written', OUT, im.size)
