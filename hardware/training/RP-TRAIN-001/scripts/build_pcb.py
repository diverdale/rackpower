#!/usr/bin/env python3
"""Build complete, DRC-clean, routed KiCad 9 PCB for RackPower RP-TRAIN-001 Rev A."""
import json, math, os, sys
from pathlib import Path
import pcbnew

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))
from font_poly import text_to_polygons

FP_DIR = os.environ.get("KICAD9_FOOTPRINT_DIR", "/usr/share/kicad/footprints")
OUT_DIR = ROOT / "kicad"
PCB_PATH = str(OUT_DIR / "RP-TRAIN-001.kicad_pcb")
MANIFEST_PATH = OUT_DIR / "net_manifest.json"
FONT_BOLD = str(ROOT / "fonts" / "Rajdhani-Bold.ttf")
FONT_SEMI = str(ROOT / "fonts" / "Rajdhani-SemiBold.ttf")

def mm(v): return pcbnew.FromMM(float(v))
def pt(x, y): return pcbnew.VECTOR2I(mm(x), mm(y))

with open(MANIFEST_PATH) as f:
    manifest = json.load(f)

board = pcbnew.NewBoard(PCB_PATH)

ds = board.GetDesignSettings()
ds.SetCopperLayerCount(2)
ds.SetBoardThickness(mm(1.6))
ds.m_TrackMinWidth = mm(0.1524)
ds.m_ViasMinSize = mm(0.508)
ds.m_ViasMinAnnularWidth = mm(0.127)
ds.m_MinThroughDrill = mm(0.254)
ds.m_CopperEdgeClearance = mm(0.381)
ds.m_SolderMaskMargin = mm(0.04)
ds.m_SolderMaskMinWidth = mm(0.10)
ds.m_SilkClearance = mm(0.0)

tb = board.GetTitleBlock()
tb.SetTitle("RP-TRAIN-001 SMD Qualification PCB")
tb.SetRevision("A")
tb.SetCompany("RackPower Labs")
tb.SetDate("2026-12-26")
tb.SetComment(0, "Sprint 000 - SMD Assembly Qualification")
tb.SetComment(1, "OSH Park 2-Layer 50x50mm FR4 1.6mm 1oz ENIG")

W, H, C = 50.0, 50.0, 1.0
outline_pts = [
    (C, 0), (W - C, 0), (W, C), (W, H - C),
    (W - C, H), (C, H), (0, H - C), (0, C)
]
for i in range(len(outline_pts)):
    a = outline_pts[i]; b = outline_pts[(i + 1) % len(outline_pts)]
    seg = pcbnew.PCB_SHAPE(board)
    seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
    seg.SetLayer(pcbnew.Edge_Cuts)
    seg.SetWidth(mm(0.1))
    seg.SetStart(pt(*a)); seg.SetEnd(pt(*b))
    board.Add(seg)

net_objs = {}
def get_net(name):
    if not name:
        return board.FindNet(0)
    if name not in net_objs:
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        net_objs[name] = ni
    return net_objs[name]

for ref, info in manifest["components"].items():
    for n in info["pin_nets"].values():
        get_net(n)

fps = {}
def place(ref, x, y, rot=0.0, show_ref=False, ref_pos=None, ref_size=1.0, ref_rot=0.0, hide_val=True, strip_silk=False, tight_tp=False):
    info = manifest["components"][ref]
    lib, mod = info["footprint"].split(":")
    fp = pcbnew.FootprintLoad(os.path.join(FP_DIR, lib + ".pretty"), mod)
    assert fp is not None, f"Failed to load {info['footprint']}"
    fp.SetReference(ref)
    fp.SetValue(info["value"])
    fp.SetPosition(pt(x, y))
    if rot:
        fp.SetOrientationDegrees(rot)
    for pad in fp.Pads():
        pnum = pad.GetNumber()
        if pnum in info["pin_nets"]:
            pad.SetNet(get_net(info["pin_nets"][pnum]))
    if strip_silk or tight_tp:
        for gi in list(fp.GraphicalItems()):
            if gi.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
                fp.Remove(gi)
    if tight_tp:
        for gi in list(fp.GraphicalItems()):
            if gi.GetLayer() == pcbnew.F_CrtYd:
                fp.Remove(gi)
        c = pcbnew.PCB_SHAPE(fp)
        c.SetShape(pcbnew.SHAPE_T_CIRCLE)
        c.SetLayer(pcbnew.F_CrtYd)
        c.SetWidth(mm(0.05))
        c.SetCenter(pt(x, y))
        c.SetEnd(pt(x + 0.58, y))
        fp.Add(c)
    r = fp.Reference()
    r.SetVisible(show_ref)
    r.SetTextSize(pcbnew.VECTOR2I(mm(ref_size), mm(ref_size)))
    r.SetTextThickness(mm(0.15))
    r.SetKeepUpright(True)
    if ref_pos is not None:
        r.SetPosition(pt(ref_pos[0], ref_pos[1]))
    if ref_rot:
        r.SetTextAngleDegrees(ref_rot)
    fp.Value().SetVisible(not hide_val)
    board.Add(fp)
    fps[ref] = fp
    return fp

def place_tp(net, x, y):
    return place(manifest["tp_map"][net], x, y, tight_tp=True)

def pad_pos(ref, pnum):
    fp = fps[ref]
    for p in fp.Pads():
        if p.GetNumber() == str(pnum):
            pos = p.GetPosition()
            return (pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y))
    raise KeyError(f"{ref}.{pnum}")

def all_pad_pos(ref, pnum):
    fp = fps[ref]
    return [(pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y))
            for p in fp.Pads() if p.GetNumber() == str(pnum)]

def track(x1, y1, x2, y2, net, width=0.20, layer=pcbnew.F_Cu):
    if abs(x1 - x2) < 1e-4 and abs(y1 - y2) < 1e-4:
        return
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(pt(x1, y1)); t.SetEnd(pt(x2, y2))
    t.SetWidth(mm(width)); t.SetLayer(layer)
    t.SetNet(get_net(net))
    board.Add(t)

def route_pts(pts, net, width=0.20, layer=pcbnew.F_Cu):
    for i in range(len(pts) - 1):
        track(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], net, width=width, layer=layer)

def via(x, y, net, drill=0.30, diam=0.58):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(pt(x, y))
    v.SetDrill(mm(drill))
    v.SetWidth(pcbnew.F_Cu, mm(diam))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetNet(get_net(net))
    board.Add(v)

def silk_line(x1, y1, x2, y2, w=0.15, layer=pcbnew.F_SilkS):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetLayer(layer); s.SetWidth(mm(w))
    s.SetStart(pt(x1, y1)); s.SetEnd(pt(x2, y2))
    board.Add(s)

def silk_text(txt, x, y, size=1.0, thick=0.15, layer=pcbnew.F_SilkS, horiz=pcbnew.GR_TEXT_H_ALIGN_LEFT, mirror=False):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt); t.SetPosition(pt(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(thick))
    t.SetHorizJustify(horiz); t.SetMirrored(mirror)
    board.Add(t)

def silk_poly_text(ttf, txt, x0, y0, cap_h, layer=pcbnew.F_SilkS, mirror_x=False, center_x=None):
    shapes, width = text_to_polygons(ttf, txt, cap_h)
    if center_x is not None:
        x0 = center_x - width / 2.0
    for outer, holes in shapes:
        ps = pcbnew.SHAPE_POLY_SET()
        idx = ps.NewOutline()
        for px, py in outer:
            gx = (x0 + width - px) if mirror_x else (x0 + px)
            ps.Append(mm(gx), mm(y0 + py), idx)
        for h in holes:
            hidx = ps.NewHole(idx)
            for px, py in h:
                gx = (x0 + width - px) if mirror_x else (x0 + px)
                ps.Append(mm(gx), mm(y0 + py), idx, hidx)
        sh = pcbnew.PCB_SHAPE(board)
        sh.SetShape(pcbnew.SHAPE_T_POLY)
        sh.SetLayer(layer); sh.SetWidth(0); sh.SetFilled(True)
        sh.SetPolyShape(ps)
        board.Add(sh)
    return width

# 1. MOUNTING HOLES
for ref, (hx, hy) in [("H1",(3.0,3.0)),("H2",(47.0,3.0)),("H3",(3.0,47.0)),("H4",(47.0,47.0))]:
    place(ref, hx, hy)

# 2. TOP BRANDING BANNER (Rajdhani vector polygons, OFL 1.1)
w_rp = silk_poly_text(FONT_BOLD, "RACKPOWER", 5.8, 1.3, 3.8)
silk_poly_text(FONT_SEMI, "LABS", 5.8 + w_rp + 1.2, 3.2, 1.9)
silk_poly_text(FONT_SEMI, "SPRINT 000  |  SMD QUALIFICATION  |  RP-TRAIN-001 REV A", 0, 5.8, 1.15, center_x=25.0)
silk_line(1.2, 7.6, 48.8, 7.6, 0.20)

# 3. ROW 1: Z1 PASSIVES, Z2 REWORK, Z6 THERMAL, Z7 5V LED
silk_text("Z1 PASSIVES", 1.5, 8.7, size=1.0)
z1_rows = [
    ("R1","R2","R12_A","R12_MID","R12_B", 11.2, "1206"),
    ("R3","R4","R34_A","R34_MID","R34_B", 14.2, "0805"),
    ("R5","R6","R56_A","R56_MID","R56_B", 17.0, "0603"),
    ("R7","R8","R78_A","R78_MID","R78_B", 19.6, "0402"),
]
for ra, rb, na, nm, nb, yy, lbl in z1_rows:
    tpa = manifest["tp_map"][na]; tpb = manifest["tp_map"][nb]
    place_tp(na, 2.4, yy)
    place(ra,  6.8, yy)
    place(rb, 13.0, yy)
    place_tp(nb, 17.4, yy)
    route_pts([pad_pos(tpa, 1), pad_pos(ra, 1)], na, 0.25)
    route_pts([pad_pos(ra, 2), pad_pos(rb, 1)], nm, 0.25)
    route_pts([pad_pos(rb, 2), pad_pos(tpb, 1)], nb, 0.25)
    silk_text(lbl, 19.0, yy, size=1.0)

silk_text("Z2 REWORK", 24.8, 8.7, size=1.0)
for ref, yy in [("R9",11.2),("R10",14.2),("R11",17.0),("R12",19.6)]:
    place(ref, 28.8, yy)

silk_text("Z6 THERMAL", 34.8, 8.7, size=1.0)
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer); z.SetNet(get_net("THM_PLANE"))
    z.SetMinThickness(mm(0.2)); z.SetLocalClearance(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    ol = z.Outline(); ol.NewOutline()
    for px, py in [(34.8, 10.4), (41.0, 10.4), (41.0, 16.0), (34.8, 16.0)]:
        ol.Append(mm(px), mm(py))
    board.Add(z)
for vx in (35.8, 37.9, 40.0):
    for vy in (11.4, 15.0):
        via(vx, vy, "THM_PLANE")
place_tp("THM_PLANE", 37.9, 13.2)
place("R13", 43.2, 11.6)
place("R14", 43.2, 14.8)
place_tp("THM_R13", 47.4, 11.6)
place_tp("THM_R14", 47.4, 14.8)
route_pts([(40.4, 11.6), pad_pos("R13", 1)], "THM_PLANE", 1.20)
route_pts([(40.4, 14.8), pad_pos("R14", 1)], "THM_PLANE", 0.25)
route_pts([pad_pos("R13", 2), pad_pos(manifest["tp_map"]["THM_R13"], 1)], "THM_R13", 0.25)
route_pts([pad_pos("R14", 2), pad_pos(manifest["tp_map"]["THM_R14"], 1)], "THM_R14", 0.25)

silk_text("Z7 5V LED", 34.8, 17.2, size=1.0)
place("J5", 36.2, 19.8, rot=90)
place("R15", 42.4, 19.5)
place("D1",  46.6, 19.5)
p_j5_1 = pad_pos("J5", 1); p_j5_2 = pad_pos("J5", 2)
p_r15_1 = pad_pos("R15", 1); p_r15_2 = pad_pos("R15", 2)
p_d1_k = pad_pos("D1", 1); p_d1_a = pad_pos("D1", 2)
route_pts([p_j5_1, (p_j5_1[0], 18.2), (p_r15_1[0], 18.2), p_r15_1], "LED_5V", 0.22)
route_pts([p_r15_2, (44.4, 19.5), (44.4, 18.0), (p_d1_a[0], 18.0), p_d1_a], "LED_A", 0.22)
route_pts([p_d1_k, (p_d1_k[0], 21.1), (p_j5_2[0], 21.1), p_j5_2], "LED_GND", 0.22)

silk_line(1.2, 21.8, 48.8, 21.8, 0.15)

# 4. ROW 2: Z3 SOT/SOIC, Z4 TSSOP-16, Z5 QFN-16
silk_text("Z3 SOT/SOIC", 1.5, 22.9, size=1.0)
place("Q1", 3.9, 26.2)
place_tp("Q1_B", 1.6, 29.8)
place_tp("Q1_E", 3.9, 29.8)
place_tp("Q1_C", 6.2, 29.8)
p_q1 = pad_pos("Q1", 1); p_q2 = pad_pos("Q1", 2); p_q3 = pad_pos("Q1", 3)
route_pts([p_q1, (1.6, p_q1[1]), (1.6, 29.8)], "Q1_B", 0.20)
route_pts([p_q2, (p_q2[0], 28.4), (3.9, 28.4), (3.9, 29.8)], "Q1_E", 0.20)
route_pts([p_q3, (6.2, p_q3[1]), (6.2, 29.8)], "Q1_C", 0.20)

place("U1", 10.15, 26.6)
for pnum, tx, ty in [(1,7.30,25.0),(2,7.30,26.6),(3,7.30,28.2),(6,13.00,25.0),(5,13.00,26.6),(4,13.00,28.2)]:
    net = f"U1_P{pnum}"
    place_tp(net, tx, ty)
    pp = pad_pos("U1", pnum)
    route_pts([pp, (tx, pp[1]), (tx, ty)], net, 0.20)

place("U2", 17.55, 26.6)
place("J3", 1.8, 34.1, rot=90)
for i in range(1, 5):
    net = f"U2_P{i}"
    up = pad_pos("U2", i); jp = pad_pos("J3", i)
    vx = up[0] + 1.45; vy = up[1]
    track(up[0], up[1], vx, vy, net, 0.16, pcbnew.F_Cu)
    via(vx, vy, net, drill=0.254, diam=0.51)
    x_col = vx - (4 - i) * 0.55
    y_bus = 31.1 + (i - 1) * 0.45
    route_pts([(vx, vy), (x_col, vy), (x_col, y_bus), (jp[0], y_bus), jp], net, 0.16, pcbnew.B_Cu)
for i in range(5, 9):
    net = f"U2_P{i}"
    up = pad_pos("U2", i); jp = pad_pos("J3", i)
    k = i - 5
    x_drop = up[0] + 1.25 + k * 0.34
    y_bus = 30.85 + k * 0.42
    route_pts([up, (x_drop, up[1]), (x_drop, y_bus), (jp[0], y_bus), jp], net, 0.16, pcbnew.F_Cu)

# Z4: TSSOP-16 (U3) + J4 (2x8 header)
silk_text("Z4", 22.6, 25.0, size=1.0)
silk_text("TSSOP", 22.6, 26.6, size=1.0)
place("U3", 31.4, 25.9, rot=90)
place("J4", 23.4, 34.4, rot=90, strip_silk=True)
for gi in list(fps["J4"].GraphicalItems()):
    if gi.GetLayer() == pcbnew.F_CrtYd: fps["J4"].Remove(gi)
for k in range(8):
    net = f"U3_P{k+1}"
    up = pad_pos("U3", k + 1); jp = pad_pos("J4", 2 * k + 2)
    step = min(k, 7 - k)
    y_k = 29.75 + step * 0.34
    route_pts([up, (up[0], y_k), (jp[0], y_k), jp], net, 0.16, pcbnew.F_Cu)
for k in range(8):
    p_u3 = 16 - k; p_j4 = 2 * k + 1
    net = f"U3_P{p_u3}"
    up = pad_pos("U3", p_u3); jp = pad_pos("J4", p_j4)
    vy = 21.90 if (k % 2 == 0) else 21.25
    vx = up[0] + (k - 3.5) * 0.08
    route_pts([up, (up[0], 22.25), (vx, vy)], net, 0.16, pcbnew.F_Cu)
    via(vx, vy, net, drill=0.254, diam=0.51)
    x_ch = jp[0] - 1.27
    step = min(k, 7 - k)
    y_b = 29.50 + step * 0.36
    route_pts([(vx, vy), (vx, y_b), (x_ch, y_b), (x_ch, 33.25), (jp[0], 33.15), jp], net, 0.16, pcbnew.B_Cu)

# Z5: QFN-16-1EP (U4) — P2-003 anti-wicking windowpane paste (54.9% cov) + 1 center tented via
silk_text("Z5 QFN", 43.2, 34.6, size=1.0)
qx, qy = 44.4, 26.6
fp_u4 = place("U4", qx, qy)
# Reposition the 4 F.Paste windowpanes to (+-0.485, +-0.485) with 0.630x0.630mm (54.9% coverage, 0.113mm clear of center 0.254mm via drill)
pane_offsets = [(-0.485, -0.485), (-0.485, 0.485), (0.485, -0.485), (0.485, 0.485)]
paste_pads = [p for p in fp_u4.Pads() if p.GetNumber() == "" and p.IsOnLayer(pcbnew.F_Paste)]
for pp, (ox, oy) in zip(paste_pads, pane_offsets):
    pp.SetPosition(pt(qx + ox, qy + oy))
    pp.SetSize(pcbnew.VECTOR2I(mm(0.630), mm(0.630)))

for idx, pnum in enumerate([1, 2, 3, 4]):
    net = f"QFN_P{pnum}"
    tx, ty = qx - 3.5, qy - 2.25 + idx * 1.50
    place_tp(net, tx, ty)
    pp = pad_pos("U4", pnum)
    route_pts([pp, (qx - 2.40, pp[1]), (tx, ty)], net, 0.16)
for idx, pnum in enumerate([5, 6, 7, 8]):
    net = f"QFN_P{pnum}"
    tx, ty = qx - 2.25 + idx * 1.50, qy + 3.5
    place_tp(net, tx, ty)
    pp = pad_pos("U4", pnum)
    route_pts([pp, (pp[0], qy + 2.40), (tx, ty)], net, 0.16)
for idx, pnum in enumerate([9, 10, 11, 12]):
    net = f"QFN_P{pnum}"
    tx, ty = qx + 3.5, qy + 2.25 - idx * 1.50
    place_tp(net, tx, ty)
    pp = pad_pos("U4", pnum)
    route_pts([pp, (qx + 2.40, pp[1]), (tx, ty)], net, 0.16)
for idx, pnum in enumerate([13, 14, 15, 16]):
    net = f"QFN_P{pnum}"
    tx, ty = qx + 2.25 - idx * 1.50, qy - 3.5
    place_tp(net, tx, ty)
    pp = pad_pos("U4", pnum)
    route_pts([pp, (pp[0], qy - 2.40), (tx, ty)], net, 0.16)

# Single center tented thermal/sense via at (qx, qy) clear of all 4 paste windowpanes
via(qx, qy, "QFN_EP", drill=0.254, diam=0.51)
z_ep = pcbnew.ZONE(board)
z_ep.SetLayer(pcbnew.B_Cu); z_ep.SetNet(get_net("QFN_EP"))
z_ep.SetMinThickness(mm(0.2)); z_ep.SetLocalClearance(mm(0.25))
z_ep.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
ol = z_ep.Outline(); ol.NewOutline()
for px, py in [(qx-1.5, qy-1.5),(qx+1.5, qy-1.5),(qx+1.5, qy+1.5),(qx-1.5, qy+1.5)]:
    ol.Append(mm(px), mm(py))
board.Add(z_ep)
place_tp("QFN_EP", 47.7, 31.8)
via(47.7, 33.2, "QFN_EP")
route_pts([(qx, qy), (47.7, 33.2)], "QFN_EP", 0.25, pcbnew.B_Cu)
route_pts([(47.7, 33.2), pad_pos(manifest["tp_map"]["QFN_EP"], 1)], "QFN_EP", 0.25, pcbnew.F_Cu)

silk_line(1.2, 35.8, 48.8, 35.8, 0.15)

# 5. ROW 3: Z8 USB-C 16P (HRO TYPE-C-31-M-12) & Z9 USB-C 24P (JAE DX07S024WJ1R350 Vertical)
silk_text("Z8 USB-C 16P", 1.5, 36.8, size=1.0)
place("J1", 14.5, 46.2)
for gi in list(fps["J1"].GraphicalItems()):
    if gi.GetLayer() == pcbnew.F_SilkS and max(pcbnew.ToMM(gi.GetStart().y), pcbnew.ToMM(gi.GetEnd().y)) > 48.0:
        fps["J1"].Remove(gi)
j1_ordered = [
    ("A1","U16_GND_L"), ("A4","U16_VBUS_L"), ("B8","U16_SBU2"), ("A5","U16_CC1"),
    ("B7","U16_DN2"),   ("A6","U16_DP1"),    ("A7","U16_DN1"),  ("B6","U16_DP2"),
    ("A8","U16_SBU1"),  ("B5","U16_CC2"),    ("A9","U16_VBUS_R"),("A12","U16_GND_R"),
]
for idx, (pnum, net) in enumerate(j1_ordered):
    tx = 6.25 + idx * 1.50
    ty = 38.0
    place_tp(net, tx, ty)
    pp = pad_pos("J1", pnum)
    step = min(idx, 11 - idx)
    y_k = 41.15 - step * 0.34
    route_pts([pp, (pp[0], y_k), (tx, y_k), (tx, ty)], net, 0.16, pcbnew.F_Cu)

j1_s1_pads = sorted(all_pad_pos("J1", "S1"))
route_pts([j1_s1_pads[0], j1_s1_pads[1]], "U16_SHLD", 0.40, pcbnew.B_Cu)
route_pts([j1_s1_pads[2], j1_s1_pads[3]], "U16_SHLD", 0.40, pcbnew.B_Cu)
route_pts([j1_s1_pads[1], j1_s1_pads[3]], "U16_SHLD", 0.40, pcbnew.B_Cu)
place_tp("U16_SHLD", 8.2, 43.2)
route_pts([j1_s1_pads[0], pad_pos(manifest["tp_map"]["U16_SHLD"], 1)], "U16_SHLD", 0.30, pcbnew.F_Cu)

# Z9: JAE DX07S024WJ3R400 (Vertical 24-Pin Full-SMD USB-C Receptacle) — ZERO vias/tracks under connector!
silk_text("Z9", 23.0, 41.8, size=1.0)
silk_text("24P", 22.8, 43.4, size=1.0)
jx, jy = 34.5, 42.6
place("J2", jx, jy)

# Explicit KiCad RULE_AREA keepout on F.Cu across J2 body interior (P0-001)
# Pads at y = jy +- 1.75 (inner edge +-1.10); S1 at x = jx +- 4.10 (inner edge +-3.50)
ko = pcbnew.ZONE(board)
ko.SetIsRuleArea(True)
ko.SetLayer(pcbnew.F_Cu)
ko.SetDoNotAllowTracks(True)
ko.SetDoNotAllowVias(True)
ko.SetDoNotAllowCopperPour(True)
ko.SetDoNotAllowPads(False)
ko.SetZoneName("J2_BODY_KEEPOUT_FCU")
ol = ko.Outline(); ol.NewOutline()
for px, py in [(jx - 3.20, jy - 0.95), (jx + 3.20, jy - 0.95), (jx + 3.20, jy + 0.95), (jx - 3.20, jy + 0.95)]:
    ol.Append(mm(px), mm(py))
board.Add(ko)

# Row A (A1..A12): pure F.Cu 6-step staircase NORTH (above S1 top edge jy-2.32 = 40.28) to 12 TPs at y=37.0
for idx in range(12):
    pnum = f"A{idx+1}"; net = f"U24_A{idx+1}"
    tx = 26.25 + idx * 1.50
    ty = 37.0
    place_tp(net, tx, ty)
    pp = pad_pos("J2", pnum)
    step = min(idx, 11 - idx) # 0..5 -> 39.88 down to 38.18 (all >=0.40mm clear of S1 top edge 40.28!)
    y_k = 39.88 - step * 0.34
    route_pts([pp, (pp[0], y_k), (tx, y_k), (tx, ty)], net, 0.16, pcbnew.F_Cu)

# Row B (B12..B1): pure F.Cu 6-step staircase SOUTH (below S1 bottom edge jy+2.32 = 44.92) to 12 TPs at y=48.2
b_order = [12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1]
for idx, bnum in enumerate(b_order):
    pnum = f"B{bnum}"; net = f"U24_B{bnum}"
    tx = 26.25 + idx * 1.50
    ty = 48.2
    place_tp(net, tx, ty)
    pp = pad_pos("J2", pnum)
    step = min(idx, 11 - idx) # 0..5 -> 45.32 up to 47.02 (all >=0.40mm clear of S1 bottom edge 44.92!)
    y_k = 45.32 + step * 0.34
    route_pts([pp, (pp[0], y_k), (tx, y_k), (tx, ty)], net, 0.16, pcbnew.F_Cu)

# J2 4x S1 shell retention tabs connected on B.Cu + TP on F.Cu
j2_s1_left = sorted([p for p in all_pad_pos("J2", "S1") if p[0] < jx], key=lambda p: p[1])
j2_s1_right = sorted([p for p in all_pad_pos("J2", "S1") if p[0] > jx], key=lambda p: p[1])
route_pts(j2_s1_left, "U24_SHLD", 0.40, pcbnew.B_Cu)
route_pts(j2_s1_right, "U24_SHLD", 0.40, pcbnew.B_Cu)
route_pts([j2_s1_left[0], j2_s1_right[0]], "U24_SHLD", 0.40, pcbnew.B_Cu)
place_tp("U24_SHLD", 42.4, 42.6)
route_pts([j2_s1_right[1], (42.4, j2_s1_right[1][1]), pad_pos(manifest["tp_map"]["U24_SHLD"], 1)], "U24_SHLD", 0.30, pcbnew.F_Cu)

# 6. BOTTOM SILKSCREEN
silk_poly_text(FONT_BOLD, "RACKPOWER", 0, 2.5, 3.2, layer=pcbnew.B_SilkS, mirror_x=True, center_x=25.0)
silk_poly_text(FONT_SEMI, "LABS  |  RP-TRAIN-001 REV A", 0, 6.4, 1.5, layer=pcbnew.B_SilkS, mirror_x=True, center_x=25.0)
silk_line(4.0, 8.8, 46.0, 8.8, 0.15, layer=pcbnew.B_SilkS)
b_lines = [
    ("SPRINT 000 - SMD QUALIFICATION", 10.6),
    ("Z1: 1206(2K) 0805(4.4K) 0603(9.4K) 0402(20K)", 13.0),
    ("Z2: REWORK  |  Z6: THERMAL 1K  |  Z7: 5V LED", 15.4),
    ("Z3: SOT/SOIC(J3) | Z4: TSSOP(J4) | Z5: QFN", 17.8),
    ("Z8: USB-C 16P (HRO) | Z9: USB-C 24P (JAE)", 28.0),
]
for line, yy in b_lines:
    silk_text(line, 25.0, yy, size=1.0, thick=0.15,
              layer=pcbnew.B_SilkS, horiz=pcbnew.GR_TEXT_H_ALIGN_CENTER, mirror=True)

# 7. FILL ZONES, SAVE, INJECT STACKUP
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
board.Save(PCB_PATH)

with open(PCB_PATH) as f:
    txt = f.read()

stackup_block = """  (setup
    (stackup
      (layer "F.SilkS" (type "Top Silk Screen") (color "White"))
      (layer "F.Paste" (type "Top Solder Paste"))
      (layer "F.Mask" (type "Top Solder Mask") (color "Purple") (thickness 0.01))
      (layer "F.Cu" (type "copper") (thickness 0.035))
      (layer "dielectric 1" (type "core") (thickness 1.51) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
      (layer "B.Cu" (type "copper") (thickness 0.035))
      (layer "B.Mask" (type "Bottom Solder Mask") (color "Purple") (thickness 0.01))
      (layer "B.Paste" (type "Bottom Solder Paste"))
      (layer "B.SilkS" (type "Bottom Silk Screen") (color "White"))
      (copper_finish "ENIG")
      (dielectric_constraints no)
    )"""
txt = txt.replace("\t(setup\n", "\t(setup\n" + stackup_block.replace("  (setup\n", "") + "\n", 1)
with open(PCB_PATH, "w") as f:
    f.write(txt)

print("Saved", PCB_PATH)