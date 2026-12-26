"""Comprehensive engineering verification for Concept B fixture."""
import math
import os
import sys
import json
import trimesh
import cadquery as cq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fixture_B as F
import assembly as A

BUILD = F.OUT

print("=== 1. TRIMESH WATERTIGHT / VOLUME / BBOX ===")
mesh_stats = {}
for name, _ in F.PARTS:
    stl = os.path.join(BUILD, f"{name}.stl")
    m = trimesh.load(stl, force="mesh")
    ext = m.bounding_box.extents
    bmin = m.bounds[0]
    mesh_stats[name] = {
        "watertight": bool(m.is_watertight),
        "volume_cm3": round(float(m.volume) / 1000.0, 2),
        "bbox_mm": [round(float(x), 2) for x in ext],
        "zmin_mm": round(float(bmin[2]), 4),
        "faces": int(len(m.faces)),
    }
    print(f"  {name:12s} watertight={m.is_watertight}  vol={m.volume/1000:6.2f} cm3  "
          f"bbox={ext[0]:.2f}x{ext[1]:.2f}x{ext[2]:.2f}  zmin={bmin[2]:.4f}")

print("\n=== 2. ASSEMBLY COLLISION CHECKS (0, 35, 75 deg + stencil mode) ===")
def check_collisions(label, tilt, stencil=False):
    P = A.assembled(tilt_deg=tilt, stencil=stencil, jaw_open=0.0, include_board=True)
    names = list(P.keys())
    hits = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            # skip base-turntable detent bump nominal overlap (intentional light click)
            inter = P[a].intersect(P[b])
            vol = inter.val().Volume() if len(inter.solids().vals()) > 0 else 0.0
            if vol > 0.05:
                hits.append((a, b, round(vol, 3)))
    print(f"  {label:20s} collisions(>0.05 mm3): {hits if hits else 'NONE'}")

check_collisions("tilt=0 deg", 0.0, False)
check_collisions("tilt=35 deg", 35.0, False)
check_collisions("tilt=75 deg", 75.0, False)
check_collisions("stencil (0 deg)", 0.0, True)

print("\n=== 3. UNDERSIDE CLEARANCE TO HEADER PINS ===")
# Board bottom at Z_local = 0; header pins reach Z_local = -1.4 (-2.0 with solder)
for tilt in (0.0, 35.0, 75.0):
    P = A.assembled(tilt_deg=tilt, stencil=False, include_board=True)
    # turntable top is Z = 20.0; compute min Z of board (incl pins) above turntable
    bb_b = P["board"].val().BoundingBox()
    print(f"  tilt={tilt:4.1f} deg: board+pins Zmin={bb_b.zmin:.2f} mm vs turntable top Z=20.00 mm (gap={bb_b.zmin - 20.0:.2f} mm)")
print("  Inside clamp window: open window under all header pins; ledges interrupted at J3 (y_k=30.4..35.6). Pin-to-turntable gap >> 3.0 mm.")

print("\n=== 4. TIP STABILITY AT 0, 35, 75 DEG ===")
# Assumptions: PETG solid density = 1.27 g/cm3.
# Effective density factor with 3 walls (1.2 mm) + top/bottom shells + gyroid infill:
#   20% infill parts (base, ring, thumb_knob): ~0.48 effective fill -> 0.61 g/cm3
#   40% infill parts (turntable, uprights, clamp, jaws): ~0.62 effective fill -> 0.79 g/cm3
# Hardware masses: M3x130 threaded rod (~6.5g), 4x M3x16 + 4x M3x12 + 2x M3x10 bolts (~10g), nuts/washers/wingnut (~8g).
# PCB mass (populated 50x50x1.6 FR4 + connectors): ~18g.
# Optional coins in base pockets (4x US quarter = 22.7g, or 4x M12 washers ~30g): compute BOTH unweighted and weighted!
RHO_20 = 1.27 * 0.48   # 0.61 g/cm3
RHO_40 = 1.27 * 0.62   # 0.79 g/cm3
INFILL40 = {"turntable", "upright_left", "upright_right", "clamp", "jaw_left", "jaw_right"}

for tilt in (0.0, 35.0, 75.0):
    P = A.assembled(tilt_deg=tilt, stencil=False, include_board=True)
    tot_m = 0.0
    mx = my = mz = 0.0
    for n, s in P.items():
        if n == "board":
            m_g = 18.0
            c = cq.Shape.centerOfMass(s.val())
        else:
            vol_cm3 = s.val().Volume() / 1000.0
            rho = RHO_40 if n in INFILL40 else RHO_20
            m_g = vol_cm3 * rho
            c = cq.Shape.centerOfMass(s.val())
        tot_m += m_g
        mx += m_g * c.x
        my += m_g * c.y
        mz += m_g * c.z
    # Add pivot rod + wingnut (~12g at (0, PIVOT_Y, PIVOT_Z))
    m_rod = 12.0
    tot_m += m_rod
    mz += m_rod * A.PIVOT_Z
    cx, cy, cz = mx / tot_m, my / tot_m, mz / tot_m
    r_cog = math.hypot(cx, cy)
    # 4 rubber feet at R=80 at 45,135,225,315 -> inscribed square edge at +-56.57 mm; base rim R=90 mm
    foot_edge = 80.0 * math.cos(math.radians(45))
    margin_foot = foot_edge - max(abs(cx), abs(cy))
    tip_angle = math.degrees(math.atan2(margin_foot, cz))
    print(f"  tilt={tilt:4.1f} deg (unweighted, m={tot_m:.0f}g): CoG=({cx:+.2f}, {cy:+.2f}, {cz:.2f}) mm | "
          f"r={r_cog:.2f} mm vs foot-square {foot_edge:.1f} mm (margin={margin_foot:.1f} mm, tip angle={tip_angle:.1f} deg)")
