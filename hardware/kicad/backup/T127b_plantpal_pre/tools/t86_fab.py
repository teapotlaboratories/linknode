"""T86 (owner 2026-11-27): PCBWay fab + assembly files from hardware/kicad/linknode.kicad_pcb / .kicad_sch.
Outputs in hardware/kicad/production/: gerbers/ (copper F/In1/In2/B, masks, pastes, silks, Edge.Cuts; Protel
extensions; zones refilled on export), drill/ (Excellon PTH + NPTH, mm, Gerber X2 drill map), linknode_pos.csv
(fitted parts only, both sides, mm), linknode_bom_pcbway.csv (PCBWay BOM template columns). Fitted = not DNP, not
exclude-from-BOM, not board-only, not MH/TP/LOGO/J501 (same rules as docs/reports/cost/build.py).
Manufacturer/MPN come from docs/reports/cost/cost.json (LCSC data, 2026-11-23); missing ones are reported."""
import os, sys, csv, json, subprocess, collections, zipfile, xml.etree.ElementTree as ET
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
K = os.environ.get('T86_K', os.path.join(ROOT, 'hardware', 'kicad')); P = os.path.join(K, 'production'); BRD = os.path.join(K, 'linknode.kicad_pcb')
SCH = os.path.join(K, 'linknode.kicad_sch'); G = os.path.join(P, 'gerbers'); D = os.path.join(P, 'drill')
for d in (G, D): os.makedirs(d, exist_ok=True)
def run(*a): r = subprocess.run(['kicad-cli', *a], capture_output=True, text=True); print(' '.join(a[:3]), '->', r.returncode); assert r.returncode == 0, r.stderr[-800:]
LAYERS = 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts'
# Gerbers from a temporary copy with no solder paste on DNP pads (R26, R27, R403): the stencil must not print on
# pads nobody fills. The design file is not changed.
import tempfile, shutil, pcbnew as _pn
TMP = tempfile.mkdtemp(prefix='t86'); TB = os.path.join(TMP, 'linknode.kicad_pcb')
for f_ in os.listdir(K):
    if f_.startswith('linknode.kicad_') or f_ in ('fp-lib-table', 'sym-lib-table'): shutil.copy(os.path.join(K, f_), TMP)
_b = _pn.LoadBoard(TB); dnp = []
for _f in _b.GetFootprints():
    if not _f.IsDNP(): continue
    dnp.append(_f.GetReference())
    for _p in _f.Pads():
        ls = _p.GetLayerSet(); ls.removeLayer(_pn.F_Paste); ls.removeLayer(_pn.B_Paste); _p.SetLayerSet(ls)
_pn.ZONE_FILLER(_b).Fill(_b.Zones()); _b.Save(TB); print('no paste on DNP pads:', dnp)
run('pcb', 'export', 'gerbers', '--layers', LAYERS, '--subtract-soldermask', '--use-drill-file-origin', '-o', G + '/', TB)   # T120: same origin as drill and pos
shutil.rmtree(TMP)
run('pcb', 'export', 'drill', '--format', 'excellon', '--excellon-units', 'mm', '--excellon-separate-th', '--drill-origin', 'plot', '--generate-map', '--map-format', 'gerberx2', '-o', D + '/', BRD)
pos_all = os.path.join(P, '_pos_all.csv')
run('pcb', 'export', 'pos', '--format', 'csv', '--units', 'mm', '--side', 'both', '--exclude-dnp', '--use-drill-file-origin', '-o', pos_all, BRD)   # T118: origin = aux origin, board bottom-left corner
xmlp = os.path.join(P, '_netlist.xml'); run('sch', 'export', 'netlist', '--format', 'kicadxml', '-o', xmlp, SCH)
import pcbnew
b = pcbnew.LoadBoard(BRD); fit = {}
for f in b.GetFootprints():
    a = f.GetAttributes(); r = f.GetReference()
    if f.IsDNP() or a & pcbnew.FP_EXCLUDE_FROM_BOM or a & pcbnew.FP_BOARD_ONLY or r.startswith(('MH', 'TP', 'LOGO')) or r == 'J501': continue
    fit[r] = dict(side='bottom' if f.IsFlipped() else 'top', tht=bool(a & pcbnew.FP_THROUGH_HOLE), fp=f.GetFPIDAsString().split(':')[-1],
                  hyb=bool(a & pcbnew.FP_SMD) and any(p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and min(p.GetDrillSize().x, p.GetDrillSize().y) >= 500000 for p in f.Pads()))   # T120: SMD part with plated legs (J1); thermal vias (< 0.5 mm) do not count
rows = list(csv.DictReader(open(pos_all)))
with open(os.path.join(P, 'linknode_pos.csv'), 'w', newline='') as fo:
    w = csv.writer(fo); w.writerow(['Designator', 'Mid X (mm)', 'Mid Y (mm)', 'Rotation', 'Layer', 'Value', 'Package'])
    n = 0
    for r in rows:
        if r['Ref'] not in fit: continue
        w.writerow([r['Ref'], r['PosX'], r['PosY'], r['Rot'], 'Top' if r['Side'] == 'top' else 'Bottom', r['Val'], r['Package']]); n += 1
os.remove(pos_all)
OVERRIDE = {'C11092': {'brand': 'JUSHUO', 'mpn': 'AFC07-S24ECC-00'},   # FPC A/B (T55; requirement H-17): newer than cost.json
            'C277476': {'brand': 'YAGEO', 'mpn': 'CC0603KRX5R7BB475'},   # T112: replaces C19666 (stock 0, 2026-12-04)
            'C38898': {'brand': 'FH (Guangdong Fenghua)', 'mpn': '0603X106K100NT'},   # T127: replaces C19702 (stock 60, 2026-12-07)
            'C192432': {'brand': 'FH (Guangdong Fenghua)', 'mpn': '0402B224K160NT'},  # T127: replaces C16772 (stock 0, 2026-12-07)
            'C440198': {'brand': 'Murata Electronics', 'mpn': 'GRM21BR61H106KE43L'},   # T118: 10 uF 50 V input caps (C4/C5/C7-C9)
            'C16772': {'brand': 'Samsung Electro-Mechanics', 'mpn': 'CL05B224KO5NNNC'},   # T118: C81 220 nF
            'C25794': {'brand': 'UNI-ROYAL', 'mpn': '0402WGF5102TCE'}}   # T118: R51 51k
cost = {x['lcsc']: x for x in json.load(open(os.path.join(ROOT, 'docs', 'reports', 'cost', 'cost.json')))['bom_lines'] if x.get('lcsc')}
hal = [x for x in json.load(open(os.path.join(ROOT, 'docs', 'reports', 'cost', 'cost.json')))['bom_lines'] if 'HT-HC01' in x['value']]
cost.update(OVERRIDE)
root = ET.parse(xmlp).getroot(); groups = collections.OrderedDict(); missing = []
for c in root.iter('comp'):
    ref = c.get('ref')
    if ref not in fit: continue
    fl = {f.get('name'): (f.text or '') for f in c.iter('field')}
    val = c.findtext('value') or ''; lc = fl.get('LCSC', '').strip()
    key = lc or (val + '|' + fit[ref]['fp'])
    g = groups.setdefault(key, dict(refs=[], val=val, fp=fit[ref]['fp'], lcsc=lc, tht=fit[ref]['tht'], hyb=fit[ref]['hyb'], sides=set()))
    g['refs'].append(ref); g['sides'].add(fit[ref]['side'])
os.remove(xmlp)
natural = lambda r: (''.join(ch for ch in r if ch.isalpha()), int(''.join(ch for ch in r if ch.isdigit()) or 0))
# T127 (owner 2026-12-07): same columns as the PlantPal BOM (Distributor, Distributor Part Number, Distributor Link,
# Datasheet), plus Notes. Description and datasheet come from hardware/tools/lcsc_bom_info.json (LCSC product data).
info = json.load(open(os.path.join(ROOT, 'hardware', 'tools', 'lcsc_bom_info.json')))['parts']
HELTEC = dict(man='Heltec Automation', mpn='HT-HC01 V2 (902-928 MHz)', desc='Wi-Fi HaLow (802.11ah) module, Morse Micro MM6108 + FEM, 902-928 MHz option',
              dist='Heltec', dpn='HT-HC01 V2, frequency option 902-928 MHz', link='https://heltec.org/project/ht-hc01-v2-wifi-halow-module/',
              ds='https://resource.heltec.cn/download/HT-HC01_V2/Datasheet/HT-HC01_V2.pdf')   # owner 2026-12-07: PCBWay buys it (was consigned)
with open(os.path.join(P, 'linknode_bom_pcbway.csv'), 'w', newline='') as fo:
    w = csv.writer(fo)
    w.writerow(['Id', 'Designator', 'Quantity', 'Manufacturer', 'Manufacturer Part Number', 'Value', 'Part Description', 'Footprint', 'Type',
                'Distributor', 'Distributor Part Number', 'Distributor Link', 'Datasheet', 'Notes'])
    items = sorted(groups.items(), key=lambda kv: natural(sorted(kv[1]['refs'], key=natural)[0]))
    for i, (k, g) in enumerate(items, 1):
        c = cost.get(g['lcsc']); x = info.get(g['lcsc']); note = ''
        if g['lcsc'] and x:
            row = [x['brand'], x['mpn'], g['val'], x['desc'], 'LCSC', g['lcsc'], 'https://www.lcsc.com/product-detail/%s.html' % g['lcsc'], x['pdf'].split('?')[0] + '?productCode=' + g['lcsc']]
            if c and c.get('mpn') and c['mpn'].replace(' ', '') != x['mpn'].replace(' ', ''): missing.append(('MPN mismatch', g['lcsc'], c['mpn'], x['mpn']))
        elif 'HT-HC01' in g['val']:
            h = HELTEC; row = [h['man'], h['mpn'], g['val'], h['desc'], h['dist'], h['dpn'], h['link'], h['ds']]; note = 'Not stocked by LCSC: please buy from Heltec (link), 902-928 MHz option.'
        else: row = ['', '', g['val'], '', '', '', '', '']; missing.append((g['refs'], g['val'], g['lcsc']))
        if g['hyb']: note = (note + ' ' if note else '') + 'SMD signal pads + plated shell legs without paste: please hand-solder the shell legs.'
        if g['sides'] == {'bottom'}: note = (note + ' ' if note else '') + 'Bottom side.'
        elif len(g['sides']) > 1: note = (note + ' ' if note else '') + 'Both sides.'
        typ = 'THT' if g['tht'] else ('Hybrid' if g['hyb'] else 'SMD')
        w.writerow([i, ', '.join(sorted(g['refs'], key=natural)), len(g['refs'])] + row[:4] + [g['fp'], typ] + row[4:] + [note])
    if dnp:   # PlantPal lists not-fitted parts as one DNP line
        fps = sorted({f.GetFPIDAsString().split(':')[-1] for f in b.GetFootprints() if f.GetReference() in dnp})
        w.writerow([len(items) + 1, ', '.join(sorted(dnp, key=natural)), len(dnp), '-', '-', 'DNP', '-', ' / '.join(fps), '-', '-', '-', '-', '-', 'Do not fit: no part, no solder paste on these pads.'])
print('placements', n, 'fitted', len(fit), 'bom lines', len(groups), 'qty', sum(len(g['refs']) for g in groups.values()))
print('missing mfr/MPN:', missing)
# T118: assembly drawings (Fab layers carry every reference designator; the silkscreen has none)
run('pcb', 'export', 'pdf', '--layers', 'F.Fab,Edge.Cuts', '--sketch-pads-on-fab-layers', '--crossout-DNP-footprints-on-fab-layers', '--exclude-value', '--scale', '0', '--mode-single', '-o', os.path.join(P, 'linknode_assembly_top.pdf'), BRD)
run('pcb', 'export', 'pdf', '--layers', 'B.Fab,Edge.Cuts', '--sketch-pads-on-fab-layers', '--crossout-DNP-footprints-on-fab-layers', '--exclude-value', '--scale', '0', '--mode-single', '--mirror', '-o', os.path.join(P, 'linknode_assembly_bottom.pdf'), BRD)
z = os.path.join(P, 'linknode_gerbers_drill.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for d in (G, D):
        for f in sorted(os.listdir(d)): zf.write(os.path.join(d, f), f)
print('zip', z, len(zipfile.ZipFile(z).namelist()), 'files')
