"""Rug clip for the Dyson Gen5detect floor head: stops washable rugs (Ruggable) being sucked into the brush bar.

Rev M: held mechanically at both ends. A 3 mm plate starts flush with the sole at the front hook, runs
in one smooth curve outward (inside face APEX_IN out at its lowest) and back to the tab level
under the back stem and lip.
- front: the front bar's edge is a ~2 mm plastic skin with two 6.5 mm U-notches (---|_|--|_|---). The two outer
  fingers sit in the notches, flush with the sole; the wide middle finger hooks over the skin through the 20 mm
  opening between them (crush rib). Its inside corner is one round crotch, like the back.
- back: a sideways Y. The stem rises from the plate; its arms are the catch over the lip's inside face and the
  tab under its outside face, meeting in one round crotch (no square corners). The crotches front and back sit
  where the lips' rounded corners seat on them (two points each), plus SNUG, so the clip is tight.
Hook and catch roots are curved (ROOT_R), not square: that corner is where a hook breaks.
Fit: hook the front on, pull the middle of the trough out (deepening it shortens the clip by CATCH_TIP - XB),
swing the back catch over the back lip, let go. The plate springs back and locks both ends.

Frame: X front (-) to back (+) across the opening, Y along the brush bar (0 = between the notches),
Z up into the head. The sole is Z = 0.
Print: on its side (-Y face down) so layer lines run along X, the way the head moves, and the hook profile
prints flat. Both fingers and the middle hook are square and symmetric (Mike); the upper finger and the middle
hook overhang as printed, so slice with tree supports (build plate only) under them.
"""
from math import cos, pi, sin, sqrt

from build123d import (Axis, Box, GeomType, Cylinder, Line, Part, Plane, Polygon, Pos, RectangleRounded, Rot, Spline, ThreePointArc,
                       Wire, extrude, fillet, make_face)

from common import *

# ---- measured (Mike, calipers, 2026-12-24) ----
SPAN = 60.0          # mm, brush-bar opening, front lip edge to back lip edge (measured)
LIP_T = 5.0          # mm, back lip thickness (measured ~5, "tough"). Rev L test fit: the front hook (5.2 gap, 0.4 rib)
                     # fits the back lip well, so the back catch copies that gap and rib (Mike)
FRONT_WALL_T = 2.0   # mm, front bar skin the middle finger hooks over (Mike: "about 2 mm" plastic, by eye; drawing 2026-12-24)
NOTCH_DEPTH = 6.5    # mm, outer notches drop this far into the head (Mike's drawing; fingers stay flush, not used)
ROLLER_GAP = 7.0     # mm, lip edge to top of bristles, approx. (measured "~7"; superseded by BRUSH_GAP)
BRUSH_GAP = 5.0      # mm, sole to the bristle tops (Mike, after Rev L wore through; superseded: Mike set APEX_IN)
NOTCH_IN = 25.0      # mm, front-bar notches, inside to inside (measured "basically 25")
MID_OPEN = 20.0      # mm, opening between the notches into the head, inside its two 2.5 mm walls (measured)
NOTCH_OUT = 45.0     # mm, notches outside to outside (measured)
NOTCH_L = 8.0        # mm, notch length from the opening edge into the front bar (measured "about 8")
NOTCH_Z_MIN = 2.0    # mm, notch depth from the sole face: TODO measure; assumed >= T from the photo

# ---- design choices ----
T = 3.0              # mm, plate thickness (Rev M: 2.0 felt too floppy; Mike chose 3.0, ~3.4x as stiff)
TONGUE_T = 2.0       # mm, outer finger thickness: stays <= NOTCH_Z_MIN
APEX_IN = 2.1        # mm, the curve's inside face at its lowest point, outward of the sole (Mike), before RUB_CLR
RUB_X = -12.0        # mm, where the brush still rubbed the Rev M print (front window's tip; Mike marked it)
RUB_CLR = 1.5        # mm, extra outward at RUB_X (Mike: "a tad more"), a local bulge ending before mid-span
LEN_ADD = 2.5        # mm, clip lengthened at the back: Rev M wobbled when fitted, ~2 mm slack (Mike: 2.5 to be safe)
FIT_PULL_MAX = 8.0   # mm, most the plate may be pulled out while fitting
ROOT_R = 2.0         # mm, curve where the hook and catch posts meet the plate
CROWN_R = 1.5        # mm, round over the top of the hook and catch
TIP_RC = 0.25        # mm, round on the catch tip corners
EDGE_CLR = FIT_SLIDE  # mm, plate front edge to the centre block, hook post to the back lip edge
TIP_CLR = FIT_SLIDE  # mm, tongue tip to the notch end wall
W = NOTCH_OUT - 2 * FIT_PRESS          # mm, plate width = tongue outside faces, snug in the notches
TONGUE_W = (NOTCH_OUT - NOTCH_IN) / 2 - FIT_PRESS - FIT_SLIDE   # mm, tongue width (outer face snug, inner loose)
TAB_L = 8.0          # mm, tab under the back lip, from the lip edge
TAPER_L = 4.0        # mm, last part of the tab thins to NOSE_T
NOSE_T = 0.8         # mm, tab thickness at the nose
CATCH_ARM = 1.2      # mm, back catch reach past the crotch over the lip's inside face
CATCH_GAP = 0.2      # mm, back catch opening over LIP_T before its crush rib (= the front hook that fit)
LIP_EDGE_R = 1.0     # mm, corner radius of the back lip and front ledge edges: TODO can't measure; assumed.
                     # Their rounded corners seat on the round crotches at two points each.
FRONT_SEAT_R = 2.0   # mm, front hook's inside-corner round the ledge corner seats in
SNUG = 0.1           # mm, each crotch sits this much past where the lip corners just touch: the plate stretches
                     # slightly when fitted, so it stays tight (PETG)
CATCH_T = 0.6        # mm, catch tip thickness before its 45 deg top
BEND_MAX = 0.035     # strain allowed when bowing to fit (fit_bow model; Rev L 2.8 % fitted in PETG; PETG yield ~4 %)
MID_W = MID_OPEN - 2 * FIT_SLIDE        # mm, middle finger width, in the 20 mm opening between the notches
POST_T = 2.5         # mm, hook post thickness (inside the opening at the front wall)
ARM_L = 4.5          # mm, middle finger reach over the inside of the front wall (from its edge)
ARM_T = 1.8          # mm, hook arm thickness
HOOK_GAP = 0.2       # mm, hook opening over LIP_T before the ribs
RIB_H = 0.4          # mm, crush ribs under the hook arm: nominal squeeze = RIB_H - HOOK_GAP
LEAD = 1.0           # mm, lead-in chamfer under the arm tip
TIP_R = 0.4          # mm, round on the finger tips (corners as printed)
EDGE_R = 0.6         # mm, round on the hook's outer corners
PLAN_R = 3.0         # mm, plan-view corner radius at the tab end
WIN_FRAME = 3.0      # mm, plate left around the windows (front/back)
WIN_BAR = 4.0        # mm, centre bar between the two windows
WIN_CORNER_R = 2.0   # mm, window corner radius in plan (Mike: no sharp points)
WIN_RIM_BOT = 0.8    # mm, round on the window edges, floor side (so the rug doesn't catch)
WIN_RIM_TOP = 0.5    # mm, round on the window edges, inside face
WIN_SIDE = 5.0       # mm, side rails
WALL_COUPONS = (1.5, 2.0, 2.5)  # front skin thickness each front coupon is sized for (skin ~2 mm by eye)

XF = -SPAN / 2                    # front lip edge (centre block edge)
XB = SPAN / 2                     # back lip edge
X0 = XF + EDGE_CLR                # plate front edge
XTIP = XF - NOTCH_L + TIP_CLR     # tongue tip
XTAB = XB + LEN_ADD + TAB_L       # tab end (moves back with the back Y)
CROTCH_R = (LIP_T + CATCH_GAP) / 2   # back Y: round crotch between the catch and the tab


def _seat_x(r: float, zc: float, lip_t: float) -> float:
    """How far past a lip's edge a crotch of radius r (centre height zc) sits when the lip's two rounded corners
    (radius LIP_EDGE_R, at the lip's top and bottom) just touch it."""
    dz = max(abs(zc - LIP_EDGE_R), abs(lip_t - LIP_EDGE_R - zc))
    return LIP_EDGE_R + sqrt(max(0.0, (r - LIP_EDGE_R) ** 2 - dz ** 2))


def _front_seat(wall_t: float) -> tuple[float, float, float]:
    """Front hook's seat: a concave round (FRONT_SEAT_R) in the hook's inside corner, tangent to the arm's underside,
    placed so the ledge's rounded top corner presses into it (plus SNUG). Returns (centre x, centre z, stem face x)."""
    g0 = wall_t + HOOK_GAP
    rf, rl = FRONT_SEAT_R, LIP_EDGE_R
    sz = g0 - rf
    sin_t = (wall_t - rl - sz) / (rf - rl)                          # direction from the seat centre to the corner's
    sx = XF - rl - (rf - rl) * sqrt(1 - sin_t ** 2) - SNUG
    return sx, sz, sx + rf


XCB = XB + _seat_x(CROTCH_R, CROTCH_R, LIP_T) + SNUG + LEN_ADD   # back crotch centre (where its arms start)
CATCH_TIP = XCB + CATCH_ARM                            # back catch tip
HXB = XCB - CROTCH_R - POST_T                          # back Y stem's plate-side face
HX1 = max(_front_seat(w)[2] for w in WALL_COUPONS) + POST_T    # front stem's plate-side face

ZB = -T                           # tab underside (tab top flush on the lip)
XA = HX1 + ROOT_R + 1.0           # curve start: flush, clear of the front stem's root round
XR = HXB - ROOT_R - 1.0           # curve end: tab level under the back stem


def _curve(u: float) -> tuple[float, float]:
    """Underside height and slope d/du at u in [0, 1] along the curve: a smooth step from flush to the tab level
    plus one sin^2 dip, both flat at the ends."""
    sn2 = sin(pi * u) ** 2
    z = -T * (1 - cos(pi * u)) / 2 - DIP * sn2
    dz = -T * pi / 2 * sin(pi * u) - DIP * pi * sin(2 * pi * u)
    if 0 < u < 2 * U_RUB:                                           # local sin^2 bulge peaking at RUB_X
        w = pi / (2 * U_RUB)
        z -= RUB_CLR * sin(w * u) ** 2
        dz -= RUB_CLR * w * sin(2 * w * u)
    return z, dz


def _dip_for(apex_in: float) -> float:
    """Dip amplitude that puts the inside face's lowest point apex_in outward of the sole (bisection)."""
    global DIP
    lo, hi = 0.0, 20.0
    for _ in range(60):
        DIP = (lo + hi) / 2
        low = min(_curve(i / 400)[0] for i in range(401)) + T          # inside face, about (gentle curve)
        lo, hi = (DIP, hi) if low > -apex_in else (lo, DIP)
    return DIP


U_RUB = 0.0                       # no local bulge while solving the dip
DIP = _dip_for(APEX_IN)
U_RUB = (RUB_X - XA) / (XR - XA)  # local bulge: XA to 2 x RUB_X - XA, RUB_CLR more outward at RUB_X
assert U_RUB < 0.5, "rub bulge must stay in the front half"
D = -min(_curve(i / 400)[0] for i in range(401))   # lowest underside point below the sole


def zb(x: float) -> float:
    """Plate underside height at X: flush (0) at the front stem, one smooth curve out and back to the tab level
    (-T) under the back stem and the lip."""
    if x <= XA:
        return 0.0
    if x >= XR:
        return -T
    return _curve((x - XA) / (XR - XA))[0]


def _top(x: float) -> tuple[float, float]:
    """Point on the plate's inside face over the underside point at X: offset T along the normal (full thickness
    on the ramps, not just vertically)."""
    s = _curve((x - XA) / (XR - XA))[1] / (XR - XA) if XA < x < XR else 0.0
    n = sqrt(1 + s * s)
    return x - T * s / n, zb(x) + T / n


def _flat_ended(pts, d: float):
    """Spline through pts, flat (direction d = +-1 in X) at both ends, parameterised by chord length so the end
    tangents are true unit tangents (the default tangent scaling overshoots into a loop)."""
    from build123d import Edge, Vector
    u = [0.0]
    for a, b in zip(pts, pts[1:]):
        u.append(u[-1] + ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5)
    return Edge.make_spline([Vector(x, z, 0) for x, z in pts], tangents=[(d, 0, 0), (d, 0, 0)],   # 2D, like the Lines
                            parameters=u, scale=False)


def _plate() -> Part:
    xt = XTAB - TAPER_L
    xs = [XA + (XR - XA) * i / 64 for i in range(65)]
    edges = [
        Line((X0, 0), (XA, 0)),                                     # flush with the sole at the front stem
        _flat_ended([(x, zb(x)) for x in xs], 1),                   # one curve out and back to the tab level
        Line((XR, ZB), (xt, ZB)),                                   # tab underside
        Line((xt, ZB), (XTAB, ZB + T - NOSE_T)),                    # taper
        ThreePointArc((XTAB, ZB + T - NOSE_T), (XTAB + NOSE_T / 2, ZB + T - NOSE_T / 2), (XTAB, ZB + T)),   # nose
        Line((XTAB, 0), (XR, 0)),                                   # tab top against the lip, back stem
        _flat_ended([_top(x) for x in reversed(xs)], -1),         # inside face
        Line((XA, T), (X0, T)),                                     # flat top at the front
        Line((X0, T), (X0, 0)),                                     # front edge
    ]
    face = make_face(Wire(edges))
    body = Pos(0, W / 2, 0) * extrude(Plane.XZ * face, W)          # Plane.XZ extrudes toward -Y
    # round the tab's plan corners (the nose is already round in section)
    xlo, xhi = X0 - 30, XTAB + NOSE_T
    plan = extrude(Pos((xlo + xhi) / 2, 0, -10) * RectangleRounded(xhi - xlo, W, PLAN_R), 20)
    return body & plan


def front_rounds(wall_t: float) -> float:
    """Crown and root radius at the front stem: the thin front skin leaves only a short step above the plate
    (hook top - plate top), so both rounds share it."""
    return min(CROWN_R, ROOT_R, 0.45 * (wall_t + HOOK_GAP + ARM_T - T))


def _front_hook(wall_t: float) -> Part:
    """Middle finger: a stem up from the plate, then an arm forward over the ledge's inside face. Its inside corner
    is a concave round the ledge's rounded top corner seats in (no square corner), with a crush rib past it."""
    g0 = wall_t + HOOK_GAP                                          # arm underside
    sx, sz, xf = _front_seat(wall_t)
    rf = FRONT_SEAT_R
    x1 = XF - ARM_L
    r1 = sx - 0.9                                                   # crush rib just past the seat
    seat = [(sx + rf * cos(pi / 2 * i / 12), sz + rf * sin(pi / 2 * i / 12)) for i in range(13)]
    pts = ([(HX1, T / 2), (xf, T / 2)] + seat +                     # stem face up into the round, out to the arm
           [(r1 + 0.4, g0), (r1, g0 - RIB_H), (r1 - 0.4, g0),
            (x1 + LEAD, g0), (x1, g0 + LEAD), (x1, g0 + ARM_T), (HX1, g0 + ARM_T)])
    h = extrude(Plane.XZ * Polygon(*pts, align=None), MID_W / 2, both=True)   # centred whatever the winding
    tops = h.edges().filter_by(Axis.Y).filter_by_position(Axis.Z, g0 + ARM_T - 0.01, 99)
    h = fillet(tops.filter_by_position(Axis.X, HX1 - 0.01, HX1 + 0.01), front_rounds(wall_t))   # crown over the post
    tops = h.edges().filter_by(Axis.Y).filter_by_position(Axis.Z, g0 + ARM_T - 0.01, 99)
    return fillet(tops.filter_by_position(Axis.X, x1 - 0.01, x1 + 0.01), EDGE_R)        # arm tip


def _back_catch(lip_t: float = LIP_T) -> Part:
    """Back Y: a stem up from the plate, arms over (catch) and under (the plate's tab) the back lip, joined by a
    round crotch instead of square corners. The lip edge sits clear of the crotch; it touches the catch on top
    and the tab below. The stem root is curved in clip()."""
    g0 = lip_t + CATCH_GAP                                          # catch underside (lip top + gap)
    xo = XCB                                                        # crotch centre: the lip's rounded corners seat on it
    r = g0 / 2                                                      # crotch radius: a full half round
    x1 = CATCH_TIP                                                  # catch tip
    top = g0 + ARM_T
    blk = Pos((HXB + x1) / 2, 0, (top - 0.5) / 2) * Box(x1 - HXB, W, top + 0.5)
    ys = blk.edges().filter_by(Axis.Y).filter_by_position(Axis.Z, top - 0.01, 99)
    blk = fillet(ys.filter_by_position(Axis.X, HXB - 0.01, HXB + 0.01), CROWN_R)     # back of the crown
    ys = blk.edges().filter_by(Axis.Y).filter_by_position(Axis.Z, top - 0.01, 99)
    blk = fillet(ys.filter_by_position(Axis.X, x1 - 0.01, x1 + 0.01), EDGE_R)        # catch tip, top
    throat = (Pos(xo, 0, r) * Rot(90, 0, 0) * Cylinder(r, W + 2)                     # round crotch
              + Pos(xo + 25, 0, g0 / 2) * Box(50, W + 2, g0))                        # the lip's slot
    c = blk - throat
    tip = [e for e in c.edges().filter_by(Axis.Y)
           if abs(e.center().X - x1) < 0.01 and abs(e.center().Z - g0) < 0.01]
    c = fillet(tip, TIP_RC)                                         # catch tip, underside (contact edge)
    xr = xo + (x1 - xo) / 2 - 0.05                                  # crush rib under the catch arm (as the front hook)
    rib = Polygon((xr - 0.4, g0 + 0.01), (xr, g0 - RIB_H), (xr + 0.4, g0 + 0.01), align=None)
    return c + extrude(Plane.XZ * rib, W / 2, both=True)


def fit_bow() -> tuple[float, float]:
    """Fitting: pull the middle of the curve further out so the clip shortens until the catch clears the lip edge.
    Inextensible plate between the stems: add a sin bow until the span is CATCH_TIP - XB + 0.2 shorter at the same
    length. Returns the extra pull (mm) and the peak bending strain (T/2 x curvature change). On this model Rev L
    needed 2.8 % (7.3 mm) and fitted in PETG."""
    import numpy as np
    short = CATCH_TIP - (XB + LEN_ADD) + 0.2                        # catch tip must clear the (fitted) lip edge
    u = np.linspace(0, 1, 2001)
    z0 = np.array([zb(HX1 + v * (HXB - HX1)) for v in u])

    def length(x, z):
        return float(np.sum(np.hypot(np.diff(x), np.diff(z))))

    def curv(x, z):
        dz = np.gradient(z, x)
        return np.gradient(dz, x) / (1 + dz ** 2) ** 1.5

    L0 = HXB - HX1
    x0 = HX1 + u * L0
    x1 = HX1 + u * (L0 - short)
    s0 = length(x0, z0)
    lo, hi = 0.0, 40.0
    for _ in range(60):
        a = (lo + hi) / 2
        lo, hi = (a, hi) if length(x1, z0 - a * np.sin(np.pi * u)) < s0 else (lo, a)
    dk = np.abs(curv(x1, z0 - a * np.sin(np.pi * u)) - curv(x0, z0))[50:-50].max()
    return a, float(T / 2 * dk)


def _tongues() -> Part:
    out = None
    reach = X0 - XTIP                                               # tongue length past the plate edge
    for s in (1, -1):
        y_out, y_in = s * W / 2, s * (W / 2 - TONGUE_W)
        pts = [(X0 + 1, y_in), (XTIP, y_in), (XTIP, y_out), (X0 + 1, y_out)]   # both fingers square, the same
        t = extrude(Polygon(*pts, align=None), TONGUE_T, dir=(0, 0, 1))   # winding differs per side
        t = fillet(t.edges().filter_by(Axis.Y).filter_by_position(Axis.X, XTIP - 0.01, XTIP + 0.01), TIP_R)
        out = t if out is None else out + t
    return out


def _windows() -> Part:
    """Two hexagon windows, 45 deg Y ends (the upper one is a ceiling as printed on its side), corners rounded."""
    xa, xb = XA + WIN_FRAME, XR - WIN_FRAME
    xm = (xa + xb) / 2
    hy = W / 2 - WIN_SIDE
    cut = None
    for x0, x1 in ((xa, xm - WIN_BAR / 2), (xm + WIN_BAR / 2, xb)):
        g = (x1 - x0) / 2
        assert hy > g + 1, "window too short in Y for 45 deg ends"
        xc = (x0 + x1) / 2
        pts = [(x0, -hy + g), (xc, -hy), (x1, -hy + g), (x1, hy - g), (xc, hy), (x0, hy - g)]
        hexagon = Polygon(*pts, align=None)
        hexagon = fillet(hexagon.vertices(), WIN_CORNER_R)          # round corners: no sharp points to crack from
        w = extrude(Pos(0, 0, -10) * hexagon, 20)
        cut = w if cut is None else cut + w
    return cut


def clip(wall_t: float = FRONT_WALL_T) -> Part:
    body = _plate() + _front_hook(wall_t) + _tongues() + _back_catch()
    # curve the roots: where each hook's plate-side face meets the plate top (the corner a hook breaks at)
    def root(x, r):
        nonlocal body
        es = [e for e in body.edges()                               # may be BSpline edges where the plate is curved
              if abs(e.center().X - x) < 0.01 and abs(e.center().Z - (zb(e.center().X) + T)) < 0.05
              and e.bounding_box().size.Y > MID_W - 3]
        body = fillet(es, r)
    root(HXB, ROOT_R)
    root(HX1, front_rounds(wall_t))
    body = body - _windows()
    # round the window rims: bigger on the floor side so the rug glides over them, smaller on the inside face
    def rims(bottom: bool):
        out = []
        for e in body.edges():
            c = e.center()
            if abs(c.Y) > W / 2 - WIN_SIDE + 0.01 or not (XA < c.X < XR):
                continue
            if e.geom_type == GeomType.LINE and abs(e.tangent_at(0).Z) > 0.99:
                continue                                            # vertical seam in a window wall
            d_bot, d_top = abs(c.Z - zb(c.X)), abs(c.Z - _top(c.X)[1])
            if min(d_bot, d_top) < 0.3 and (d_bot < d_top) == bottom:
                out.append(e)
        return out
    body = fillet(rims(True), WIN_RIM_BOT)
    body = fillet(rims(False), WIN_RIM_TOP)
    return Part(body)


def front_coupon(wall_t: float) -> Part:
    """The front end (fingers and middle hook), to test the fit on the front wall before the whole clip."""
    x0, x1 = XTIP - 1, HX1 + 4
    return Part(clip(wall_t) & Pos((x0 + x1) / 2, 0, 0) * Box(x1 - x0, W + 2, 30))


def verify() -> None:
    p = clip()
    bb = p.bounding_box()
    assert len(p.solids()) == 1 and p.is_valid, "clip is not one valid solid"
    assert abs(bb.size.Y - W) < 0.01, bb
    assert abs(bb.min.X - XTIP) < 0.01 and bb.max.X < XTAB + NOSE_T + 0.01, bb
    assert abs(bb.min.Z + D) < 0.01, bb
    front = p & Pos((XTIP - 1 + XA) / 2, 0, -5) * Box(XA - XTIP + 1, W + 2, 10)   # up to the trough ramp
    assert front.bounding_box().min.Z > -0.01, "something pokes below the sole at the front"
    assert abs(zb(XF)) < 1e-6 and abs(zb(XB) - ZB) < 1e-6, "plate must be flush at the front and on the lip at the back"
    assert T - D <= -APEX_IN + 1e-6, f"curve apex inside face {T - D:.2f}, want <= {-APEX_IN}"
    assert TONGUE_T <= NOTCH_Z_MIN, "tongues deeper than the notch"
    assert XF - XTIP < NOTCH_L and TONGUE_W > MIN_WALL and T >= MIN_WALL and ARM_T >= MIN_WALL
    assert RIB_H > HOOK_GAP, "ribs must squeeze the lip"
    h, strain = fit_bow()
    # while fitting, the plate is pushed briefly into the (soft, stopped) bristles; keep it well short of the roller core
    assert h < FIT_PULL_MAX and strain < BEND_MAX, f"fitting needs a {h:.1f} mm pull ({strain:.1%} strain)"
    assert (W / 2 - TONGUE_W) - MID_W / 2 > (NOTCH_IN - MID_OPEN) / 2 + 0.4, "no room for the walls beside the middle finger"
    for t in WALL_COUPONS:
        c = front_coupon(t)
        assert len(c.solids()) == 1 and c.is_valid


def build() -> dict:
    verify()
    out = {"rug_clip": on_side(clip())}
    for t in WALL_COUPONS:
        out[f"front_coupon_skin{str(t).replace('.', 'p')}"] = on_side(front_coupon(t))
    return out


def on_side(p: Part) -> Part:
    """Print orientation: -Y face on the bed, centred."""
    p = Rot(90, 0, 0) * p
    bb = p.bounding_box()
    return Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * p


if __name__ == "__main__":
    verify()
    bb = clip().bounding_box()
    h, strain = fit_bow()
    print(f"clip {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm; plate {T} mm; curve floor face {D:.1f} mm "
          f"below the sole, inside face {D - T:.1f} mm out; back catch {CATCH_TIP - XB - LEN_ADD:.1f} past the lip edge; "
          f"fitting pulls the curve {h:.1f} mm further out ({strain:.1%} strain)")
