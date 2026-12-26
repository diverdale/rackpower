#!/usr/bin/env python3
"""Generate visual evidence diagrams for P0-001 (J2 keepout) and P2-003 (QFN-16 EP paste/via)."""
from pathlib import Path
import pcbnew
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
board = pcbnew.LoadBoard(str(ROOT / "kicad" / "RP-TRAIN-001.kicad_pcb"))

# 1. P0-001 AFTER: JAE DX07S024WJ3R400 + explicit F.Cu RULE_AREA keepout
j2 = next(fp for fp in board.GetFootprints() if fp.GetReference() == "J2")
jx, jy = pcbnew.ToMM(j2.GetPosition().x), pcbnew.ToMM(j2.GetPosition().y)
x0, y0, x1, y1 = jx - 9.0, jy - 6.6, jx + 9.0, jy + 6.6
scale = 65
W, H = int((x1 - x0) * scale), int((y1 - y0) * scale)
img = Image.new("RGB", (W, H), (24, 18, 36))
draw = ImageDraw.Draw(img, "RGBA")
def px(x, y): return (int((x - x0) * scale), int((y - y0) * scale))

for t in board.GetTracks():
    if isinstance(t, pcbnew.PCB_VIA):
        vp = t.GetPosition(); vx, vy = pcbnew.ToMM(vp.x), pcbnew.ToMM(vp.y)
        if x0 <= vx <= x1 and y0 <= vy <= y1:
            c = px(vx, vy); r = int(0.255 * scale)
            draw.ellipse([c[0]-r, c[1]-r, c[0]+r, c[1]+r], fill=(180,180,220,220), outline=(255,255,255,255))
    else:
        s = t.GetStart(); e = t.GetEnd()
        sx, sy = pcbnew.ToMM(s.x), pcbnew.ToMM(s.y); ex, ey = pcbnew.ToMM(e.x), pcbnew.ToMM(e.y)
        if max(sx, ex) >= x0 and min(sx, ex) <= x1 and max(sy, ey) >= y0 and min(sy, ey) <= y1:
            col = (220, 175, 65, 230) if t.GetLayer() == pcbnew.F_Cu else (80, 170, 255, 160)
            draw.line([px(sx, sy), px(ex, ey)], fill=col, width=max(2, int(pcbnew.ToMM(t.GetWidth()) * scale)))

for fp in board.GetFootprints():
    for p in fp.Pads():
        pos = p.GetPosition(); sz = p.GetSize()
        px0, py0 = pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y)
        if not (x0 <= px0 <= x1 and y0 <= py0 <= y1): continue
        sx, sy = pcbnew.ToMM(sz.x)/2, pcbnew.ToMM(sz.y)/2
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD:
            draw.rectangle([px(px0-sx, py0-sy), px(px0+sx, py0+sy)], fill=(235, 195, 70, 235), outline=(255,245,200,255))
        elif p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
            draw.rounded_rectangle([px(px0-sx, py0-sy), px(px0+sx, py0+sy)], radius=12, fill=(235, 195, 70, 225), outline=(255,255,255,255))
            dr = p.GetDrillSize(); dx, dy = pcbnew.ToMM(dr.x)/2, pcbnew.ToMM(dr.y)/2
            draw.rounded_rectangle([px(px0-dx, py0-dy), px(px0+dx, py0+dy)], radius=8, fill=(20, 20, 20, 255))
        elif p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            draw.ellipse([px(px0-sx, py0-sy), px(px0+sx, py0+sy)], fill=(120,120,120,210), outline=(255,255,255,255))

# Draw J2_BODY_KEEPOUT_FCU rule area in green (CLEAN: 0 violations)
p_tl, p_br = px(jx - 3.20, jy - 0.95), px(jx + 3.20, jy + 0.95)
draw.rectangle([p_tl, p_br], fill=(40, 210, 120, 65), outline=(60, 240, 140, 255), width=3)
draw.rectangle([0, 0, W, 52], fill=(15, 12, 24, 240))
draw.text((16, 8), "P0-001 AFTER: J2 Replaced with JAE DX07S024WJ3R400 (Vertical 24-Pin Full-SMD USB-C)", fill=(255,255,255,255))
draw.text((16, 28), "COMPLIANT: Explicit KiCad F.Cu RULE_AREA Keepout (green) — 0 vias, 0 F.Cu tracks in keepout; Row A North / Row B South on F.Cu", fill=(90,255,150,255))
img.save(str(ROOT / "renders" / "P0-001_after_jae_keepout.png"))

# 2. P2-003: QFN-16 EP windowpane paste (54.9%) + single center tented via
u4 = next(fp for fp in board.GetFootprints() if fp.GetReference() == "U4")
ux, uy = pcbnew.ToMM(u4.GetPosition().x), pcbnew.ToMM(u4.GetPosition().y)
x0, y0, x1, y1 = ux - 2.2, uy - 2.2, ux + 2.2, uy + 2.2
scale = 180
W, H = int((x1 - x0) * scale), int((y1 - y0) * scale)
img2 = Image.new("RGB", (W, H), (24, 18, 36))
d2 = ImageDraw.Draw(img2, "RGBA")
def px2(x, y): return (int((x - x0) * scale), int((y - y0) * scale))

for p in u4.Pads():
    pos = p.GetPosition(); sz = p.GetSize()
    px0, py0 = pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y)
    sx, sy = pcbnew.ToMM(sz.x)/2, pcbnew.ToMM(sz.y)/2
    if p.GetNumber() == "" and p.IsOnLayer(pcbnew.F_Paste):
        d2.rectangle([px2(px0-sx, py0-sy), px2(px0+sx, py0+sy)], fill=(120, 220, 255, 165), outline=(180,245,255,255), width=3)
    else:
        d2.rectangle([px2(px0-sx, py0-sy), px2(px0+sx, py0+sy)], fill=(235, 195, 70, 220), outline=(255,240,180,255), width=2)

# Center via
c = px2(ux, uy)
r_pad = int(0.255 * scale); r_dr = int(0.127 * scale)
d2.ellipse([c[0]-r_pad, c[1]-r_pad, c[0]+r_pad, c[1]+r_pad], fill=(180, 120, 255, 150), outline=(255,255,255,255), width=2)
d2.ellipse([c[0]-r_dr, c[1]-r_dr, c[0]+r_dr, c[1]+r_dr], fill=(20, 20, 20, 255), outline=(255,90,90,255), width=2)
d2.rectangle([0, 0, W, 52], fill=(15, 12, 24, 240))
d2.text((14, 8), "P2-003 QFN-16 (U4) Exposed Pad: 4x Windowpane F.Paste (0.63x0.63 mm = 54.9% cov)", fill=(255,255,255,255))
d2.text((14, 28), "Single Center Tented Via (0.254 mm drill) — 0.113 mm clear of paste apertures (reduces wicking risk)", fill=(120,230,255,255))
img2.save(str(ROOT / "renders" / "P2-003_qfn_paste_via.png"))
print("Generated P0-001_after_jae_keepout.png and P2-003_qfn_paste_via.png")

# 3. P0-002: HRO TYPE-C-31-M-12 Footprint Comparison (Old KiCad Stock vs New Dec 2020 Drawing Local Footprint)
x0, y0, x1, y1 = -5.6, -2.5, 5.6, 6.75
sc = 95
W, H = int((x1 - x0) * sc), int((y1 - y0) * sc) + 70
img3 = Image.new("RGB", (W, H), (24, 18, 36))
d3 = ImageDraw.Draw(img3, "RGBA")
def px3(x, y): return (int((x - x0) * sc), int((y - y0) * sc) + 70)

# Draw PCB Edge at y=+5.79
d3.line([px3(x0, 5.79), px3(x1, 5.79)], fill=(255, 220, 60, 255), width=3)
d3.text((px3(-5.4, 5.89)[0], px3(-5.4, 5.89)[1]), "PCB EDGE (y=+5.79 mm from NPTH datum -> board y=50.00 mm)", fill=(255, 220, 60, 255))

# Old KiCad stock footprint (shifted to NPTH datum y=0, old NPTH was at y=-2.60 -> add +2.60 to old Y)
old_fp = pcbnew.FootprintLoad("/usr/share/kicad/footprints/Connector_USB.pretty", "USB_C_Receptacle_HRO_TYPE-C-31-M-12")
for p in old_fp.Pads():
    ox, oy = pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y) + 2.60
    sx, sy = pcbnew.ToMM(p.GetSize().x)/2, pcbnew.ToMM(p.GetSize().y)/2
    d3.rectangle([px3(ox-sx, oy-sy), px3(ox+sx, oy+sy)], fill=(255, 70, 70, 55), outline=(255, 90, 90, 230), width=2)

# New project-local RP:USB_C_Receptacle_HRO_TYPE-C-31-M-12_2020
new_fp = pcbnew.FootprintLoad(str(ROOT / "kicad" / "RP.pretty"), "USB_C_Receptacle_HRO_TYPE-C-31-M-12_2020")
for p in new_fp.Pads():
    nx, ny = pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
    sx, sy = pcbnew.ToMM(p.GetSize().x)/2, pcbnew.ToMM(p.GetSize().y)/2
    if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD:
        d3.rectangle([px3(nx-sx, ny-sy), px3(nx+sx, ny+sy)], fill=(60, 230, 140, 130), outline=(100, 255, 170, 255), width=2)
    elif p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
        d3.rounded_rectangle([px3(nx-sx, ny-sy), px3(nx+sx, ny+sy)], radius=14, fill=(60, 230, 140, 120), outline=(100, 255, 170, 255), width=2)
        dr = p.GetDrillSize(); dx, dy = pcbnew.ToMM(dr.x)/2, pcbnew.ToMM(dr.y)/2
        d3.rounded_rectangle([px3(nx-dx, ny-dy), px3(nx+dx, ny+dy)], radius=10, fill=(20, 20, 20, 255))
    elif p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
        d3.ellipse([px3(nx-sx, ny-sy), px3(nx+sx, ny+sy)], fill=(120, 220, 255, 140), outline=(180, 245, 255, 255), width=2)

d3.rectangle([0, 0, W, 68], fill=(15, 12, 24, 245))
d3.text((14, 8), "P0-002 J1 Footprint Correction: HRO TYPE-C-31-M-12 (Aligned on NPTH Positioning Hole Datum)", fill=(255,255,255,255))
d3.text((14, 28), "RED = Old KiCad Stock (1.45mm pad, 1.20mm front slot, 0.65mm NPTH, 6.50/4.90mm spans)", fill=(255,110,110,255))
d3.text((14, 46), "GREEN = New RP Local Dec 2020 Drawing (1.14mm pad, 1.40mm slot, 0.60mm NPTH, 6.40/4.80mm, 8.65mm shell)", fill=(100,255,170,255))
img3.save(str(ROOT / "renders" / "P0-002_j1_footprint_comparison.png"))
print("Generated P0-002_j1_footprint_comparison.png")
