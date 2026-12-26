"""
RP-TRAIN-001 Rev A - Concept B fixture: rotating turntable base + tilting clamp frame with sliding jaws.
Parametric CadQuery source. Run with the CadQuery venv python. Writes STEP/STL to ../step.

Frames
------
Board (KiCad) coords: x right, y down, origin at board corner. Model frame for the clamp:
  X = x_k - 25, Y = 25 - y_k, Z = 0 at the board BOTTOM face.
  => J1 mating edge (y_k = 50) is at model Y = -25 (front, kept open); board top edge (y_k = 0) at Y = +25.
"""
import math
import os
import cadquery as cq

# ============================== PARAMS ==============================
# --- board (measured from 42ab58f RP-TRAIN-001.kicad_pcb) ---
BOARD_W = 50.0
BOARD_H = 50.0
BOARD_T = 1.6
BOARD_W_MIN, BOARD_W_MAX = 49.5, 50.5      # accepted width range
BOARD_T_MIN, BOARD_T_MAX = 1.4, 1.8        # accepted thickness range
BOARD_CHAMFER = 1.0
J1_OVERHANG = 0.49                         # J1 body beyond front edge
PIN_PROTRUSION = 1.4                       # header pins below bottom face
PIN_SOLDER = 0.6

# --- fits ---
EDGE_CLEAR = 0.30          # nominal board edge to clamp side wall
SLIDE_CLEAR = 0.25         # sliding fits 0.2-0.3
PIVOT_CLEAR = 0.20         # pivot fits 0.15-0.2 (diametral)
UNDERSIDE_CLEAR = 5.0      # min free space below board bottom (>= 1.4 pin + 0.6 solder + 3.0)

# --- base / turntable ---
BASE_D = 180.0
BASE_T = 12.0
RIM_H = 4.0
RIM_INNER_R = 76.2
TT_D = 150.0
TT_T = 8.0
PIVOT_PIN_D = 10.0
DETENTS = 12
FOOT_D = 12.0
FOOT_DEPTH = 2.0
COIN_D = 25.0
COIN_DEPTH = 3.5

# --- uprights / tilt ---
TILT_MIN, TILT_MAX = 0.0, 75.0
UPRIGHT_T = 8.0
UPRIGHT_FLANGE_W = 10.0    # outward flange beyond main web (total X = 18)
UPRIGHT_FLANGE_H = 8.0
UPRIGHT_INNER_X = 46.0
UPRIGHT_BOLT_X_LOCAL = UPRIGHT_T + UPRIGHT_FLANGE_W / 2   # 13.0 -> world |X| = 59.0
UPRIGHT_BOLT_Y = 14.0
PIVOT_Z_ABOVE_TT = 40.0
M3_CLEAR_D = 3.4

# --- clamp frame (local coords, Z=0 board bottom) ---
FRAME_OUT_X = 44.5
FRAME_BACK_Y = 41.0
FRAME_FRONT_Y = -33.0
FRAME_BOT = -9.8           # deep enough for captive sliding nut track + 45 deg taper + 1.7 mm slot roof
CHAN_FLOOR = -4.2          # jaw channel floor
BEAM_TOP = -1.6            # stencil ring seat: ring top = BEAM_TOP + RING_T = 1.6 = board top
WALL_IN_X = BOARD_W / 2 + EDGE_CLEAR      # 25.3
WALL_TOP = 0.0             # flush with board bottom; stencil ring registers over it with 1.6 mm top wall
PIVOT_LOCAL = (0.0, 40.0, -3.2)   # tilt axis in clamp local coords (behind back beam)
KNUCKLE_D = 12.0           # bottom at -9.2 > FRAME_BOT (-9.8), sits flat on bed
KNUCKLE_W = 90.0           # spans -45..+45, leaving 1.0 mm/side for M3 friction washers to uprights at +-46

# --- jaws ---
CHAN_Y = (-23.0, 23.0)
JAW_LIP_REACH = 2.5        # short lip reaches 2.5 mm inboard (|X| = 22.5)
JAW_LIP_Z0 = 2.0           # underside of lips: clears max board thickness 1.8 + 0.2
JAW_TOP_Z = 8.3            # flat print face when printed upside down (Z_bed = 0)
JAW_RISER_W = 5.0
JAW_LOCK_X = 39.0          # nominal X of jaw locking screw in slide plate
JAW_SLOT_X = (36.5, 42.0)  # 6.0 mm travel in clamp channel floor (-2.0 inward, +4.0 outward)
HOLDDOWN_X = 25.2          # M3 hold-down screw center (Ø3.0 tip engages 1.3 mm of board edge; boss >=1.05 mm from TP38)
HOLDDOWN_BOSS_IN_X = 20.3  # |X| inner face of long-lip nut boss (x_k = 4.7 left, 45.3 right)
NUT_AF = 5.5
NUT_T = 2.4
NUT_SLOT_W = NUT_AF + 0.3  # 5.8 mm
NUT_SLOT_H = NUT_T + 0.3   # 2.7 mm

# --- stencil ring ---
RING_T = 3.2
RING_OUT_X = 86.0
RING_OUT_Y = 76.0
RING_OPEN_CLEAR = 0.30

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "step")

# Jaw lip windows, KiCad y (chosen in gaps between edge test points / pads)
LIPS_LEFT_YK = [(5.6, 9.6), (36.4, 45.4)]   # long lip 9.0 mm wide -> 1.6 mm wall around 5.8 mm nut slot
LIPS_RIGHT_YK = [(5.6, 10.0), (35.0, 44.4)] # long lip 9.4 mm wide -> 1.8 mm wall around 5.8 mm nut slot

# Bottom support ledges, KiCad coords (x0, x1, y0, y1); left interrupted at J3.1 / B.Cu track y 31.0-35.0
LEDGE_LEFT = [(0.0, 2.2, 6.0, 30.4), (0.0, 2.2, 35.6, 44.5)]
LEDGE_RIGHT = [(47.8, 50.0, 6.0, 44.5)]


def ky(yk):
    return 25.0 - yk


def kx(xk):
    return xk - 25.0


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl_z(d, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").circle(d / 2).extrude(z1 - z0).translate((x, y, z0))


def cyl_x(d, x0, x1, y=0.0, z=0.0):
    return cq.Workplane("YZ").circle(d / 2).extrude(x1 - x0).translate((x0, y, z))


def hex_z(af, z0, z1, x=0.0, y=0.0):
    r = af / math.sqrt(3.0)
    return cq.Workplane("XY").polygon(6, 2 * r).extrude(z1 - z0).translate((x, y, z0))


def lip_windows(side):
    wins = LIPS_LEFT_YK if side < 0 else LIPS_RIGHT_YK
    return [(ky(b), ky(a)) for (a, b) in wins]   # (Y0, Y1) in model coords


# ============================== BASE ==============================
def make_base():
    R = BASE_D / 2
    base = cq.Workplane("XY").circle(R).extrude(BASE_T)
    base = base.union(cq.Workplane("XY").circle(R).circle(RIM_INNER_R).extrude(RIM_H).translate((0, 0, BASE_T)))
    # detent grooves (vertical, half-round) on rim inner face, every 30 deg
    for i in range(DETENTS):
        a = math.radians(i * 360.0 / DETENTS)
        base = base.cut(cyl_z(3.0, BASE_T - 0.01, BASE_T + RIM_H + 0.01,
                              RIM_INNER_R * math.cos(a), RIM_INNER_R * math.sin(a)))
    # index marks on rim top every 30 deg
    for i in range(DETENTS):
        m = box(RIM_INNER_R + 1.2, R - 1.2, -0.35, 0.35, BASE_T + RIM_H - 0.6, BASE_T + RIM_H + 0.01)
        base = base.cut(m.rotate((0, 0, 0), (0, 0, 1), i * 360.0 / DETENTS))
    # printed pivot pin (turntable drops over it)
    base = base.union(cyl_z(PIVOT_PIN_D, BASE_T - 0.01, BASE_T + TT_T - 0.4))
    # underside recesses: rubber feet + coin/weight pockets
    for i in range(4):
        a = math.radians(45 + 90 * i)
        base = base.cut(cyl_z(FOOT_D, -0.01, FOOT_DEPTH, 80 * math.cos(a), 80 * math.sin(a)))
    for i in range(4):
        a = math.radians(90 * i)
        base = base.cut(cyl_z(COIN_D, -0.01, COIN_DEPTH, 48 * math.cos(a), 48 * math.sin(a)))
    base = base.cut(cyl_z(16.0, -0.01, COIN_DEPTH))
    return base


# ============================== TURNTABLE ==============================
def make_turntable():
    R = TT_D / 2
    tt = cq.Workplane("XY").circle(R).extrude(TT_T)
    tt = tt.cut(cyl_z(PIVOT_PIN_D + PIVOT_CLEAR, -0.01, TT_T + 0.01))
    # cantilever detent finger along +X: slot separates finger from disc
    tt = tt.cut(box(56.0, R + 0.01, 2.6, 4.2, -0.01, TT_T + 0.01))
    # finger extension + bump reaching the rim grooves
    tt = tt.union(box(R - 6.0, RIM_INNER_R - 1.2, -1.6, 2.6, 0, TT_T))
    bump_c = RIM_INNER_R - 0.15
    bump = cyl_z(3.0, 0, TT_T, bump_c, 0).intersect(box(bump_c, bump_c + 2.0, -2, 2, -0.1, TT_T + 0.1))
    tt = tt.union(bump).union(box(RIM_INNER_R - 1.4, bump_c, -1.0, 1.0, 0, TT_T))
    # pointer groove at 90 deg
    ptr = box(-0.4, 0.4, R - 8, R - 1.0, TT_T - 0.6, TT_T + 0.01)
    tt = tt.cut(ptr.rotate((0, 0, 0), (0, 0, 1), 90))
    # upright flange mounting: M3 clearance + captive nut pocket from underside at |X|=59, Y=+-14
    for sx in (-1, 1):
        for yy in (-UPRIGHT_BOLT_Y, UPRIGHT_BOLT_Y):
            x = sx * (UPRIGHT_INNER_X + UPRIGHT_BOLT_X_LOCAL)
            tt = tt.cut(cyl_z(M3_CLEAR_D, -0.01, TT_T + 0.01, x, yy))
            tt = tt.cut(hex_z(NUT_SLOT_W, -0.01, NUT_SLOT_H, x, yy))
    return tt


# ============================== UPRIGHT ==============================
def make_upright(scale=True):
    """Upright in assembly orientation (inner face at X=0, outer flange X=8..18). Print laid flat on X=0."""
    T = UPRIGHT_T
    P = PIVOT_Z_ABOVE_TT
    up = (cq.Workplane("YZ")
          .moveTo(-26, 0).lineTo(26, 0).lineTo(26, P - 8)
          .threePointArc((0, P + 12.0), (-26, P - 8))
          .close().extrude(T))
    # outward mounting flange for accessible top-down M3 bolts into turntable captive nuts
    up = up.union(box(T - 0.01, T + UPRIGHT_FLANGE_W, -22.0, 22.0, 0.0, UPRIGHT_FLANGE_H))
    # pivot M3 clearance hole
    up = up.cut(cyl_x(M3_CLEAR_D, -0.01, T + 0.01, 0, P))
    # flange mounting M3 clearance holes
    for yy in (-UPRIGHT_BOLT_Y, UPRIGHT_BOLT_Y):
        up = up.cut(cyl_z(M3_CLEAR_D, -0.01, UPRIGHT_FLANGE_H + 0.01, UPRIGHT_BOLT_X_LOCAL, yy))
    if scale:
        # symmetric 0..75 deg angle ticks every 15 deg on outer face (X = T) so left/right share one STL
        for sgn in (-1, 1):
            for i in range(0, 6):
                if sgn == -1 and i == 0:
                    continue
                ang = sgn * i * 15.0
                L0, L1 = 15.0, (20.0 if i % 2 == 0 else 18.0)
                tick = box(T - 0.6, T + 0.01, -0.4, 0.4, L0, L1)
                tick = tick.rotate((0, 0, 0), (1, 0, 0), ang).translate((0, 0, P))
                up = up.cut(tick)
    return up


# ============================== CLAMP FRAME ==============================
def make_clamp():
    X = FRAME_OUT_X
    z0, zb = FRAME_BOT, BEAM_TOP
    fr = box(-X, -WALL_IN_X, FRAME_FRONT_Y, FRAME_BACK_Y, z0, zb)
    fr = fr.union(box(WALL_IN_X, X, FRAME_FRONT_Y, FRAME_BACK_Y, z0, zb))
    fr = fr.union(box(-X, X, 25.0 + EDGE_CLEAR, FRAME_BACK_Y, z0, zb))
    # low guide walls (WALL_TOP = 0.0) that guide jaws and register stencil ring
    for sx in (-1, 1):
        a, b = sorted((sx * WALL_IN_X, sx * (WALL_IN_X + 3.0)))
        fr = fr.union(box(a, b, -27.0, 27.0, zb, WALL_TOP))
    # support ledges with 45 deg self-supporting underside chamfer (no supports)
    for (x0, x1, y0, y1) in LEDGE_LEFT + LEDGE_RIGHT:
        ya, yb = ky(y1), ky(y0)
        if x0 == 0.0:
            # left ledge: inner edge at kx(2.2) = -22.8, wall at -WALL_IN_X = -25.3 (span 2.5 mm)
            span = WALL_IN_X - abs(kx(x1))
            pts = [(-WALL_IN_X, 0.0), (kx(x1), 0.0), (kx(x1), -2.5), (-WALL_IN_X, -2.5 - span)]
        else:
            span = WALL_IN_X - abs(kx(x0))
            pts = [(WALL_IN_X, 0.0), (kx(x0), 0.0), (kx(x0), -2.5), (WALL_IN_X, -2.5 - span)]
        ledge = cq.Workplane("XZ").polyline(pts).close().extrude(yb - ya).translate((0, yb, 0))
        fr = fr.union(ledge)
    # full-width pivot knuckle on back (-45..+45) with flat bottom at FRAME_BOT
    px, py, pz = PIVOT_LOCAL
    kn = cyl_x(KNUCKLE_D, -KNUCKLE_W / 2, KNUCKLE_W / 2, py, pz)
    fr = fr.union(kn)
    fr = fr.union(box(-KNUCKLE_W / 2, KNUCKLE_W / 2, py - KNUCKLE_D / 2, FRAME_BACK_Y, z0, pz))
    fr = fr.cut(cyl_x(M3_CLEAR_D, -KNUCKLE_W / 2 - 0.01, KNUCKLE_W / 2 + 0.01, py, pz))
    # jaw channels + travel slots with self-supporting 45 deg captive sliding nut tracks
    for sx in (-1, 1):
        # open channel in side beam
        a, b = sorted((sx * (WALL_IN_X + 3.0), sx * (X + 0.01)))
        fr = fr.cut(box(a, b, CHAN_Y[0], CHAN_Y[1], CHAN_FLOOR, BEAM_TOP + 0.01))
        # travel slot in channel floor: X in [34.5, 40.5]
        s0, s1 = sorted((sx * JAW_SLOT_X[0], sx * JAW_SLOT_X[1]))
        # 1) bottom captive nut track (z0 .. z0+2.7 = -9.8..-7.1), width NUT_SLOT_W = 5.8
        z_nut_top = z0 + NUT_SLOT_H
        fr = fr.cut(box(s0 - 1.5, s1 + 1.5, -NUT_SLOT_W / 2, NUT_SLOT_W / 2, z0 - 0.01, z_nut_top))
        # 2) 45 deg taper from NUT_SLOT_W (5.8) to M3_CLEAR_D (3.4): height = 1.2 mm (-7.1..-5.9)
        taper_h = (NUT_SLOT_W - M3_CLEAR_D) / 2.0
        z_taper_top = z_nut_top + taper_h
        tpts = [
            (-NUT_SLOT_W / 2, z_nut_top),
            (NUT_SLOT_W / 2, z_nut_top),
            (M3_CLEAR_D / 2, z_taper_top),
            (-M3_CLEAR_D / 2, z_taper_top),
        ]
        taper = cq.Workplane("YZ").polyline(tpts).close().extrude(s1 - s0 + 3.0).translate((s0 - 1.5, 0, 0))
        fr = fr.cut(taper)
        # 3) upper M3 clearance slot (z_taper_top .. CHAN_FLOOR = -5.9..-4.2, thickness 1.7 mm >= 1.6)
        fr = fr.cut(box(s0, s1, -M3_CLEAR_D / 2, M3_CLEAR_D / 2, z_taper_top - 0.01, CHAN_FLOOR + 0.01))
    return fr


# ============================== JAWS ==============================
def make_jaw(side=-1):
    """Jaw in nominal closed position, clamp-local coords. side=-1 left, +1 right.
    Print upside down (z = JAW_TOP_Z on bed) for 100% support-free printing.
    """
    sx = side
    x_riser_in = WALL_IN_X + 3.0 + SLIDE_CLEAR         # 28.55
    x_riser_out = x_riser_in + JAW_RISER_W             # 33.55
    x_plate_out = FRAME_OUT_X - 1.0                    # 42.0
    y0_j, y1_j = CHAN_Y[0] + SLIDE_CLEAR, CHAN_Y[1] - SLIDE_CLEAR
    z_p0, z_p1 = CHAN_FLOOR + 0.1, BEAM_TOP - 0.1      # -4.1 .. -1.7

    # slide plate in channel
    a, b = sorted((sx * x_riser_in, sx * x_plate_out))
    jaw = box(a, b, y0_j, y1_j, z_p0, z_p1)
    # riser
    a, b = sorted((sx * x_riser_in, sx * x_riser_out))
    jaw = jaw.union(box(a, b, y0_j, y1_j, z_p0, JAW_TOP_Z))
    # 45 deg self-supporting gussets from riser outer face to slide plate (leaving Y=-6..+6 flat for M3 lock screw)
    gus_dx = x_plate_out - x_riser_out                 # 8.45 mm
    z_gus_top = min(JAW_TOP_Z, z_p1 + gus_dx)          # 6.75 mm <= 8.3 mm
    for (gy0, gy1) in [(y0_j, -6.0), (6.0, y1_j)]:
        pts = [
            (sx * x_riser_out, z_p1),
            (sx * x_plate_out, z_p1),
            (sx * x_riser_out, z_gus_top),
        ]
        g = cq.Workplane("XZ").polyline(pts).close().extrude(gy1 - gy0).translate((0, gy1, 0))
        jaw = jaw.union(g)

    # lips (z = JAW_LIP_Z0 .. JAW_TOP_Z so top is coplanar with riser for upside-down printing)
    wins = lip_windows(sx)
    # wins[0] is lower/long lip (more negative Y), wins[1] is upper/short lip (positive Y)
    for idx, (wy0, wy1) in enumerate(wins):
        is_long = (idx == 0)
        tip_x = HOLDDOWN_BOSS_IN_X if is_long else (BOARD_W / 2 - JAW_LIP_REACH)
        a, b = sorted((sx * tip_x, sx * x_riser_out))
        jaw = jaw.union(box(a, b, wy0, wy1, JAW_LIP_Z0, JAW_TOP_Z))
        if is_long:
            # Positive hold-down: vertical M3 hole + side-entry captive M3 nut slot entering from outer riser
            ym = 0.5 * (wy0 + wy1)
            xh = sx * HOLDDOWN_X
            jaw = jaw.cut(cyl_z(M3_CLEAR_D, JAW_LIP_Z0 - 0.01, JAW_TOP_Z + 0.01, xh, ym))
            # side-entry nut slot at z = 3.8..6.5 (1.8 mm wall below, 1.8 mm wall above)
            # nut center at HOLDDOWN_X (25.2); slot extends inward to HOLDDOWN_X - 3.3 = 21.9 (1.6 mm from 20.3)
            # and outward through the riser outer face (x_riser_out + 0.5)
            ns_in = sx * (HOLDDOWN_X - 3.3)
            ns_out = sx * (x_riser_out + 0.5)
            na, nb = sorted((ns_in, ns_out))
            jaw = jaw.cut(box(na, nb, ym - NUT_SLOT_W / 2, ym + NUT_SLOT_W / 2, 3.8, 3.8 + NUT_SLOT_H))

    # jaw locking screw clearance hole in slide plate at |X| = JAW_LOCK_X, Y = 0
    jaw = jaw.cut(cyl_z(M3_CLEAR_D, z_p0 - 0.1, z_p1 + 0.1, sx * JAW_LOCK_X, 0.0))
    return jaw


# ============================== THUMB KNOB (x4) ==============================
def make_thumb_knob():
    """Tool-less M3 thumb-wheel knob (press-fit onto M3 hex bolt head, 4x: 2 jaw locks + 2 hold-down)."""
    R = 5.2
    H = 6.0
    k = cq.Workplane("XY").circle(R).extrude(H)
    for i in range(12):
        a = math.radians(i * 30.0)
        k = k.cut(cyl_z(1.8, -0.01, H + 0.01, (R + 0.3) * math.cos(a), (R + 0.3) * math.sin(a)))
    k = k.cut(cyl_z(M3_CLEAR_D, -0.01, H + 0.01))
    k = k.cut(hex_z(NUT_AF + 0.15, H - 3.2, H + 0.01))   # snug press-fit for M3 hex bolt head
    return k


# ============================== STENCIL RING ==============================
def make_stencil_ring():
    ox, oy = RING_OUT_X / 2, RING_OUT_Y / 2
    ring = box(-ox, ox, -oy, 33.5, BEAM_TOP, BEAM_TOP + RING_T)
    c = BOARD_W / 2 + RING_OPEN_CLEAR
    ring = ring.cut(box(-c, c, -c, c, BEAM_TOP - 0.01, BEAM_TOP + RING_T + 0.01))
    # J1 overhang relief on front edge of opening
    ring = ring.cut(box(kx(9.0), kx(20.0), -c - 2.0, -c + 0.01, BEAM_TOP - 0.01, BEAM_TOP + RING_T + 0.01))
    # underside alignment relief over clamp guide walls (|X| = 25.3..28.3, z = -1.6..0.0), leaving 1.6 mm top wall
    for sx in (-1, 1):
        a, b = sorted((sx * (WALL_IN_X - 0.01), sx * (WALL_IN_X + 3.0 + SLIDE_CLEAR)))
        ring = ring.cut(box(a, b, -27.0 - SLIDE_CLEAR, 27.0 + SLIDE_CLEAR, BEAM_TOP - 0.01, WALL_TOP + 0.05))
    return ring


# ============================== PRINT-BED ORIENTATION ==============================
def on_bed(name, shape):
    """Return shape rotated & translated so its flat print face lies on Z = 0, centered in XY."""
    if name == "upright":
        # lay inner face X=0 flat on Z=0 (outer face + flange + engraved ticks facing UP)
        s = shape.rotate((0, 0, 0), (0, 1, 0), -90)
    elif name in ("jaw_left", "jaw_right"):
        # print upside down so top of riser + lips (z = JAW_TOP_Z) sit flat on Z=0
        s = shape.rotate((0, 0, 0), (1, 0, 0), 180)
    else:
        s = shape
    bb = s.val().BoundingBox()
    return s.translate((-(bb.xmin + bb.xmax) / 2.0, -(bb.ymin + bb.ymax) / 2.0, -bb.zmin))


PARTS = [
    ("base", make_base),
    ("turntable", make_turntable),
    ("upright", make_upright),
    ("clamp", make_clamp),
    ("jaw_left", lambda: make_jaw(-1)),
    ("jaw_right", lambda: make_jaw(1)),
    ("ring", make_stencil_ring),
    ("thumb_knob", make_thumb_knob),
]


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, fn in PARTS:
        s = on_bed(name, fn())
        cq.exporters.export(s, os.path.join(OUT, f"{name}.step"))
        cq.exporters.export(s, os.path.join(OUT, f"{name}.stl"), tolerance=0.04)
        bb = s.val().BoundingBox()
        print(f"{name:12s} bbox {bb.xlen:5.1f} x {bb.ylen:5.1f} x {bb.zlen:5.1f}  "
              f"solids={len(s.solids().vals())}  vol={s.val().Volume()/1000:5.1f} cm3")
