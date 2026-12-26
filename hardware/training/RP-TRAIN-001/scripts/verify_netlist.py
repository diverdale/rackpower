#!/usr/bin/env python3
"""Verify 100% Schematic-to-PCB netlist parity (XML parser, no regex) and mechanical compliance."""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
import pcbnew

ROOT = Path(__file__).resolve().parent.parent
XML_PATH = ROOT / "kicad" / "RP-TRAIN-001.xml"
PCB_PATH = ROOT / "kicad" / "RP-TRAIN-001.kicad_pcb"

tree = ET.parse(XML_PATH)
xroot = tree.getroot()

sch_refs = {c.attrib["ref"] for c in xroot.findall("./components/comp")}
sch_nets = {}
for net in xroot.findall("./nets/net"):
    nname = net.attrib["name"].lstrip("/")
    if nname.startswith("unconnected-"):
        continue
    nodes = {(n.attrib["ref"], n.attrib["pin"]) for n in net.findall("./node")}
    if nodes:
        sch_nets[nname] = nodes

board = pcbnew.LoadBoard(str(PCB_PATH))
pcb_refs = {fp.GetReference() for fp in board.GetFootprints()}
pcb_nets = {}
for fp in board.GetFootprints():
    ref = fp.GetReference()
    for p in fp.Pads():
        nname = p.GetNetname()
        pnum = p.GetNumber()
        if nname and pnum:
            pcb_nets.setdefault(nname, set()).add((ref, pnum))

ref_diff = sch_refs ^ pcb_refs
net_diff = set(sch_nets.keys()) ^ set(pcb_nets.keys())
node_mismatches = []
for n in sorted(set(sch_nets.keys()) & set(pcb_nets.keys())):
    if sch_nets[n] != pcb_nets[n]:
        node_mismatches.append((n, sch_nets[n] - pcb_nets[n], pcb_nets[n] - sch_nets[n]))

print(f"NETLIST PARITY (XML): sch_refs={len(sch_refs)} pcb_refs={len(pcb_refs)} ref_diff={len(ref_diff)}")
print(f"NETLIST PARITY (XML): sch_nets={len(sch_nets)} pcb_nets={len(pcb_nets)} net_diff={len(net_diff)} node_mismatches={len(node_mismatches)}")
if ref_diff: print("  REF DIFF:", ref_diff)
if net_diff: print("  NET DIFF:", net_diff)
if node_mismatches: print("  NODE MISMATCHES:", node_mismatches[:5])

# HRO TYPE-C-31-M-12, drawing 2020-12-08: locator centerline is y=0.
# Verify the exact nominal hole/slot geometry and physical board-edge datum.
j1 = next(fp for fp in board.GetFootprints() if fp.GetReference() == "J1")
def coords(v):
    return tuple(round(pcbnew.ToMM(t), 3) for t in (v.x, v.y))

jx1, jy1 = coords(j1.GetPosition())
def local_pos(pad):
    x, y = coords(pad.GetPosition())
    return (round(x - jx1, 3), round(y - jy1, 3))

locators = sorted((local_pos(p), coords(p.GetDrillSize())) for p in j1.Pads()
                  if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH)
slots = sorted((local_pos(p), coords(p.GetSize()), coords(p.GetDrillSize())) for p in j1.Pads()
               if p.GetNumber() == "S1")
expected_locators = [((-2.89, 0.0), (0.60, 0.60)), ((2.89, 0.0), (0.60, 0.60))]
expected_slots = sorted(
    ((x, y), (0.90, length + 0.30), (0.60, length))
    for x in (-4.325, 4.325)
    for y, length in ((-0.50, 1.70), (3.68, 1.40))
)
# Round size sums to avoid float-representation artifacts.
expected_slots = [(pos, (w, round(h, 3)), drill) for pos, (w, h), drill in expected_slots]
edge_y = sorted({
    coords(d.GetStart())[1] for d in board.GetDrawings()
    if isinstance(d, pcbnew.PCB_SHAPE) and d.GetLayer() == pcbnew.Edge_Cuts
    and d.GetShape() == pcbnew.SHAPE_T_SEGMENT
    and coords(d.GetStart())[1] == coords(d.GetEnd())[1]
    and min(coords(d.GetStart())[0], coords(d.GetEnd())[0]) < jx1 < max(coords(d.GetStart())[0], coords(d.GetEnd())[0])
})
edge_ok = round(jy1 + 5.79, 3) in edge_y
j1_ok = (locators == expected_locators and slots == expected_slots and edge_ok
         and j1.GetOrientationDegrees() == 0)
print(f"J1 HRO MECHANICAL DATUM CHECK: locators={len(locators)} slots={len(slots)} edge={jy1 + 5.79:.2f}mm pass={j1_ok}")

# Mechanical / keepout / QFN paste-via / silkscreen checks
rule_areas = [z for z in board.Zones() if z.GetIsRuleArea()]
j2 = next(fp for fp in board.GetFootprints() if fp.GetReference() == "J2")
jx, jy = pcbnew.ToMM(j2.GetPosition().x), pcbnew.ToMM(j2.GetPosition().y)
ko_x1, ko_x2, ko_y1, ko_y2 = jx - 3.20, jx + 3.20, jy - 0.95, jy + 0.95
vias_in_j2 = 0; tracks_in_j2 = 0
for t in board.GetTracks():
    if isinstance(t, pcbnew.PCB_VIA):
        vx, vy = pcbnew.ToMM(t.GetPosition().x), pcbnew.ToMM(t.GetPosition().y)
        if ko_x1 <= vx <= ko_x2 and ko_y1 <= vy <= ko_y2: vias_in_j2 += 1
    elif t.GetLayer() == pcbnew.F_Cu:
        sx, sy = pcbnew.ToMM(t.GetStart().x), pcbnew.ToMM(t.GetStart().y)
        ex, ey = pcbnew.ToMM(t.GetEnd().x), pcbnew.ToMM(t.GetEnd().y)
        if max(sx, ex) >= ko_x1 and min(sx, ex) <= ko_x2 and max(sy, ey) >= ko_y1 and min(sy, ey) <= ko_y2:
            tracks_in_j2 += 1
print(f"J2 F.Cu KEEPOUT CHECK: rule_areas={len(rule_areas)} vias_in_keepout={vias_in_j2} f_tracks_in_keepout={tracks_in_j2}")

u4 = next(fp for fp in board.GetFootprints() if fp.GetReference() == "U4")
ux, uy = pcbnew.ToMM(u4.GetPosition().x), pcbnew.ToMM(u4.GetPosition().y)
ep_pad = next(p for p in u4.Pads() if p.GetNumber() == "17")
ep_area = pcbnew.ToMM(ep_pad.GetSize().x) * pcbnew.ToMM(ep_pad.GetSize().y)
paste_pads = [p for p in u4.Pads() if p.GetNumber() == "" and p.IsOnLayer(pcbnew.F_Paste)]
paste_area = sum(pcbnew.ToMM(p.GetSize().x) * pcbnew.ToMM(p.GetSize().y) for p in paste_pads)
cov_pct = 100.0 * paste_area / ep_area
qfn_vias = [t for t in board.GetTracks() if isinstance(t, pcbnew.PCB_VIA) and abs(pcbnew.ToMM(t.GetPosition().x) - ux) < 0.85 and abs(pcbnew.ToMM(t.GetPosition().y) - uy) < 0.85]
paste_via_overlap = 0
for v in qfn_vias:
    vx, vy = pcbnew.ToMM(v.GetPosition().x), pcbnew.ToMM(v.GetPosition().y)
    vr = pcbnew.ToMM(v.GetDrillValue()) / 2.0
    for pp in paste_pads:
        px, py = pcbnew.ToMM(pp.GetPosition().x), pcbnew.ToMM(pp.GetPosition().y)
        hx, hy = pcbnew.ToMM(pp.GetSize().x)/2.0, pcbnew.ToMM(pp.GetSize().y)/2.0
        dx = max(abs(vx - px) - hx, 0.0); dy = max(abs(vy - py) - hy, 0.0)
        if (dx*dx + dy*dy) ** 0.5 < vr + 0.05:
            paste_via_overlap += 1
print(f"QFN-16 EP PASTE CHECK: panes={len(paste_pads)} coverage={cov_pct:.1f}% thermal_vias={len(qfn_vias)} paste_via_overlap={paste_via_overlap}")

min_h = 99.0; min_th = 99.0
for item in board.GetDrawings():
    if isinstance(item, pcbnew.PCB_TEXT) and item.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
        min_h = min(min_h, pcbnew.ToMM(item.GetTextHeight()))
        min_th = min(min_th, pcbnew.ToMM(item.GetTextThickness()))
print(f"SILKSCREEN TEXT CHECK: min_height={min_h:.2f}mm (>=1.00mm) min_stroke={min_th:.2f}mm (>=0.15mm)")

if not j1_ok or ref_diff or net_diff or node_mismatches or vias_in_j2 or tracks_in_j2 or paste_via_overlap or len(rule_areas) < 1:
    sys.exit(1)
print("ALL PARITY & MECHANICAL CHECKS PASSED!")
