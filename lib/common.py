"""Shared constants and helpers. Millimetres only.

Values marked "starting value" are replaced after printing calibration/fit_test.py.
Parts import this as `from common import *` (the build runner puts lib/ on sys.path).
"""
from math import sqrt
from build123d import (
    Align,
    Axis,
    Box,
    CenterArc,
    Cylinder,
    Line,
    Location,
    Part,
    Plane,
    Pos,
    Rot,
    chamfer,
    extrude,
    make_face,
)

# ---- Printer / process ----
NOZZLE = 0.4                  # mm, installed nozzle diameter
LINE_W = 0.42                 # mm, extrusion width
LAYER_H = 0.2                 # mm
MIN_WALL = 3 * LINE_W         # mm, thinnest wall to design (3 perimeters)
BED = (256, 256, 260)         # mm, X2D build volume
BOTTOM_CHAMFER = 0.5          # mm, first-layer chamfer against elephant's foot


def wall(perimeters: int = 3) -> float:
    """Wall thickness aligned to extrusion line width (default 3 perimeters)."""
    if perimeters < 1:
        raise ValueError(f"perimeters must be >= 1, got {perimeters}")
    return round(perimeters * LINE_W, 3)


# ---- Fits: clearance per side (mm). Starting values; replace after fit test. ----
FIT_PRESS = 0.10
FIT_SNUG = 0.20
FIT_SLIDE = 0.30
FIT_LOOSE = 0.50

CLEARANCE_TIERS = {
    "press": FIT_PRESS,
    "snug": FIT_SNUG,
    "slide": FIT_SLIDE,
    "loose": FIT_LOOSE,
}

# Printed holes come out undersized. Starting values; replace after fit test.
HOLE_COMP = 0.20              # mm added to vertical (Z-axis) hole diameter
HORIZONTAL_HOLE_COMP = 0.25   # mm added to horizontal (X/Y-axis) hole diameter


def hole_d(d: float, horizontal: bool = False) -> float:
    """Compensated hole diameter for a nominal diameter d."""
    return d + (HORIZONTAL_HOLE_COMP if horizontal else HOLE_COMP)


def teardrop_hole(d: float, l: float, axis: str = "X", center: bool = False) -> Part:
    """Support-free horizontal hole with a 45-degree teardrop roof pointing toward +Z.

    Args:
        d: Nominal hole diameter in mm (automatically compensated via hole_d(..., horizontal=True)).
        l: Extrusion length along `axis` in mm.
        axis: Horizontal hole axis, either "X" or "Y".
        center: If True, centered on 0 along `axis`; otherwise spans 0..l.
    """
    r = hole_d(d, horizontal=True) / 2.0
    # 45-degree tangents meet at z = r * sqrt(2) above center; tangent points at +/-45 deg from +Z
    tx = r * sqrt(2.0) / 2.0
    tz = r * sqrt(2.0) / 2.0
    peak_z = r * sqrt(2.0)

    # Build 2D teardrop in the XY plane with peak along +Y, then map +Y -> +Z on the target plane
    arc = CenterArc((0.0, 0.0), r, start_angle=135.0, arc_size=270.0)
    left_line = Line((-tx, tz), (0.0, peak_z))
    right_line = Line((0.0, peak_z), (tx, tz))
    face = make_face([arc, left_line, right_line])

    axis_upper = axis.upper()
    if axis_upper == "X":
        # Plane.YZ has local X -> +Y, local Y -> +Z, normal -> +X
        oriented = Plane.YZ * face
        solid = extrude(oriented, l / 2.0 if center else l, both=center)
    elif axis_upper == "Y":
        # Plane.XZ has local X -> +X, local Y -> +Z, normal -> -Y; negate extrusion to go +Y
        oriented = Plane.XZ * face
        if center:
            solid = extrude(oriented, l / 2.0, both=True)
        else:
            solid = extrude(oriented, -l)
    else:
        raise ValueError(f"teardrop_hole axis must be 'X' or 'Y', got {axis!r}")
    return Part(solid)


def bottom_chamfer(part: Part, size: float = BOTTOM_CHAMFER, z_tol: float = 0.05) -> Part:
    """Apply a 45-degree elephant's-foot chamfer to all edges sitting on the part's bottom plane."""
    bb = part.bounding_box()
    z_min = bb.min.Z
    bottom_edges = [
        e for e in part.edges()
        if abs(e.bounding_box().min.Z - z_min) <= z_tol
        and abs(e.bounding_box().max.Z - z_min) <= z_tol
    ]
    if not bottom_edges:
        raise ValueError(f"No bottom edges found at z={z_min:.3f} (tol={z_tol})")
    return Part(chamfer(bottom_edges, size))


def fit_coupon_slice(part: Part, z_min: float, z_max: float) -> Part:
    """Slice a thin horizontal Z-band [z_min, z_max] from `part` and drop it onto Z=0.

    Use to export a fast 3-5 mm mating-interface test print (`*_fit_coupon.step`).
    """
    if z_max <= z_min:
        raise ValueError(f"z_max ({z_max}) must be > z_min ({z_min})")
    bb = part.bounding_box()
    pad = 10.0
    slab = Pos(
        (bb.min.X + bb.max.X) / 2.0,
        (bb.min.Y + bb.max.Y) / 2.0,
        z_min,
    ) * Box(
        bb.size.X + 2 * pad,
        bb.size.Y + 2 * pad,
        z_max - z_min,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    sliced = part & slab
    sbb = sliced.bounding_box()
    return Part(Pos(0, 0, -sbb.min.Z) * sliced)


# ---- Metric screws: (clearance hole d, socket head d, socket head h, countersink d) ----
SCREW_TABLE = {
    "M2": (2.4, 3.8, 2.0, 4.4),
    "M3": (3.4, 5.5, 3.0, 6.6),
    "M4": (4.5, 7.0, 4.0, 8.8),
    "M5": (5.5, 8.5, 5.0, 10.4),
    # Wood/decking screws. Nominal sizes; TODO verify head diameter with calipers on the screws bought.
    # #8 flat head: nominal 4.2 shank, about 8.4 head; csk d leaves 0.4 spare, 90 degree cone.
    "#8": (4.5, 8.4, 2.4, 8.8),
    "#10": (5.2, 9.5, 3.5, 9.5),
}


def _screw_row(size: str) -> tuple:
    try:
        return SCREW_TABLE[size]
    except KeyError:
        raise ValueError(f"unknown screw size: {size}") from None


def screw_clear_d(size: str) -> float:
    return _screw_row(size)[0]


def screw_head_d(size: str) -> float:
    return _screw_row(size)[1]


def screw_head_h(size: str) -> float:
    return _screw_row(size)[2]


def screw_csk_d(size: str) -> float:
    return _screw_row(size)[3]


def _cyl(d: float, h: float, z0: float = 0.0) -> Part:
    """Cylinder of diameter d and height h with its base at z0."""
    return Pos(0, 0, z0) * Cylinder(d / 2, h, align=(Align.CENTER, Align.CENTER, Align.MIN))


def screw_hole(size: str, l: float, center: bool = False) -> Part:
    """Clearance hole along +Z from z=0 up to length l (centered on z=0 if center)."""
    return _cyl(hole_d(screw_clear_d(size)), l, -l / 2 if center else 0.0)


def screw_hole_csk(size: str, l: float) -> Part:
    """Countersunk hole: head flush at z=0, screw toward +Z through length l.

    Cone faces -Z (open at z=0), 90 degree angle.
    """
    from build123d import Cone

    dc = screw_csk_d(size)
    dh = hole_d(screw_clear_d(size))
    ch = (dc - dh) / 2  # 45 degree cone height
    cone = Cone(dc / 2, dh / 2, ch, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return cone + _cyl(dh, l - ch + 0.01, ch - 0.01) + _cyl(dc + 0.02, 0.01, -0.01)


# ---- Self-tapping screws straight into plastic: pilot hole d (vertical) ----
# TODO verify with a test print (PLA/PETG); tighten or loosen 0.1 if screws strip or crack the boss.
PILOT_TABLE = {
    "M2": 1.6,
    "M2.5": 2.0,
    "M3": 2.5,
}


def pilot_d(size: str) -> float:
    try:
        return PILOT_TABLE[size]
    except KeyError:
        raise ValueError(f"unknown pilot size: {size}") from None


# ---- Heat-set inserts: (pocket d, pocket depth) ----
# TODO verify against purchased inserts (pocket diameters vary by brand).
INSERT_TABLE = {
    "M2": (3.2, 4.0),
    "M3": (4.0, 5.0),
    "M4": (5.6, 6.5),
    "M5": (6.4, 8.0),
}


def _insert_row(size: str) -> tuple:
    try:
        return INSERT_TABLE[size]
    except KeyError:
        raise ValueError(f"unknown insert size: {size}") from None


def insert_d(size: str) -> float:
    return _insert_row(size)[0]


def insert_depth(size: str) -> float:
    return _insert_row(size)[1]


def insert_pocket(size: str) -> Part:
    """Blind pocket opening at z=0 going toward +Z.

    Pocket d is NOT run through hole_d(): the table values are already printed-size
    targets (verify with a test print).
    """
    return _cyl(insert_d(size), insert_depth(size) + 0.01, -0.01)


# ---- Hex nuts (ISO 4032): (across flats, thickness) ----
# TODO verify against purchased nuts with calipers.
NUT_TABLE = {
    "M3": (5.5, 2.4),
    "M4": (7.0, 3.2),
    "M5": (8.0, 4.7),
}
NUT_CLEAR = 0.3               # mm added to the nut's across-flats width and thickness for a pocket


def nut_af(size: str) -> float:
    try:
        return NUT_TABLE[size][0]
    except KeyError:
        raise ValueError(f"unknown nut size: {size}") from None


def nut_h(size: str) -> float:
    try:
        return NUT_TABLE[size][1]
    except KeyError:
        raise ValueError(f"unknown nut size: {size}") from None
