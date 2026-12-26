"""Convert TTF text (e.g. Rajdhani Bold/SemiBold) to KiCad F.SilkS / B.SilkS vector polygons."""
import math
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen

def _cubic(p0, p1, p2, p3, steps=8):
    pts = []
    for i in range(1, steps + 1):
        t = i / steps
        mt = 1 - t
        x = mt**3*p0[0] + 3*mt**2*t*p1[0] + 3*mt*t**2*p2[0] + t**3*p3[0]
        y = mt**3*p0[1] + 3*mt**2*t*p1[1] + 3*mt*t**2*p2[1] + t**3*p3[1]
        pts.append((x, y))
    return pts

def _quad(p0, p1, p2, steps=6):
    pts = []
    for i in range(1, steps + 1):
        t = i / steps
        mt = 1 - t
        x = mt**2*p0[0] + 2*mt*t*p1[0] + t**2*p2[0]
        y = mt**2*p0[1] + 2*mt*t*p1[1] + t**2*p2[1]
        pts.append((x, y))
    return pts

def _signed_area(poly):
    a = 0.0
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return 0.5 * a

def _pt_in_poly(pt, poly):
    x, y = pt
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside

def glyph_contours(font, ch):
    cmap = font.getBestCmap()
    gname = cmap.get(ord(ch))
    if not gname:
        return [], 0
    gset = font.getGlyphSet()
    glyph = gset[gname]
    pen = RecordingPen()
    glyph.draw(pen)
    contours = []
    cur = []
    for op, args in pen.value:
        if op == "moveTo":
            if cur: contours.append(cur)
            cur = [args[0]]
        elif op == "lineTo":
            cur.append(args[0])
        elif op == "qCurveTo":
            # TrueType quadratic splines with implied on-curve midpoints
            pts = list(args)
            if pts[-1] is None:
                # all off-curve
                p0 = ((pts[-2][0]+pts[0][0])/2, (pts[-2][1]+pts[0][1])/2)
                cur = [p0]
                for i in range(len(pts)-1):
                    p1 = pts[i]
                    p2 = ((pts[i][0]+pts[(i+1)%(len(pts)-1)][0])/2, (pts[i][1]+pts[(i+1)%(len(pts)-1)][1])/2)
                    cur.extend(_quad(cur[-1], p1, p2))
            else:
                for i in range(len(pts) - 1):
                    p0 = cur[-1]
                    p1 = pts[i]
                    if i == len(pts) - 2:
                        p2 = pts[-1]
                    else:
                        p2 = ((pts[i][0] + pts[i+1][0]) / 2, (pts[i][1] + pts[i+1][1]) / 2)
                    cur.extend(_quad(p0, p1, p2))
        elif op == "curveTo":
            cur.extend(_cubic(cur[-1], args[0], args[1], args[2]))
        elif op in ("closePath", "endPath"):
            if len(cur) >= 3:
                contours.append(cur)
            cur = []
    if len(cur) >= 3:
        contours.append(cur)
    adv = font["hmtx"][gname][0]
    return contours, adv

def text_to_polygons(ttf_path, text, cap_height_mm, letter_spacing=0.0):
    """Return list of (outer_poly, [hole_polys]) in mm, origin at top-left of cap height, +Y down, and total width_mm."""
    font = TTFont(ttf_path)
    cap_h = font["OS/2"].sCapHeight or 700
    scale = cap_height_mm / cap_h
    x_cur = 0.0
    shapes = []
    for ch in text:
        contours, adv = glyph_contours(font, ch)
        # transform to mm (+Y down, y=0 at cap top, y=cap_height_mm at baseline)
        mm_contours = []
        for c in contours:
            mc = [(x_cur + px * scale, (cap_h - py) * scale) for (px, py) in c]
            if abs(_signed_area(mc)) > 1e-6:
                mm_contours.append(mc)
        # Classify outers vs holes by containment depth (even = outer, odd = hole)
        depths = []
        for i, c in enumerate(mm_contours):
            d = 0
            for j, other in enumerate(mm_contours):
                if i != j and _pt_in_poly(c[0], other):
                    d += 1
            depths.append(d)
        outers = [i for i, d in enumerate(depths) if d % 2 == 0]
        holes = [i for i, d in enumerate(depths) if d % 2 == 1]
        for oi in outers:
            my_holes = []
            for hi in holes:
                if _pt_in_poly(mm_contours[hi][0], mm_contours[oi]):
                    my_holes.append(mm_contours[hi])
            shapes.append((mm_contours[oi], my_holes))
        x_cur += adv * scale + letter_spacing
    return shapes, x_cur

if __name__ == "__main__":
    from pathlib import Path
    fdir = Path(__file__).resolve().parent.parent / "fonts"
    bold = str(fdir / "Rajdhani-Bold.ttf")
    semi = str(fdir / "Rajdhani-SemiBold.ttf")
    for path, txt, h in [
        (bold, "RACKPOWER", 4.0),
        (semi, "LABS", 2.0),
        (semi, "SPRINT 000", 1.35),
        (semi, "SMD QUALIFICATION", 1.35),
        (semi, "RP-TRAIN-001 | REV A", 1.35),
    ]:
        sh, w = text_to_polygons(path, txt, h)
        # Estimate stroke width from 'I' or 'L' or 'E' stem width
        i_sh, _ = text_to_polygons(path, "I", h)
        if i_sh:
            xs = [p[0] for p in i_sh[0][0]]
            stem = max(xs) - min(xs)
        else:
            stem = 0
        print(f"{txt:22s} h={h:.2f}mm -> width={w:.2f}mm shapes={len(sh)} holes={sum(len(x[1]) for x in sh)} stem~={stem:.3f}mm")
