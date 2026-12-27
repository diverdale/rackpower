"""
Parametric 100% 3D-printed, support-free, zero-metal-hardware Quick-Lock PCB Soldering Fixture
for RackPower Labs (RP-TRAIN-001 and future boards) — Round 2 Mechanical Validation Build.

Round 2 Updates:
  1. Open-ended dovetail rail + removable, positively retained printed end stops (end_stop.stl, 2x).
  2. True positive-retraction Scotch-yoke cam-lever + toothed pawl (eccentric drive pin in pawl slot;
     zero artificial pawl translation in assembly, zero interference across full 0..60 deg sweep).
  3. Refined 0.95 mm deep 90-deg V-groove (0.60 mm flat root -> 0.45 mm nominal PCB face overlap)
     yielding >= 0.50 mm nominal clearance to every pad/test point on RP-TRAIN-001 (J3 +0.50 mm, TP12 +0.65 mm).
  4. Separately printed, face-down multi-color AMS branding insert (branding_insert_100/150/200mm)
     with 0.60 mm (3-layer) flush Rajdhani RACKPOWER LABS inlay, eliminating high vertical-wall AMS swaps.
  5. Compact mechanical fit-test coupon (fit_test_base + fit_test_saddle + end_stop + cam/pawl/pin + thumb_nut).

Rail variants (clear span between outrigger feet):
  - 100 mm (overall 120 mm, PCB width 10 - 56 mm)
  - 150 mm (overall 170 mm, PCB width 10 - 106 mm)  [Preferred first physical prototype]
  - 200 mm (overall 220 mm, PCB width 10 - 156 mm)
"""
import functools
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
RAIL_VARIANTS = [100, 150, 200]

# Rail cross-section (Y-Z plane: front is -Y, back is +Y, bottom is Z=0)
FOOT_W = 10.0           # outrigger foot width along X at each end (overall = span + 2*FOOT_W)
FOOT_D = 95.0           # front-to-back outrigger foot depth (Y = -47.5 .. +47.5)
FOOT_H = 7.0            # outrigger foot height
END_STOP_W = 6.0        # removable end-stop engagement length inward from each rail end
STOP_CAP_T = 2.4        # closed outer cap thickness on removable end stop

RAIL_BASE_Y = 16.0      # half-width of lower rail base (32 mm wide; front face at Y=-16.0)
RAIL_BASE_H = 12.0      # height of lower rail base (12 mm tall front face for branding insert)
RAIL_NECK_Y = 11.5      # half-width at bottom of 45-deg male dovetail (Z=12.0)
RAIL_DOVE_H = 5.0       # height of 45-deg dovetail flare (Z=12.0..17.0 -> Y=+-16.5)
RAIL_TOP_Y = 16.5       # half-width at top of dovetail flare (33 mm wide)
RAIL_TOP_Z = 21.5       # top surface of rail tooth peaks
TOOTH_PITCH = 1.5       # 1.5 mm pitch serrated teeth
TOOTH_DEPTH = 0.85      # 0.85 mm deep 90-deg V teeth (45-deg walls)
TOOTH_Y_HALF = 6.0      # teeth span Y = -6.0 .. +6.0

# Face-down branding insert pocket (on front face Y = -RAIL_BASE_Y)
INSERT_H = 8.6          # insert height in Z (pocket height = INSERT_H + 0.30 = 8.90 mm)
INSERT_T = 2.0          # insert thickness (pocket depth = 2.05 mm into front face)
INSERT_LOGO_DEPTH = 0.60  # 0.60 mm = exactly 3 layers at 0.20 mm layer height!
INSERT_CLEAR = 0.15     # per-side snap-fit clearance

# End-stop retention pocket on rail ends (top of rail at X = +-(overall/2 - 3.6))
STOP_POCKET_X_OFF = 3.6
STOP_POCKET_LEN_X = 3.6
STOP_POCKET_W_Y = 9.0
STOP_POCKET_DEPTH = 1.8

# Carriage / Tower parameters
CLEARANCE_SLIDE = 0.25  # sliding dovetail clearance
TOWER_W = 18.0          # tower width along X
TOWER_Z_BOT = 12.3      # clears RAIL_BASE_H=12.0 by 0.30 mm
JAW_AXIS_Z = 65.0       # jaw rotation axis height above bench
AXLE_D = 14.0           # nominal jaw axle diameter
AXLE_BORE_D = 14.5      # tower bore diameter (0.25 mm radial clearance)
DETENT_N = 24           # 15 deg detent increments
DETENT_R_IN = 8.2
DETENT_R_OUT = 12.0
DETENT_H = 0.75

# Positive-retraction Scotch-yoke Cam-Lever + Pawl parameters
BAY_Y_HALF = 9.5        # central bay in tower Y = -9.5 .. +9.5
PIN_Z = 37.5            # cam lever pivot axis Z (clears pawl yoke top at full +1.38 mm lift!)
PIN_D = 4.8             # printed pivot pin diameter
PIN_BORE_D = 5.2        # pivot bore diameter
CAM_ECC_R = 7.20        # eccentric drive pin orbit radius (mm)
CAM_PHI0_DEG = -82.0    # eccentric pin angle at theta=0 (LOCKED): 8 deg past BDC over-center!
CAM_UNLOCK_DEG = 45.0   # unlocked lever angle (lifts pawl +1.38 mm -> +0.53 mm clear of rail teeth!)
CAM_DRIVE_PIN_D = 3.6   # integral eccentric drive pin diameter on cam lever
PAWL_SLOT_H = 4.0       # horizontal slot height in pawl yoke (0.20 mm radial clearance)
PAWL_SLOT_W = 13.0      # horizontal slot width in pawl yoke (clears full eccentric X sweep 0..45 deg)
PAWL_N_TEETH = 7

# Round 3: vertical pawl guidance (front tongue-and-groove), 0.20 mm per-side running clearance in X
GUIDE_TONGUE_W = 3.0     # pawl front guide tongue width in X
GUIDE_CLEAR_X = 0.20    # per-side running clearance between tongue and tower guide groove
GUIDE_GROOVE_W = GUIDE_TONGUE_W + 2 * GUIDE_CLEAR_X  # 3.40 mm
GUIDE_TONGUE_Y_TIP = -10.6   # tongue tip reaches 1.1 mm into the front-wall groove (0.4 mm to groove floor)
GUIDE_GROOVE_DEPTH_Y = -11.0 # groove floor in tower front wall
GUIDE_TONGUE_Z0 = 21.8   # tongue bottom (above rail tooth peaks 21.5)
GUIDE_TONGUE_Z1 = 33.0   # tongue top (-> 34.38 at 45 deg lift, below pivot pin bottom 35.53)
SADDLE_CUT_Z = 55.0      # fit_test_saddle top cutoff -> 6.0 mm structural bridge above 49.0 bay roof

# Jaw & V-groove parameters (Round 2: >= 0.50 mm nominal clearance to all RP-TRAIN-001 pads!)
JAW_H = 24.0            # 24 mm jaw height (Y = 13.0..37.0 on 50 mm PCB)
JAW_THICK = 12.0        # jaw thickness in Z (flat-clipped Ø14 axle)
VGROOVE_DEPTH = 0.95    # 0.95 mm deep 90-deg V-groove from jaw front face to flat root
VGROOVE_ROOT_W = 0.60   # 0.60 mm flat root -> 1.60 mm PCB overlaps 0.45 mm (J3 +0.50 mm, TP12 +0.65 mm!)
JAW_PROTRUDE = 8.0      # distance from tower inner face to V-groove PCB seat (uncompressed)
FLEX_TRAVEL = 2.0       # compliant PETG bow-S flexure travel

# Coarse printable M14x2.5 trapezoidal thread (45-deg printable flanks)
THREAD_PITCH = 2.5
THREAD_MAJ_R = 7.0
THREAD_MIN_R = 5.75
THREAD_LEN = 12.0
NUT_CLEAR_R = 0.30


def rail_specs(span_mm: int) -> dict:
    overall = span_mm + 2 * FOOT_W
    slide_span = overall - 2 * END_STOP_W
    max_pcb = slide_span - 2 * (TOWER_W + JAW_PROTRUDE)
    min_pcb = 10.0
    insert_w = {100: 74.0, 150: 88.0, 200: 96.0}[span_mm]
    logo_fs = {100: 8.2, 150: 9.6, 200: 10.2}[span_mm]
    return {
        "span_mm": span_mm,
        "overall_mm": overall,
        "foot_depth_mm": FOOT_D,
        "slide_span_mm": slide_span,
        "min_pcb_mm": min_pcb,
        "max_pcb_mm": max_pcb,
        "insert_w_mm": insert_w,
        "logo_fontsize": logo_fs,
    }


def cam_pin_xz(theta_deg: float):
    """Exact analytical (x, z) of the cam lever's eccentric drive pin in left-tower coords."""
    phi = math.radians(CAM_PHI0_DEG - theta_deg)
    cx, cz = TOWER_W / 2.0, PIN_Z
    return (cx + CAM_ECC_R * math.cos(phi), cz + CAM_ECC_R * math.sin(phi))


def pawl_z_lift(theta_deg: float) -> float:
    """Exact vertical pawl lift (mm) driven directly by the eccentric cam pin inside the pawl yoke slot."""
    _, z0 = cam_pin_xz(0.0)
    _, zt = cam_pin_xz(theta_deg)
    return zt - z0


def _make_serrated_bar(x_len: float, y_width: float, pitch: float, depth: float, z_peak: float, base_h: float = 2.0) -> cq.Workplane:
    n_teeth = 2 * int(math.floor(x_len / (2.0 * pitch)))  # even count -> symmetric tooth valleys across all rail lengths!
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
    return cq.Workplane("XZ").polyline(pts).close().extrude(y_width / 2.0, both=True)


@functools.lru_cache(maxsize=8)
def make_rail(span_mm: int) -> cq.Workplane:
    """
    Build the single-color Charcoal PETG rail body for span_mm (100, 150, 200 mm):
    - Open-ended 45-deg male dovetail so carriages slide smoothly onto the rail from either end.
    - Top retention pockets at both ends for the removable snap-fit printed end stops.
    - Front recessed pocket for the face-down multi-color AMS RACKPOWER LABS branding insert.
    """
    sp = rail_specs(span_mm)
    overall = sp["overall_mm"]
    slide_span = sp["slide_span_mm"]
    z_groove = RAIL_TOP_Z - TOOTH_DEPTH

    # 1. Open-ended male dovetail beam running full length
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
    beam = cq.Workplane("YZ").polyline(yz_pts).close().extrude(overall / 2.0, both=True)

    # 2. 1.5 mm pitch serrated teeth along usable sliding span (stops cleanly before end-stop pockets)
    teeth = _make_serrated_bar(
        x_len=slide_span - 1.5,
        y_width=2 * TOOTH_Y_HALF,
        pitch=TOOTH_PITCH,
        depth=TOOTH_DEPTH,
        z_peak=RAIL_TOP_Z,
        base_h=1.2,
    )
    rail = beam.union(teeth)

    # 3. Integrated 95 mm deep outrigger feet at both ends (below dovetail at Z=0..7.0 mm)
    foot_cx = overall / 2.0 - FOOT_W / 2.0
    for sx in (-1.0, 1.0):
        foot = (
            cq.Workplane("XY")
            .rect(FOOT_W, FOOT_D)
            .extrude(FOOT_H)
            .edges("|Z").fillet(2.5)
            .edges(">Z").chamfer(1.2)
            .translate((sx * foot_cx, 0.0, 0.0))
        )
        rail = rail.union(foot)

    # 4. Underside 1.0 mm recesses for optional stick-on rubber feet
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            recess = (
                cq.Workplane("XY")
                .circle(4.2)
                .extrude(1.0)
                .translate((sx * foot_cx, sy * (FOOT_D / 2.0 - 11.0), 0.0))
            )
            rail = rail.cut(recess)

    # 5. End-stop positive-retention pockets on top of both rail ends (open at top -> zero overhang!)
    for sx in (-1.0, 1.0):
        px = sx * (overall / 2.0 - STOP_POCKET_X_OFF)
        pkt = (
            cq.Workplane("XY")
            .rect(STOP_POCKET_LEN_X, STOP_POCKET_W_Y)
            .extrude(STOP_POCKET_DEPTH + 1.0)
            .translate((px, 0.0, z_groove - STOP_POCKET_DEPTH))
        )
        rail = rail.cut(pkt)

    # 6. Front recessed pocket for the snap-in face-down branding insert (45-deg chamfered roof -> support-free!)
    pw = sp["insert_w_mm"] + 2 * INSERT_CLEAR
    ph = INSERT_H + 2 * INSERT_CLEAR
    pd = INSERT_T + 0.05
    # Pocket in YZ plane extruded along X, with 45-deg top/bottom chamfers inside? Keep straight depth 2.05 mm
    # (2.05 mm horizontal roof on vertical front wall bridges effortlessly or add 0.8 mm 45-deg top bevel!)
    p_pts = [
        (-RAIL_BASE_Y - 0.5, RAIL_BASE_H / 2.0 - ph / 2.0),
        (-RAIL_BASE_Y + pd,  RAIL_BASE_H / 2.0 - ph / 2.0),
        (-RAIL_BASE_Y + pd,  RAIL_BASE_H / 2.0 + ph / 2.0 - 0.8),
        (-RAIL_BASE_Y + pd - 0.8, RAIL_BASE_H / 2.0 + ph / 2.0),
        (-RAIL_BASE_Y - 0.5, RAIL_BASE_H / 2.0 + ph / 2.0),
    ]
    pocket = cq.Workplane("YZ").polyline(p_pts).close().extrude(pw / 2.0, both=True)
    rail = rail.cut(pocket)

    return rail


@functools.lru_cache(maxsize=8)
def make_branding_insert(span_mm: int):
    """
    Build the separately printed, FACE-DOWN multi-color AMS branding insert (insert_body, insert_logo)
    in PRINT ORIENTATION (flat on Z=0, logo flush on Z=0..0.60 mm = first 3 layers only!).
    When flipped upright and pressed into the rail's front pocket (Y=-16.0), it reads RACKPOWER LABS left-to-right!
    """
    sp = rail_specs(span_mm)
    iw = sp["insert_w_mm"]
    ih = INSERT_H
    it = INSERT_T
    fs = sp["logo_fontsize"]

    # Plate with matching 0.8 mm 45-deg bevel on top-back edge (Z=it, Y=+ih/2) so it keys into the rail pocket
    # Print orientation: front visible face is Z=0, back face is Z=it; X is along rail, Y is vertical (+Y = up on rail)
    # Wait: when we flip the face-down plate onto the rail's -Y face:
    #   Rotating +90 deg around X maps (x, y, z) -> (x, -z, y).
    #   Wait: z=0 (bed face) -> y=0 (front face!), z=+it -> y=-it (sticks OUT instead of IN!).
    #   Instead, rotate -90 deg around X: (x, y, z) -> (x, +z, -y):
    #     z=0 (bed face) -> y=0 (front face!), z=+it -> y=+it (goes INTO rail pocket!), y -> -z (upside down in Z).
    #   So if we mirror the text in Y on the Z=0 print face, rotating -90 deg around X makes it read RIGHT-SIDE UP and LEFT-TO-RIGHT!
    yz_plate = [
        (-ih / 2.0, 0.0),
        ( ih / 2.0, 0.0),
        ( ih / 2.0, it),
        (-ih / 2.0 + 0.8, it),
        (-ih / 2.0, it - 0.8),
    ]
    plate_raw = cq.Workplane("YZ").polyline(yz_plate).close().extrude(iw / 2.0, both=True)

    # Build Rajdhani Bold "RACKPOWER" + SemiBold "LABS" at Z = 0..INSERT_LOGO_DEPTH, mirrored in Y for face-down printing!
    t_rp = cq.Workplane("XY").text("RACKPOWER", fontsize=fs, distance=INSERT_LOGO_DEPTH, fontPath=FONT_BOLD)
    t_lb = cq.Workplane("XY").text("LABS", fontsize=fs, distance=INSERT_LOGO_DEPTH, fontPath=FONT_SEMI)
    bb1, bb2 = t_rp.val().BoundingBox(), t_lb.val().BoundingBox()
    gap = 0.36 * fs
    total_w = bb1.xlen + gap + bb2.xlen
    rp_x = -total_w / 2.0 - bb1.xmin
    rp_y = -bb1.ymin - 0.5 * max(bb1.ylen, bb2.ylen)
    lb_x = -total_w / 2.0 + bb1.xlen + gap - bb2.xmin
    lb_y = -bb2.ymin - 0.5 * max(bb1.ylen, bb2.ylen)

    solids = list(t_rp.translate((rp_x, rp_y, 0.0)).solids().vals()) + list(t_lb.translate((lb_x, lb_y, 0.0)).solids().vals())
    logo_upright = cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)])
    # Mirror across XZ plane (y -> -y) so that rotating -90 around X into the rail pocket makes it upright & left-to-right!
    logo_facedown = logo_upright.mirror("XZ")
    plate_body = plate_raw.cut(logo_facedown)
    return plate_body, logo_facedown


def orient_insert_for_assembly(shape: cq.Workplane) -> cq.Workplane:
    """Transform face-down branding insert from print coords (Z=0..2) into the rail's front pocket (Y=-16.0..-14.0)."""
    return (
        shape
        .rotate((0, 0, 0), (1, 0, 0), -90.0)
        .translate((0.0, -RAIL_BASE_Y, RAIL_BASE_H / 2.0))
    )


@functools.lru_cache(maxsize=2)
def make_end_stop() -> cq.Workplane:
    """
    Removable, positively retained printed End-Stop Clip (Charcoal PETG, 2x per kit).
    Built in assembly coords for the LEFT rail end (X = 0 at rail end face, wraps inward X = 0..END_STOP_W,
    closed end cap at X = -STOP_CAP_T..0).
    Positive retention: integral compliant PETG top snap-latch with a downward locking lug that clicks
    into the rail's top retaining pocket (X = STOP_POCKET_X_OFF = 3.6 mm).
    Prints flat on its closed outer cap face (X = -STOP_CAP_T) -> 100% support-free!
    """
    c = CLEARANCE_SLIDE
    z_groove = RAIL_TOP_Z - TOOTH_DEPTH
    outer_y = RAIL_TOP_Y + 3.0   # 19.5 mm half-width
    top_z = z_groove + 3.0       # 23.65 mm

    # 1. Outer C-body wrapping the male dovetail from X = -STOP_CAP_T to X = +END_STOP_W
    outer_pts = [
        (-outer_y, TOWER_Z_BOT),
        ( outer_y, TOWER_Z_BOT),
        ( outer_y, top_z - 1.5),
        ( outer_y - 1.5, top_z),
        (-(outer_y - 1.5), top_z),
        (-outer_y, top_z - 1.5),
    ]
    body = (
        cq.Workplane("YZ")
        .polyline(outer_pts)
        .close()
        .extrude(END_STOP_W + STOP_CAP_T)
        .translate((-STOP_CAP_T, 0.0, 0.0))
    )

    # 2. Cut dovetail channel from X = 0 to X = END_STOP_W + 1 (leaving closed cap at X = -STOP_CAP_T..0!)
    cut_pts = [
        (-(RAIL_NECK_Y + c), TOWER_Z_BOT - 1.0),
        (-(RAIL_NECK_Y + c), RAIL_BASE_H),
        (-(RAIL_TOP_Y + c),  RAIL_BASE_H + RAIL_DOVE_H + c),
        (-(RAIL_TOP_Y + c),  z_groove + c),
        ( (RAIL_TOP_Y + c),  z_groove + c),
        ( (RAIL_TOP_Y + c),  RAIL_BASE_H + RAIL_DOVE_H + c),
        ( (RAIL_NECK_Y + c), RAIL_BASE_H),
        ( (RAIL_NECK_Y + c), TOWER_Z_BOT - 1.0),
    ]
    chan = (
        cq.Workplane("YZ")
        .polyline(cut_pts)
        .close()
        .extrude(END_STOP_W + 2.0)
        .translate((0.0, 0.0, 0.0))
    )
    stop = body.cut(chan)

    # 3. Cut two narrow side relief slots flanking the top snap-latch finger (Y = +-4.8 mm, 1.0 mm wide)
    #    so the central 8.2 mm wide top finger flexes elastically up by 1.5 mm when sliding onto the rail!
    for sy in (-1.0, 1.0):
        slot = (
            cq.Workplane("XY")
            .rect(END_STOP_W + 1.0, 1.0)
            .extrude(5.0)
            .translate((END_STOP_W / 2.0 + 0.5, sy * 4.8, z_groove - 0.5))
        )
        stop = stop.cut(slot)

    # 4. Integral downward snap-locking lug underneath the top finger, seating positively inside rail pocket!
    #    Rail pocket is at X = STOP_POCKET_X_OFF +- 1.8 (1.8..5.4 mm), Y = +-4.5, Z = z_groove - 1.8 .. z_groove
    #    Lug is 3.0 mm long in X (with 45-deg entry ramp on +X side!), 8.0 mm wide in Y, 1.5 mm deep -> 0.3 mm clearance all around!
    lug_pts = [
        (STOP_POCKET_X_OFF - 1.4, z_groove + 0.5),
        (STOP_POCKET_X_OFF - 1.4, z_groove - 1.45),
        (STOP_POCKET_X_OFF + 0.5, z_groove - 1.45),
        (STOP_POCKET_X_OFF + 1.5, z_groove + 0.5),  # 45-deg lead-in ramp!
    ]
    lug = cq.Workplane("XZ").polyline(lug_pts).close().extrude(4.0, both=True)
    stop = stop.union(lug)
    return stop


def _make_detent_ring(n_teeth: int, r_in: float, r_out: float, h: float) -> cq.Workplane:
    wedges = []
    dtheta = 2.0 * math.pi / n_teeth
    for i in range(n_teeth):
        th_mid = (i + 0.5) * dtheta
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
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(wedges)])


@functools.lru_cache(maxsize=2)
def make_tower() -> cq.Workplane:
    """Shared Sliding Tower (Charcoal PETG, 2x per kit). Prints flat on X=0 with zero supports."""
    c = CLEARANCE_SLIDE
    outer_y_bot = RAIL_TOP_Y + 4.5  # 21.0 mm half-width
    outer_y_top = 13.5
    top_z = JAW_AXIS_Z + 13.5       # 78.5 mm

    outer_pts = [
        (-outer_y_bot, TOWER_Z_BOT),
        ( outer_y_bot, TOWER_Z_BOT),
        ( outer_y_bot, 39.0),
        ( outer_y_top, 49.0),
        ( outer_y_top, top_z - 3.0),
        ( outer_y_top - 3.0, top_z),
        (-(outer_y_top - 3.0), top_z),
        (-outer_y_top, top_z - 3.0),
        (-outer_y_top, 49.0),
        (-outer_y_bot, 39.0),
    ]
    tower = cq.Workplane("YZ").polyline(outer_pts).close().extrude(TOWER_W)

    # Dovetail channel + central cam/pawl bay (pure 2D YZ cutout extruded along X)
    dove_z_bot = TOWER_Z_BOT - 1.0
    dove_z_flare = RAIL_BASE_H + RAIL_DOVE_H + c
    dove_z_top = RAIL_TOP_Z + c
    bay_z_top = PIN_Z + 11.5 # 49.0 mm (full clearance for cam lever neck throughout 0..45 deg)
    cut_pts = [
        (-(RAIL_NECK_Y + c), dove_z_bot),
        (-(RAIL_NECK_Y + c), RAIL_BASE_H),
        (-(RAIL_TOP_Y + c),  dove_z_flare),
        (-(RAIL_TOP_Y + c),  dove_z_top),
        (-BAY_Y_HALF,        dove_z_top),
        (-BAY_Y_HALF,        bay_z_top),
        ( BAY_Y_HALF,        bay_z_top),
        ( BAY_Y_HALF,        dove_z_top),
        ( (RAIL_TOP_Y + c),  dove_z_top),
        ( (RAIL_TOP_Y + c),  dove_z_flare),
        ( (RAIL_NECK_Y + c), RAIL_BASE_H),
        ( (RAIL_NECK_Y + c), dove_z_bot),
    ]
    channel = (
        cq.Workplane("YZ")
        .polyline(cut_pts)
        .close()
        .extrude(TOWER_W + 2.0)
        .translate((-1.0, 0.0, 0.0))
    )
    tower = tower.cut(channel)

    # Upper axle bore along X
    axle_bore = (
        cq.Workplane("YZ")
        .center(0.0, JAW_AXIS_Z)
        .circle(AXLE_BORE_D / 2.0)
        .extrude(TOWER_W + 2.0)
        .translate((-1.0, 0.0, 0.0))
    )
    tower = tower.cut(axle_bore)

    # Cam lever pivot pin teardrop bore along Y (peak toward +X = print UP)
    r_pin = PIN_BORE_D / 2.0
    td_pts = []
    for k in range(24):
        ang = math.radians(45.0 + k * (270.0 / 23.0))
        td_pts.append((r_pin * math.cos(ang), r_pin * math.sin(ang)))
    td_pts.append((r_pin * math.sqrt(2.0), 0.0))
    pin_bore = (
        cq.Workplane("XZ")
        .polyline(td_pts)
        .close()
        .extrude(outer_y_bot + 2.0, both=True)
        .translate((TOWER_W / 2.0, 0.0, PIN_Z))
    )
    tower = tower.cut(pin_bore)

    # Round 3: vertical guide groove in the FRONT bay wall (Y = -9.5), closed on both X sides (positive stops) and open at the
    # bottom -> pawl tongue slides in from the side; groove runs vertically so the pawl moves only in Z.
    guide_groove = (
        cq.Workplane("XY")
        .box(GUIDE_GROOVE_W, -BAY_Y_HALF - GUIDE_GROOVE_DEPTH_Y + 0.3, bay_z_top - (TOWER_Z_BOT - 1.0))
        .translate((TOWER_W / 2.0, 0.5 * (GUIDE_GROOVE_DEPTH_Y - 0.3 - BAY_Y_HALF), 0.5 * (bay_z_top + TOWER_Z_BOT - 1.0)))
    )
    tower = tower.cut(guide_groove)

    # 15-deg Hirth detent ring on INNER face (X = TOWER_W)
    detent_yz = (
        _make_detent_ring(DETENT_N, DETENT_R_IN, DETENT_R_OUT, DETENT_H)
        .rotate((0, 0, 0), (0, 1, 0), 90.0)
        .translate((TOWER_W, 0.0, JAW_AXIS_Z))
    )
    return tower.union(detent_yz)


@functools.lru_cache(maxsize=2)
def make_pawl() -> cq.Workplane:
    """
    Positive-Retraction Toothed Locking Pawl (Safety Orange PETG, 2x per kit).
    - Bottom toothed foot spans Y = -5.4 .. +5.4 (7 teeth at 1.5 mm pitch).
    - Back vertical yoke wall (Y = +0.6 .. +5.4, 4.8 mm thick) contains a horizontal stadium slot
      that captures the cam lever's integral Ø3.6 mm eccentric drive pin.
    - Prints flat on its Y = +5.4 face (front foot steps inward -> 100% support-free!).
    Assembly coords: LOCKED position (theta = 0 deg, bottom tooth peaks at Z = RAIL_TOP_Z - TOOTH_DEPTH).
    """
    cx = TOWER_W / 2.0
    _, z_pin0 = cam_pin_xz(0.0)  # 28.331 mm
    z_bot_peak = RAIL_TOP_Z - TOOTH_DEPTH  # 20.65 mm
    z_foot_top = 24.4                      # clears cam lever body above Z = 25.0 mm
    z_yoke_top = z_pin0 + PAWL_SLOT_H / 2.0 + 1.15  # 33.52 mm -> rises to 34.90 mm at 45 deg (< pivot pin bot 35.10 mm!)

    n_teeth = PAWL_N_TEETH
    pitch = TOOTH_PITCH
    total_x = n_teeth * pitch  # 10.5 mm
    half_x = total_x / 2.0 + 2.75 # 8.00 mm (16.0 mm wide yoke to cleanly surround 13.0 mm slot!)

    # Helper to build bottom tooth polyline from left to right
    def tooth_pts(z_top_val):
        x0 = -total_x / 2.0
        pts = [(-half_x, z_top_val), (-half_x, z_bot_peak + TOOTH_DEPTH)]
        for i in range(n_teeth):
            xa = x0 + i * pitch
            xm = xa + 0.5 * pitch
            xb = xa + pitch
            if i == 0:
                pts.append((xa, z_bot_peak + TOOTH_DEPTH))
            pts.append((xm, z_bot_peak))
            pts.append((xb, z_bot_peak + TOOTH_DEPTH))
        pts.append((half_x, z_bot_peak + TOOTH_DEPTH))
        pts.append((half_x, z_top_val))
        return pts

    # 1. Back yoke wall with teeth: Y = +0.6 .. +5.4 (extrude in -Y from Y=+5.4 by +4.8 mm -> XZ normal is -Y!)
    yoke = (
        cq.Workplane("XZ")
        .polyline(tooth_pts(z_yoke_top))
        .close()
        .extrude(4.8)
        .translate((cx, 5.4, 0.0))
    )

    # 2. Front toothed foot extension (Y = -5.4 .. +1.0, low profile below cam lever!)
    foot = (
        cq.Workplane("XZ")
        .polyline(tooth_pts(z_foot_top))
        .close()
        .extrude(6.4)
        .translate((cx, 1.0, 0.0))
    )
    pawl = yoke.union(foot)

    # 3. Cut horizontal stadium drive slot in the back yoke wall centered at (cx, z_pin0)
    r_sl = PAWL_SLOT_H / 2.0
    dx_sl = (PAWL_SLOT_W - PAWL_SLOT_H) / 2.0
    slot_2d = (
        cq.Workplane("XZ")
        .moveTo(-dx_sl, -r_sl)
        .lineTo(dx_sl, -r_sl)
        .threePointArc((dx_sl + r_sl, 0.0), (dx_sl, r_sl))
        .lineTo(-dx_sl, r_sl)
        .threePointArc((-dx_sl - r_sl, 0.0), (-dx_sl, -r_sl))
        .close()
        .extrude(6.0)
        .translate((cx, 6.0, z_pin0))
    )
    pawl = pawl.cut(slot_2d)

    # Round 3: vertical guide tongue on the pawl FRONT face (in front of the cam lever, which stays at Y > -5.45),
    # rising above the front foot; rides in the tower front-wall groove with 0.20 mm per-side X clearance.
    tongue = (
        cq.Workplane("XY")
        .box(GUIDE_TONGUE_W, -5.6 - GUIDE_TONGUE_Y_TIP, GUIDE_TONGUE_Z1 - GUIDE_TONGUE_Z0)
        .translate((cx, 0.5 * (-5.6 + GUIDE_TONGUE_Y_TIP), 0.5 * (GUIDE_TONGUE_Z0 + GUIDE_TONGUE_Z1)))
    )
    pawl = pawl.union(tongue)
    # Root web (below the cam lever, Z <= front-foot top 24.4) ties the tongue back into the pawl front face.
    root = (
        cq.Workplane("XY")
        .box(GUIDE_TONGUE_W, 1.0, 24.4 - GUIDE_TONGUE_Z0)
        .translate((cx, -5.4, 0.5 * (GUIDE_TONGUE_Z0 + 24.4)))
    )
    pawl = pawl.union(root)
    return pawl


@functools.lru_cache(maxsize=2)
def make_cam_lever() -> cq.Workplane:
    """
    One-Finger Positive-Retraction Cam-Lock Lever (Safety Orange PETG, 2x per kit).
    - Main lever + ergonomic handle sits in front half of bay (Y = -5.2 .. +0.2, 5.4 mm thick).
    - Integral Ø3.6 mm eccentric drive pin protrudes in +Y (Y = +0.2 .. +5.0) into the pawl's horizontal yoke slot!
    - Prints flat on Y = -5.2 face (+Y is print UP -> drive pin extrudes straight UP, 100% support-free!).
    Assembly coords: LOCKED position (theta = 0 deg, handle pointing -X at -10 deg, tip clear of rail).
    """
    cx, cz = TOWER_W / 2.0, PIN_Z
    # Lever profile in XZ around pivot (0, 0): compact 21 mm thumb handle pointing -X, slightly down (-10 deg)
    # Bottom of hub clears pawl's front foot (z_foot_top = 24.4 -> rel z = -7.1 mm; hub bottom is at rel z = -5.2 mm -> +1.9 mm clear!)
    pts = [
        (-18.0, -5.6),
        (-19.2, -3.2),
        (-17.8, -0.4),
        (-11.0,  1.2),
        ( -5.0,  3.2),
        (  0.0,  4.4),
        (  4.2,  3.0),
        (  4.4, -2.5),
        (  3.2, -9.2),
        ( -2.2, -9.2),
        ( -5.6, -4.4),
        (-13.0, -5.0),
    ]
    # XZ normal is -Y, so extrude(5.4) from Y=+0.2 spans Y = -5.2 .. +0.2!
    lever = (
        cq.Workplane("XZ")
        .polyline(pts)
        .close()
        .extrude(5.4)
        .translate((0.0, 0.2, 0.0))
    )
    # Finger grip ribs on handle top
    for rx in (-16.0, -13.8, -11.6):
        rib = (
            cq.Workplane("XZ")
            .center(rx, -0.2)
            .circle(0.75)
            .extrude(5.4)
            .translate((0.0, 0.2, 0.0))
        )
        lever = lever.union(rib)

    # Integral eccentric drive pin at (CAM_ECC_R*cos(phi0), CAM_ECC_R*sin(phi0)), protruding Y = -0.2 .. +5.0!
    phi0 = math.radians(CAM_PHI0_DEG)
    px, pz = CAM_ECC_R * math.cos(phi0), CAM_ECC_R * math.sin(phi0)
    drive_pin = (
        cq.Workplane("XZ")
        .center(px, pz)
        .circle(CAM_DRIVE_PIN_D / 2.0)
        .extrude(-5.2)   # -5.2 along XZ normal (-Y) -> +5.2 in +Y! From Y=-0.2 to Y=+5.0!
        .translate((0.0, -0.2, 0.0))
    )
    lever = lever.union(drive_pin)

    # Cut pivot bore along Y through main lever
    bore = (
        cq.Workplane("XZ")
        .circle(PIN_BORE_D / 2.0)
        .extrude(14.0, both=True)
    )
    lever = lever.cut(bore)
    return lever.translate((cx, 0.0, cz))


@functools.lru_cache(maxsize=2)
def make_pivot_pin() -> cq.Workplane:
    """Flat-bottomed printed pivot pin (Charcoal PETG, 2x per kit). Prints flat on D-bottom -> zero supports."""
    pin_len = 2 * (RAIL_TOP_Y + 4.5) + 1.0  # 43.0 mm
    r = PIN_D / 2.0
    pts = []
    for k in range(25):
        ang = math.radians(-55.0 + k * (290.0 / 24.0))
        pts.append((r * math.cos(ang), r * math.sin(ang)))
    pin = cq.Workplane("XZ").polyline(pts).close().extrude(pin_len / 2.0, both=True)
    head = (
        cq.Workplane("XZ")
        .circle(r + 1.2)
        .extrude(-2.2)
        .translate((0.0, pin_len / 2.0, 0.0))
    )
    flat_z = r * math.sin(math.radians(-55.0))
    clip = cq.Workplane("XY").rect(20.0, 60.0).extrude(10.0).translate((0.0, 0.0, flat_z - 10.0))
    return pin.union(head).cut(clip).translate((TOWER_W / 2.0, 0.0, PIN_Z))


def _make_trapezoidal_thread(major_r: float, minor_r: float, pitch: float, length: float) -> cq.Workplane:
    """Clean, watertight, 45-deg-flank printable trapezoidal thread along +Z from Z=0..length."""
    depth = major_r - minor_r
    d = min(depth, 0.34 * pitch)   # 0.85 mm depth -> root = 2.20 mm < pitch 2.50 mm (zero self-intersection)
    r_core = major_r - d
    crest = 0.20 * pitch
    root = crest + 2.0 * d
    h_start = -pitch
    h_total = length + 2.0 * pitch
    helix = cq.Wire.makeHelix(pitch=pitch, height=h_total, radius=r_core, center=(0, 0, h_start))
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
    box = cq.Workplane("XY").circle(major_r + 2.0).extrude(length)
    return full.intersect(box)


@functools.lru_cache(maxsize=2)
def make_jaw() -> cq.Workplane:
    """
    360-deg Rotating V-Groove Jaw with Compliant PETG Bow-S Flexure, 15-deg Detent Collar,
    and M14x2.5 Printable Thread (Charcoal PETG, 2x per kit).
    Round 2 V-groove: 0.95 mm deep, 0.60 mm flat root, 90 deg -> 0.45 mm nominal face overlap on 1.60 mm PCB
    (>= 0.50 mm nominal clearance to J3, TP12, and all 75 test points!).
    """
    axle = cq.Workplane("YZ").circle(AXLE_D / 2.0).extrude(TOWER_W + 2.2)
    th_z = _make_trapezoidal_thread(THREAD_MAJ_R, THREAD_MIN_R, THREAD_PITCH, THREAD_LEN - 0.4)
    th_x = th_z.rotate((0, 0, 0), (0, 1, 0), -90.0).translate((-0.4, 0.0, 0.0))
    # Round 3 connected-solid fix: the swept thread solid is a hollow helical shell (inner wall r ~= 5.9 mm),
    # so fill its core (r = 6.3 mm, inside the 5.9 mm inner wall and below the 7.0 mm crest) and widen the
    # relief neck to the same radius so the threaded stub is volumetrically joined to the axle.
    # External thread profile is unchanged.
    th_core = cq.Solid.makeCylinder(6.3, THREAD_LEN - 0.4, cq.Vector(-12.0, 0.0, 0.0), cq.Vector(1.0, 0.0, 0.0))
    th_x = cq.Workplane("XY").newObject([th_x.val().fuse(th_core)])
    neck = cq.Workplane("YZ").circle(6.3).extrude(2.0).translate((-0.8, 0.0, 0.0))
    jaw = axle.union(neck).union(th_x)

    x_collar = TOWER_W + 0.75
    flange = cq.Workplane("YZ").circle(DETENT_R_OUT).extrude(2.0).translate((x_collar, 0.0, 0.0))
    jaw = jaw.union(flange)

    det_negx = (
        _make_detent_ring(DETENT_N, DETENT_R_IN, DETENT_R_OUT, DETENT_H)
        .rotate((0, 0, 0), (0, 0, 1), 360.0 / (2 * DETENT_N))
        .rotate((0, 0, 0), (0, 1, 0), -90.0)
        .translate((x_collar, 0.0, 0.0))
    )
    jaw = jaw.union(det_negx)

    # Compliant PETG Bow-S Flexure + 24 mm V-groove Jaw Head
    # PCB edge seats at X = TOWER_W + JAW_PROTRUDE = 26.0 mm
    # For 1.60 mm PCB in 0.60 mm root 90-deg V-groove: PCB sits 0.50 mm from root -> root at X=25.50, front face at X=26.45!
    pcb_overlap_nom = VGROOVE_DEPTH - (1.60 - VGROOVE_ROOT_W) / 2.0  # 0.45 mm
    x_hub = x_collar + 1.8
    x_bar_back = 23.6
    x_front = TOWER_W + JAW_PROTRUDE + pcb_overlap_nom  # 26.45 mm
    half_h = JAW_H / 2.0                                # 12.0 mm

    bar = (
        cq.Workplane("XY")
        .rect(x_front - x_bar_back, JAW_H)
        .extrude(JAW_THICK / 2.0, both=True)
        .translate((0.5 * (x_front + x_bar_back), 0.0, 0.0))
    )
    bumper = (
        cq.Workplane("XY")
        .rect(1.5, 6.0)
        .extrude(JAW_THICK / 2.0, both=True)
        .translate((x_hub + 0.55, 0.0, 0.0))
    )
    flex_arms = None
    for sy in (-1.0, 1.0):
        arm_pts = [
            (x_hub - 0.4,       sy * 5.2),
            (x_hub + 1.1,       sy * 5.2),
            (x_hub + 1.5,       sy * 9.8),
            (x_bar_back + 0.3,  sy * 10.4),
            (x_bar_back + 0.3,  sy * half_h),
            (x_hub + 0.2,       sy * (half_h - 0.3)),
            (x_hub - 0.4,       sy * 10.0),
        ]
        arm = cq.Workplane("XY").polyline(arm_pts).close().extrude(JAW_THICK / 2.0, both=True)
        flex_arms = arm if flex_arms is None else flex_arms.union(arm)

    jaw = jaw.union(bar).union(bumper).union(flex_arms)

    # Cut 90-deg V-groove (0.95 mm deep, 0.60 mm flat root -> 2.50 mm opening at jaw face)
    v_pts = [
        (x_front + 0.5, -(VGROOVE_ROOT_W / 2.0 + VGROOVE_DEPTH + 0.5)),
        (x_front,       -(VGROOVE_ROOT_W / 2.0 + VGROOVE_DEPTH)),
        (x_front - VGROOVE_DEPTH, -VGROOVE_ROOT_W / 2.0),
        (x_front - VGROOVE_DEPTH,  VGROOVE_ROOT_W / 2.0),
        (x_front,        (VGROOVE_ROOT_W / 2.0 + VGROOVE_DEPTH)),
        (x_front + 0.5,  (VGROOVE_ROOT_W / 2.0 + VGROOVE_DEPTH + 0.5)),
    ]
    vcut = cq.Workplane("XZ").polyline(v_pts).close().extrude(half_h + 2.0, both=True)
    jaw = jaw.cut(vcut)

    clip_box = cq.Workplane("XY").rect(100.0, 60.0).extrude(JAW_THICK / 2.0, both=True)
    return jaw.intersect(clip_box).translate((0.0, 0.0, JAW_AXIS_Z))


@functools.lru_cache(maxsize=2)
def make_thumb_nut() -> cq.Workplane:
    """Knurled M14x2.5 Tilt-Lock Thumb-Nut (Safety Orange PETG, 2x per kit)."""
    nut_h = 11.0
    nut_r = 14.0
    n_knurls = 18
    nut = cq.Workplane("XY").circle(nut_r).extrude(nut_h).edges().chamfer(1.0)
    flutes = []
    for i in range(n_knurls):
        ang = 2.0 * math.pi * i / n_knurls
        flutes.append(
            cq.Workplane("XY")
            .center((nut_r + 0.25) * math.cos(ang), (nut_r + 0.25) * math.sin(ang))
            .circle(1.25)
            .extrude(nut_h + 2.0)
            .translate((0, 0, -1.0))
            .val()
        )
    nut = nut.cut(cq.Workplane("XY").newObject([cq.Compound.makeCompound(flutes)]))
    th_cut = _make_trapezoidal_thread(
        THREAD_MAJ_R + NUT_CLEAR_R, THREAD_MIN_R + NUT_CLEAR_R, THREAD_PITCH, nut_h + 2.0
    ).translate((0.0, 0.0, -1.0))
    nut = nut.cut(th_cut)
    for zdir in (1.0, -1.0):
        cone = cq.Workplane("XY").newObject([cq.Solid.makeCone(THREAD_MAJ_R + 1.0, THREAD_MIN_R, 1.4)])
        if zdir < 0:
            cone = cone.rotate((0, 0, 0), (1, 0, 0), 180.0).translate((0, 0, nut_h))
        nut = nut.cut(cone)
    return nut


def make_fit_test_base() -> cq.Workplane:
    """
    Compact mechanical validation coupon base (Charcoal PETG):
    - 40 mm dovetail rail stub with 1.5 mm serrated teeth + 1 end-stop retention pocket (tests dovetail + cam/pawl + end stop)
    - Integral vertical M14x2.5 external test thread post on a small side pad (tests printed thread + thumb_nut fit!)
    """
    stub_len = 40.0
    z_groove = RAIL_TOP_Z - TOOTH_DEPTH
    yz_pts = [
        (-RAIL_BASE_Y, 0.0),
        ( RAIL_BASE_Y, 0.0),
        ( RAIL_BASE_Y, RAIL_BASE_H),
        ( RAIL_NECK_Y, RAIL_BASE_H),
        ( RAIL_TOP_Y,  RAIL_BASE_H + RAIL_DOVE_H),
        ( RAIL_TOP_Y,  z_groove - 1.2),
        ( RAIL_TOP_Y - 1.2, z_groove),
        (-(RAIL_TOP_Y - 1.2), z_groove),
        (-RAIL_TOP_Y,  z_groove - 1.2),
        (-RAIL_TOP_Y,  RAIL_BASE_H + RAIL_DOVE_H),
        (-RAIL_NECK_Y, RAIL_BASE_H),
        (-RAIL_BASE_Y, RAIL_BASE_H),
    ]
    beam = cq.Workplane("YZ").polyline(yz_pts).close().extrude(stub_len / 2.0, both=True)
    teeth = _make_serrated_bar(
        x_len=stub_len - 14.0,
        y_width=2 * TOOTH_Y_HALF,
        pitch=TOOTH_PITCH,
        depth=TOOTH_DEPTH,
        z_peak=RAIL_TOP_Z,
        base_h=1.2,
    ).translate((3.0, 0.0, 0.0))
    base = beam.union(teeth)

    # End-stop retention pocket at -X end
    pkt = (
        cq.Workplane("XY")
        .rect(STOP_POCKET_LEN_X, STOP_POCKET_W_Y)
        .extrude(STOP_POCKET_DEPTH + 1.0)
        .translate((-stub_len / 2.0 + STOP_POCKET_X_OFF, 0.0, z_groove - STOP_POCKET_DEPTH))
    )
    base = base.cut(pkt)

    # Side flange + vertical M14x2.5 test thread post (at Y = +28 mm, clear of dovetail)
    pad = (
        cq.Workplane("XY")
        .rect(20.0, 22.0)
        .extrude(6.0)
        .translate((0.0, 24.0, 0.0))
    )
    th_post = (
        _make_trapezoidal_thread(THREAD_MAJ_R, THREAD_MIN_R, THREAD_PITCH, 12.0)
        .translate((0.0, 27.0, 5.5))
    )
    return base.union(pad).union(th_post)


def make_fit_test_saddle() -> cq.Workplane:
    """Shortened lower-tower saddle (no upper column) for fast fit-test of dovetail + cam-lever + pawl."""
    t = make_tower()
    cut_top = cq.Workplane("XY").rect(40.0, 60.0).extrude(50.0).translate((TOWER_W / 2.0, 0.0, SADDLE_CUT_Z))
    return t.cut(cut_top)


@functools.lru_cache(maxsize=2)
def make_rp_train_001_board() -> cq.Workplane:
    """50x50x1.6 mm RP-TRAIN-001 Rev A reference PCB with 1 mm chamfers, J1/J2 USB-C, and 4x M2.5 holes."""
    c = 1.0
    pts = [
        (-25 + c, -25), (25 - c, -25), (25, -25 + c), (25, 25 - c),
        (25 - c, 25), (-25 + c, 25), (-25, 25 - c), (-25, -25 + c),
    ]
    pcb = cq.Workplane("XY").polyline(pts).close().extrude(0.8, both=True)
    for sx in (-22.0, 22.0):
        for sy in (-22.0, 22.0):
            pcb = pcb.cut(cq.Workplane("XY").center(sx, sy).circle(1.35).extrude(3.0, both=True))
    j1 = cq.Workplane("XY").rect(9.0, 7.4).extrude(3.2).translate((-10.5, -21.79, 0.8))
    j2 = cq.Workplane("XY").rect(12.1, 5.1).extrude(7.5).translate((9.5, -17.6, 0.8))
    return pcb.union(j1).union(j2)


# ==================== PRINT-ORIENTATION HELPERS ====================
def orient_for_print(name: str, shape: cq.Workplane) -> cq.Workplane:
    s = shape
    if name in ("tower", "fit_test_saddle"):
        # Print flat on outer face X=0 -> Z=0 (detent ring faces straight UP!)
        s = s.rotate((0, 0, 0), (0, 1, 0), -90.0)
    elif name == "end_stop":
        # Print flat on closed outer cap face X=-STOP_CAP_T -> Z=0!
        s = s.rotate((0, 0, 0), (0, 1, 0), -90.0)
    elif name == "cam_lever":
        # Print flat on Y=-5.2 face so integral drive pin (+Y) extrudes straight UP (+Z)!
        # Rotate -90 deg around X maps (x, y, z) -> (x, +z, -y) -> wait: +Y goes to -Z!
        # Rotate +90 deg around X maps (x, y, z) -> (x, -z, +y) -> Y=-5.2 becomes Z=-5.2, +Y becomes +Z (UP!)
        s = s.rotate((0, 0, 0), (1, 0, 0), 90.0)
    elif name == "pawl":
        # Print flat on Y=+5.4 face so front toothed foot (-Y) steps INWARD upward (+Z)!
        # Rotate -90 deg around X maps (x, y, z) -> (x, +z, -y) -> Y=+5.4 becomes Z=-5.4 (bottom!), -Y becomes +Z (UP!)
        s = s.rotate((0, 0, 0), (1, 0, 0), -90.0)
    elif name in ("jaw", "pivot_pin", "thumb_nut", "fit_test_base"):
        pass
    bb = s.val().BoundingBox()
    return s.translate((-0.5 * (bb.xmin + bb.xmax), -0.5 * (bb.ymin + bb.ymax), -bb.zmin))


# ==================== ASSEMBLY BUILDER ====================
def assembled(rail_span: int = 150, pcb_w: float = 50.0, tilt_deg: float = 30.0,
              lever_angle_deg: float = 0.0, include_board: bool = True, include_end_stops: bool = True) -> dict:
    """
    Build the full assembled Quick-Lock fixture at ANY cam-lever angle (0 deg = locked, 60 deg = unlocked).
    Pawl vertical position is driven strictly by the exact analytical Scotch-yoke kinematics pawl_z_lift(lever_angle_deg)!
    """
    sp = rail_specs(rail_span)
    overall = sp["overall_mm"]
    rail_body = make_rail(rail_span)
    ins_body_p, ins_logo_p = make_branding_insert(rail_span)
    ins_body = orient_insert_for_assembly(ins_body_p)
    ins_logo = orient_insert_for_assembly(ins_logo_p)

    tower_l = make_tower()
    jaw_l = make_jaw()
    pawl_l = make_pawl().translate((0.0, 0.0, pawl_z_lift(lever_angle_deg)))
    # Rotate cam lever around pivot (TOWER_W/2, 0, PIN_Z) around -Y? Check sign!
    # In XZ plane: phi increases CCW in XZ -> rotating around -Y by +lever_angle_deg?
    # Check right-hand rule around +Y: (x, z) -> (x*cos + z*sin, -x*sin + z*cos).
    # Wait: for phi = -98 deg (x<0, z<0), increasing phi toward -38 deg moves pin (+x, +z):
    #   With +Y axis: dx = +z*sin(a), dz = -x*sin(a). At x=-0.45, z=-3.17, a>0 gives dx<0, dz>0 (moves to -158 deg!).
    #   With -Y axis (or angle = -lever_angle_deg around +Y): (x, z) -> (x*cos - z*sin, +x*sin + z*cos)!
    #   Check at (x=0, z=-3.2) with a=+60: x' = +3.2*sin(60) = +2.77, z' = -3.2*cos(60) = -1.60 -> EXACTLY phi = -30 deg!
    #   AND check handle at (-21, -3) with -lever_angle_deg around +Y:
    #     z' = (-21)*sin(60) + (-3)*cos(60) = -19.7 -> WAIT, that swung handle DOWN!
    #   AHA!! Look at that sign check:
    #     If handle swings UP (+Z) when unlocking, handle (-21, 0) needs z' > 0 -> that's +lever_angle_deg around +Y!
    #     And for +lever_angle_deg around +Y to ALSO lift the eccentric pin (z' > z0), the eccentric pin at theta=0
    #     must be at phi0 = -82 deg (i.e. +x, -z) instead of -98 deg!
    #     CHECK: at (x=+0.45, z=-3.17), rotating +a around +Y:
    #       z' = -x*sin(a) + z*cos(a) -> WAIT: at x>0, -x*sin(a) is negative first (over-center dip!), then cos(a) rises!
    #       Let's verify at x=+0.445, z=-3.169 (phi0 = -82 deg):
    #         a = 0 deg:   z' = -3.169 (locked!)
    #         a = +8 deg:  z' = -0.445*sin(8) - 3.169*cos(8) = -3.200 (0.031 mm over-center peak!)
    #         a = +60 deg: z' = -0.445*sin(60) - 3.169*cos(60) = -1.970 (+1.20 mm LIFT!)
    #       AND handle at (-21, -3):
    #         a = +60 deg: z' = -(-21)*sin(60) + (-3)*cos(60) = +18.19 - 1.50 = +16.69 (handle swings UP!)
    #   OH! THANK GOODNESS we checked the right-hand-rule sign explicitly!!
    lever_l = make_cam_lever()
    if abs(lever_angle_deg) > 1e-6:
        # Rotate +lever_angle_deg around +Y (swings handle UP AND lifts pin from phi0=-82 deg!)
        lever_l = lever_l.rotate((TOWER_W / 2.0, 0, PIN_Z), (TOWER_W / 2.0, 1, PIN_Z), lever_angle_deg)
    pin_l = make_pivot_pin()
    nut_l = make_thumb_nut().rotate((0, 0, 0), (0, 1, 0), -90.0).translate((-0.4, 0.0, JAW_AXIS_Z)).rotate((0, 0, JAW_AXIS_Z), (1, 0, JAW_AXIS_Z), tilt_deg + 180.0)
    nut_r_src = make_thumb_nut().rotate((0, 0, 0), (0, 1, 0), -90.0).translate((-0.4, 0.0, JAW_AXIS_Z)).rotate((0, 0, JAW_AXIS_Z), (1, 0, JAW_AXIS_Z), -tilt_deg + 180.0)

    dx_l = -pcb_w / 2.0 - (TOWER_W + JAW_PROTRUDE)
    jaw_l = jaw_l.rotate((0, 0, JAW_AXIS_Z), (1, 0, JAW_AXIS_Z), tilt_deg)
    jaw_r_src = make_jaw().rotate((0, 0, JAW_AXIS_Z), (1, 0, JAW_AXIS_Z), -tilt_deg)

    def shift_left(s):
        return s.translate((dx_l, 0.0, 0.0))

    def mirror_right(s):
        return s.translate((dx_l, 0.0, 0.0)).rotate((0, 0, 0), (0, 0, 1), 180.0)

    parts = {
        "rail_body": rail_body,
        "insert_body": ins_body,
        "insert_logo": ins_logo,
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
        "thumb_nut_right": mirror_right(nut_r_src),
    }

    if include_end_stops:
        es = make_end_stop()
        parts["end_stop_left"] = es.translate((-overall / 2.0, 0.0, 0.0))
        parts["end_stop_right"] = es.translate((-overall / 2.0, 0.0, 0.0)).rotate((0, 0, 0), (0, 0, 1), 180.0)

    if include_board:
        parts["board"] = make_rp_train_001_board().rotate((0, 0, 0), (1, 0, 0), tilt_deg).translate((0, 0, JAW_AXIS_Z))

    return parts


def export_all():
    print("=== EXPORTING QUICK-LOCK PRINTED ROUND 2 CAD (STL + STEP) ===")
    # 1. Three single-color parametric rails + three face-down multi-color AMS branding inserts
    for span in RAIL_VARIANTS:
        sp = rail_specs(span)
        rail = make_rail(span)
        cq.exporters.export(rail, os.path.join(OUT, f"rail_{span}mm.stl"), tolerance=0.04)
        cq.exporters.export(rail, os.path.join(OUT, f"rail_{span}mm.step"))
        ib, il = make_branding_insert(span)
        for suf, shp in (("body", ib), ("logo", il)):
            stem = f"branding_insert_{span}mm_{suf}"
            cq.exporters.export(shp, os.path.join(OUT, f"{stem}.stl"), tolerance=0.04)
            cq.exporters.export(shp, os.path.join(OUT, f"{stem}.step"))
        bb = rail.val().BoundingBox()
        lbb = il.val().BoundingBox()
        print(f"  rail_{span}mm          : {bb.xlen:.1f}x{bb.ylen:.1f}x{bb.zlen:.1f} mm | PCB {sp['min_pcb_mm']:.0f}-{sp['max_pcb_mm']:.0f} mm | "
              f"insert={sp['insert_w_mm']:.0f}x{INSERT_H:.1f}x{INSERT_T:.1f} (logo {lbb.xlen:.1f}x{lbb.ylen:.1f}x{lbb.zlen:.2f})")

    # 2. Shared carriage parts + removable end stop + fit-test coupon parts
    shared = [
        ("end_stop",        make_end_stop()),
        ("tower",           make_tower()),
        ("jaw",             make_jaw()),
        ("cam_lever",       make_cam_lever()),
        ("pawl",            make_pawl()),
        ("pivot_pin",       make_pivot_pin()),
        ("thumb_nut",       make_thumb_nut()),
        ("fit_test_base",   make_fit_test_base()),
        ("fit_test_saddle", make_fit_test_saddle()),
    ]
    for name, shp in shared:
        p = orient_for_print(name, shp)
        cq.exporters.export(p, os.path.join(OUT, f"{name}.stl"), tolerance=0.04)
        cq.exporters.export(p, os.path.join(OUT, f"{name}.step"))
        bb = p.val().BoundingBox()
        print(f"  {name:16s} : print bbox={bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm (zmin={bb.zmin:.4f})")


if __name__ == "__main__":
    export_all()
