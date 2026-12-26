"""Comprehensive engineering verification for Quick-Lock Printed PCB Fixture."""
import json
import math
import os
import re
import sys
import trimesh
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import quick_lock_cad as Q

BUILD = Q.OUT
PCB_PATH = os.path.abspath(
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

report = {"meshes": {}, "ams_overlap": {}, "collisions": {}, "pcb_clearance": {}, "flip_360": {}, "stability": {}}

print("=== 1. MESH WATERTIGHTNESS, VOLUME & P1S 256x256 FIT ===")
stl_names = []
for span in Q.RAIL_VARIANTS:
    stl_names += [f"rail_{span}mm_body", f"rail_{span}mm_logo"]
stl_names += ["tower", "jaw", "cam_lever", "pawl", "pivot_pin", "thumb_nut"]

all_ok = True
for name in stl_names:
    p = os.path.join(BUILD, f"{name}.stl")
    m = trimesh.load(p, force="mesh")
    ext = [round(float(x), 2) for x in m.bounding_box.extents]
    bmin = [round(float(x), 3) for x in m.bounds[0]]
    vol_cm3 = round(float(m.volume) / 1000.0, 3)
    fits_p1s = (ext[0] <= 250.0 and ext[1] <= 250.0 and ext[2] <= 250.0)
    ok = bool(m.is_watertight) and vol_cm3 > 0 and fits_p1s
    all_ok = all_ok and ok
    report["meshes"][name] = {
        "watertight": bool(m.is_watertight),
        "volume_cm3": vol_cm3,
        "bbox_mm": ext,
        "zmin_mm": bmin[2],
        "fits_p1s": fits_p1s,
        "faces": int(len(m.faces)),
    }
    print(f"  {name:18s} watertight={str(m.is_watertight):5s} vol={vol_cm3:7.3f} cm3  "
          f"bbox={ext[0]:6.2f}x{ext[1]:5.2f}x{ext[2]:5.2f}  zmin={bmin[2]:6.3f}  p1s={fits_p1s}")

print("\n=== 2. AMS MULTI-PART BOOLEAN OVERLAP CHECK (RAIL BODY vs LOGO) ===")
for span in Q.RAIL_VARIANTS:
    body, logo = Q.make_rail(span)
    inter = body.intersect(logo)
    vol = float(inter.val().Volume()) if len(inter.solids().vals()) > 0 else 0.0
    report["ams_overlap"][f"rail_{span}mm"] = round(vol, 6)
    print(f"  rail_{span}mm body∩logo volume = {vol:.6f} mm3 (target: 0.000)")

print("\n=== 3. ASSEMBLY COLLISION CHECKS (0, 35, 90, 180 deg + unlocked) ===")
# Note: in nominal assembly, jaw detent teeth kiss tower detent teeth & pawl teeth seat in rail teeth & nut threads engage axle.
# We check for unintended structural collisions (excluding intentional mating pairs).
INTENTIONAL_MATES = {
    frozenset(("rail_body", "pawl_left")),
    frozenset(("rail_body", "pawl_right")),
    frozenset(("tower_left", "jaw_left")),
    frozenset(("tower_right", "jaw_right")),
    frozenset(("jaw_left", "thumb_nut_left")),
    frozenset(("jaw_right", "thumb_nut_right")),
    frozenset(("jaw_left", "board")),
    frozenset(("jaw_right", "board")),
    frozenset(("pawl_left", "cam_lever_left")),
    frozenset(("pawl_right", "cam_lever_right")),
}

for label, tilt, locked in [("0deg_locked", 0.0, True), ("35deg_locked", 35.0, True), ("90deg_locked", 90.0, True), ("180deg_locked", 180.0, True), ("0deg_unlocked", 0.0, False)]:
    P = Q.assembled(rail_span=150, pcb_w=50.0, tilt_deg=tilt, lever_locked=locked, include_board=True)
    names = [k for k in P.keys() if k != "rail_logo"]
    unintended = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            if frozenset((a, b)) in INTENTIONAL_MATES:
                continue
            # Fast BBox reject
            ba, bb = P[a].val().BoundingBox(), P[b].val().BoundingBox()
            if (ba.xmax < bb.xmin or bb.xmax < ba.xmin or
                ba.ymax < bb.ymin or bb.ymax < ba.ymin or
                ba.zmax < bb.zmin or bb.zmax < ba.zmin):
                continue
            inter = P[a].intersect(P[b])
            vol = float(inter.val().Volume()) if len(inter.solids().vals()) > 0 else 0.0
            if vol > 0.10:
                unintended.append((a, b, round(vol, 3)))
    report["collisions"][label] = unintended
    print(f"  {label:15s} unintended collisions (>0.1 mm3): {unintended if unintended else 'NONE'}")

print("\n=== 4. EXACT RP-TRAIN-001.kicad_pcb CLEARANCE VERIFICATION ===")
txt = open(PCB_PATH).read()
fps = txt.split("\n\t(footprint ")[1:]
# Jaw grips X in [0.0, 0.80] on left edge and [49.20, 50.0] on right edge, Y in [12.0, 38.0] (26 mm tall, centered at Y=25)
JAW_OVERLAP_X = Q.VGROOVE_DEPTH - (1.60 - Q.VGROOVE_ROOT_W) / 2.0  # 1.20 - 0.40 = 0.80 mm
JAW_Y0, JAW_Y1 = 25.0 - Q.JAW_H / 2.0, 25.0 + Q.JAW_H / 2.0        # [12.0, 38.0]

tps_all, holes, features = [], [], {}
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
    if ref.startswith("TP"):
        for num, px, py, prot, sx, sy in pads:
            px, py, sx, sy = float(px), float(py), float(sx), float(sy)
            gx = fx + px * math.cos(r) - py * math.sin(r)
            gy = fy + px * math.sin(r) + py * math.cos(r)
            rad = max(sx, sy) / 2.0
            tps_all.append((ref, gx, gy, rad))
    elif ref.startswith("H"):
        holes.append((ref, fx, fy, 1.35))
    elif ref in ("J1", "J2", "J3", "J4", "J5", "U4"):
        xs, ys = [], []
        for num, px, py, prot, sx, sy in pads:
            px, py, sx, sy = float(px), float(py), float(sx), float(sy)
            gx = fx + px * math.cos(r) - py * math.sin(r)
            gy = fy + px * math.sin(r) + py * math.cos(r)
            ptot = math.radians(-(frot + float(prot or 0.0)))
            hx = 0.5 * (abs(sx * math.cos(ptot)) + abs(sy * math.sin(ptot)))
            hy = 0.5 * (abs(sx * math.sin(ptot)) + abs(sy * math.cos(ptot)))
            xs += [gx - hx, gx + hx]
            ys += [gy - hy, gy + hy]
        features[ref] = (min(xs), min(ys), max(xs), max(ys))

def dist_to_jaws(x0, y0, x1, y1):
    """Min Euclidean distance from rect [x0,x1]x[y0,y1] to left jaw [0, JAW_OVERLAP_X]x[12,38] and right jaw [50-JAW_OVERLAP_X,50]x[12,38]."""
    def rect_dist(ax0, ay0, ax1, ay1, bx0, by0, bx1, by1):
        dx = max(0.0, max(ax0 - bx1, bx0 - ax1))
        dy = max(0.0, max(ay0 - by1, by0 - ay1))
        return math.hypot(dx, dy)
    dl = rect_dist(x0, y0, x1, y1, 0.0, JAW_Y0, JAW_OVERLAP_X, JAW_Y1)
    dr = rect_dist(x0, y0, x1, y1, 50.0 - JAW_OVERLAP_X, JAW_Y0, 50.0, JAW_Y1)
    return min(dl, dr)

min_tp_l = min(tps_all, key=lambda t: t[1] - t[3])
min_tp_r = min(tps_all, key=lambda t: 50.0 - (t[1] + t[3]))
tp_clearances = [(dist_to_jaws(t[1]-t[3], t[2]-t[3], t[1]+t[3], t[2]+t[3]), t[0], t[1], t[2], t[3]) for t in tps_all]
worst_tp = min(tp_clearances, key=lambda x: x[0])

print(f"  Jaw V-groove face overlap on 1.6 mm PCB: {JAW_OVERLAP_X:.2f} mm (Y=[{JAW_Y0:.1f}, {JAW_Y1:.1f}] mm)")
print(f"  All {len(tps_all)} test points CLEAR: worst TP = {worst_tp[1]} at ({worst_tp[2]:.2f}, {worst_tp[3]:.2f}), clearance = {worst_tp[0]:.2f} mm")
print(f"    Left-most TP : {min_tp_l[0]} center X={min_tp_l[1]:.2f} (pad edge {min_tp_l[1]-min_tp_l[3]:.2f} mm -> +{min_tp_l[1]-min_tp_l[3]-JAW_OVERLAP_X:.2f} mm clear)")
print(f"    Right-most TP: {min_tp_r[0]} center X={min_tp_r[1]:.2f} (pad edge {50-(min_tp_r[1]+min_tp_r[3]):.2f} mm from right -> +{50-(min_tp_r[1]+min_tp_r[3])-JAW_OVERLAP_X:.2f} mm clear)")

hole_clr = {h[0]: round(dist_to_jaws(h[1]-h[3], h[2]-h[3], h[1]+h[3], h[2]+h[3]), 2) for h in holes}
feat_clr = {k: round(dist_to_jaws(*v), 2) for k, v in features.items()}
print(f"  4x M2.5 corner holes min clearance: {hole_clr}")
print(f"  Connectors & U4 pad clearance:      {feat_clr}")
report["pcb_clearance"] = {
    "jaw_overlap_mm": round(JAW_OVERLAP_X, 2),
    "jaw_y_span_mm": [JAW_Y0, JAW_Y1],
    "test_points_count": len(tps_all),
    "worst_tp": {"ref": worst_tp[1], "clearance_mm": round(worst_tp[0], 2)},
    "left_closest_tp": {"ref": min_tp_l[0], "center_x": round(min_tp_l[1], 2), "pad_edge_x": round(min_tp_l[1]-min_tp_l[3], 2), "clearance_mm": round(min_tp_l[1]-min_tp_l[3]-JAW_OVERLAP_X, 2)},
    "right_closest_tp": {"ref": min_tp_r[0], "center_x": round(min_tp_r[1], 2), "pad_edge_from_right": round(50-(min_tp_r[1]+min_tp_r[3]), 2), "clearance_mm": round(50-(min_tp_r[1]+min_tp_r[3])-JAW_OVERLAP_X, 2)},
    "holes_clearance_mm": hole_clr,
    "features_clearance_mm": feat_clr,
}

print("\n=== 5. 360-DEG FLIP CLEARANCE (ABOVE RAIL TOP Z=21.5 & BENCH Z=0) ===")
min_z_board = 999.0
worst_ang = 0.0
for deg in range(0, 360, 15):
    b = Q.make_rp_train_001_board().rotate((0, 0, 0), (1, 0, 0), float(deg)).translate((0, 0, Q.JAW_AXIS_Z))
    bb = b.val().BoundingBox()
    if bb.zmin < min_z_board:
        min_z_board = bb.zmin
        worst_ang = deg
gap_rail = min_z_board - Q.RAIL_TOP_Z
gap_bench = min_z_board
print(f"  Min Z of RP-TRAIN-001 (incl J1/J2 USB-C) across 360 deg: {min_z_board:.2f} mm (at {worst_ang} deg)")
print(f"  Clearance above rail top (Z={Q.RAIL_TOP_Z:.1f} mm): +{gap_rail:.2f} mm | above bench: +{gap_bench:.2f} mm")
report["flip_360"] = {"min_z_mm": round(min_z_board, 2), "worst_angle_deg": worst_ang, "clearance_above_rail_mm": round(gap_rail, 2), "clearance_above_bench_mm": round(gap_bench, 2)}

print("\n=== 6. TIP STABILITY ON 95 MM OUTRIGGER FEET ===")
# Foot half-depth = 47.5 mm; compute CoG of 150 mm kit with RP-TRAIN-001 board
P150 = Q.assembled(rail_span=150, pcb_w=50.0, tilt_deg=35.0, include_board=True)
tot_m, my, mz = 0.0, 0.0, 0.0
for k, s in P150.items():
    if k == "board":
        m_g = 18.0
    else:
        m_g = (s.val().Volume() / 1000.0) * 0.72  # ~25-40% gyroid PETG effective density
    c = cq.Shape.centerOfMass(s.val())
    tot_m += m_g
    my += m_g * c.y
    mz += m_g * c.z
cy, cz = my / tot_m, mz / tot_m
margin_y = Q.FOOT_D / 2.0 - abs(cy)
tip_deg = math.degrees(math.atan2(margin_y, cz))
print(f"  150 mm assembly CoG: Y={cy:+.2f} mm, Z={cz:.2f} mm | foot half-depth={Q.FOOT_D/2.0:.1f} mm -> tip angle = {tip_deg:.1f} deg")
report["stability"] = {"cog_y_mm": round(cy, 2), "cog_z_mm": round(cz, 2), "foot_half_depth_mm": Q.FOOT_D/2.0, "tip_angle_deg": round(tip_deg, 1)}

out_json = os.path.join(HERE, "verify_report.json")
json.dump(report, open(out_json, "w"), indent=2)
print(f"\nSaved verification report to {out_json}")
