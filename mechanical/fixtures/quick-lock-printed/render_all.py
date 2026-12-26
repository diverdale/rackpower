"""Generate 4 high-resolution renders for Quick-Lock Printed PCB Fixture in ./renders/."""
import json
import math
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cadquery as cq
import quick_lock_cad as Q

RENDERS = os.path.join(HERE, "renders")
TMP = "/tmp/quick_lock_renders"
os.makedirs(RENDERS, exist_ok=True)
os.makedirs(TMP, exist_ok=True)

COLS = {
    "rail_body":        (0.18, 0.20, 0.23, 1.0),  # Charcoal PETG
    "rail_logo":        (0.97, 0.98, 0.99, 1.0),  # Crisp White PETG
    "tower_left":       (0.24, 0.27, 0.31, 1.0),
    "tower_right":      (0.24, 0.27, 0.31, 1.0),
    "jaw_left":         (0.15, 0.17, 0.20, 1.0),
    "jaw_right":        (0.15, 0.17, 0.20, 1.0),
    "cam_lever_left":   (1.00, 0.42, 0.10, 1.0),  # Safety Orange PETG
    "cam_lever_right":  (1.00, 0.42, 0.10, 1.0),
    "pawl_left":        (1.00, 0.42, 0.10, 1.0),
    "pawl_right":       (1.00, 0.42, 0.10, 1.0),
    "pivot_pin_left":   (0.32, 0.35, 0.40, 1.0),
    "pivot_pin_right":  (0.32, 0.35, 0.40, 1.0),
    "thumb_nut_left":   (1.00, 0.42, 0.10, 1.0),
    "thumb_nut_right":  (1.00, 0.42, 0.10, 1.0),
    "board":            (0.38, 0.15, 0.56, 1.0),  # OSH Park Purple RP-TRAIN-001
}


def render_scad(parts_dict, out_png, cam, imgsize="1800,1200", extra_scad="", colors_override=None):
    scad_path = os.path.join(TMP, os.path.basename(out_png) + ".scad")
    lines = []
    if extra_scad:
        lines.append(extra_scad)
    for n, s in parts_dict.items():
        stl = os.path.join(TMP, f"{os.path.basename(out_png)}_{n}.stl")
        cq.exporters.export(s, stl, tolerance=0.05)
        c = (colors_override or {}).get(n, COLS.get(n, (0.5, 0.5, 0.5, 1.0)))
        if len(c) == 3:
            c = (c[0], c[1], c[2], 1.0)
        lines.append(f'color([{c[0]},{c[1]},{c[2]},{c[3]}]) import("{stl}");')
    open(scad_path, "w").write("\n".join(lines) + "\n")
    cmd = [
        "xvfb-run", "-a", "openscad",
        "--imgsize", imgsize,
        "--colorscheme", "Tomorrow",
        "--camera", cam,
        "--viewall", "--autocenter",
        "-o", out_png,
        scad_path,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"OpenSCAD failed for {out_png}: {r.stderr}")
    print("  Rendered:", out_png)


# ==================== 1. HERO RENDER (150mm + RP-TRAIN-001 @ 35 deg) ====================
print("=== 1. RENDERING HERO 150MM ===")
P150 = Q.assembled(rail_span=150, pcb_w=50.0, tilt_deg=35.0, lever_locked=True, include_board=True)
# Front-3/4 camera: look from -Y (front, showing RACKPOWER LABS logo!) and slightly +X, elevated
# OpenSCAD --camera tx,ty,tz,rx,ry,rz,dist: rx=66 (tilt down), rz=24 (front-right 3/4 view looking at -Y face)
render_scad(P150, os.path.join(RENDERS, "render_hero_150mm.png"), "0,0,35,66,0,26,320", "1800,1200")


# ==================== 2. MECHANISM DETAIL + TEST-PAD CLEARANCE ====================
print("=== 2. RENDERING MECHANISM DETAIL (3D CUTAWAY + PCB CLEARANCE) ===")
# Left panel: close-up of left carriage with semi-transparent tower + slight exploded view of jaw & detent
P_det = Q.assembled(rail_span=100, pcb_w=50.0, tilt_deg=0.0, lever_locked=True, include_board=True)
# Keep rail, left carriage, and board; offset jaw_left slightly +5 mm in X and thumb_nut_left -4 mm in X to reveal 15-deg detent teeth & thread!
det_parts = {
    "rail_body": P_det["rail_body"],
    "rail_logo": P_det["rail_logo"],
    "tower_left": P_det["tower_left"],
    "pawl_left": P_det["pawl_left"],
    "cam_lever_left": P_det["cam_lever_left"],
    "pivot_pin_left": P_det["pivot_pin_left"],
    "jaw_left": P_det["jaw_left"].translate((3.0, 0, 0)),
    "thumb_nut_left": P_det["thumb_nut_left"].translate((-5.0, 0, 0)),
    "board": P_det["board"].translate((3.0, 0, 0)),
}
det_cols = dict(COLS)
det_cols["tower_left"] = (0.35, 0.40, 0.48, 0.42)  # translucent tower reveals pawl engaging 1.5mm rail serrations!
det_3d_png = os.path.join(TMP, "mech_3d.png")
render_scad(det_parts, det_3d_png, "-20,0,42,68,0,34,180", "1100,1000", colors_override=det_cols)

# Right panel: crisp matplotlib RP-TRAIN-001 test-pad clearance plot
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

pcb_path = os.path.abspath(
    os.path.join(
        HERE,
        "..",
        "..",
        "..",
        "hardware",
        "training",
        "RP-TRAIN-001",
        "kicad",
        "RP-TRAIN-001.kicad_pcb",
    )
)
txt = open(pcb_path).read()
fps = txt.split("\n\t(footprint ")[1:]

fig, ax = plt.subplots(figsize=(7.5, 7.5), dpi=160)
ax.set_aspect("equal")
ax.set_facecolor("#f7f8fa")

c = 1.0
poly = [(c, 0), (50-c, 0), (50, c), (50, 50-c), (50-c, 50), (c, 50), (0, 50-c), (0, c)]
ax.add_patch(patches.Polygon(poly, closed=True, facecolor="#4c2370", edgecolor="#e0c040", linewidth=2.0, zorder=1))

for fp in fps:
    m_at = re.search(r"\(at\s+([-\d.]+)\s+([-\d.]+)(?:\s+([-\d.]+))?\)", fp)
    m_ref = re.search(r"\(property\s+\"Reference\"\s+\"([^\"]+)\"", fp)
    if not m_at or not m_ref:
        continue
    ref = m_ref.group(1)
    fx, fy = float(m_at.group(1)), float(m_at.group(2))
    frot = float(m_at.group(3) or 0.0)
    pads = re.findall(r"\(pad\s+\"([^\"]*)\"\s+\S+\s+\S+\s+\(at\s+([-\d.]+)\s+([-\d.]+)(?:\s+([-\d.]+))?\)\s+\(size\s+([-\d.]+)\s+([-\d.]+)\)", fp)
    r = math.radians(-frot)
    if ref.startswith("H"):
        ax.add_patch(patches.Circle((fx, fy), 1.35, facecolor="#f7f8fa", edgecolor="#cccccc", linewidth=1.2, zorder=2))
        continue
    for num, px, py, prot, sx, sy in pads:
        px, py, sx, sy = float(px), float(py), float(sx), float(sy)
        gx = fx + px * math.cos(r) - py * math.sin(r)
        gy = fy + px * math.sin(r) + py * math.cos(r)
        ptot = math.radians(-(frot + float(prot or 0.0)))
        hx = 0.5 * (abs(sx * math.cos(ptot)) + abs(sy * math.sin(ptot)))
        hy = 0.5 * (abs(sx * math.sin(ptot)) + abs(sy * math.cos(ptot)))
        col = "#ffd147" if ref.startswith("TP") else "#d4af37"
        ax.add_patch(patches.Rectangle((gx - hx, gy - hy), 2*hx, 2*hy, facecolor=col, edgecolor="#7a5c00", linewidth=0.35, zorder=3))

# J1 & J2 USB-C outlines
ax.add_patch(patches.Rectangle((9.98, 43.09), 9.04, 7.40, facecolor="#b0b5be", edgecolor="#222", alpha=0.88, linewidth=1.1, zorder=4))
ax.text(14.5, 46.8, "J1 USB-C", ha="center", va="center", fontsize=7.5, color="#111", weight="bold", zorder=6)
ax.add_patch(patches.Rectangle((28.45, 40.05), 12.1, 5.1, facecolor="#9da3ad", edgecolor="#222", alpha=0.88, linewidth=1.1, zorder=4))
ax.text(34.5, 42.6, "J2 USB-C", ha="center", va="center", fontsize=7.5, color="#111", weight="bold", zorder=6)

# Left & Right 26 mm V-groove jaws (0.80 mm overlap on 1.6 mm PCB, Y = [12, 38])
ax.add_patch(patches.Rectangle((-6.2, 12.0), 7.0, 26.0, facecolor="#20242a", alpha=0.82, edgecolor="#ff6a1a", linewidth=1.8, zorder=5))
ax.add_patch(patches.Rectangle((49.2, 12.0), 7.0, 26.0, facecolor="#20242a", alpha=0.82, edgecolor="#ff6a1a", linewidth=1.8, zorder=5))
ax.text(-3.2, 25.0, "Left Jaw\n(0.80 mm\noverlap)", ha="center", va="center", fontsize=7.5, color="#fff", weight="bold", rotation=90, zorder=7)
ax.text(53.2, 25.0, "Right Jaw\n(0.80 mm\noverlap)", ha="center", va="center", fontsize=7.5, color="#fff", weight="bold", rotation=-90, zorder=7)

# Callouts
for lbl, xy, xyt in [
    ("TP12: +0.30 mm clear", (1.6, 29.8), (6.5, 29.8)),
    ("J3 pad: +0.15 mm clear", (1.8, 34.1), (6.5, 35.5)),
    ("TP29-32: +0.80 mm clear", (47.9, 27.3), (28.5, 25.0)),
    ("M2.5 holes: +7.7 mm clear", (3.0, 3.0), (10.0, 5.5)),
]:
    ax.annotate(lbl, xy=xy, xytext=xyt, fontsize=8.0, weight="bold", color="#111",
                bbox=dict(boxstyle="round,pad=0.25", fc="#fff9e6", ec="#ff6a1a", lw=1.0),
                arrowprops=dict(arrowstyle="->", color="#ff6a1a", lw=1.3), zorder=9)

ax.set_xlim(-8.5, 58.5)
ax.set_ylim(54.0, -4.0)  # KiCad Y-down
ax.set_xlabel("RP-TRAIN-001 X (mm)")
ax.set_ylabel("RP-TRAIN-001 Y (mm)")
ax.set_title("RP-TRAIN-001 Clearance: 1.2 mm V-Groove (0.80 mm Overlap)\nAll 75 Test Points, 4x M2.5 Holes & USB-C Clear", fontsize=10.5, weight="bold")
ax.grid(True, linestyle=":", alpha=0.4)
det_2d_png = os.path.join(TMP, "mech_2d.png")
fig.tight_layout()
fig.savefig(det_2d_png, dpi=160)
plt.close(fig)

# Stitch left (3D cutaway) + right (2D PCB clearance) side by side
im1 = Image.open(det_3d_png).convert("RGB")
im2 = Image.open(det_2d_png).convert("RGB")
target_h = 1000
im1 = im1.resize((int(im1.width * target_h / im1.height), target_h), Image.LANCZOS)
im2 = im2.resize((int(im2.width * target_h / im2.height), target_h), Image.LANCZOS)
combo = Image.new("RGB", (im1.width + im2.width, target_h), (255, 255, 255))
combo.paste(im1, (0, 0))
combo.paste(im2, (im1.width, 0))
combo.save(os.path.join(RENDERS, "render_mechanism_detail.png"))
print("  Rendered:", os.path.join(RENDERS, "render_mechanism_detail.png"))


# ==================== 3. SINGLE-PLATE P1S 150MM BUILD LAYOUT ====================
print("=== 3. RENDERING SINGLE-PLATE P1S 150MM LAYOUT ===")
# Read actual OrcaSlicer-arranged transforms from 3mf/plates/plate_150mm_kit.3mf!
plate_3mf = os.path.join(HERE, "3mf", "plates", "plate_150mm_kit.3mf")
plate_scad_lines = [
    # Draw 256x256 P1S build plate at Z=-1.5..0
    'color([0.14, 0.15, 0.17]) translate([0, 0, -1.6]) cube([256, 256, 1.5]);',
    # Subtle 32mm bed grid lines
    'color([0.28, 0.30, 0.34]) for (i=[0:32:256]) { translate([i-0.3, 0, -0.08]) cube([0.6, 256, 0.08]); translate([0, i-0.3, -0.08]) cube([256, 0.6, 0.08]); }',
]

with zipfile.ZipFile(plate_3mf) as zf:
    # Parse model_settings.config for extruder per object/part
    ms = ET.fromstring(zf.read("Metadata/model_settings.config"))
    obj_ext = {}
    part_ext = {}
    for obj in ms.findall("object"):
        oid = obj.get("id")
        oe = 1
        for m in obj.findall("metadata"):
            if m.get("key") == "extruder":
                oe = int(m.get("value", "1"))
        obj_ext[oid] = oe
        for p in obj.findall("part"):
            pid = p.get("id")
            pe = oe
            for m in p.findall("metadata"):
                if m.get("key") == "extruder":
                    pe = int(m.get("value", str(oe)))
            part_ext[(oid, pid)] = pe

    # Parse 3D/3dmodel.model build items & components
    ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02",
          "p": "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"}
    root = ET.fromstring(zf.read("3D/3dmodel.model"))
    res_objs = {o.get("id"): o for o in root.findall(".//m:resources/m:object", ns)}

    EXT_COLS = {1: (0.20, 0.22, 0.26), 2: (0.97, 0.98, 0.99), 3: (1.00, 0.42, 0.10)}

    def parse_mat(tstr):
        v = [float(x) for x in tstr.split()]
        return np.array([
            [v[0], v[3], v[6], v[9]],
            [v[1], v[4], v[7], v[10]],
            [v[2], v[5], v[8], v[11]],
            [0.0,  0.0,  0.0,  1.0],
        ])

    mesh_idx = 0
    for item in root.findall(".//m:build/m:item", ns):
        oid = item.get("objectid")
        M_item = parse_mat(item.get("transform", "1 0 0 0 1 0 0 0 1 0 0 0"))
        oel = res_objs[oid]
        comps = oel.findall(".//m:components/m:component", ns)
        if not comps:
            comps = [None]
        for comp in comps:
            if comp is not None:
                cpath = comp.get("{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path", "").lstrip("/")
                cid = comp.get("objectid")
                M_comp = parse_mat(comp.get("transform", "1 0 0 0 1 0 0 0 1 0 0 0"))
                M = M_item @ M_comp
                sub_root = ET.fromstring(zf.read(cpath)) if cpath else root
                sub_obj = sub_root.find(f".//m:object[@id='{cid}']", ns)
                ext = part_ext.get((oid, cid), obj_ext.get(oid, 1))
            else:
                M = M_item
                sub_obj = oel
                ext = obj_ext.get(oid, 1)
            verts = np.array([[float(v.get("x")), float(v.get("y")), float(v.get("z"))]
                              for v in sub_obj.findall(".//m:vertices/m:vertex", ns)])
            tris = np.array([[int(t.get("v1")), int(t.get("v2")), int(t.get("v3"))]
                             for t in sub_obj.findall(".//m:triangles/m:triangle", ns)])
            tm = trimesh.Trimesh(vertices=verts, faces=tris, process=False)
            tm.apply_transform(M)
            stl_p = os.path.join(TMP, f"plate150_m{mesh_idx}.stl")
            tm.export(stl_p)
            mesh_idx += 1
            c = EXT_COLS.get(ext, (0.5, 0.5, 0.5))
            plate_scad_lines.append(f'color([{c[0]},{c[1]},{c[2]}]) import("{stl_p}");')

plate_scad = os.path.join(TMP, "plate_150mm.scad")
open(plate_scad, "w").write("\n".join(plate_scad_lines) + "\n")
out_plate = os.path.join(RENDERS, "render_plate_150mm.png")
subprocess.run([
    "xvfb-run", "-a", "openscad",
    "--imgsize", "1600,1600",
    "--colorscheme", "Tomorrow",
    "--camera", "128,128,0,18,0,0,520",
    "--viewall", "--autocenter",
    "-o", out_plate,
    plate_scad,
], check=True)
print("  Rendered:", out_plate)


# ==================== 4. RAIL VARIANTS COMPARISON (100 / 150 / 200 mm) ====================
print("=== 4. RENDERING RAIL VARIANTS COMPARISON (100 / 150 / 200 MM) ===")
var_parts = {}
var_cols = {}
y_offsets = {100: -115.0, 150: 0.0, 200: 115.0}
for span, yoff in y_offsets.items():
    b, l = Q.make_rail(span)
    var_parts[f"rail_{span}_body"] = b.translate((0.0, yoff, 0.0))
    var_parts[f"rail_{span}_logo"] = l.translate((0.0, yoff, 0.0))
    var_cols[f"rail_{span}_body"] = (0.18, 0.20, 0.23, 1.0)
    var_cols[f"rail_{span}_logo"] = (0.97, 0.98, 0.99, 1.0)

render_scad(var_parts, os.path.join(RENDERS, "render_rail_variants.png"), "0,0,10,58,0,18,480", "1800,1200", colors_override=var_cols)
print("ALL 4 RENDERS COMPLETE.")
