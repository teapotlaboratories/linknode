"""T86 (owner 2026-11-27), PlantPal layout since T127 (owner 2026-12-07: "follow whatever PlantPal is doing as that is
approved by PCBWay"): PCBWay fab + assembly files from hardware/kicad/linknode.kicad_pcb / .kicad_sch, named and laid out
like ~/Developments/plantpal/hardware/kicad/production:
  TeapotlabsLinknode_Gerber.zip     PCBWay Fabrication Toolkit output (hardware/tools/pcbway_toolkit, PCBWay's own KiCad plugin
                                    code): Gerbers .gbr, Excellon drill, PCBWay_netlist.ipc (IPC-356), PCBWay_bom.csv, PCBWay_positions.csv
  TeapotlabsLinknode_BOM.csv        BOM, PlantPal columns (Distributor, Distributor Link, Datasheet), plus ship-loose and DNP lines
  TeapotlabsLinknode_CPL.csv        pick and place, PlantPal columns (Designator, Mid X, Mid Y, Rotation, Layer)
  TeapotlabsLinknode_ManufacturingInfo.txt   board spec, stack-up, order and assembly notes
  TeapotlabsLinknode_InteractiveBOM.html     InteractiveHtmlBom (.tools/InteractiveHtmlBom)
  TeapotlabsLinknode_Assembly.zip   assembly PDF, top/bottom renders, interactive BOM, manufacturing info
All plots come from a temporary copy of the board with zones refilled, no solder paste on DNP pads and the test pads
marked not-in-BOM; the design file is not changed. Fitted = not DNP, not exclude-from-BOM, not board-only, not
MH/TP/LOGO/J501 (same rules as docs/reports/cost/build.py)."""

MFG = """Thickness = 1.6mm

--------------------

Size: {W:.1f} x {H:.1f}mm
Number of layers: 4
Material: TG150 FR-4

Min. track/spacing: 4/4mil (0.12/0.12mm)
Min. hole size: 0.2mm (via pad 0.5mm)
Vias: tented both sides, except the vias inside pads listed below

Surface finish: ENIG (0.35mm-pitch QFN, U100)
Solder mask: Green
Silkscreen: White

--------------------

ORDER

5 PCBs, assemble 2 of them (turnkey: PCBWay sources every part). Ship the other 3 bare.

--------------------

SUGGESTED STACK-UP (PCBWay standard, no impedance control)

L1	Copper		1oz					linknode-F_Cu.gbr

	Prepreg		0.1855mm	Dk=4.74 (7628)

L2	Copper		1oz					linknode-In1_Cu.gbr

	Core		1.03mm		FR-4

L3	Copper		1oz					linknode-In2_Cu.gbr

	Prepreg		0.1855mm	Dk=4.74 (7628)

L4	Copper		1oz					linknode-B_Cu.gbr

--------------------

ASSEMBLY

Both sides: {top} parts on top, {bot} on the bottom ({n} placements, {lines} BOM lines).
Through-hole: {tht}.
Origin of Gerbers, drill and CPL: board bottom-left corner. Bottom-side positions are seen from the top.
Stencil: 0.10mm.
Not fitted (DNP): {dnp}. No solder paste on their pads.

--------------------

SPECIAL NOTES

U701 (Heltec HT-HC01 V2 HaLow module): not stocked by LCSC. Please buy it from Heltec, frequency option 902-928MHz:
https://heltec.org/project/ht-hc01-v2-wifi-halow-module/
Its two large GND centre pads are printed through 2 x 2 paste windows each (about half the pad area).

{hyb} (USB-C): the 4 plated shell legs have no paste. Please hand-solder them after reflow.

J2-PLUG (BOM line {loose_id}): the screw plug for J2 (Kefa KF2EDGK-3.81-2P, LCSC C440858). Please buy 1 per assembled
board and ship it loose with the boards. Do not solder it and do not push it into J2. It has no footprint and no CPL row.

Vias inside pads (open: no solder mask, no filling or capping; PCBWay 2026-12-08; please check these 0402 parts for lifted ends):
U100 exposed pad; C4.2, C13.2, C202.2, R2.2, R10.2; U10.2 + R100.2; U21.2 + C200.2; Q2.3; L11.2; J1001 MP.

Panel: please add >= 5mm process rails on the top and bottom edges with fiducials, tooling holes and mouse bites
(>= 2mm routed gap); no V-score. Breakaway tabs on the bottom edge only at x < 9.5mm or x > 58.5mm (CPL coordinates):
J2, SW1, J1 and J401 overhang that edge between x 10 and 57.7mm.

Solder mask dams between the U100 pads (0.17mm gap) if the process allows >= 0.07mm; gang relief is acceptable.
"""
import os, sys, csv, json, subprocess, collections, zipfile, tempfile, shutil, xml.etree.ElementTree as ET
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
K = os.environ.get('T86_K', os.path.join(ROOT, 'hardware', 'kicad')); P = os.path.join(K, 'production'); BRD = os.path.join(K, 'linknode.kicad_pcb')
SCH = os.path.join(K, 'linknode.kicad_sch'); NAME = 'TeapotlabsLinknode'; os.makedirs(P, exist_ok=True)
out = lambda suffix: os.path.join(P, NAME + '_' + suffix)
def run(*a): r = subprocess.run(['kicad-cli', *a], capture_output=True, text=True); print(' '.join(a[:3]), '->', r.returncode); assert r.returncode == 0, r.stderr[-800:]
# Outputs of the pre-PlantPal layout (T86..T127): removed by name so the folder holds one set of files.
for old in ('linknode_gerbers_drill.zip', 'linknode_bom_pcbway.csv', 'linknode_pos.csv', 'linknode_assembly_top.pdf', 'linknode_assembly_bottom.pdf'):
    if os.path.isfile(os.path.join(P, old)): os.remove(os.path.join(P, old))
for old in ('gerbers', 'drill'):
    if os.path.isdir(os.path.join(P, old)): shutil.rmtree(os.path.join(P, old))
import pcbnew
# Temporary copy: zones refilled, no solder paste on DNP pads (R26, R27, R403: the stencil must not print on pads nobody
# fills), test pads marked not-in-BOM (copper only, nothing to buy). The design file is not changed.
TMP = tempfile.mkdtemp(prefix='t86'); TB = os.path.join(TMP, 'linknode.kicad_pcb')
for f_ in os.listdir(K):
    if f_.startswith('linknode.kicad_') or f_ in ('fp-lib-table', 'sym-lib-table'): shutil.copy(os.path.join(K, f_), TMP)
tb = pcbnew.LoadBoard(TB); dnp = []
for f in tb.GetFootprints():
    if f.GetReference().startswith('TP'): f.SetAttributes(f.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM)
    if not f.IsDNP(): continue
    dnp.append(f.GetReference())
    for pd in f.Pads():
        ls = pd.GetLayerSet(); ls.removeLayer(pcbnew.F_Paste); ls.removeLayer(pcbnew.B_Paste); pd.SetLayerSet(ls)
pcbnew.ZONE_FILLER(tb).Fill(tb.Zones()); tb.Save(TB); print('no paste on DNP pads:', dnp)
# 1. Gerber zip, made by PCBWay's own plugin code exactly as the KiCad button does (Gerbers .gbr with aux origin, Excellon,
#    IPC-356 netlist, PCBWay_bom.csv, PCBWay_positions.csv), without its window or upload.
sys.path.insert(0, os.path.join(ROOT, 'hardware', 'tools'))
from pcbway_toolkit.process import PCBWayProcess
class Headless(PCBWayProcess):
    def __init__(self, board): self.board = board; self.pctl = pcbnew.PLOT_CONTROLLER(board); self.bom = []; self.components = []
tb = pcbnew.LoadBoard(TB); GZ = tempfile.mkdtemp(prefix='t86g'); pw = Headless(tb)
pw.get_gerber_file(GZ); pw.get_netlist_file(GZ); pw.get_components_file(GZ); gp = pw.get_gerber_parameter(); print('plugin board', gp)
with zipfile.ZipFile(out('Gerber.zip'), 'w', zipfile.ZIP_DEFLATED) as zf:
    for f_ in sorted(os.listdir(GZ)): zf.write(os.path.join(GZ, f_), f_)
print('gerber zip', sorted(zipfile.ZipFile(out('Gerber.zip')).namelist())); shutil.rmtree(GZ)
# 2. CPL (PlantPal columns), fitted parts only. Origin = KiCad aux origin at the board's bottom-left corner, the same origin
#    the plugin uses for the Gerbers, drill and PCBWay_positions.csv; X right, Y up.
pos_all = os.path.join(P, '_pos_all.csv')
run('pcb', 'export', 'pos', '--format', 'csv', '--units', 'mm', '--side', 'both', '--exclude-dnp', '--use-drill-file-origin', '-o', pos_all, BRD)
xmlp = os.path.join(P, '_netlist.xml'); run('sch', 'export', 'netlist', '--format', 'kicadxml', '-o', xmlp, SCH)
b = pcbnew.LoadBoard(BRD); fit = {}
for f in b.GetFootprints():
    a = f.GetAttributes(); r = f.GetReference()
    if f.IsDNP() or a & pcbnew.FP_EXCLUDE_FROM_BOM or a & pcbnew.FP_BOARD_ONLY or r.startswith(('MH', 'TP', 'LOGO')) or r == 'J501': continue
    fit[r] = dict(side='bottom' if f.IsFlipped() else 'top', tht=bool(a & pcbnew.FP_THROUGH_HOLE), fp=f.GetFPIDAsString().split(':')[-1],
                  hyb=bool(a & pcbnew.FP_SMD) and any(p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and min(p.GetDrillSize().x, p.GetDrillSize().y) >= 500000 for p in f.Pads()))   # T120: SMD part with plated legs (J1); thermal vias (< 0.5 mm) do not count
num = lambda v: ('%.4f' % float(v)).rstrip('0').rstrip('.')
rows = list(csv.DictReader(open(pos_all))); n = 0
with open(out('CPL.csv'), 'w', newline='', encoding='utf-8-sig') as fo:   # PlantPal: UTF-8 with BOM, CRLF
    w = csv.writer(fo); w.writerow(['Designator', 'Mid X', 'Mid Y', 'Rotation', 'Layer'])
    for r in rows:
        if r['Ref'] not in fit: continue
        w.writerow([r['Ref'], num(r['PosX']), num(r['PosY']), num(r['Rot']), r['Side']]); n += 1
os.remove(pos_all)
OVERRIDE = {'C11092': {'brand': 'JUSHUO', 'mpn': 'AFC07-S24ECC-00'},   # FPC A/B (T55; requirement H-17): newer than cost.json
            'C277476': {'brand': 'YAGEO', 'mpn': 'CC0603KRX5R7BB475'},   # T112: replaces C19666 (stock 0, 2026-12-04)
            'C38898': {'brand': 'FH (Guangdong Fenghua)', 'mpn': '0603X106K100NT'},   # T127: replaces C19702 (stock 60, 2026-12-07)
            'C192432': {'brand': 'FH (Guangdong Fenghua)', 'mpn': '0402B224K160NT'},  # T127: replaces C16772 (stock 0, 2026-12-07)
            'C440198': {'brand': 'Murata Electronics', 'mpn': 'GRM21BR61H106KE43L'},   # T118: 10 uF 50 V input caps (C4/C5/C7-C9)
            'C16772': {'brand': 'Samsung Electro-Mechanics', 'mpn': 'CL05B224KO5NNNC'},   # T118: C81 220 nF
            'C25794': {'brand': 'UNI-ROYAL', 'mpn': '0402WGF5102TCE'}}   # T118: R51 51k
cost = {x['lcsc']: x for x in json.load(open(os.path.join(ROOT, 'docs', 'reports', 'cost', 'cost.json')))['bom_lines'] if x.get('lcsc')}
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
# 3. BOM, PlantPal columns. Manufacturer, MPN, description and datasheet from hardware/tools/lcsc_bom_info.json (LCSC data).
info = json.load(open(os.path.join(ROOT, 'hardware', 'tools', 'lcsc_bom_info.json')))['parts']
HELTEC = dict(man='Heltec Automation', mpn='HT-HC01 V2 (902-928 MHz)', desc='Wi-Fi HaLow (802.11ah) module, Morse Micro MM6108 + FEM, 902-928 MHz option',
              dist='Heltec', dpn='HT-HC01 V2, frequency option 902-928 MHz', link='https://heltec.org/project/ht-hc01-v2-wifi-halow-module/',
              ds='https://resource.heltec.cn/download/HT-HC01_V2/Datasheet/HT-HC01_V2.pdf')   # owner 2026-12-07: PCBWay buys it (was consigned)
items = sorted(groups.items(), key=lambda kv: natural(sorted(kv[1]['refs'], key=natural)[0]))
with open(out('BOM.csv'), 'w', newline='') as fo:
    w = csv.writer(fo)
    w.writerow(['Id', 'Designator', 'Quantity', 'Manufacturer', 'Manufacturer Part Number', 'Value', 'Part Description', 'Footprint', 'Type',
                'Distributor', 'Distributor Part Number', 'Distributor Link', 'Datasheet'])
    for i, (k, g) in enumerate(items, 1):
        c = cost.get(g['lcsc']); x = info.get(g['lcsc'])
        if g['lcsc'] and x:
            row = [x['brand'], x['mpn'], g['val'], x['desc'], 'LCSC', g['lcsc'], 'https://www.lcsc.com/product-detail/%s.html' % g['lcsc'], x['pdf'].split('?')[0] + '?productCode=' + g['lcsc']]
            if c and c.get('mpn') and c['mpn'].replace(' ', '') != x['mpn'].replace(' ', ''): missing.append(('MPN mismatch', g['lcsc'], c['mpn'], x['mpn']))
        elif 'HT-HC01' in g['val']:
            h = HELTEC; row = [h['man'], h['mpn'], g['val'], h['desc'], h['dist'], h['dpn'], h['link'], h['ds']]
        else: row = ['', '', g['val'], '', '', '', '', '']; missing.append((g['refs'], g['val'], g['lcsc']))
        typ = 'THT' if g['tht'] else 'SMD'   # PlantPal types; J1's hand-soldered shell legs are in ManufacturingInfo
        w.writerow([i, ', '.join(sorted(g['refs'], key=natural)), len(g['refs'])] + row[:4] + [g['fp'], typ] + row[4:])
    # T128 (owner 2026-12-08: "ship them loose"): J2's screw plug, bought by PCBWay, not assembled, no footprint, no CPL row
    x = info['C440858']; loose_id = len(items) + 1
    w.writerow([loose_id, 'J2-PLUG', 1, x['brand'], x['mpn'], 'J2 plug', 'SHIP LOOSE, DO NOT ASSEMBLE: ' + x['desc'] + ' (mates with J2)', '-',
                'Ship loose', 'LCSC', 'C440858', 'https://www.lcsc.com/product-detail/C440858.html', x['pdf']])
    if dnp:   # PlantPal lists not-fitted parts as one DNP line
        fps = sorted({f.GetFPIDAsString().split(':')[-1] for f in b.GetFootprints() if f.GetReference() in dnp})
        w.writerow([len(items) + 2, ', '.join(sorted(dnp, key=natural)), len(dnp), '-', '-', 'DNP', '-', ' / '.join(fps), '-', '-', '-', '-', '-'])
print('placements', n, 'fitted', len(fit), 'bom lines', len(groups), 'qty', sum(len(g['refs']) for g in groups.values()))
print('missing mfr/MPN:', missing)
# 4. Manufacturing info (PlantPal's ManufacturingInfo.txt: spec, stack-up, special notes)
top = sum(1 for v in fit.values() if v['side'] == 'top'); bot = len(fit) - top
tht = sorted((r for r, v in fit.items() if v['tht']), key=natural); hyb = sorted((r for r, v in fit.items() if v['hyb']), key=natural)
bb = b.GetBoardEdgesBoundingBox(); W, H = pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight())
nvia = sum(1 for t in b.GetTracks() if t.GetClass() == 'PCB_VIA')
open(out('ManufacturingInfo.txt'), 'w', newline='\r\n').write(MFG.format(W=W, H=H, top=top, bot=bot, n=n, lines=len(groups), tht=', '.join(tht),
     hyb=', '.join(hyb), dnp=', '.join(sorted(dnp, key=natural)), nvia=nvia, loose_id=loose_id))
# 5. Assembly drawing (F.Fab / B.Fab carry every reference designator; the silkscreen has none). Page 2 = bottom, mirrored.
TOPPDF, BOTPDF = os.path.join(TMP, 'top.pdf'), os.path.join(TMP, 'bottom.pdf')
run('pcb', 'export', 'pdf', '--layers', 'F.Fab,Edge.Cuts', '--sketch-pads-on-fab-layers', '--crossout-DNP-footprints-on-fab-layers', '--exclude-value', '--scale', '0', '--mode-single', '-o', TOPPDF, BRD)
run('pcb', 'export', 'pdf', '--layers', 'B.Fab,Edge.Cuts', '--sketch-pads-on-fab-layers', '--crossout-DNP-footprints-on-fab-layers', '--exclude-value', '--scale', '0', '--mode-single', '--mirror', '-o', BOTPDF, BRD)
pdfs = [(TOPPDF, out('AssemblyTop.pdf')), (BOTPDF, out('AssemblyBottom.pdf'))]
# 6. Renders (PlantPal: AssemblyTop.png / AssemblyBottom.png)
if not os.environ.get('T86_NO_RENDER'):
    for side in ('top', 'bottom'):
        run('pcb', 'render', '--side', side, '--quality', 'high', '--width', '2400', '--height', '2240', '--background', 'opaque', '-o', os.path.join(TMP, side + '.png'), BRD)
# 7. Interactive BOM (InteractiveHtmlBom, PlantPal settings), from the temporary copy (test pads not in the BOM)
IB = os.path.join(ROOT, '.tools', 'InteractiveHtmlBom', 'InteractiveHtmlBom', 'generate_interactive_bom.py')
if os.path.isfile(IB):
    r = subprocess.run([sys.executable, IB, '--no-browser', '--dest-dir', P, '--name-format', NAME + '_InteractiveBOM', '--checkboxes', 'Sourced,Placed',
                        '--layer-view', 'FB', '--show-fields', 'Value,Footprint', '--blacklist', 'J501,TP*,MH*,LOGO*', TB],
                       capture_output=True, text=True, env=dict(os.environ, INTERACTIVE_HTML_BOM_NO_DISPLAY='1'))
    print('ibom ->', r.returncode); assert r.returncode == 0 and os.path.isfile(out('InteractiveBOM.html')), (r.stdout + r.stderr)[-800:]
else: print('NOTE: .tools/InteractiveHtmlBom missing: git clone https://github.com/openscopeproject/InteractiveHtmlBom .tools/InteractiveHtmlBom')
with zipfile.ZipFile(out('Assembly.zip'), 'w', zipfile.ZIP_DEFLATED) as zf:
    for src, dst in pdfs: zf.write(src, os.path.basename(dst))
    for side in ('top', 'bottom'):
        if os.path.isfile(os.path.join(TMP, side + '.png')): zf.write(os.path.join(TMP, side + '.png'), NAME + '_Assembly%s.png' % side.title())
    for f_ in (out('InteractiveBOM.html'), out('ManufacturingInfo.txt')):
        if os.path.isfile(f_): zf.write(f_, os.path.basename(f_))
print('assembly zip', zipfile.ZipFile(out('Assembly.zip')).namelist())
shutil.rmtree(TMP)
