"""Generate high-resolution renders for Concept B fixture in ./renders/."""
import json
import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
import fixture_B as F
import assembly as A

HERE = os.path.dirname(os.path.abspath(__file__))
RENDERS = os.path.join(HERE, "..", "renders")
TMP = "/tmp/concept_b_renders"
os.makedirs(RENDERS, exist_ok=True)
os.makedirs(TMP, exist_ok=True)

COLS = {
    "base": (0.20, 0.22, 0.26),
    "turntable": (0.34, 0.38, 0.44),
    "upright_left": (0.34, 0.38, 0.44),
    "upright_right": (0.34, 0.38, 0.44),
    "clamp": (0.93, 0.50, 0.12),
    "jaw_left": (0.16, 0.18, 0.20),
    "jaw_right": (0.16, 0.18, 0.20),
    "knob_lock_left": (0.85, 0.22, 0.18),
    "knob_lock_right": (0.85, 0.22, 0.18),
    "knob_hd_left": (0.85, 0.22, 0.18),
    "knob_hd_right": (0.85, 0.22, 0.18),
    "ring": (0.68, 0.72, 0.76),
    "board": (0.38, 0.15, 0.56),   # OSH Park purple!
}


def render_scad(parts_dict, out_png, cam, imgsize="1600,1200"):
    scad_path = os.path.join(TMP, os.path.basename(out_png) + ".scad")
    lines = []
    for n, s in parts_dict.items():
        stl = os.path.join(TMP, f"{os.path.basename(out_png)}_{n}.stl")
        cq.exporters.export(s, stl, tolerance=0.06)
        c = COLS.get(n, (0.5, 0.5, 0.5))
        lines.append(f'color([{c[0]},{c[1]},{c[2]}]) import("{stl}");')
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


print("=== 1. RENDERING 3D VIEWS WITH OPENSCAD ===")
# Camera format: tx,ty,tz,rx,ry,rz,dist (with --viewall --autocenter, only rx,ry,rz matter)
render_scad(A.assembled(0.0, stencil=False), os.path.join(RENDERS, "assembled_0deg.png"), "0,0,40,62,0,38,320")
render_scad(A.assembled(35.0, stencil=False), os.path.join(RENDERS, "assembled_35deg.png"), "0,0,45,62,0,38,320")
render_scad(A.assembled(75.0, stencil=False), os.path.join(RENDERS, "assembled_75deg.png"), "0,0,55,66,0,52,330")
render_scad(A.assembled(0.0, stencil=True), os.path.join(RENDERS, "stencil_mode.png"), "0,0,40,56,0,35,310")

# Exploded view: separate along Z and X
P_exp = A.assembled(0.0, stencil=False)
exp_offsets = {
    "base": (0, 0, -25),
    "turntable": (0, 0, 0),
    "upright_left": (-22, 0, 22),
    "upright_right": (22, 0, 22),
    "clamp": (0, 0, 48),
    "board": (0, 0, 74),
    "jaw_left": (-28, 0, 62),
    "jaw_right": (28, 0, 62),
    "knob_lock_left": (-28, 0, 82),
    "knob_lock_right": (28, 0, 82),
    "knob_hd_left": (-28, 0, 96),
    "knob_hd_right": (28, 0, 96),
}
P_exp_out = {n: s.translate(exp_offsets[n]) for n, s in P_exp.items()}
# Add stencil ring floating above board in exploded view
px, py, pz = F.PIVOT_LOCAL
ring_exp = F.make_stencil_ring().translate((-px, -py, -pz)).translate((0, A.PIVOT_Y, A.PIVOT_Z + 102))
P_exp_out["ring"] = ring_exp
render_scad(P_exp_out, os.path.join(RENDERS, "exploded.png"), "0,0,60,64,0,38,440")

print("=== 2. RENDERING TOP-DOWN JAW CLEARANCE DIAGRAM ===")
# Load PCB pads dumped by system python3
pads = json.load(open(os.path.join(TMP, "pcb_pads.json")))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

fig, ax = plt.subplots(figsize=(10, 10), dpi=180)
ax.set_aspect("equal")
ax.set_facecolor("#f7f8fa")

# Board outline (50x50 with 1mm corner chamfers, KiCad coords y down)
c = 1.0
poly = [(c, 0), (50-c, 0), (50, c), (50, 50-c), (50-c, 50), (c, 50), (0, 50-c), (0, c)]
ax.add_patch(patches.Polygon(poly, closed=True, facecolor="#4c2370", edgecolor="#e0c040", linewidth=2.0, zorder=1))

# Draw all PCB pads
for p in pads:
    x0, y0, x1, y1, ref, num = p["x0"], p["y0"], p["x1"], p["y1"], p["ref"], p["num"]
    if ref.startswith("H"):
        cx, cy = 0.5*(x0+x1), 0.5*(y0+y1)
        ax.add_patch(patches.Circle((cx, cy), 1.35, facecolor="#f7f8fa", edgecolor="#cccccc", linewidth=1.0, zorder=2))
    else:
        col = "#f4c430" if ref.startswith("TP") else "#d4af37"
        ax.add_patch(patches.Rectangle((x0, y0), x1-x0, y1-y0, facecolor=col, edgecolor="#7a5c00", linewidth=0.4, zorder=3))

# J1 overhang outline
ax.add_patch(patches.Rectangle((9.98, 43.09), 19.02-9.98, 50.49-43.09, facecolor="#b0b5be", edgecolor="#333333", alpha=0.85, linewidth=1.2, zorder=4))
ax.text(14.5, 47.0, "J1 USB-C\n(+0.49 mm)", ha="center", va="center", fontsize=7.5, color="#111", weight="bold", zorder=6)

# J2 outline
ax.add_patch(patches.Rectangle((28.45, 40.05), 40.55-28.45, 45.15-40.05, facecolor="#9da3ad", edgecolor="#222", alpha=0.85, linewidth=1.2, zorder=4))
ax.text(34.5, 42.6, "J2 USB-C", ha="center", va="center", fontsize=7.5, color="#111", weight="bold", zorder=6)

# Draw Jaw risers & lips (semi-transparent dark charcoal)
jaw_color = "#22262c"
# Left & right risers
ax.add_patch(patches.Rectangle((-8.55, 2.25), 5.0, 45.5, facecolor=jaw_color, alpha=0.85, edgecolor="#111", linewidth=1.0, zorder=5))
ax.add_patch(patches.Rectangle((53.55, 2.25), 5.0, 45.5, facecolor=jaw_color, alpha=0.85, edgecolor="#111", linewidth=1.0, zorder=5))

lips = [
    ("Left short lip", -3.55, 2.5, 5.6, 9.6),
    ("Left long lip\n(M3 hold-down)", -3.55, 4.7, 36.4, 45.4),
    ("Right short lip", 47.5, 53.55, 5.6, 10.0),
    ("Right long lip\n(M3 hold-down)", 45.3, 53.55, 35.0, 44.4),
]
for label, x0, x1, y0, y1 in lips:
    ax.add_patch(patches.Rectangle((x0, y0), x1-x0, y1-y0, facecolor="#1a1d22", alpha=0.78, edgecolor="#ff8822", linewidth=1.6, zorder=6))

# M3 hold-down screws (Ø3.0 mm at |X|=25.2 -> x_k = -0.2 left, 50.2 right)
for xk, yk in [(-0.2, 40.9), (50.2, 39.7)]:
    ax.add_patch(patches.Circle((xk, yk), 1.5, facecolor="#e63946", edgecolor="#ffffff", linewidth=1.2, zorder=8))
    ax.add_patch(patches.Circle((xk, yk), 5.2, facecolor="none", edgecolor="#e63946", linestyle="--", linewidth=1.0, zorder=7))

# Clearance annotations
ann = [
    ("TP1: 1.10 mm clear", (2.4, 10.7), (-8.0, 13.0)),
    ("TP10: 1.10 mm clear", (47.4, 11.1), (51.0, 13.5)),
    ("TP38: 1.05 mm clear", (5.75, 38.0), (8.5, 31.0)),
    ("TP73: 2.05 mm clear", (43.25, 37.0), (35.5, 31.0)),
    ("M3 hold-down\n(captive nut)", (-0.2, 40.9), (-9.0, 48.0)),
    ("M3 hold-down\n(captive nut)", (50.2, 39.7), (51.5, 47.5)),
    ("J1 front edge\n100% open", (14.5, 50.5), (14.5, 55.0)),
]
for txt, xy, xytext in ann:
    ax.annotate(txt, xy=xy, xytext=xytext, fontsize=8.5, weight="bold", color="#111111",
                bbox=dict(boxstyle="round,pad=0.3", fc="#fffbe6", ec="#cc8800", lw=1.0),
                arrowprops=dict(arrowstyle="->", color="#cc4400", lw=1.3), zorder=10)

ax.set_xlim(-11, 61)
ax.set_ylim(58, -4)   # KiCad Y down
ax.set_xlabel("KiCad X (mm)", fontsize=10, weight="bold")
ax.set_ylabel("KiCad Y (mm, top=0, J1 edge=50)", fontsize=10, weight="bold")
ax.set_title("RP-TRAIN-001 Concept B — Jaw Lip & M3 Hold-Down Clearance to PCB Pads\n(All copper pads ≥ 1.05 mm clear; J1 front mating edge fully open)", fontsize=11, weight="bold", pad=12)
ax.grid(True, linestyle=":", alpha=0.45)
plt.tight_layout()
out_top = os.path.join(RENDERS, "jaw_clearance_top.png")
plt.savefig(out_top, dpi=180)
print("  Rendered:", out_top)
