// Shared constants and helpers. Millimetres only.
// Values marked "starting value" are replaced after printing calibration/fit-test.scad.

// ---- Printer / process ----
NOZZLE   = 0.4;            // mm, installed nozzle diameter
LINE_W   = 0.42;           // mm, extrusion width
LAYER_H  = 0.2;            // mm
MIN_WALL = 3 * LINE_W;     // mm, thinnest wall to design (3 perimeters)
BED      = [256, 256, 260]; // mm, X2D build volume
BOTTOM_CHAMFER = 0.5;      // mm, first-layer chamfer against elephant's foot

// ---- Fits: clearance per side (mm). Starting values; replace after fit test. ----
FIT_PRESS = 0.10;
FIT_SNUG  = 0.20;
FIT_SLIDE = 0.30;
FIT_LOOSE = 0.50;

// Printed holes come out undersized. Starting value; replace after fit test.
HOLE_COMP = 0.20;          // mm added to hole diameter

// Compensated hole diameter for a nominal diameter d.
function hole_d(d) = d + HOLE_COMP;

// ---- Metric screws: [clearance hole d, socket head d, socket head h, countersink d] ----
SCREW_TABLE = [
  ["M2", [2.4, 3.8, 2.0,  4.4]],
  ["M3", [3.4, 5.5, 3.0,  6.6]],
  ["M4", [4.5, 7.0, 4.0,  8.8]],
  ["M5", [5.5, 8.5, 5.0, 10.4]],
];
function screw_row(size) =
  let(r = [for (e = SCREW_TABLE) if (e[0] == size) e[1]])
  assert(len(r) == 1, str("unknown screw size: ", size)) r[0];
function screw_clear_d(size) = screw_row(size)[0];
function screw_head_d(size)  = screw_row(size)[1];
function screw_head_h(size)  = screw_row(size)[2];
function screw_csk_d(size)   = screw_row(size)[3];

// Clearance hole along +Z from z=0 up to length l (centered if center=true).
module screw_hole(size, l, center = false) {
  translate([0, 0, center ? -l/2 : 0])
    cylinder(d = hole_d(screw_clear_d(size)), h = l, $fn = 48);
}

// Countersunk hole: head sits flush at z=0, screw goes toward +Z through length l.
// Head cone faces -Z (open at z=0). Cone angle 90 degrees.
module screw_hole_csk(size, l) {
  dc = screw_csk_d(size);
  dh = hole_d(screw_clear_d(size));
  ch = (dc - dh) / 2;          // 45 degree cone height
  translate([0, 0, -0.01]) cylinder(d = dc + 0.02, h = 0.01, $fn = 48);
  cylinder(d1 = dc, d2 = dh, h = ch, $fn = 48);
  translate([0, 0, ch - 0.01]) cylinder(d = dh, h = l - ch + 0.01, $fn = 48);
}

// ---- Heat-set inserts: [pocket d, pocket depth] ----
// TODO verify against purchased inserts (pocket diameters vary by brand).
INSERT_TABLE = [
  ["M2", [3.2, 4.0]],
  ["M3", [4.0, 5.0]],
  ["M4", [5.6, 6.5]],
  ["M5", [6.4, 8.0]],
];
function insert_row(size) =
  let(r = [for (e = INSERT_TABLE) if (e[0] == size) e[1]])
  assert(len(r) == 1, str("unknown insert size: ", size)) r[0];
function insert_d(size)     = insert_row(size)[0];
function insert_depth(size) = insert_row(size)[1];

// Blind pocket opening at z=0 and going toward +Z. Pocket d is NOT run through hole_d():
// the table values are already printed-size targets (verify with a test print).
module insert_pocket(size) {
  translate([0, 0, -0.01])
    cylinder(d = insert_d(size), h = insert_depth(size) + 0.01, $fn = 48);
}
