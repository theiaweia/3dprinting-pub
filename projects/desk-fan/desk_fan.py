"""Desk fan: one assembled model (base + fan frame with grille + filter ring), split into printable parts later.

Fan: Noctua NF-A20 5V PWM, 200 x 200 x 30 mm. Airflow runs along +X; the intake (filter) faces -X.
Stack along the airflow: filter ring | foam | frame (grille) | NA-AV3 pads | fan.
"""
import math
import sys
from pathlib import Path

from build123d import Align, Axis, Box, Compound, Cylinder, GeomType, Part, Pos, RegularPolygon, Rot, chamfer, extrude, fillet

from common import *

sys.path.insert(0, str(Path(__file__).resolve().parent))   # the build runner only puts lib/ on the path
import controller_box as cb  # noqa: E402

# ---- Fan (Noctua datasheet) ----
FAN = 200.0               # mm, fan frame width and height
FAN_T = 30.0              # mm, fan thickness without the anti-vibration pads
PAD_T = 2.0               # mm, space taken by the NA-AV3 pads (datasheet: 32 mm with pads)
FAN_PITCH = 154.0         # mm, mounting hole spacing used (datasheet also lists 170 and 110 x 180)
FAN_SCREW = "M4"          # Noctua CAD: 4.3 mm holes at 154, 170 and 110 x 180 pitches = M4 clearance (through-bolt)
FAN_OPEN_D = 192.0        # mm, narrowest round opening in the fan frame (Noctua CAD, impeller 187 mm); confirm with calipers

# ---- Frame ----
WALL = 4.0                # mm, frame border beyond the fan outline
FRAME_T = 10.0            # mm, frame thickness (fan screws pass through it into captive nuts; M3 inserts sit in it)
FRAME = FAN + 2 * WALL    # mm, outer width of frame and filter ring

# ---- Grille (rigid support so the fan cannot pull the foam into the blades) ----
GRILLE_T = 3.0            # mm, grille depth; its face is flush with the frame's intake face
STRUT_W = 2.4             # mm, spoke and ring width
N_RINGS = 2               # concentric rings inside the opening
N_SPOKE_LINES = 4         # each line is two spokes (4 lines = 8 spokes)

# ---- Filter (washable open-cell foam disc held between the ring and the grille) ----
FOAM_T = 6.35             # mm, foam sheet thickness (1/4 in, 10 PPI reticulated); TODO measure foam bought
COMPRESS = 0.2            # fraction the foam is squeezed at the border
FOAM_GAP = FOAM_T * (1 - COMPRESS)   # mm, ring-to-frame gap set by the standoffs
FOAM_D = 206.0            # mm, foam disc diameter to cut (covers the opening plus a border, clear of the corner screws)
RING_T = 3.0              # mm, filter ring thickness
BOSS_D = 10.0             # mm, standoff diameter at each clamp screw
CLAMP_SCREW = "M3"        # screw clamping ring to frame through the standoffs
CLAMP_INSET = 10.0        # mm, clamp screw centre distance from the outer edge
FRAME_R = CLAMP_INSET     # mm, frame and ring corner radius, concentric with the clamp screws so the standoffs sit flush
BASE_R = 16.0             # mm, base plate corner radius
CHEEK_R = 28.0            # mm, radius easing each cheek's rear top corner (the front stays near-square so it keeps carrying the pod)
CHEEK_R_FRONT = 8.0       # mm, radius on the cheek's front top corner
SOFT = 1.5                # mm, small edge fillet on visible top edges

# ---- Vibration damping ----
GASKET_W = 5.0            # mm, foam gasket strip width on the fan side (uxcell 5 x 3 mm strip); TODO measure strip bought
GASKET_D = 1.0            # mm, gasket groove depth; a 3 mm strip then stands 2 mm proud, matching PAD_T
FOOT_D = 12.7             # mm, self-adhesive 1/2 inch bumper (listing: 0.1 in thick); TODO measure feet bought
FOOT_H = 2.54             # mm, bumper thickness (0.1 in)
FOOT_RECESS = 1.0         # mm, foot recess depth in the base underside; the pad then stands FOOT_H - FOOT_RECESS proud

# ---- Base (thin plate below the opening so it never blocks the airflow; cheeks hold the stack at its sides) ----
BASE_H = 8.0              # mm, plate height; the opening's lowest edge stays (FRAME - FAN_OPEN_D) / 2 - EMBED above the plate top however thick this is
EMBED = 2.0               # mm, how far the stack's bottom edge sits into the plate
CHEEK_T = 6.0             # mm, side cheek thickness (also the plate's border beyond the frame)
CHEEK_H = 70.0            # mm, side cheek height above the stack's bottom edge
TILT = 5.0                # degrees, airflow tilts up from horizontal
POD_GAP = 3.0             # mm, clearance between the controller pod and the filter ring
POD_INSET = 4.0           # mm, pod set in from the plate's front and outer edges
BASE_REAR = 38.0          # mm, plate extent behind the assembly centre (the front extent follows the pod)

# ---- Split into printable parts ----
POD_POCKET_D = 1.0        # mm, locating pocket depth in the plate for the pod (the pod is glued in)
CHEEK_DOWN = 4.0          # mm, cheek extends below the stack's bottom edge so it fuses into the plate
SIDE_SCREW = "M3"         # side hole size in the cheeks and frame (already printed: glued pins use these holes, no screws or inserts)
PIN_D = 3.0               # mm, glued pin. Printed cheek hole measures 3.34 mm (modelled 3.65), so 0.17 mm per side
PIN_END_CHAMFER = 0.5     # mm, chamfer on both pin ends so it starts into the hole
SIDE_SCREW_Z = (25.0, 55.0)   # mm, heights of the side pins above the stack's bottom edge (stack coordinates)

# ---- TPU damping parts (printed in TPU on the left nozzle; replace foam strip, NA-AV3 pads and bumpers) ----
TPU_STRIP_W = 12.0        # mm, support strip width along the airflow, under the fan's bottom edge
TPU_STRIP_L = 120.0       # mm, support strip length across the plate
TPU_STRIP_T = 2.0         # mm, support strip thickness (the ledge in the plate sits this far below the stack's bottom edge)
TPU_WASHER_OD = 10.0      # mm, spacer washer outer diameter at each fan screw
TPU_WASHER_T = PAD_T      # mm, spacer washer thickness, fills the pad gap between frame and fan
TPU_GASKET_H = GASKET_D + PAD_T   # mm, gasket ring height: sits in the groove and stands PAD_T proud

# ---- Lead tape weight pockets in the plate underside, fore and aft of the stack ----
LEAD_L = 120.0            # mm, pocket length across the plate; TODO measure tape width bought
LEAD_W = 20.0             # mm, pocket width along the airflow
LEAD_D = 1.5              # mm, pocket depth (layers of tape); TODO measure tape thickness

# ---- Derived stack positions along the airflow (x from the ring's intake face) ----
FRAME_X = RING_T + FOAM_GAP
FAN_X = FRAME_X + FRAME_T + PAD_T
STACK_T = FAN_X + FAN_T
OPEN_R = FAN_OPEN_D / 2

# ---- Controller pod on the base plate, front corner, ahead of the ring ----
# The stack tilts up toward +x, so the ring's front face moves toward -x as it rises; use its position at the pod's top.
_POD_TOP = cb.OUT_Z + cb.LID_T + 2.0 + cb.KNOB_H                       # mm above the plate, knob included
_ring_z = (_POD_TOP - (BASE_H - EMBED) + (STACK_T / 2) * math.sin(math.radians(TILT))) / math.cos(math.radians(TILT))
RING_FRONT_X = -(STACK_T / 2) * math.cos(math.radians(TILT)) - _ring_z * math.sin(math.radians(TILT))
POD_X1 = RING_FRONT_X - POD_GAP                                        # pod rear edge
POD_X0 = POD_X1 - cb.OUT_X                                             # pod front edge
PLATE_X0 = POD_X0 - POD_INSET                                          # plate front
PLATE_X1 = BASE_REAR                                                   # plate rear
PLATE_W = FRAME + 2 * CHEEK_T + 2 * FIT_SLIDE                          # plate width across (cheeks stand a slide fit clear of the frame)


def _flat_box(w: float, l: float, h: float, z0: float = 0.0) -> Part:
    return Pos(0, 0, z0) * Box(w, l, h, align=(Align.CENTER, Align.CENTER, Align.MIN))


def _annulus(r_in: float, r_out: float, h: float, z0: float = 0.0) -> Part:
    ring = Pos(0, 0, z0) * Cylinder(r_out, h, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return ring - Pos(0, 0, z0 - 0.01) * Cylinder(r_in, h + 0.02, align=(Align.CENTER, Align.CENTER, Align.MIN))


def _corners(inset: float):
    h = FRAME / 2 - inset
    return [(sx * h, sy * h) for sx in (-1, 1) for sy in (-1, 1)]


def frame() -> Part:
    """Flat frame, intake face at z = 0 (grille flush with it), fan face at z = FRAME_T."""
    body = fillet(_flat_box(FRAME, FRAME, FRAME_T).edges().filter_by(Axis.Z), FRAME_R)
    # Opening: full depth behind the grille, grille struts left standing in front.
    body -= _annulus(0, OPEN_R, FRAME_T - GRILLE_T + 0.01, GRILLE_T)
    struts = None
    for i in range(1, N_RINGS + 1):
        r = OPEN_R * i / (N_RINGS + 1)
        ring = _annulus(r - STRUT_W / 2, r + STRUT_W / 2, GRILLE_T + 0.02, -0.01)
        struts = ring if struts is None else struts + ring
    for k in range(N_SPOKE_LINES):
        spoke = Rot(0, 0, k * 180 / N_SPOKE_LINES) * _flat_box(2 * OPEN_R, STRUT_W, GRILLE_T + 0.02, -0.01)
        struts = struts + spoke
    body -= _annulus(0, OPEN_R, GRILLE_T + 0.02, -0.01) - struts
    # Gasket groove on the fan face, just outside the opening.
    body -= _annulus(OPEN_R + 2, OPEN_R + 2 + GASKET_W, GASKET_D + 0.01, FRAME_T - GASKET_D)
    # Fan screws: clear hole through the frame, captive hex nut pocket opening on the intake face (ring goes on after the nuts).
    p = FAN_PITCH / 2
    nut_r = (nut_af(FAN_SCREW) + NUT_CLEAR) / math.sqrt(3)     # circumradius for the across-flats width
    nut_pocket = extrude(RegularPolygon(nut_r, 6), nut_h(FAN_SCREW) + NUT_CLEAR + 0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            body -= Pos(sx * p, sy * p, -0.01) * screw_hole(FAN_SCREW, FRAME_T + 0.02)
            body -= Pos(sx * p, sy * p, -0.01) * nut_pocket
    # Side screw inserts in the frame's side edges (screws pass through the cheeks).
    for sy in (-1, 1):
        for z in SIDE_SCREW_Z:
            body -= Pos(FRAME / 2 - z, sy * FRAME / 2, FRAME_T / 2) * Rot(sy * 90, 0, 0) * insert_pocket(SIDE_SCREW)
    # Clamp screw inserts, opening on the intake face.
    for x, y in _corners(CLAMP_INSET):
        body -= Pos(x, y, 0) * insert_pocket(CLAMP_SCREW)
    return body


def filter_ring() -> Part:
    """Flat ring with a standoff at each clamp screw; the foam border is squeezed between the ring and the frame."""
    ring = fillet(_flat_box(FRAME, FRAME, RING_T).edges().filter_by(Axis.Z), FRAME_R)
    ring -= Pos(0, 0, -0.01) * Cylinder(OPEN_R, RING_T + 0.02, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for x, y in _corners(CLAMP_INSET):
        ring += Pos(x, y, RING_T - 0.01) * Cylinder(BOSS_D / 2, FOAM_GAP + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
        ring -= Pos(x, y, -0.01) * screw_hole(CLAMP_SCREW, RING_T + FOAM_GAP + 0.1)
    return ring


def _to_stack(shape: Part, x0: float) -> Part:
    """Flat part (thickness along +z, centred in x/y) -> stack coordinates: thickness along +x from x0, bottom edge at z = 0."""
    return Pos(x0, 0, FRAME / 2) * Rot(0, 90, 0) * shape


def _tilted(shape: Part) -> Part:
    """Stack coordinates -> assembly: centred on the base, bottom edge SLOT_D deep, tilted up toward +x."""
    return Pos(0, 0, BASE_H - EMBED) * Rot(0, -TILT, 0) * Pos(-STACK_T / 2, 0, 0) * shape


def pod_xy() -> tuple:
    """Pod centre on the plate (x, y)."""
    return (POD_X0 + POD_X1) / 2, PLATE_W / 2 - POD_INSET - cb.OUT_Y / 2


def base() -> Part:
    """Plate with its cheeks: groove for the frame and ring, ledge under the fan, pod pocket, tape pockets, feet. One print."""
    body = Pos((PLATE_X0 + PLATE_X1) / 2, 0, 0) * _flat_box(PLATE_X1 - PLATE_X0, PLATE_W, BASE_H)
    body = fillet(body.edges().filter_by(Axis.Z), BASE_R)
    # Groove for the ring and frame: its floor is the stack's tilted bottom plane (so the plate keeps at least 1.8 mm under it).
    groove_w = FRAME + 2 * FIT_SLIDE
    body -= _tilted(Pos(-FIT_SLIDE, -groove_w / 2, 0) * Box(FRAME_X + FRAME_T + 2 * FIT_SLIDE, groove_w, 30, align=(Align.MIN, Align.MIN, Align.MIN)))
    # Ledge under the fan: lowered to TPU_STRIP_T below the stack's bottom edge so a TPU strip carries the fan.
    fan_w = FRAME + 2 * FIT_SLIDE
    body -= _tilted(Pos(FAN_X - PAD_T - FIT_SLIDE, -fan_w / 2, -TPU_STRIP_T) * Box(
        PAD_T + FAN_T + 2 * FIT_SLIDE, fan_w, 40, align=(Align.MIN, Align.MIN, Align.MIN)))
    # Locating pocket for the controller pod (the pod is glued in).
    px, py = pod_xy()
    pocket = fillet(Box(cb.OUT_X + 2 * FIT_SLIDE, cb.OUT_Y + 2 * FIT_SLIDE, POD_POCKET_D + 0.02,
                        align=(Align.CENTER, Align.CENTER, Align.MIN)).edges().filter_by(Axis.Z), cb.CORNER_R + FIT_SLIDE)
    body -= Pos(px, py, BASE_H - POD_POCKET_D) * pocket
    # Lead tape pockets in the underside, fore and aft of the stack.
    for sx in (-1, 1):
        lx = (STACK_T / 2 + PLATE_X1) / 2 if sx > 0 else (PLATE_X0 + RING_FRONT_X) / 2
        body -= Pos(lx, 0, -0.01) * Box(LEAD_W, LEAD_L, LEAD_D + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Four foot recesses at the corners, clear of the groove and the ledge.
    fx, fy = (PLATE_X1 - PLATE_X0) / 2 - 2 * FOOT_D, PLATE_W / 2 - 2 * FOOT_D
    for sx in (-1, 1):
        for sy in (-1, 1):
            body -= Pos((PLATE_X0 + PLATE_X1) / 2 + sx * fx, sy * fy, -0.01) * Cylinder(FOOT_D / 2, FOOT_RECESS + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body = chamfer(body.faces().sort_by(Axis.Z)[0].edges(), BOTTOM_CHAMFER)
    # Cheeks, clipped above the plate's underside so they never poke out below it.
    clip = Pos(0, 0, 1.0) * Box(600, 600, 200, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return body + (_tilted(cheeks()) & clip)


def cheeks() -> Part:
    """Side walls a slide fit clear of the frame, in stack coordinates, with the side screw holes; they fuse into the plate."""
    out = None
    full_h = CHEEK_H + CHEEK_DOWN
    for sy in (-1, 1):
        c = Box(STACK_T, CHEEK_T, full_h, align=(Align.MIN, Align.CENTER, Align.MIN))

        def top_edge(part, at_rear):
            x = STACK_T if at_rear else 0.0
            return [e for e in part.edges().filter_by(Axis.Y)
                    if abs(e.center().X - x) < 0.5 and abs(e.center().Z - full_h) < 0.5]

        c = fillet(top_edge(c, True), CHEEK_R)           # rear top corner eased toward the exhaust end
        c = fillet(top_edge(c, False), CHEEK_R_FRONT)    # front top corner, small so the pod stays supported
        for z in SIDE_SCREW_Z:
            c -= Pos(FRAME_X + FRAME_T / 2, 0, z + CHEEK_DOWN) * Rot(90, 0, 0) * Cylinder(
                hole_d(screw_clear_d(SIDE_SCREW), horizontal=True) / 2, CHEEK_T + 2, align=(Align.CENTER, Align.CENTER, Align.CENTER))
        c = Pos(0, sy * (FRAME / 2 + FIT_SLIDE + CHEEK_T / 2), -CHEEK_DOWN) * c
        out = c if out is None else out + c
    return out


def pin() -> Part:
    """Glue-in pin for the printed side holes: through the cheek's clearance hole and the slide gap into the frame's insert pocket. Print lying down."""
    length = CHEEK_T + FIT_SLIDE + insert_depth(SIDE_SCREW) - 1.0     # stops 1 mm short of the pocket bottom, so glue pools there
    p = Pos(0, 0, PIN_D / 2) * Rot(0, 90, 0) * Cylinder(PIN_D / 2, length, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    return chamfer(p.edges().filter_by(GeomType.CIRCLE), PIN_END_CHAMFER)


def pod_box() -> Part:
    px, py = pod_xy()
    return Pos(px, py, BASE_H - POD_POCKET_D) * cb.box()


def pod_lid() -> Part:
    px, py = pod_xy()
    return Pos(px, py, BASE_H - POD_POCKET_D + cb.OUT_Z) * cb.lid()


def ring_placed() -> Part:
    return _tilted(_to_stack(filter_ring(), 0))


def frame_placed() -> Part:
    return _tilted(_to_stack(frame(), FRAME_X))


# ---- TPU parts (flat, ready to print) ----
def tpu_gasket() -> Part:
    """Ring that sits in the frame's gasket groove on the fan face."""
    return _annulus(OPEN_R + 2, OPEN_R + 2 + GASKET_W, TPU_GASKET_H)


def tpu_washer() -> Part:
    """Spacer at each fan screw, between the frame and the fan; print four."""
    return _annulus(screw_clear_d(FAN_SCREW) / 2 + FIT_SNUG, TPU_WASHER_OD / 2, TPU_WASHER_T)


def tpu_fan_strip() -> Part:
    """Strip on the plate's ledge that the fan's bottom edge rests on."""
    return _flat_box(TPU_STRIP_W, TPU_STRIP_L, TPU_STRIP_T)


def tpu_foot() -> Part:
    """Foot pad pressed into a recess in the plate underside; print four."""
    return Cylinder(FOOT_D / 2, FOOT_H, align=(Align.CENTER, Align.CENTER, Align.MIN))


def tpu_strip_placed() -> Part:
    return _tilted(Pos(FAN_X + FAN_T / 2, 0, -TPU_STRIP_T) * tpu_fan_strip())


def assembly() -> Compound:
    """All printed parts as separate bodies in place (never fused), for viewing and clash checks."""
    return Compound([base(), ring_placed(), frame_placed(), pod_box(), pod_lid(), tpu_strip_placed()])


def exploded(gap: float = 45.0) -> Compound:
    """The same bodies pulled apart: ring and fan side along the airflow, pod lid and frame lifted."""
    ring = _tilted(Pos(-gap, 0, 0) * _to_stack(filter_ring(), 0))
    frame_up = Pos(0, 0, 0) * frame_placed()
    lid_up = Pos(0, 0, gap) * pod_lid()
    fan = _tilted(Pos(FAN_X + gap, 0, 0) * Box(FAN_T, FAN, FAN, align=(Align.MIN, Align.CENTER, Align.MIN)))
    return Compound([base(), ring, frame_up, pod_box(), lid_up, tpu_strip_placed(), fan])


def fan_reference() -> Part:
    """Fan envelope in place. Reference only; not printed."""
    return _tilted(Pos(FAN_X, 0, 0) * Box(FAN_T, FAN, FAN, align=(Align.MIN, Align.CENTER, Align.MIN)))


def build():
    return {
        # Printed parts (PLA/ASA/PETG), each flat on the bed in its print orientation.
        "base": base(),
        "frame": frame(),
        "filter_ring": filter_ring(),
        "pin": pin(),
        # TPU parts.
        "tpu_gasket": tpu_gasket(),
        "tpu_washer": tpu_washer(),
        "tpu_fan_strip": tpu_fan_strip(),
        "tpu_foot": tpu_foot(),
        # Views, never printed. The controller pod box and lid come from controller_box.py.
        "desk_fan_assembly": assembly(),
        "desk_fan_exploded": exploded(),
        "fan_reference": fan_reference(),
    }
