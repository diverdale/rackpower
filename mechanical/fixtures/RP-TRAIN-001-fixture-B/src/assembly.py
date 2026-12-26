"""Assembly placement for Concept B fixture. Returns dict name -> shape in world coords."""
import math
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
import fixture_B as F

TT_TOP = F.BASE_T + F.TT_T                 # 20
PIVOT_Z = TT_TOP + F.PIVOT_Z_ABOVE_TT      # 60
PIVOT_Y = 0.0


def board_shape(t=F.BOARD_T, w=F.BOARD_W, headers=True):
    c = F.BOARD_CHAMFER
    hw, hh = w / 2, F.BOARD_H / 2
    pts = [(-hw + c, -hh), (hw - c, -hh), (hw, -hh + c), (hw, hh - c),
           (hw - c, hh), (-hw + c, hh), (-hw, hh - c), (-hw, -hh + c)]
    b = cq.Workplane("XY").polyline(pts).close().extrude(t)
    for (x, y) in [(3, 3), (47, 3), (3, 47), (47, 47)]:
        b = b.cut(F.cyl_z(2.7, -0.01, t + 0.01, F.kx(x), F.ky(y)))
    if headers:
        # header plastic + pins (simplified boxes), pins to -1.4
        for (x0, x1, y0, y1) in [(0.48, 20.90, 32.78, 35.42), (22.08, 42.50, 30.54, 35.72), (34.88, 40.06, 18.48, 21.12)]:
            b = b.union(F.box(F.kx(x0), F.kx(x1), F.ky(y1), F.ky(y0), t, t + 2.54))
            b = b.union(F.box(F.kx(x0) + 0.6, F.kx(x1) - 0.6, F.ky(y1) + 0.6, F.ky(y0) - 0.6, -F.PIN_PROTRUSION, t + 8.54))
        # J2 vertical USB-C 10 mm tall
        b = b.union(F.box(F.kx(28.45), F.kx(40.55), F.ky(45.15), F.ky(40.05), t, t + 10.0))
        # J1 horizontal, overhangs front edge
        b = b.union(F.box(F.kx(9.98), F.kx(19.02), -hh - F.J1_OVERHANG, F.ky(43.09), t, t + 3.26))
    return b


def place_clamp_group(tilt_deg, stencil=False, jaw_open=0.0, include_board=True):
    """Return dict of shapes in world coords for clamp + jaws + board (+ring), tilted by tilt_deg."""
    px, py, pz = F.PIVOT_LOCAL
    parts = {"clamp": F.make_clamp()}
    if not stencil:
        parts["jaw_left"] = F.make_jaw(-1).translate((-jaw_open, 0, 0))
        parts["jaw_right"] = F.make_jaw(1).translate((jaw_open, 0, 0))
        # place 4 thumb knobs on the 2 jaw lock screws + 2 hold-down screws
        parts["knob_lock_left"] = F.make_thumb_knob().translate((-F.JAW_LOCK_X - jaw_open, 0.0, F.BEAM_TOP + 0.2))
        parts["knob_lock_right"] = F.make_thumb_knob().translate((F.JAW_LOCK_X + jaw_open, 0.0, F.BEAM_TOP + 0.2))
        ym_l = 0.5 * sum(F.lip_windows(-1)[0])
        ym_r = 0.5 * sum(F.lip_windows(1)[0])
        parts["knob_hd_left"] = F.make_thumb_knob().translate((-F.HOLDDOWN_X - jaw_open, ym_l, F.JAW_TOP_Z + 1.0))
        parts["knob_hd_right"] = F.make_thumb_knob().translate((F.HOLDDOWN_X + jaw_open, ym_r, F.JAW_TOP_Z + 1.0))
    if include_board:
        parts["board"] = board_shape(headers=not stencil)
    if stencil:
        parts["ring"] = F.make_stencil_ring()
    out = {}
    for n, s in parts.items():
        s = s.translate((-px, -py, -pz))
        s = s.rotate((0, 0, 0), (1, 0, 0), -tilt_deg)
        s = s.translate((0, PIVOT_Y, PIVOT_Z))
        out[n] = s
    return out


def assembled(tilt_deg=0.0, stencil=False, jaw_open=0.0, spin_deg=0.0, include_board=True):
    parts = {"base": F.make_base()}
    parts["turntable"] = F.make_turntable().translate((0, 0, F.BASE_T))
    # right upright: inner face at +UPRIGHT_INNER_X, flange outward
    parts["upright_right"] = F.make_upright().translate((F.UPRIGHT_INNER_X, 0, TT_TOP))
    # left upright: rotate 180 around Z so inner face is at -UPRIGHT_INNER_X and flange faces outward
    parts["upright_left"] = F.make_upright().rotate((0, 0, 0), (0, 0, 1), 180).translate((-F.UPRIGHT_INNER_X, 0, TT_TOP))
    parts.update(place_clamp_group(tilt_deg, stencil, jaw_open, include_board=include_board))
    if spin_deg:
        for n in parts:
            if n != "base":
                parts[n] = parts[n].rotate((0, 0, 0), (0, 0, 1), spin_deg)
    return parts
