"""Workbench anchor bracket: ties the back of the bench to the wall.

Profile (x = distance from the wall face, y = down from the tabletop underside) is extruded
WIDTH along z and printed flat on the z=0 face. Table face is y=0. The wall plate lies flat
on the wall (x=0) and is screwed to a stud through two countersunk slots that run along the
wall, so the bracket can slide sideways to find the stud. The rail passes through the notch
between the two towers, which stops the bench racking. The inner tower is a solid block back to
the wall, so the rail's push compresses into the wall. The outer tower's table face is
stuck to the tabletop with VHB tape, with a countersunk slot for a backup screw.

Based on the layout of the Seville UltraHD anchor bracket (ProjectSkyDroid, MakerWorld
126638, CC BY-NC-SA); dimensions here are our own, see README.md.
"""
from build123d import Align, Axis, Box, Pos, Rot, extrude, fillet, Polygon
from common import *

# ---- Measurements (README). TODO = not measured yet; values are placeholders. ----
TABLE_EDGE_MIN = 30.0     # mm, wall to tabletop edge, smallest measured
TABLE_EDGE_MAX = 33.0     # mm, wall to tabletop edge, largest measured
RAIL_NEAR_MIN = 44.0      # mm, wall to near face of rail (about 44)
RAIL_NEAR_MAX = 44.0      # mm, wall to near face of rail (about 44; no spread measured)
RAIL_W = 59.0             # mm, rail width wall-to-table, consistent along its length
RAIL_DEPTH = 16.0         # mm, rail drop below tabletop underside

# ---- Design choices ----
WIDTH = 30.0              # mm, bracket width along the wall; room for the sideways wall slots (reference 20)
WALL_T = 8.0              # mm, wall plate thickness (reference 5.3; thicker for strength)
ARM_T = 8.0               # mm, arm bar thickness (reference 5.0; thicker for strength)
TOWER_MIN_H = 18.0        # mm, tower height from tabletop face to arm bar (reference value)
BRACE_RUN_Y = 55.0        # mm, how far down the wall plate the brace lands (sets the plate height)
BRACE_FILLET = 4.0        # mm, fillet at the inside corners around the brace
TRUSS_W = 10.0            # mm, diagonal brace width
ROOT_FILLET = 3.0         # mm, fillet at tower roots against stress concentration
RAIL_SLOP = 3.0           # mm, free play each side of the rail in the notch
WALL_SCREW = "#8"         # wall screw into the stud: Hillman Power Pro 8 x 1-3/4" (44.5 mm), common.py table
WALL_SLOT_EDGE = 4.0      # mm, plate left each side of the countersink at the slot ends
WALL_SLOT_TRAVEL = 10.0   # mm, vertical adjustment of each wall slot (kept short: the slot roof bridges this far)
WALL_SLOT_GAP = 8.0       # mm, clear plate between the brace root and the lower wall slot
WALL_END = 10.0           # mm, plate left below the lower wall slot
TABLE_SCREW = "#8"        # backup tabletop screw if the tape fails, same Hillman 8 x 1-3/4", common.py table
TOWER2_LEN = 60.0         # mm, outer tower length along x; its table face is the VHB tape pad

# ---- Derived layout (x from the wall) ----
TOWER_H = max(TOWER_MIN_H, RAIL_DEPTH + RAIL_SLOP)   # notch deep enough for the rail
BAR_TOP = TOWER_H
BAR_BOT = TOWER_H + ARM_T
T1_START = 0.0                                       # solid block from the wall: the rail's push goes straight into the wall
T1_END = RAIL_NEAR_MIN - RAIL_SLOP                   # inner tower is a stop; the lip is too narrow to screw
NOTCH_W = (RAIL_NEAR_MAX - RAIL_NEAR_MIN) + RAIL_W + 2 * RAIL_SLOP
T2_START = RAIL_NEAR_MIN + (RAIL_NEAR_MAX - RAIL_NEAR_MIN) + RAIL_W + RAIL_SLOP
ARM_LEN = T2_START + TOWER2_LEN
BRACE_RUN_X = T2_START - WALL_T                      # brace lands under the start of the outer tower
_brace_len = (BRACE_RUN_X ** 2 + BRACE_RUN_Y ** 2) ** 0.5
BRACE_DV = TRUSS_W * _brace_len / BRACE_RUN_X        # brace width measured vertically
BRACE_DH = TRUSS_W * _brace_len / BRACE_RUN_Y        # and horizontally
BRACE_ROOT_TOP = BAR_BOT + BRACE_RUN_Y - BRACE_DV    # where the brace meets the plate, top
BRACE_ROOT_BOT = BAR_BOT + BRACE_RUN_Y               # and bottom
_head = screw_csk_d(WALL_SCREW)
# one slot above the brace root, one below, so the screws straddle it
_slot_h = _head + WALL_SLOT_TRAVEL                   # overall slot length along y
WALL_SLOT_D = [BAR_BOT + 8.0 + _slot_h / 2, BRACE_ROOT_BOT + WALL_SLOT_GAP + _slot_h / 2]   # slot centres, mm below the table face
WALL_H = WALL_SLOT_D[1] + _slot_h / 2 + WALL_END     # wall plate height below the tabletop face


def block(x0, x1, y0, y1):
    """Box between x0..x1 and y0..y1 (y measured down from the table face), z 0..WIDTH."""
    return Pos(x0, -y1, 0) * Box(x1 - x0, y1 - y0, WIDTH, align=Align.MIN)


def csk_slot(size, depth, travel):
    """Countersunk slot cutter, long along z, drilled along x through `depth` of material.

    Head face at x=depth opening toward +x, 90 degree countersink, centred on y=0. The slot
    runs from z=0 up to travel, with a countersink cone at each end.
    """
    dc = screw_csk_d(size)
    dh = hole_d(screw_clear_d(size))
    ch = (dc - dh) / 2
    prism = extrude(Polygon((depth + 0.01, dc / 2), (depth + 0.01, -dc / 2),
                            (depth - ch, -dh / 2), (-1, -dh / 2), (-1, dh / 2),
                            (depth - ch, dh / 2), align=None), travel, dir=(0, 0, 1))
    cone = Pos(depth, 0, 0) * Rot(0, -90, 0) * screw_hole_csk(size, depth + 1)
    return prism + cone + Pos(0, 0, travel) * cone


def make_bracket(towers=True):
    """One bracket; towers=False is the flat variant (arm bar top is the table face)."""
    p = block(0, WALL_T, BAR_TOP, WALL_H)                # wall plate
    p += block(0, ARM_LEN, BAR_TOP, BAR_BOT)             # arm bar
    if towers:
        p += block(T1_START, T1_END, 0, BAR_TOP)         # inner tower
        p += block(T2_START, ARM_LEN, 0, BAR_TOP)        # outer tower
    # brace from the wall plate down-left up to the arm, under the outer tower
    outer = Polygon((WALL_T, -BAR_BOT), (WALL_T, -(BAR_BOT + BRACE_RUN_Y)),
                    (WALL_T + BRACE_RUN_X, -BAR_BOT), align=None)
    opening = Polygon((WALL_T, -BAR_BOT), (WALL_T, -(BAR_BOT + BRACE_RUN_Y - BRACE_DV)),
                      (WALL_T + BRACE_RUN_X - BRACE_DH, -BAR_BOT), align=None)
    p += extrude(outer, WIDTH, dir=(0, 0, 1)) - extrude(opening, WIDTH, dir=(0, 0, 1))
    # fillet the inside corners: tower roots, then the corners around the brace
    def corner_edges(points):
        return p.edges().filter_by(Axis.Z).filter_by(
            lambda e: any(abs(e.center().X - x) < 0.01 and abs(e.center().Y + y) < 0.01
                          for x, y in points))
    if towers:
        p = fillet(corner_edges([(T1_END, BAR_TOP), (T2_START, BAR_TOP)]), ROOT_FILLET)
    p = fillet(corner_edges([
        (WALL_T, BAR_BOT),                                         # plate meets arm, inside
        (WALL_T, BAR_BOT + BRACE_RUN_Y),                           # brace meets plate, outside
        (WALL_T, BAR_BOT + BRACE_RUN_Y - BRACE_DV),                # brace meets plate, opening
        (WALL_T + BRACE_RUN_X, BAR_BOT),                           # brace meets arm, outside
        (WALL_T + BRACE_RUN_X - BRACE_DH, BAR_BOT)]), BRACE_FILLET)  # brace meets arm, opening
    # wall slots: countersunk, drilled along x, long along y (height adjustment), centred in
    # the width. The cutter is built long along z, so turn it about x to lie along y.
    cutter = Rot(90, 0, 0) * csk_slot(WALL_SCREW, WALL_T, WALL_SLOT_TRAVEL)   # spans y 0..-travel
    assert WALL_SLOT_D[0] + _slot_h / 2 < BRACE_ROOT_TOP - 5, "upper slot hits the brace root"
    assert WALL_SLOT_D[1] - _slot_h / 2 > BRACE_ROOT_BOT + 5, "lower slot hits the brace root"
    for d in WALL_SLOT_D:
        p -= Pos(0, -d + WALL_SLOT_TRAVEL / 2, WIDTH / 2) * cutter
    # backup tabletop slot: countersunk from the arm underside up through the outer tower,
    # long along z (an arch top prints without bridging)
    ttravel = WIDTH - screw_csk_d(TABLE_SCREW) - 2 * WALL_SLOT_EDGE
    tcut = csk_slot(TABLE_SCREW, BAR_BOT, ttravel)
    p -= Pos(T2_START + TOWER2_LEN / 2, 0, (WIDTH - ttravel) / 2) * Rot(0, 0, -90) * tcut
    return p if towers else Pos(0, BAR_TOP, 0) * p       # flat: lift so the arm top sits at y=0


def build():
    p = make_bracket()
    flat = make_bracket(towers=False)
    # two on a plate, stacked along y; both print flat on the z=0 face
    gap = 10.0                                           # mm between the two parts
    plate = p + Pos(0, -(WALL_H + gap), 0) * p
    assert ARM_LEN <= BED[0] and 2 * WALL_H + gap <= BED[1], "plate exceeds the bed"
    return {"bracket": p, "plate": plate, "bracket_flat": flat}
