"""Controller pod for the desk fan: XIAO ESP32-S3, BME280, one panel pot on the lid, all soldered direct.

Local frame: floor on z = 0 (fuses to the stand's cheek), lid outward on +z. X runs along the airflow (+X = exhaust).
Layout in plan: pots in one band (knobs on the lid), XIAO and BME280 in the other band.
The BME280 sits on pegs against the -X wall's inner face, chip looking out through a window to the intake; the XIAO's USB-C port faces the +Y (outer) wall and is clamped between a
floor pad and a lid rib so plugging in loads the plastic, not the solder pads.
Dimensions marked TODO are placeholders until measured with calipers.
"""
from build123d import Align, Axis, Box, Compound, Cylinder, Pos, Rot, chamfer, fillet

from common import *

# ---- XIAO ESP32-S3 (measured) ----
XIAO_L = 22.0             # mm, board length (measured)
XIAO_W = 18.0             # mm, board width (measured)
XIAO_PCB_T = 1.25         # mm, board thickness (measured)
XIAO_TOP = 4.5            # mm, board bottom to top of the USB-C shell (measured)
XIAO_USB_Z = 2.9          # mm, port centre above the board bottom; TODO measure (assumes a 3.2 mm tall port shell)
USBC_W = 10.0             # mm, USB-C cutout width (plug shell about 8.3 plus clearance); TODO verify with a plug
USBC_H = 4.5              # mm, USB-C cutout height (plug about 2.6 plus clearance); TODO verify with a plug
USB_LEN = 7.0             # mm, port shell length along X, clamped by the lid rib; TODO measure
STOP_T = 2.0              # mm, backstop thickness along Y
SUPPORT_L = 3.0           # mm, end support length along Y under each end of the board
EDGE_FREE = 2.0           # mm, board edge kept clear of supports so the castellated pads stay open for soldering
STOP_ABOVE = 1.5          # mm, backstop stands this far above the board's top face
PAD_H = 1.0               # mm, floor pad under the XIAO so solder tails and the underside clear the floor

# ---- BME280 module (measured) ----
BME_L = 15.5              # mm, board length (measured)
BME_W = 12.5              # mm, board width (measured)
BME_T = 1.6               # mm, board thickness (measured)
BME_HOLE_D = 2.9          # mm, mounting hole diameter (measured: 13.28 outer span and 7.45 inner span of the two holes)
BME_HOLE_PITCH = 10.37    # mm, hole centre to centre, along the board's long side (measured, (13.28 + 7.45) / 2)
BME_HOLE_EDGE = 2.5       # mm, hole centres from the board's nearer long edge; TODO measure
BME_WIN = 8.0             # mm, square window through the wall over the chip, centred on the board; TODO measure the chip
PEG_D = BME_HOLE_D - FIT_SLIDE   # mm, retention peg diameter: slips through the hole, glued from the cavity side
PEG_L = BME_T + 1.2       # mm, peg length from the wall: through the board plus 1.2 mm to glue
BME_Z0 = 3.0              # mm, board bottom above the pod floor plane (z = 0)
BME_DY = -3.5             # mm, board shifted along Y from the XIAO centre so it clears the corner insert post

# ---- Panel pot, 16 mm class (measured) ----
POT_CAN_D = 16.39         # mm, can diameter (measured)
POT_CAN_H = 15.0          # mm, can height without the knob (measured)
POT_BUSH_D = 6.84         # mm, bushing across the threads (measured)
POT_SHAFT_D = 5.8         # mm, shaft (measured)
POT_BUSH_L = 7.0          # mm, threaded bushing length above the can; TODO measure (must exceed LID_T plus the nut)
POT_LUG_H = 6.0           # mm, solder lug and wire clearance behind the can; TODO measure the lugs
KNOB_D = 12.0             # mm, knob diameter (measured; confirm which of 12 / 15 is the diameter)
KNOB_H = 15.0             # mm, knob height (measured)
FAN_SLOT_W = 12.0         # mm, fan-lead slot width in the +X wall, open to the top so the wired fan plug drops in (lid closes it); TODO measure the plug
FAN_SLOT_Y = 2.0          # mm, slot centre along Y from the box centre: between the pot band and the XIAO, clear of the corner posts
FAN_SLOT_Z = 3.0          # mm, slot bottom above the floor's top face (the wires rest here)
N_POTS = 1                # one pot on hand: target temperature (fan speed follows the sensor)
POT_PITCH = 20.0          # mm, centre to centre; knobs stay clear of each other

# ---- Pod ----
WALL = 2.0                # mm, walls
FLOOR = 2.0               # mm, floor
LID_T = 3.0               # mm, lid thickness
CORNER_R = 5.0            # mm, rounded vertical corners
POST = 6.0                # mm, square insert post at each cavity corner

BAND_POT = POT_CAN_D + 2 * FIT_LOOSE          # mm (Y), band holding the pot can, on the -Y (inner) side
BAND_XIAO = XIAO_L + 2 * FIT_LOOSE            # mm (Y), band holding the XIAO, USB-C end against the +Y (outer) wall
CAV_X = 36.0                                  # mm; wide enough that the corner posts leave 3 mm beside each XIAO long edge (pads stay open)
CAV_Y = BAND_POT + BAND_XIAO
CAV_H = POT_CAN_H + POT_LUG_H
OUT_X = CAV_X + 2 * WALL
OUT_Y = CAV_Y + 2 * WALL
OUT_Z = FLOOR + CAV_H                         # lid underside height
YP = -OUT_Y / 2 + WALL + BAND_POT / 2         # pot centre
YX = OUT_Y / 2 - WALL - XIAO_L / 2            # XIAO and sensor centre along Y (XIAO flush to the +Y wall)

POT_X = [(i - (N_POTS - 1) / 2) * POT_PITCH for i in range(N_POTS)]
XIAO_X = 0.0                                  # XIAO centre along X: centred between the corner posts
USB_Z = FLOOR + PAD_H + XIAO_USB_Z            # port centre height


YB = YX + BME_DY                              # BME280 centre along Y


def _peg_positions():
    """Peg centres (x at the wall's inner face, y, z): holes lie along the board's long side (z), near one long edge (-y)."""
    x = -OUT_X / 2 + WALL - 0.01
    y = YB - BME_W / 2 + BME_HOLE_EDGE
    zc = BME_Z0 + BME_L / 2
    return [(x, y, zc - BME_HOLE_PITCH / 2), (x, y, zc + BME_HOLE_PITCH / 2)]


def _box(x, y, z, sx, sy, sz) -> Box:
    """Box with its -Z face at z, centred at x, y."""
    return Pos(x, y, z) * Box(sx, sy, sz, align=(Align.CENTER, Align.CENTER, Align.MIN))


def _posts():
    return [(sx * (OUT_X / 2 - WALL - POST / 2), sy * (OUT_Y / 2 - WALL - POST / 2)) for sx in (-1, 1) for sy in (-1, 1)]


def _round_verticals(part, r):
    return fillet(part.edges().filter_by(Axis.Z), r)


def box():
    body = _round_verticals(_box(0, 0, 0, OUT_X, OUT_Y, OUT_Z), CORNER_R)
    body -= _box(0, 0, FLOOR, CAV_X, CAV_Y, CAV_H + 0.01)
    for x, y in _posts():
        body += _box(x, y, FLOOR - 0.01, POST, POST, CAV_H + 0.01)
        body -= Pos(x, y, OUT_Z) * Rot(180, 0, 0) * insert_pocket("M3")
    # XIAO cradle, built to leave the board's long-edge castellated pads open for soldering: two short end supports under
    # the middle of the board (clear of the edge pads), and a backstop wall past the far end so a plugged-in cable cannot push
    # the board back. The USB-C cutout sets the sideways position; hot glue goes over the board once it is wired and tested.
    top = FLOOR + PAD_H + XIAO_PCB_T + STOP_ABOVE            # backstop reaches this far above the floor
    far_y = YX - XIAO_L / 2                                  # board's far end
    for y in (far_y + SUPPORT_L / 2, YX + XIAO_L / 2 - SUPPORT_L / 2):
        body += _box(XIAO_X, y, FLOOR - 0.01, XIAO_W - 2 * EDGE_FREE, SUPPORT_L, PAD_H + 0.01)
    body += _box(XIAO_X, far_y - FIT_SNUG - STOP_T / 2, FLOOR - 0.01, XIAO_W, STOP_T, top - FLOOR + 0.01)
    # BME280 retention: window over the chip through the -X wall, two pegs on the wall's inner face through the board holes.
    wx = -OUT_X / 2 + WALL                       # inner face of the -X wall
    body -= _box(-OUT_X / 2 + WALL / 2, YB, BME_Z0 + BME_L / 2 - BME_WIN / 2, WALL + 0.02, BME_WIN, BME_WIN)
    for x, y, z in _peg_positions():
        body += Pos(x, y, z) * Rot(0, 90, 0) * Cylinder(PEG_D / 2, PEG_L + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Fan lead slot in the +X wall, open at the top: wire and test the fan outside, drop the plug in from above, the lid closes it.
    slot_h = OUT_Z - FLOOR - FAN_SLOT_Z + 0.01
    body -= Pos(OUT_X / 2 - WALL / 2, FAN_SLOT_Y, FLOOR + FAN_SLOT_Z + slot_h / 2) * Box(WALL + 0.02, FAN_SLOT_W, slot_h)
    # USB-C cutout in the +Y (outer) wall at the port's height and the XIAO's position along X.
    body -= _box(XIAO_X, OUT_Y / 2 - WALL / 2, USB_Z - USBC_H / 2, USBC_W, WALL + 0.02, USBC_H)
    return chamfer_bottom(body)


def chamfer_bottom(body):
    return chamfer(body.faces().sort_by(Axis.Z)[0].edges(), BOTTOM_CHAMFER)


def lid():
    plate = _round_verticals(_box(0, 0, 0, OUT_X, OUT_Y, LID_T), CORNER_R)
    for x in POT_X:
        plate -= Pos(x, YP, -0.01) * Cylinder(hole_d(POT_BUSH_D) / 2, LID_T + 0.02, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for x, y in _posts():
        plate -= Pos(x, y, -0.01) * screw_hole("M3", LID_T + 0.02)
    # Rib that clamps the USB-C port shell against the floor pad: hangs from the lid onto the port's top.
    rib_h = OUT_Z - (FLOOR + PAD_H + XIAO_TOP) - 0.1
    plate += _box(XIAO_X, OUT_Y / 2 - WALL - USB_LEN / 2, -rib_h, USBC_W - 1.0, USB_LEN, rib_h + 0.01)
    top = plate.faces().sort_by(Axis.Z)[-1]
    return plate


def lid_print():
    """Lid in print orientation: outer face on the bed, the clamp rib standing up from the inside face."""
    flipped = Pos(0, 0, LID_T) * Rot(180, 0, 0) * lid()
    bottom = flipped.faces().sort_by(Axis.Z)[0]
    return chamfer(bottom.outer_wire().edges(), BOTTOM_CHAMFER)   # chamfer the outer edge only, not the screw holes


def reference_parts():
    """Pots, XIAO and BME280 as solids in place (lid in place at z = OUT_Z). For clash checks only; never printed."""
    parts = {}
    for i, x in enumerate(POT_X):
        can = Pos(x, YP, OUT_Z - POT_CAN_H) * Cylinder(POT_CAN_D / 2, POT_CAN_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        bush = Pos(x, YP, OUT_Z) * Cylinder(POT_BUSH_D / 2, POT_BUSH_L, align=(Align.CENTER, Align.CENTER, Align.MIN))
        knob = Pos(x, YP, OUT_Z + LID_T + 2.0) * Cylinder(KNOB_D / 2, KNOB_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        parts[f"pot{i}"] = can + bush + knob
    parts["xiao"] = _box(XIAO_X, YX, FLOOR + PAD_H, XIAO_W, XIAO_L, XIAO_PCB_T) + _box(
        XIAO_X, YX + XIAO_L / 2 - USB_LEN / 2, FLOOR + PAD_H + XIAO_PCB_T, 8.94, USB_LEN, XIAO_TOP - XIAO_PCB_T)
    bme = _box(-OUT_X / 2 + WALL + BME_T / 2, YB, BME_Z0, BME_T, BME_W, BME_L)
    for x, y, z in _peg_positions():
        bme -= Pos(x, y, z) * Rot(0, 90, 0) * Cylinder(BME_HOLE_D / 2, 10, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    parts["bme"] = bme
    return parts


def review(lift: float = 30.0):
    """Box open, lid lifted off by `lift` mm, and the pot, XIAO and BME280 in place. For looking inside; never printed."""
    ref = reference_parts()
    pot_up = Pos(0, 0, lift)   # the pot hangs from the lid, so it lifts with it
    parts = [box(), Pos(0, 0, OUT_Z + lift) * lid(), ref["xiao"], ref["bme"]]
    parts += [pot_up * ref[n] for n in ref if n.startswith("pot")]
    return Compound(parts)


def build():
    return {"controller_box": box(), "controller_lid": lid_print(), "controller_review": review()}
