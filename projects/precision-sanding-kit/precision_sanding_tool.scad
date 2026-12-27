// ============================================================================
// Parametric Precision Sanding Tool — Master Model (OpenSCAD Customizer)
// ============================================================================
// Configure any profile, nominal dimension, handle style, and PSA paper
// thickness using the OpenSCAD Customizer panel or CLI -D overrides.
//
// Example CLI export:
//   OPENSCADPATH=lib openscad --backend=manifold \
//     -D 'profile="convex"' -D 'profile_dim=3' \
//     -o build/convex_r3.stl projects/precision-sanding-kit/precision_sanding_tool.scad
// ============================================================================

include <lib/sanding_kit_lib.scad>

/* [Working Surface Profile] */
// Working tip geometry family
profile = "flat"; // [flat, convex, concave, angled, pointed, rounded_end, cylindrical, pointed_cyl, pad]

// Primary dimension: width (flat/rounded_end), tip width (pointed), radius (convex/concave), angle deg (angled), base diameter (cylindrical/pointed_cyl), pad diameter/size (pad)
profile_dim = 5.0; // [1.0 : 0.5 : 90.0]

// Tip diameter for pointed_cyl (conical cylinder, mm)
tip_dim = 1.6; // [1.2 : 0.2 : 6.0]

// Micro Pad head shape (when profile = "pad")
pad_shape = "round"; // [round, square]

// Micro Pad orientation: outward = small circle/square facing forward (+X) to poke into recesses; side = lollipop/dental-mirror pad on slim neck
pad_facing = "outward"; // [outward, side]

// Independent curve arc span for convex (30-180 deg) and concave (30-160 deg); 0 = Auto proportional width
curve_arc_deg = 0; // [0 : 5 : 180]

// Dedicated PSA sandpaper working surface length (mm)
work_length = 20.0; // [10.0 : 1.0 : 60.0]

// PSA sandpaper thickness (mm) — compensated automatically on curved/cylindrical profiles
paper_thickness = 0.25; // [0.10 : 0.05 : 0.50]

/* [Handle / Block Configuration] */
// Tool form factor: offset/angled ergonomic handles (default), palm sanding block, or straight (axial bore only)
handle_style = "offset"; // [offset, angled, block, straight]

// Palm block width for convex/concave blocks (mm; for flat blocks, profile_dim is the width)
block_width = 60.0; // [25.0 : 5.0 : 100.0]

// Palm block height (mm)
block_height = 28.0; // [18.0 : 1.0 : 40.0]

// Include sculpted <= 31 deg support-free side finger-grip scallops on palm blocks
block_grip = true;

// Bend plane for angled/offset handles: auto uses pitch (knuckle clearance) for flat/pointed, lateral (sightline) for others
handle_bend_dir = "auto"; // [auto, pitch, lateral]

// Offset/bend side: below = -\_ trowel (pad below hand, knuckles stay above large flat parts); above = _/- (pad above hand)
handle_offset_side = "below"; // [below, above]

// Overall tool length (mm)
overall_length = 120.0; // [90.0 : 5.0 : 180.0]

// Handle equivalent width (mm)
handle_width = 12.0; // [9.0 : 0.5 : 16.0]

// Handle thickness in Z (mm, 0.8 mm multiples match 0.16 & 0.20 mm layers)
handle_height = 9.6; // [8.0 : 0.8 : 12.8]

// Bend angle for angled handle (degrees)
handle_angle = 20.0; // [10.0 : 2.0 : 35.0]

// Crank offset distance for offset handle (mm; 22-28 mm gives full knuckle clearance on large flat blocks)
handle_offset = 16.0; // [6.0 : 1.0 : 34.0]

/* [Markings & Features] */
// Override auto-generated profile marking (leave blank for automatic code e.g. F5, CX3, CV5)
custom_label = "";

// Include recessed grit label pad on handle top (fits 6 mm label tape or Sharpie)
include_grit_pad = true;

// Include 4 mm pegboard / lanyard hanging hole at butt end
include_hang_hole = true;

/* [Advanced FDM Options] */
// Cylindrical bottom bed-contact flat ratio (0.293 = strict 45 deg support-free 270 deg arc; 0.05 = near-full circle)
cyl_flat_ratio = 0.293; // [0.05 : 0.01 : 0.35]

/* [Hidden] */
$fn = 48;

precision_sanding_tool(
    profile            = profile,
    dim                = profile_dim,
    tip_dim            = tip_dim,
    curve_arc_deg      = curve_arc_deg,
    pad_shape          = pad_shape,
    pad_facing         = pad_facing,
    handle_style       = handle_style,
    handle_bend_dir    = handle_bend_dir,
    handle_offset_side = handle_offset_side,
    overall_length     = overall_length,
    handle_width       = handle_width,
    handle_height      = handle_height,
    work_length        = work_length,
    paper_thickness    = paper_thickness,
    handle_angle       = handle_angle,
    handle_offset      = handle_offset,
    cyl_flat_ratio     = cyl_flat_ratio,
    block_width        = block_width,
    block_height       = block_height,
    block_grip         = block_grip,
    custom_label       = custom_label,
    include_grit_pad   = include_grit_pad,
    include_hang_hole  = include_hang_hole,
    echo_spec          = true
);
