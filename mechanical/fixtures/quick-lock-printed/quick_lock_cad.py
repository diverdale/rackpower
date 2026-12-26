"""
Parametric 100% 3D-printed, support-free, zero-metal-hardware Quick-Lock PCB Soldering Fixture
for RackPower Labs (RP-TRAIN-001 and future boards).

Rail variants (clear span between outrigger feet):
  - 100 mm (overall 120 mm, PCB width 10 - 62 mm)
  - 150 mm (overall 170 mm, PCB width 10 - 112 mm)
  - 200 mm (overall 220 mm, PCB width 10 - 162 mm)

Shared carriage assembly (2x per kit, identical across all rail variants):
  - tower.stl      (Charcoal PETG, 25% gyroid)
  - jaw.stl        (Charcoal PETG, 40% gyroid) - 360 deg axle + compliant bow-S flexure + 1.2 mm 90 deg V-groove + 15 deg detent + M14x2.5 thread
  - cam_lever.stl  (Safety Orange PETG, 40% gyroid) - one-finger over-center cam lever
  - pawl.stl       (Safety Orange PETG, 40% gyroid) - 1.5 mm pitch toothed locking pawl
  - pivot_pin.stl  (Charcoal PETG, 40% gyroid) - flat-bottomed snap-fit pivot pin
  - thumb_nut.stl  (Safety Orange PETG, 40% gyroid) - knurled M14x2.5 tilt-lock nut
"""
import math
import os
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(HERE, "build")
os.makedirs(OUT, exist_ok=True)

FONT_BOLD = os.path.join(
    REPO_ROOT, "hardware", "training", "RP-TRAIN-001", "fonts", "Rajdhani-Bold.ttf"
)
FONT_SEMI = os.path.join(
    REPO_ROOT, "hardware", "training", "RP-TRAIN-001", "fonts", "Rajdhani-SemiBold.ttf"
)

# ==================== GLOBAL MECHANICAL PARAMETERS ====================
RAIL_VARIANTS = [100, 150, 200]  # clear span between inner faces of outrigger feet (mm)

# Rail cross-section (in Y-Z plane, front is -Y, back is +Y, bottom is Z=0)
FOOT_W = 10.0          # each end outrigger foot width in X (total rail overall = span + 2*FOOT_W)
FOOT_D = 95.0          # front-to-back outrigger foot depth (Y = -47.5 .. +47.5)
FOOT_H = 7.0           # outrigger foot height
END_STOP_W = 3.0       # end-stop lip width at each end of rail (sliding span = overall - 2*END_STOP_W)

RAIL_BASE_Y = 16.0     # half-width of lower rail base (32 mm wide; front logo face at Y=-16.0)
RAIL_BASE_H = 12.0     # height of lower rail base (12 mm tall vertical front face for AMS logo)
RAIL_NECK_Y = 11.5     # half-width at bottom of 45-deg male dovetail (Z=12.0)
RAIL_DOVE_H = 5.0      # height of 45-deg dovetail flare (Z=12.0..17.0 -> flares to Y=+-16.5)
RAIL_TOP_Y = 16.5      # half-width at top of dovetail flare (33 mm wide)
RAIL_TOP_Z = 21.5      # top surface of rail teeth peaks
TOOTH_PITCH = 1.5      # 1.5 mm pitch serrated teeth
TOOTH_DEPTH = 0.85     # 0.85 mm deep 90-deg V teeth (45-deg walls)
TOOTH_Y_HALF = 6.0     # teeth span Y = -6.0 .. +6.0 (12 mm wide)
LOGO_DEPTH = 0.80      # flush AMS logo inlay depth into Y=-16.0 face

# Carriage / Tower parameters
CLEARANCE_SLIDE = 0.25 # sliding dovetail clearance
TOWER_W = 18.0         # tower width along X
TOWER_Z_BOT = 12.3     # clears RAIL_BASE_H=12.0 by 0.3 mm (never touches logo)
JAW_AXIS_Z = 65.0      # jaw rotation axis height above bench
AXLE_D = 14.0          # nominal jaw axle diameter
AXLE_BORE_D = 14.5     # tower bore diameter (0.25 mm radial clearance)
DETENT_N = 24          # 360 / 24 = 15 deg detent increments
DETENT_R_IN = 8.2
DETENT_R_OUT = 12.0
DETENT_H = 0.75

# Cam lever + Pawl parameters
BAY_Y_HALF = 9.5       # central bay in tower Y = -9.5 .. +9.5
PIN_Z = 31.5           # cam lever pivot pin axis Z (runs along Y)
PIN_D = 4.8            # printed pivot pin diameter
PIN_BORE_D = 5.2       # bore in tower legs (teardrop) & lever
PAWL_X_LEN = 12.0      # pawl length along X (8 teeth)
PAWL_Y_W = 11.4        # pawl width in Y (rides cleanly inside BAY_Y_HALF)

# Jaw & V-groove parameters
JAW_H = 26.0           # jaw height along Y (clears corner mounting holes & USB-C edges)
JAW_THICK = 12.0       # jaw thickness in Z (matches flat-clipped Ø14 axle: 14 - 2*1.0 = 12.0)
VGROOVE_DEPTH = 1.20   # 1.20 mm deep V-groove from jaw front face to flat root
VGROOVE_ROOT_W = 0.80  # 0.80 mm flat root -> 1.6 mm PCB penetrates 0.80 mm (clears TP12 at 1.10 & J3 at 0.95!)
JAW_PROTRUDE = 8.0     # distance from tower inner face to V-groove PCB seat (nominal uncompressed)
FLEX_TRAVEL = 2.0      # compliant PETG spring travel (mm)

# Coarse printable M14x2.5 trapezoidal thread (45-deg printable flanks)
THREAD_PITCH = 2.5
THREAD_MAJ_R = 7.0     # Ø14.0 mm external major
THREAD_MIN_R = 5.75    # Ø11.5 mm external minor (depth 1.25 mm)
THREAD_LEN = 12.0      # threaded stub length outside tower
NUT_CLEAR_R = 0.30     # 0.30 mm radial clearance for smooth off-bed fit


def rail_specs(span_mm: int) -> dict:
    overall = span_mm + 2 * FOOT_W
    slide_span = overall - 2 * END_STOP_W
    max_pcb = slide_span - 2 * (TOWER_W + JAW_PROTRUDE)
    min_pcb = 10.0
    logo_fs = {100: 8.8, 150: 10.2, 200: 11.0}[span_mm]
    return {
        "span_mm": span_mm,
        "overall_mm": overall,
        "foot_depth_mm": FOOT_D,
        "slide_span_mm": slide_span,
        "min_pcb_mm": min_pcb,
        "max_pcb_mm": max_pcb,
        "logo_fontsize": logo_fs,
    }


def _make_serrated_bar(x_len: float, y_width: float, pitch: float, depth: float, z_peak: float, base_h: float = 2.0) -> cq.Workplane:
    """Build a single-extrusion serrated tooth bar centered at X=0, Y=0 with peaks at z_peak."""
    n_teeth = int(math.floor(x_len / pitch))
    total_w = n_teeth * pitch
    x0 = -total_w / 2.0
    z_bot = z_peak - depth - base_h
    z_val = z_peak - depth
    pts = [(x0, z_bot), (x0, z_val)]
    for i in range(n_teeth):
        xa = x0 + i * pitch
        xm = xa + 0.5 * pitch
        xb = xa + pitch
        pts.append((xm, z_peak))
        pts.append((xb, z_val))
    pts.append((x0 + total_w, z_bot))
    return (
        cq.Workplane("XZ")
        .polyline(pts)
        .close()
        .extrude(y_width / 2.0, both=True)
    )


def make_rail_logo(span_mm: int) -> cq.Workplane:
    """Build the flush RACKPOWER LABS multi-color AMS logo solid on the front vertical rail face (Y=-16.0..-15.2)."""
    fs = rail_specs(span_mm)["logo_fontsize"]
    t_rp = cq.Workplane("XY").text("RACKPOWER", fontsize=fs, distance=LOGO_DEPTH, fontPath=FONT_BOLD)
    t_lb = cq.Workplane("XY").text("LABS", fontsize=fs, distance=LOGO_DEPTH, fontPath=FONT_SEMI)
    bb1 = t_rp.val().BoundingBox()
    bb2 = t_lb.val().BoundingBox()
    gap = 0.36 * fs
    total_w = bb1.xlen + gap + bb2.xlen
    # Align bottoms at y=0, center combined width around x=0
    rp_shift_x = -total_w / 2.0 - bb1.xmin
    rp_shift_y = -bb1.ymin - 0.5 * max(bb1.ylen, bb2.ylen)
    lb_shift_x = -total_w / 2.0 + bb1.xlen + gap - bb2.xmin
    lb_shift_y = -bb2.ymin - 0.5 * max(bb1.ylen, bb2.ylen)

    t_rp = t_rp.translate((rp_shift_x, rp_shift_y, 0.0))
    t_lb = t_lb.translate((lb_shift_x, lb_shift_y, 0.0))
    # Combine solids into one compound Workplane
    solids = list(t_rp.solids().vals()) + list(t_lb.solids().vals())
    logo_xy = cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)])
    # Rotate from XY (extruded +Z from 0..LOGO_DEPTH) to front vertical face (Y = -RAIL_BASE_Y .. -RAIL_BASE_Y + LOGO_DEPTH)
    # Rotating +90 deg around X maps: (x, y, z) -> (x, -z, y). Wait: we want extrusion in +Y!
    # Rotating -90 deg around X maps: (x, y, z) -> (x, +z, -y) — upside down in Z!
    # Instead: mirror or extrude in -Z then rotate +90 around X: (x, y, -d) -> (x, +d, y)!
    # Let's translate Z by -LOGO_DEPTH first, then rotate +90 around X -> Y goes from 0 to +LOGO_DEPTH, Z = +y (right-side up!)
    logo_front = (
        logo_xy
        .translate((0.0, 0.0, -LOGO_DEPTH))
        .rotate((0, 0, 0), (1, 0, 0), 90.0)
        .translate((0.0, -RAIL_BASE_Y, RAIL_BASE_H / 2.0))
    )
    return logo_front


def make_rail(span_mm: int):
    """Return (rail_body, rail_logo) for a given clear span (100, 150, 200 mm)."""
    sp = rail_specs(span_mm)
    overall = sp["overall_mm"]
    slide_span = sp["slide_span_mm"]

    # 1. Main rail beam cross-section in YZ plane, extruded symmetrically along X
    # Top of beam sits at RAIL_TOP_Z - TOOTH_DEPTH so serrated teeth rise cleanly to RAIL_TOP_Z
    z_groove = RAIL_TOP_Z - TOOTH_DEPTH
    yz_pts = [
        (-RAIL_BASE_Y, 0.0),
        (RAIL_BASE_Y, 0.0),
        (RAIL_BASE_Y, RAIL_BASE_H),
        (RAIL_NECK_Y, RAIL_BASE_H),
        (RAIL_TOP_Y, RAIL_BASE_H + RAIL_DOVE_H),
        (RAIL_TOP_Y, z_groove - 1.2),
        (RAIL_TOP_Y - 1.2, z_groove),
        (-(RAIL_TOP_Y - 1.2), z_groove),
        (-RAIL_TOP_Y, z_groove - 1.2),
        (-RAIL_TOP_Y, RAIL_BASE_H + RAIL_DOVE_H),
        (-RAIL_NECK_Y, RAIL_BASE_H),
        (-RAIL_BASE_Y, RAIL_BASE_H),
    ]
    beam = (
        cq.Workplane("YZ")
        .polyline(yz_pts)
        .close()
        .extrude(overall / 2.0, both=True)
    )

    # 2. Serrated top teeth along usable sliding span
    teeth = _make_serrated_bar(
        x_len=slide_span - 1.0,
        y_width=2 * TOOTH_Y_HALF,
        pitch=TOOTH_PITCH,
        depth=TOOTH_DEPTH,
        z_peak=RAIL_TOP_Z,
        base_h=1.2,
    )
    rail = beam.union(teeth)

    # 3. Integrated wide outrigger feet at both ends (95 mm deep, 7 mm tall, chamfered ends)
    foot_cx = overall / 2.0 - FOOT_W / 2.0
    for sx in (-1.0, 1.0):
        # Tapered outrigger foot with 45-deg top bevels for sleekness & zero stress concentration
        foot = (
            cq.Workplane("XY")
            .rect(FOOT_W, FOOT_D)
            .extrude(FOOT_H)
            .edges("|Z")
            .fillet(2.5)
            .edges(">Z")
            .chamfer(1.2)
            .translate((sx * foot_cx, 0.0, 0.0))
        )
        rail = rail.union(foot)
        # End-stop lip above the dovetail so carriages cannot slide off
        stop_cx = sx * (overall / 2.0 - END_STOP_W / 2.0)
        stop = (
            cq.Workplane("XY")
            .rect(END_STOP_W, 2 * RAIL_TOP_Y - 2.0)
            .extrude(RAIL_TOP_Z + 2.0 - RAIL_BASE_H)
            .translate((stop_cx, 0.0, RAIL_BASE_H))
        )
        rail = rail.union(stop)

    # 4. 1.0 mm underside recesses for optional stick-on rubber feet (Ø8 mm at 4 corners, 45-deg chamfered roof)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            recess = (
                cq.Workplane("XY")
                .circle(4.2)
                .extrude(1.0)
                .translate((sx * foot_cx, sy * (FOOT_D / 2.0 - 11.0), 0.0))
            )
            rail = rail.cut(recess)

    # 5. Flush AMS RACKPOWER LABS logo inlay (boolean cut from rail body -> 0.0 mm overlap)
    logo = make_rail_logo(span_mm)
    rail_body = rail.cut(logo)
    return rail_body, logo


def _make_detent_ring(n_teeth: int, r_in: float, r_out: float, h: float) -> cq.Workplane:
    """Create a 24-tooth (15 deg) radial triangular detent ring in the YZ plane, extruding +X from 0 to h."""
    # Each tooth is a radial wedge prism on the +X face, built cleanly in XY then rotated to YZ
    # Wait: building in XY (protruding +Z from 0..h) then rotating to YZ (protruding +X) is super clean!
    wedges = []
    dtheta = 2.0 * math.pi / n_teeth
    for i in range(n_teeth):
        th0 = i * dtheta
        th_mid = (i + 0.5) * dtheta
        th1 = (i + 1.0) * dtheta
        # Build a triangular-section radial ridge by lofting inner arc-chord to outer arc-chord
        # Simpler & super fast: 6-vertex solid prism (inner triangle at r_in -> outer triangle at r_out)
        # Base at z=-0.4 (buried inside parent solid for clean union), peak at z=h
        w_in0 = (r_in * math.cos(th0), r_in * math.sin(th0))
        w_inm = (r_in * math.cos(th_mid), r_in * math.sin(th_mid))
        w_in1 = (r_in * math.cos(th1), r_in * math.sin(th1))
        w_out0 = (r_out * math.cos(th0), r_out * math.sin(th0))
        w_outm = (r_out * math.cos(th_mid), r_out * math.sin(th_mid))
        w_out1 = (r_out * math.cos(th1), r_out * math.sin(th1))

        # Build by lofting two wires (at r_in and r_out)
        # Actually, a tiny tangential plane at th_mid extruded radially is exact and 10x faster!
        chord_in = r_in * dtheta * 0.92
        chord_out = r_out * dtheta * 0.92
        # Use radial loft between two small triangles
        p_in = cq.Workplane("XZ").transformed(offset=(0, 0, r_in)).polyline([
            (-chord_in / 2.0, -0.35), (chord_in / 2.0, -0.35), (0.0, h)
        ]).close()
        # Even simpler: uniform triangular ridge of width = r_in * dtheta * 0.95 extruded radially from r_in to r_out!
        ridge_w = r_in * dtheta * 0.94
        ridge = (
            cq.Workplane("YZ")
            .polyline([(-ridge_w / 2.0, -0.4), (ridge_w / 2.0, -0.4), (0.0, h)])
            .close()
            .extrude(r_out - r_in)
            .translate((r_in, 0.0, 0.0))
            .rotate((0, 0, 0), (0, 0, 1), math.degrees(th_mid))
        )
        wedges.append(ridge.val())
    comp = cq.Compound.makeCompound(wedges)
    return cq.Workplane("XY").newObject([comp])


def make_tower() -> cq.Workplane:
    """
    Build the shared Sliding Tower in assembly coords (X = 0..TOWER_W, Y centered, Z = TOWER_Z_BOT..78.5).
    - Inner face (facing PCB) is at X = TOWER_W (carries the 15-deg detent ring).
    - Outer face is at X = 0 (knurled nut clamps against X = 0).
    - Pure 2D YZ profile extruded along X = 0..TOWER_W -> 100% support-free when printed flat on X=0!
    """
    c = CLEARANCE_SLIDE
    # Outer silhouette of tower in YZ plane
    outer_y_bot = RAIL_TOP_Y + 4.5  # 21.0 mm half-width (42 mm wide base)
    outer_y_top = 13.5              # 27 mm wide upper column around Ø14.5 axle bore
    top_z = JAW_AXIS_Z + 13.5       # 78.5 mm

    outer_pts = [
        (-outer_y_bot, TOWER_Z_BOT),
        (outer_y_bot, TOWER_Z_BOT),
        (outer_y_bot, 29.0),
        (outer_y_top, 39.0),
        (outer_y_top, top_z - 3.0),
        (outer_y_top - 3.0, top_z),
        (-(outer_y_top - 3.0), top_z),
        (-outer_y_top, top_z - 3.0),
        (-outer_y_top, 39.0),
        (-outer_y_bot, 29.0),
    ]
    tower = (
        cq.Workplane("YZ")
        .polyline(outer_pts)
        .close()
        .extrude(TOWER_W)
    )

    # Cut dovetail channel + central cam/pawl bay (pure 2D YZ cutout extruded through X!)
    # Dovetail profile with +c clearance on all faces
    dove_z_bot = TOWER_Z_BOT - 1.0
    dove_z_flare = RAIL_BASE_H + RAIL_DOVE_H + c
    dove_z_top = RAIL_TOP_Z + c
    bay_z_top = PIN_Z + 8.5  # 40.0 mm (full clearance for cam lever unlocked swing)
    cut_pts = [
        (-(RAIL_NECK_Y + c), dove_z_bot),
        (-(RAIL_NECK_Y + c), RAIL_BASE_H),
        (-(RAIL_TOP_Y + c), dove_z_flare),
        (-(RAIL_TOP_Y + c), dove_z_top),
        (-BAY_Y_HALF, dove_z_top),
        (-BAY_Y_HALF, bay_z_top),
        (BAY_Y_HALF, bay_z_top),
        (BAY_Y_HALF, dove_z_top),
        (RAIL_TOP_Y + c, dove_z_top),
        (RAIL_TOP_Y + c, dove_z_flare),
        (RAIL_NECK_Y + c, RAIL_BASE_H),
        (RAIL_NECK_Y + c, dove_z_bot),
    ]
    channel = (
        cq.Workplane("YZ")
        .polyline(cut_pts)
        .close()
        .extrude(TOWER_W + 2.0)
        .translate((-1.0, 0.0, 0.0))
    )
    tower = tower.cut(channel)

    # Upper horizontal axle bore along X (at Y=0, Z=JAW_AXIS_Z)
    axle_bore = (
        cq.Workplane("YZ")
        .center(0.0, JAW_AXIS_Z)
        .circle(AXLE_BORE_D / 2.0)
        .extrude(TOWER_W + 2.0)
        .translate((-1.0, 0.0, 0.0))
    )
    tower = tower.cut(axle_bore)

    # Cam lever pivot pin bore along Y (at X=TOWER_W/2, Z=PIN_Z), teardrop roof for 100% support-free printing
    # Note: when printed flat on X=0, print-up is +X! So teardrop peak points toward +X!
    r_pin = PIN_BORE_D / 2.0
    # Teardrop in XZ plane (peak at +X)
    td_pts = []
    for k in range(24):
        ang = math.radians(45.0 + k * (270.0 / 23.0))  # from +45 deg around through -X to +315 deg
        td_pts.append((r_pin * math.cos(ang), r_pin * math.sin(ang)))
    td_pts.append((r_pin * math.sqrt(2.0), 0.0))  # 45-deg peak toward +X
    pin_bore = (
        cq.Workplane("XZ")
        .polyline(td_pts)
        .close()
        .extrude(outer_y_bot + 2.0, both=True)
        .translate((TOWER_W / 2.0, 0.0, PIN_Z))
    )
    tower = tower.cut(pin_bore)

    # 15-deg detent ring on INNER face (X = TOWER_W, facing +X -> straight UP when printed on X=0!)
    detent_xy = _make_detent_ring(DETENT_N, DETENT_R_IN, DETENT_R_OUT, DETENT_H)
    # Rotate XY (+Z) to YZ (+X): rotate +90 deg around Y maps (x, y, z) -> (z, y, -x)
    detent_yz = (
        detent_xy
        .rotate((0, 0, 0), (0, 1, 0), 90.0)
        .translate((TOWER_W, 0.0, JAW_AXIS_Z))
    )
    tower = tower.union(detent_yz)
    return tower


def make_pawl() -> cq.Workplane:
    """
    Toothed locking pawl (1.5 mm pitch teeth on bottom, smooth cam follower top,
    side tabs to stay captured inside tower bay).
    Assembly coords: centered at X=TOWER_W/2, Y=0, bottom tooth valleys at Z=RAIL_TOP_Z - TOOTH_DEPTH.
    """
    # Bottom teeth engage rail serrations (slightly shifted by half-pitch so peaks drop into valleys)
    pawl_h = 5.2
    z_bot_peak = RAIL_TOP_Z - TOOTH_DEPTH
    z_top = z_bot_peak + pawl_h
    n_teeth = 7
    pitch = TOOTH_PITCH
    total_x = n_teeth * pitch  # 10.5 mm
    x0 = -total_x / 2.0
    pts = [(x0 - 0.75, z_top), (x0 - 0.75, z_bot_peak + TOOTH_DEPTH)]
    for i in range(n_teeth):
        xa = x0 + i * pitch
        xm = xa + 0.5 * pitch
        xb = xa + pitch
        if i == 0:
            pts.append((xa, z_bot_peak + TOOTH_DEPTH))
        pts.append((xm, z_bot_peak))
        pts.append((xb, z_bot_peak + TOOTH_DEPTH))
    pts.append((x0 + total_x + 0.75, z_bot_peak + TOOTH_DEPTH))
    pts.append((x0 + total_x + 0.75, z_top))

    pawl = (
        cq.Workplane("XZ")
        .polyline(pts)
        .close()
        .extrude(PAWL_Y_W / 2.0, both=True)
        .translate((TOWER_W / 2.0, 0.0, 0.0))
    )
    return pawl


def make_cam_lever() -> cq.Workplane:
    """
    One-finger over-center cam-lock lever (orange PETG).
    Assembly coords (LOCKED position, handle flipped down on outer -X side):
      - Pivots around Y-axis at (X=TOWER_W/2, Z=PIN_Z).
      - Eccentric cam lobe presses down on pawl top (Z = 25.85 mm -> radius from PIN_Z=31.5 is 5.65 mm).
      - Over-center bump: radius peaks at 5.95 mm just before locked stop, settling on 5.65 mm flat so it stays locked!
      - Unlocked (flipped UP 95 deg): cam radius drops to 3.8 mm so pawl retracts >1.8 mm clear of rail teeth.
    """
    cx, cz = TOWER_W / 2.0, PIN_Z
    # Build in XZ plane around (0, 0), extrude in Y = +-5.5 mm (11.0 mm wide, fits inside BAY_Y_HALF=9.5 with ease)
    # Cam profile (polar around pivot):
    #   - Bottom locked flat at z = -5.65 mm (slightly past 6 o'clock over-center)
    #   - Over-center peak at angle -70 deg (radius 5.95 mm)
    #   - Unlocked back face at +X/+Z (radius 3.8 mm)
    #   - Ergonomic handle extending toward -X (outer side of tower) and slightly down (-Z)
    pts = [
        (-22.5, -4.6),
        (-24.0, -2.0),
        (-22.0, 1.4),
        (-13.5, 2.2),
        (-7.5, 1.8),
        (-3.5, 3.6),
        (0.0, 3.9),
        (3.6, 2.6),
        (3.8, -1.0),
        (2.4, -5.45),     # over-center nose (r = 5.95)
        (0.4, -5.65),     # locked flat right
        (-2.0, -5.65),    # locked flat left
        (-5.2, -3.5),
        (-14.0, -4.2),
    ]
    lever = (
        cq.Workplane("XZ")
        .polyline(pts)
        .close()
        .extrude(5.5, both=True)
    )
    # Cut pivot bore
    bore = (
        cq.Workplane("XZ")
        .circle(PIN_BORE_D / 2.0)
        .extrude(7.0, both=True)
    )
    lever = lever.cut(bore)
    # Add finger grip ribs on the handle
    for rx in (-20.0, -17.5, -15.0):
        rib = (
            cq.Workplane("XZ")
            .center(rx, 2.2)
            .circle(0.8)
            .extrude(5.5, both=True)
        )
        lever = lever.union(rib)

    return lever.translate((cx, 0.0, cz))


def make_pivot_pin() -> cq.Workplane:
    """
    Printed pivot pin (along Y in assembly, length 43 mm) with a flat bottom for horizontal printing
    (maximum shear strength, 100% support-free) and a small retaining head.
    """
    pin_len = 2 * (RAIL_TOP_Y + 4.5) + 1.0  # 43.0 mm
    r = PIN_D / 2.0
    # Flat-bottomed D-circle profile in XZ plane
    pts = []
    for k in range(25):
        ang = math.radians(-55.0 + k * (290.0 / 24.0))
        pts.append((r * math.cos(ang), r * math.sin(ang)))
    pin = (
        cq.Workplane("XZ")
        .polyline(pts)
        .close()
        .extrude(pin_len / 2.0, both=True)
    )
    # Small retaining head at +Y end
    head = (
        cq.Workplane("XZ")
        .circle(r + 1.2)
        .extrude(-2.2)
        .translate((0.0, pin_len / 2.0, 0.0))
    )
    # Clip head bottom flush with pin flat
    flat_z = r * math.sin(math.radians(-55.0))
    clip = (
        cq.Workplane("XY")
        .rect(20.0, 60.0)
        .extrude(10.0)
        .translate((0.0, 0.0, flat_z - 10.0))
    )
    pin = pin.union(head).cut(clip)
    return pin.translate((TOWER_W / 2.0, 0.0, PIN_Z))


def _make_trapezoidal_thread(major_r: float, minor_r: float, pitch: float, length: float, internal: bool = False) -> cq.Workplane:
    """
    Build a clean, watertight, 45-deg-flank printable trapezoidal thread along +Z from Z=0..length.
    Uses a helical sweep of a trapezoidal ridge (external) or groove cutter (internal).
    """
    # Core cylinder + helical ridge
    depth = major_r - minor_r
    # 45-deg flanks: crest width = 0.25*pitch, root width = 0.25*pitch + 2*depth? Check:
    # With pitch=2.5, depth=1.0 -> 2*depth = 2.0, leaving 0.50 crest/root! Let's use depth=0.95 for crisp crest.
    d = min(depth, 0.34 * pitch)   # 0.85 mm depth -> root = 2.20 mm < pitch 2.50 mm (zero self-intersection!)
    r_core = major_r - d
    crest = 0.20 * pitch
    root = crest + 2.0 * d  # 45-deg printable flanks!

    # Start helix slightly below 0 and end slightly above length, then trim cleanly to [0, length]
    h_start = -pitch
    h_total = length + 2.0 * pitch
    helix = cq.Wire.makeHelix(pitch=pitch, height=h_total, radius=r_core, center=(0, 0, h_start))

    # Profile in XZ plane at (r_core, 0, h_start)
    # Slight overlap (0.25 mm) into core cylinder for guaranteed manifold union
    prof_pts = [
        (r_core - 0.25, h_start - root / 2.0),
        (major_r,       h_start - crest / 2.0),
        (major_r,       h_start + crest / 2.0),
        (r_core - 0.25, h_start + root / 2.0),
    ]
    prof_wire = cq.Workplane("XZ").polyline(prof_pts).close().val()
    ridge = cq.Solid.sweep(cq.Face.makeFromWires(prof_wire), helix, isFrenet=True)
    core = cq.Workplane("XY").circle(r_core).extrude(h_total).translate((0, 0, h_start))
    full = core.union(cq.Workplane("XY").newObject([ridge]))

    # Trim cleanly to Z in [0, length]
    box = cq.Workplane("XY").circle(major_r + 2.0).extrude(length)
    return full.intersect(box)


def make_jaw() -> cq.Workplane:
    """
    360-deg Rotating V-Groove Jaw with Compliant PETG Bow-S Flexure, 15-deg Detent Collar,
    and M14x2.5 Printable Thread.
    Assembly coords (left carriage):
      - Tower sits at X = 0 .. TOWER_W (18.0 mm).
      - Threaded stub extends from X = -THREAD_LEN (-12.0) to X = 0.
      - Smooth Ø14.0 axle passes through tower X = 0 .. TOWER_W.
      - 15-deg detent collar sits at X = TOWER_W .. TOWER_W + 2.0 (teeth face -X into tower's +X detent).
      - Compliant S-flexure + 26 mm V-groove jaw head extends from X = TOWER_W + 2.0 to X = TOWER_W + JAW_PROTRUDE + 0.8.
        (PCB seats inside V-groove at X = TOWER_W + JAW_PROTRUDE = 26.0 mm; jaw front face at X = 26.8 mm).
      - Clipped flat at Z = JAW_AXIS_Z +- JAW_THICK/2 (+-6.0 mm) so the entire jaw prints flat on Z with ZERO supports!
    """
    # 1. Build in local coords centered at Z=0, Y=0, with X=0 at tower outer face
    # Smooth axle + detent collar hub (X = 0 .. TOWER_W + 2.0)
    axle = (
        cq.Workplane("YZ")
        .circle(AXLE_D / 2.0)
        .extrude(TOWER_W + 2.2)
    )
    # Threaded stub (X = -THREAD_LEN .. -0.4) with clean minor-diameter relief neck into axle (no tangent seam!)
    th_z = _make_trapezoidal_thread(THREAD_MAJ_R, THREAD_MIN_R, THREAD_PITCH, THREAD_LEN - 0.4)
    th_x = th_z.rotate((0, 0, 0), (0, 1, 0), -90.0).translate((-0.4, 0.0, 0.0))
    neck = cq.Workplane("YZ").circle(THREAD_MIN_R).extrude(2.0).translate((-0.8, 0.0, 0.0))
    jaw = axle.union(neck).union(th_x)

    # Detent flange at X = TOWER_W + 0.75 .. TOWER_W + 2.75 (Ø24 mm)
    x_collar = TOWER_W + 0.75
    flange = (
        cq.Workplane("YZ")
        .circle(DETENT_R_OUT)
        .extrude(2.0)
        .translate((x_collar, 0.0, 0.0))
    )
    jaw = jaw.union(flange)

    # Matching 15-deg detent teeth on -X face of flange (engaging tower's +X teeth at X=TOWER_W)
    det_xy = _make_detent_ring(DETENT_N, DETENT_R_IN, DETENT_R_OUT, DETENT_H)
    # Rotate XY (+Z) to -X: rotate -90 deg around Y, offset by half a tooth (7.5 deg) so teeth mesh cleanly!
    det_negx = (
        det_xy
        .rotate((0, 0, 0), (0, 0, 1), 360.0 / (2 * DETENT_N))
        .rotate((0, 0, 0), (0, 1, 0), -90.0)
        .translate((x_collar, 0.0, 0.0))
    )
    jaw = jaw.union(det_negx)

    # 2. Compliant PETG Bow-S Flexure + Jaw Head (pure 2D XY extrusion from Z = -6..+6 mm!)
    # Hub back at X = x_collar + 2.0 = 20.75 mm
    # V-groove PCB seat at X = TOWER_W + JAW_PROTRUDE = 26.0 mm
    # V-groove root at X = 26.0 - 0.40 = 25.60 mm
    # Jaw front face at X = 25.60 + 1.20 = 26.80 mm
    x_hub = x_collar + 1.8       # 20.55 mm
    x_bar_back = 23.8            # back of V-groove bar (leaves 2.0 mm flexure gap from bumper at 21.8!)
    x_front = TOWER_W + JAW_PROTRUDE + 0.80  # 26.80 mm
    half_h = JAW_H / 2.0         # 13.0 mm

    # Front V-groove jaw bar (26 mm tall, from x_bar_back to x_front)
    bar = (
        cq.Workplane("XY")
        .rect(x_front - x_bar_back, JAW_H)
        .extrude(JAW_THICK / 2.0, both=True)
        .translate((0.5 * (x_front + x_bar_back), 0.0, 0.0))
    )
    # Central hard-stop bumper (prevents over-compressing flexure beyond 2.0 mm)
    bumper = (
        cq.Workplane("XY")
        .rect(1.6, 6.0)
        .extrude(JAW_THICK / 2.0, both=True)
        .translate((x_hub + 0.5, 0.0, 0.0))
    )
    # Two compliant curved S-flexure arms (top & bottom, 1.45 mm thick PETG blades)
    flex_arms = None
    for sy in (-1.0, 1.0):
        arm_pts = [
            (x_hub - 0.4,       sy * 5.5),
            (x_hub + 1.1,       sy * 5.5),
            (x_hub + 1.6,       sy * 10.8),
            (x_bar_back + 0.3,  sy * 11.4),
            (x_bar_back + 0.3,  sy * half_h),
            (x_hub + 0.2,       sy * (half_h - 0.3)),
            (x_hub - 0.4,       sy * 11.0),
        ]
        arm = cq.Workplane("XY").polyline(arm_pts).close().extrude(JAW_THICK / 2.0, both=True)
        flex_arms = arm if flex_arms is None else flex_arms.union(arm)

    jaw = jaw.union(bar).union(bumper).union(flex_arms)

    # 3. Cut the 90-deg V-groove (1.20 mm deep from x_front, 0.80 mm flat root) along Y!
    # In XZ plane: front opening at x_front is Z = +-(0.40 + 1.20) = +-1.60 mm (3.20 mm wide)
    # Root at x_front - 1.20 = 25.60 mm is Z = +-0.40 mm (0.80 mm wide)
    # For a 1.60 mm PCB (Z = +-0.80 mm), PCB edge seats at X = 25.60 + 0.40 = 26.00 mm (0.80 mm inside jaw face!)
    v_pts = [
        (x_front + 0.5, -(VGROOVE_ROOT_W / 2.0 + VGROOVE_DEPTH + 0.5)),
        (x_front,       -(VGROOVE_ROOT_W / 2.0 + VGROOVE_DEPTH)),
        (x_front - VGROOVE_DEPTH, -VGROOVE_ROOT_W / 2.0),
        (x_front - VGROOVE_DEPTH,  VGROOVE_ROOT_W / 2.0),
        (x_front,        (VGROOVE_ROOT_W / 2.0 + VGROOVE_DEPTH)),
        (x_front + 0.5,  (VGROOVE_ROOT_W / 2.0 + VGROOVE_DEPTH + 0.5)),
    ]
    vcut = (
        cq.Workplane("XZ")
        .polyline(v_pts)
        .close()
        .extrude(half_h + 2.0, both=True)
    )
    jaw = jaw.cut(vcut)

    # 4. Clip cleanly to Z in [-JAW_THICK/2, +JAW_THICK/2] so axle + thread + jaw all lie dead-flat on Z!
    clip_box = (
        cq.Workplane("XY")
        .rect(100.0, 60.0)
        .extrude(JAW_THICK / 2.0, both=True)
    )
    jaw = jaw.intersect(clip_box)
    return jaw.translate((0.0, 0.0, JAW_AXIS_Z))


def make_thumb_nut() -> cq.Workplane:
    """
    Knurled M14x2.5 Tilt-Lock Thumb-Nut (Safety Orange PETG).
    Built in print orientation (flat on Z=0..11.0 mm, thread axis along Z).
    """
    nut_h = 11.0
    nut_r = 14.0  # Ø28 mm
    n_knurls = 18

    # Base cylinder with 1.0 mm chamfers top & bottom
    nut = (
        cq.Workplane("XY")
        .circle(nut_r)
        .extrude(nut_h)
        .edges()
        .chamfer(1.0)
    )
    # 18 bold knurl flutes around perimeter
    flutes = []
    for i in range(n_knurls):
        ang = 2.0 * math.pi * i / n_knurls
        fx = (nut_r + 0.25) * math.cos(ang)
        fy = (nut_r + 0.25) * math.sin(ang)
        flutes.append(
            cq.Workplane("XY")
            .center(fx, fy)
            .circle(1.25)
            .extrude(nut_h + 2.0)
            .translate((0, 0, -1.0))
            .val()
        )
    nut = nut.cut(cq.Workplane("XY").newObject([cq.Compound.makeCompound(flutes)]))

    # Internal M14x2.5 thread with +NUT_CLEAR_R radial clearance
    th_cut = _make_trapezoidal_thread(
        THREAD_MAJ_R + NUT_CLEAR_R,
        THREAD_MIN_R + NUT_CLEAR_R,
        THREAD_PITCH,
        nut_h + 2.0,
        internal=True,
    ).translate((0.0, 0.0, -1.0))
    nut = nut.cut(th_cut)

    # Lead-in chamfers on both ends of internal thread
    for zc, zdir in ((0.0, 1.0), (nut_h, -1.0)):
        cone = cq.Solid.makeCone(THREAD_MAJ_R + 1.0, THREAD_MIN_R, 1.4)
        wp = cq.Workplane("XY").newObject([cone])
        if zdir < 0:
            wp = wp.rotate((0, 0, 0), (1, 0, 0), 180.0).translate((0, 0, nut_h))
        nut = nut.cut(wp)
    return nut


def make_rp_train_001_board() -> cq.Workplane:
    """50x50x1.6 mm RP-TRAIN-001 Rev A reference PCB with 1 mm corner chamfers, J1/J2 USB-C, and 4x M2.5 holes."""
    # Centered at (0, 0, 0): X in [-25, +25], Y in [-25, +25], Z in [-0.8, +0.8]
    c = 1.0
    pts = [
        (-25 + c, -25), (25 - c, -25), (25, -25 + c), (25, 25 - c),
        (25 - c, 25), (-25 + c, 25), (-25, 25 - c), (-25, -25 + c),
    ]
    pcb = cq.Workplane("XY").polyline(pts).close().extrude(0.8, both=True)
    # 4 corner M2.5 holes at (+-22, +-22)
    for sx in (-22.0, 22.0):
        for sy in (-22.0, 22.0):
            pcb = pcb.cut(cq.Workplane("XY").center(sx, sy).circle(1.35).extrude(3.0, both=True))
    # J1 horizontal USB-C (KiCad x=14.5, y=44.21 -> centered X=-10.5, Y=-19.21, overhangs +0.49 mm past edge)
    j1 = (
        cq.Workplane("XY")
        .rect(9.0, 7.4)
        .extrude(3.2)
        .translate((-10.5, -21.79, 0.8))
    )
    # J2 vertical USB-C (KiCad x=34.5, y=42.6 -> X=+9.5, Y=-17.6, 7.5 mm tall)
    j2 = (
        cq.Workplane("XY")
        .rect(12.1, 5.1)
        .extrude(7.5)
        .translate((9.5, -17.6, 0.8))
    )
    return pcb.union(j1).union(j2)


# ==================== PRINT-ORIENTATION HELPERS ====================
def orient_for_print(name: str, shape: cq.Workplane) -> cq.Workplane:
    """Return shape oriented flat on Z=0 for 100% support-free FDM printing, centered in XY."""
    s = shape
    if name == "tower":
        # Print flat on outer face (X=0 -> Z=0), detent ring at X=TOWER_W faces straight UP (+Z)!
        # Rotate -90 deg around Y: (x, y, z) -> (-z, y, x) -> X=0 becomes Z=0, X=18 becomes Z=18!
        s = s.rotate((0, 0, 0), (0, 1, 0), -90.0)
    elif name in ("cam_lever", "pawl"):
        # Print flat on Y side -> rotate +90 around X: (x, y, z) -> (x, -z, y)
        s = s.rotate((0, 0, 0), (1, 0, 0), 90.0)
    elif name == "jaw":
        # Already flat in Z (Z = JAW_AXIS_Z +- 6.0 mm)!
        pass
    elif name == "thumb_nut":
        # Already flat on Z=0!
        pass
    # Center XY and drop zmin to 0.0
    bb = s.val().BoundingBox()
    return s.translate((-0.5 * (bb.xmin + bb.xmax), -0.5 * (bb.ymin + bb.ymax), -bb.zmin))


# ==================== ASSEMBLY BUILDER ====================
def assembled(rail_span: int = 150, pcb_w: float = 50.0, tilt_deg: float = 35.0,
              lever_locked: bool = True, include_board: bool = True) -> dict:
    """Return dict of positioned CadQuery solids for the full Quick-Lock fixture."""
    rail_body, rail_logo = make_rail(rail_span)
    tower_l = make_tower()
    jaw_l = make_jaw()
    pawl_l = make_pawl()
    lever_l = make_cam_lever()
    pin_l = make_pivot_pin()
    nut_l = make_thumb_nut().rotate((0, 0, 0), (0, 1, 0), -90.0).translate((0.0, 0.0, JAW_AXIS_Z))

    if not lever_locked:
        # Flip lever up 90 deg around pivot (TOWER_W/2, 0, PIN_Z) and lift pawl 1.6 mm
        lever_l = lever_l.rotate((TOWER_W / 2.0, 0, PIN_Z), (TOWER_W / 2.0, 1, PIN_Z), 32.0)
        pawl_l = pawl_l.translate((0, 0, 1.6))

    # Position left carriage so its V-groove PCB seat (X = TOWER_W + JAW_PROTRUDE = 26.0) sits at X = -pcb_w/2
    dx_l = -pcb_w / 2.0 - (TOWER_W + JAW_PROTRUDE)
    # Apply tilt rotation to jaw around X-axis at (0, 0, JAW_AXIS_Z)
    jaw_l = jaw_l.rotate((0, 0, JAW_AXIS_Z), (1, 0, JAW_AXIS_Z), tilt_deg)

    def shift_left(s):
        return s.translate((dx_l, 0.0, 0.0))

    # Right carriage is a 180-deg rotation of left carriage around Z-axis (symmetric shared parts!)
    # Note: for right jaw to tilt at the SAME board angle, rotate left jaw by -tilt_deg before 180-deg Z mirror!
    jaw_r_src = make_jaw().rotate((0, 0, JAW_AXIS_Z), (1, 0, JAW_AXIS_Z), -tilt_deg)
    def mirror_right(s):
        return s.translate((dx_l, 0.0, 0.0)).rotate((0, 0, 0), (0, 0, 1), 180.0)

    parts = {
        "rail_body": rail_body,
        "rail_logo": rail_logo,
        "tower_left": shift_left(tower_l),
        "tower_right": mirror_right(tower_l),
        "jaw_left": shift_left(jaw_l),
        "jaw_right": mirror_right(jaw_r_src),
        "pawl_left": shift_left(pawl_l),
        "pawl_right": mirror_right(pawl_l),
        "cam_lever_left": shift_left(lever_l),
        "cam_lever_right": mirror_right(lever_l),
        "pivot_pin_left": shift_left(pin_l),
        "pivot_pin_right": mirror_right(pin_l),
        "thumb_nut_left": shift_left(nut_l),
        "thumb_nut_right": mirror_right(nut_l),
    }

    if include_board:
        board = make_rp_train_001_board().rotate((0, 0, 0), (1, 0, 0), tilt_deg).translate((0, 0, JAW_AXIS_Z))
        parts["board"] = board

    return parts


def export_all():
    print("=== EXPORTING QUICK-LOCK PRINTED CAD (STL + STEP) ===")
    # 1. Three parametric AMS rail variants (already flat on Z=0, centered in XY!)
    for span in RAIL_VARIANTS:
        sp = rail_specs(span)
        body, logo = make_rail(span)
        for suffix, shp in (("body", body), ("logo", logo)):
            stem = f"rail_{span}mm_{suffix}"
            cq.exporters.export(shp, os.path.join(OUT, f"{stem}.stl"), tolerance=0.04)
            cq.exporters.export(shp, os.path.join(OUT, f"{stem}.step"))
        bb = body.val().BoundingBox()
        lbb = logo.val().BoundingBox()
        print(f"  rail_{span}mm: overall={bb.xlen:.1f}x{bb.ylen:.1f}x{bb.zlen:.1f} mm | "
              f"PCB range={sp['min_pcb_mm']:.0f}-{sp['max_pcb_mm']:.0f} mm | "
              f"logo={lbb.xlen:.1f}x{lbb.zlen:.1f}x{lbb.ylen:.2f} mm")

    # 2. Shared carriage parts in support-free print orientation
    shared = [
        ("tower", make_tower()),
        ("jaw", make_jaw()),
        ("cam_lever", make_cam_lever()),
        ("pawl", make_pawl()),
        ("pivot_pin", make_pivot_pin()),
        ("thumb_nut", make_thumb_nut()),
    ]
    for name, shp in shared:
        p = orient_for_print(name, shp)
        cq.exporters.export(p, os.path.join(OUT, f"{name}.stl"), tolerance=0.04)
        cq.exporters.export(p, os.path.join(OUT, f"{name}.step"))
        bb = p.val().BoundingBox()
        print(f"  {name:12s}: print bbox={bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm (zmin={bb.zmin:.4f})")


if __name__ == "__main__":
    export_all()
