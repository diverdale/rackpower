"""Generate 5 high-resolution Round 3 renders for Quick-Lock Printed PCB Fixture in ./renders/."""
import math
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
import numpy as np
import trimesh
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cadquery as cq
import quick_lock_cad as Q

RENDERS = os.path.join(HERE, "renders")
TMP = "/tmp/quick_lock_renders_r3"
os.makedirs(RENDERS, exist_ok=True)
os.makedirs(TMP, exist_ok=True)

COLS = {
    "rail_body":        (0.18, 0.20, 0.23, 1.0),
    "insert_body":      (0.16, 0.18, 0.21, 1.0),
    "insert_logo":      (0.97, 0.98, 0.99, 1.0),
    "end_stop_left":    (0.28, 0.31, 0.36, 1.0),
    "end_stop_right":   (0.28, 0.31, 0.36, 1.0),
    "tower_left":       (0.24, 0.27, 0.31, 1.0),
    "tower_right":      (0.24, 0.27, 0.31, 1.0),
    "jaw_left":         (0.15, 0.17, 0.20, 1.0),
    "jaw_right":        (0.15, 0.17, 0.20, 1.0),
    "cam_lever_left":   (1.00, 0.42, 0.10, 1.0),
    "cam_lever_right":  (1.00, 0.42, 0.10, 1.0),
    "pawl_left":        (1.00, 0.42, 0.10, 1.0),
    "pawl_right":       (1.00, 0.42, 0.10, 1.0),
    "pivot_pin_left":   (0.32, 0.35, 0.40, 1.0),
    "pivot_pin_right":  (0.32, 0.35, 0.40, 1.0),
    "thumb_nut_left":   (1.00, 0.42, 0.10, 1.0),
    "thumb_nut_right":  (1.00, 0.42, 0.10, 1.0),
    "board":            (0.38, 0.15, 0.56, 1.0),
}


def render_scad(parts_dict, out_png, cam, imgsize="1800,1200", colors_override=None):
    scad_path = os.path.join(TMP, os.path.basename(out_png) + ".scad")
    lines = []
    for n, s in parts_dict.items():
        stl = os.path.join(TMP, f"{os.path.basename(out_png)}_{n}.stl")
        cq.exporters.export(s, stl, tolerance=0.05)
        c = (colors_override or {}).get(n, COLS.get(n, (0.5, 0.5, 0.5, 1.0)))
        if len(c) == 3:
            c = (c[0], c[1], c[2], 1.0)
        lines.append(f'color([{c[0]},{c[1]},{c[2]},{c[3]}]) import("{stl}");')
    open(scad_path, "w").write("\n".join(lines) + "\n")
    r = subprocess.run([
        "xvfb-run", "-a", "openscad",
        "--imgsize", imgsize,
        "--colorscheme", "Tomorrow",
        "--camera", cam,
        "--viewall", "--autocenter",
        "-o", out_png,
        scad_path,
    ], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"OpenSCAD failed for {out_png}: {r.stderr}")
    print("  Rendered:", out_png)


# ==================== 1. HERO 150MM (30 DEG DETENT, REMOVABLE END STOPS + FACE-DOWN INSERT) ====================
print("=== 1. RENDERING HERO 150MM ===")
P150 = Q.assembled(rail_span=150, pcb_w=50.0, tilt_deg=30.0, lever_angle_deg=0.0, include_board=True, include_end_stops=True)
render_scad(P150, os.path.join(RENDERS, "render_hero_150mm.png"), "0,0,35,66,0,26,320", "1800,1200")


# ==================== 2. MECHANISM DETAIL (LOCKED 0° + UNLOCKED 45° + RP-TRAIN-001 >=0.50MM MAP) ====================
print("=== 2. RENDERING MECHANISM DETAIL (LOCKED 0° vs UNLOCKED 45° + PCB CLEARANCE) ===")
det_cols = dict(COLS)
det_cols["tower_left"] = (0.35, 0.40, 0.48, 0.38)
det_cols["pawl_left"] = (1.00, 0.55, 0.05, 1.0)
det_cols["cam_lever_left"] = (0.95, 0.28, 0.08, 1.0)

for tag, lang in (("locked0", 0.0), ("unlocked45", 45.0)):
    P_d = Q.assembled(rail_span=100, pcb_w=50.0, tilt_deg=0.0, lever_angle_deg=lang, include_board=True, include_end_stops=True)
    sub = {k: P_d[k] for k in ("rail_body", "insert_body", "insert_logo", "end_stop_left",
                               "tower_left", "pawl_left", "cam_lever_left", "pivot_pin_left",
                               "jaw_left", "thumb_nut_left", "board")}
    render_scad(sub, os.path.join(TMP, f"mech_{tag}.png"), "-22,0,38,72,0,28,170", "900,900", colors_override=det_cols)

# Right panel: updated RP-TRAIN-001 clearance plot (>=0.50 mm nominal!)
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

fig, ax = plt.subplots(figsize=(7.5, 7.5), dpi=140)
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

ax.add_patch(patches.Rectangle((9.98, 43.09), 9.04, 7.40, facecolor="#b0b5be", edgecolor="#222", alpha=0.88, linewidth=1.1, zorder=4))
ax.text(14.5, 46.8, "J1 USB-C", ha="center", va="center", fontsize=7.5, color="#111", weight="bold", zorder=6)
ax.add_patch(patches.Rectangle((28.45, 40.05), 12.1, 5.1, facecolor="#9da3ad", edgecolor="#222", alpha=0.88, linewidth=1.1, zorder=4))
ax.text(34.5, 42.6, "J2 USB-C", ha="center", va="center", fontsize=7.5, color="#111", weight="bold", zorder=6)

# 24 mm V-groove jaws: 0.45 mm nominal overlap, Y = [13.0, 37.0]
ax.add_patch(patches.Rectangle((-6.55, 13.0), 7.0, 24.0, facecolor="#20242a", alpha=0.82, edgecolor="#ff6a1a", linewidth=1.8, zorder=5))
ax.add_patch(patches.Rectangle((49.55, 13.0), 7.0, 24.0, facecolor="#20242a", alpha=0.82, edgecolor="#ff6a1a", linewidth=1.8, zorder=5))
ax.text(-3.4, 25.0, "Left Jaw\n(0.45 mm nom)", ha="center", va="center", fontsize=7.5, color="#fff", weight="bold", rotation=90, zorder=7)
ax.text(53.4, 25.0, "Right Jaw\n(0.45 mm nom)", ha="center", va="center", fontsize=7.5, color="#fff", weight="bold", rotation=-90, zorder=7)

for lbl, xy, xyt in [
    ("TP12: +0.65 mm nom\n(+0.37 mm worst-case)", (1.6, 29.8), (6.5, 27.5)),
    ("J3 pad: +0.50 mm nom\n(+0.22 mm worst-case)", (1.8, 34.1), (6.5, 35.5)),
    ("TP29-32: +1.15 mm nom", (47.9, 27.3), (27.5, 24.5)),
    ("M2.5 holes: +8.73 mm", (3.0, 3.0), (10.0, 5.5)),
]:
    ax.annotate(lbl, xy=xy, xytext=xyt, fontsize=7.8, weight="bold", color="#111",
                bbox=dict(boxstyle="round,pad=0.25", fc="#fff9e6", ec="#ff6a1a", lw=1.0),
                arrowprops=dict(arrowstyle="->", color="#ff6a1a", lw=1.3), zorder=9)

ax.set_xlim(-8.5, 58.5)
ax.set_ylim(54.0, -4.0)
ax.set_xlabel("RP-TRAIN-001 X (mm)")
ax.set_ylabel("RP-TRAIN-001 Y (mm)")
ax.set_title("Round 3 Clearance: 0.95 mm V-Groove (0.45 mm Nom)\n>= 0.50 mm Nominal to Every Pad & Test Point", fontsize=10.0, weight="bold")
ax.grid(True, linestyle=":", alpha=0.4)
det_2d_png = os.path.join(TMP, "mech_2d.png")
fig.tight_layout()
fig.savefig(det_2d_png, dpi=140)
plt.close(fig)

im_l = Image.open(os.path.join(TMP, "mech_locked0.png")).convert("RGB")
im_u = Image.open(os.path.join(TMP, "mech_unlocked45.png")).convert("RGB")
im_2 = Image.open(det_2d_png).convert("RGB")
th = 900
im_l = im_l.resize((int(im_l.width * th / im_l.height), th), Image.LANCZOS)
im_u = im_u.resize((int(im_u.width * th / im_u.height), th), Image.LANCZOS)
im_2 = im_2.resize((int(im_2.width * th / im_2.height), th), Image.LANCZOS)
combo = Image.new("RGB", (im_l.width + im_u.width + im_2.width, th), (255, 255, 255))
combo.paste(im_l, (0, 0))
combo.paste(im_u, (im_l.width, 0))
combo.paste(im_2, (im_l.width + im_u.width, 0))
combo.save(os.path.join(RENDERS, "render_mechanism_detail.png"))
print("  Rendered:", os.path.join(RENDERS, "render_mechanism_detail.png"))


# ==================== 3. SINGLE-PLATE P1S 150MM BUILD LAYOUT (ACTUAL 3MF TRANSFORMS) ====================
def render_plate_3mf(plate_3mf_path, out_png, cam="128,128,0,18,0,0,520"):
    lines = [
        'color([0.14, 0.15, 0.17]) translate([0, 0, -1.6]) cube([256, 256, 1.5]);',
        'color([0.28, 0.30, 0.34]) for (i=[0:32:256]) { translate([i-0.3, 0, -0.08]) cube([0.6, 256, 0.08]); translate([0, i-0.3, -0.08]) cube([256, 0.6, 0.08]); }',
    ]
    EXT_COLS = {1: (0.20, 0.22, 0.26), 2: (0.97, 0.98, 0.99), 3: (1.00, 0.42, 0.10)}
    with zipfile.ZipFile(plate_3mf_path) as zf:
        ms = ET.fromstring(zf.read("Metadata/model_settings.config"))
        obj_ext, part_ext = {}, {}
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
        ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02",
              "p": "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"}
        root = ET.fromstring(zf.read("3D/3dmodel.model"))
        res_objs = {o.get("id"): o for o in root.findall(".//m:resources/m:object", ns)}
        def pmat(tstr):
            v = [float(x) for x in tstr.split()]
            return np.array([[v[0],v[3],v[6],v[9]],[v[1],v[4],v[7],v[10]],[v[2],v[5],v[8],v[11]],[0,0,0,1]])
        mi = 0
        stem = os.path.splitext(os.path.basename(out_png))[0]
        for item in root.findall(".//m:build/m:item", ns):
            oid = item.get("objectid")
            M_item = pmat(item.get("transform", "1 0 0 0 1 0 0 0 1 0 0 0"))
            oel = res_objs[oid]
            comps = oel.findall(".//m:components/m:component", ns) or [None]
            for comp in comps:
                if comp is not None:
                    cpath = comp.get("{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path", "").lstrip("/")
                    cid = comp.get("objectid")
                    M = M_item @ pmat(comp.get("transform", "1 0 0 0 1 0 0 0 1 0 0 0"))
                    sub_root = ET.fromstring(zf.read(cpath)) if cpath else root
                    sub_obj = sub_root.find(f".//m:object[@id='{cid}']", ns)
                    ext = part_ext.get((oid, cid), obj_ext.get(oid, 1))
                else:
                    M, sub_obj, ext = M_item, oel, obj_ext.get(oid, 1)
                verts = np.array([[float(v.get("x")), float(v.get("y")), float(v.get("z"))] for v in sub_obj.findall(".//m:vertices/m:vertex", ns)])
                tris = np.array([[int(t.get("v1")), int(t.get("v2")), int(t.get("v3"))] for t in sub_obj.findall(".//m:triangles/m:triangle", ns)])
                tm = trimesh.Trimesh(vertices=verts, faces=tris, process=False)
                tm.apply_transform(M)
                stl_p = os.path.join(TMP, f"{stem}_m{mi}.stl")
                tm.export(stl_p)
                mi += 1
                c = EXT_COLS.get(ext, (0.5, 0.5, 0.5))
                lines.append(f'color([{c[0]},{c[1]},{c[2]}]) import("{stl_p}");')
    scad_p = os.path.join(TMP, f"{stem}.scad")
    open(scad_p, "w").write("\n".join(lines) + "\n")
    subprocess.run([
        "xvfb-run", "-a", "openscad", "--imgsize", "1500,1500", "--colorscheme", "Tomorrow",
        "--camera", cam, "--viewall", "--autocenter", "-o", out_png, scad_p,
    ], check=True)
    print("  Rendered:", out_png)

print("=== 3. RENDERING SINGLE-PLATE P1S 150MM LAYOUT ===")
render_plate_3mf(os.path.join(HERE, "3mf", "plates", "plate_150mm_kit.3mf"), os.path.join(RENDERS, "render_plate_150mm.png"))

print("=== 4. RENDERING FIT-TEST COUPON (SINGLE-COLOR PLATE + SADDLE CAM-BAY BRIDGE) ===")
from PIL import ImageDraw, ImageFont
coupon_plate_png = os.path.join(TMP, "coupon_plate.png")
render_plate_3mf(os.path.join(HERE, "3mf", "plates", "plate_fit_test_coupon.3mf"), coupon_plate_png, "128,128,0,48,0,28,360")

# Saddle in assembly orientation, viewed along the rail axis so the cam/pawl bay opening and the
# continuous bridge above the bay roof (Z = 49 -> 55 mm) are clearly visible.
saddle = Q.make_fit_test_saddle()
saddle_png = os.path.join(TMP, "coupon_saddle_bridge.png")
render_scad({"fit_test_saddle": saddle}, saddle_png, "9,0,34,80,0,90,150", "1000,1000",
            colors_override={"fit_test_saddle": (0.20, 0.22, 0.26, 1.0)})

def _font(sz, bold=False):
    for fp in (["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if bold else []) + ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(fp):
            return ImageFont.truetype(fp, sz)
    return ImageFont.load_default()

TH = 1000
im_p = Image.open(coupon_plate_png).convert("RGB")
im_p = im_p.resize((int(im_p.width * TH / im_p.height), TH), Image.LANCZOS)
im_s = Image.open(saddle_png).convert("RGB").resize((TH, TH), Image.LANCZOS)
HDR = 70
combo = Image.new("RGB", (im_p.width + TH, TH + HDR), (255, 255, 255))
combo.paste(im_p, (0, HDR))
combo.paste(im_s, (im_p.width, HDR))
dr = ImageDraw.Draw(combo)
dr.text((20, 18), "Coupon plate: single-color Charcoal PETG, 0 AMS swaps", fill=(20, 22, 26), font=_font(26, True))
dr.text((im_p.width + 20, 18), "fit_test_saddle: 6.0 mm bridge above cam-bay roof", fill=(20, 22, 26), font=_font(26, True))

# Annotate bridge: map design coordinates (Y horizontal, Z vertical) to pixels using the rendered silhouette.
g = np.asarray(im_s.convert("L")).astype(int)
bg = g[5, 5]
mask = np.abs(g - bg) > 12
ys, xs = np.nonzero(mask)
# silhouette extents in design coords: Y = -21..21 (42 mm), Z = 12.3..55.0 (42.7 mm)
px_per_mm = (xs.max() - xs.min()) / 42.0
cx = 0.5 * (xs.min() + xs.max())
top_px = ys.min()  # Z = 55.0
def to_px(y_mm, z_mm):
    return im_p.width + cx + y_mm * px_per_mm, HDR + top_px + (55.0 - z_mm) * px_per_mm
x_r = 13.0
x1, y_top = to_px(x_r, 55.0)
_, y_roof = to_px(x_r, 49.0)
col = (255, 106, 26)
dr.line([(x1, y_top), (x1, y_roof)], fill=col, width=5)
for yy in (y_top, y_roof):
    dr.line([(x1 - 14, yy), (x1 + 14, yy)], fill=col, width=5)
lbl = "6.0 mm\nbridge"
dr.multiline_text((x1 + 18, 0.5 * (y_top + y_roof) - 28), lbl, fill=(200, 70, 10), font=_font(26, True), spacing=4)
xb, yb = to_px(0.0, 40.0)
dr.text((xb - 70, yb), "cam / pawl bay", fill=(60, 64, 72), font=_font(26, True))
combo.save(os.path.join(RENDERS, "render_fit_test_coupon.png"))
print("  Rendered:", os.path.join(RENDERS, "render_fit_test_coupon.png"))

# ==================== 5. RAIL VARIANTS + EXPLODED END STOP & BRANDING INSERT ====================
print("=== 5. RENDERING RAIL VARIANTS (100/150/200 MM + REMOVABLE END STOP & FACE-DOWN INSERT) ===")
var_parts, var_cols = {}, {}
es = Q.make_end_stop()
for span, yoff in ((100, -115.0), (150, 0.0), (200, 115.0)):
    ov = Q.rail_specs(span)["overall_mm"]
    r = Q.make_rail(span)
    ib_p, il_p = Q.make_branding_insert(span)
    ib = Q.orient_insert_for_assembly(ib_p)
    il = Q.orient_insert_for_assembly(il_p)
    # On 100mm rail, explode left end stop (-16 mm) and branding insert (-14 mm in Y) to clearly show removable design!
    ins_dy = -14.0 if span == 100 else 0.0
    es_dx  = -16.0 if span == 100 else 0.0
    var_parts[f"r{span}"] = r.translate((0, yoff, 0))
    var_parts[f"ib{span}"] = ib.translate((0, yoff + ins_dy, 0))
    var_parts[f"il{span}"] = il.translate((0, yoff + ins_dy, 0))
    var_parts[f"esl{span}"] = es.translate((-ov / 2.0 + es_dx, yoff, 0))
    var_parts[f"esr{span}"] = es.translate((-ov / 2.0, 0, 0)).rotate((0,0,0),(0,0,1),180.0).translate((0, yoff, 0))
    var_cols[f"r{span}"] = (0.18, 0.20, 0.23, 1.0)
    var_cols[f"ib{span}"] = (0.15, 0.17, 0.20, 1.0)
    var_cols[f"il{span}"] = (0.97, 0.98, 0.99, 1.0)
    var_cols[f"esl{span}"] = (0.30, 0.34, 0.40, 1.0)
    var_cols[f"esr{span}"] = (0.30, 0.34, 0.40, 1.0)

render_scad(var_parts, os.path.join(RENDERS, "render_rail_variants.png"), "0,0,10,58,0,18,480", "1800,1200", colors_override=var_cols)
print("ALL 5 ROUND 3 RENDERS COMPLETE.")
