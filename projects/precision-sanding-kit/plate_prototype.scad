// ============================================================================
// Prototype Test Plate — 6 Precision Sanding Tools (Bambu Lab X2D)
// ============================================================================
// Includes: Flat 5 mm, Flat 10 mm, Convex R3, Concave R5, Pointed, Offset Flat 5
// Total footprint ~120 x 122 mm (fits comfortably in center of 256x256 X2D bed).
// ============================================================================

include <lib/sanding_kit_lib.scad>

/* [Prototype Plate Parameters] */
paper_thickness = 0.25; // [0.10 : 0.05 : 0.50]
row_pitch       = 19.0; // mm, Y spacing between straight tools

/* [Hidden] */
$fn = 48;

// 1. Flat 5 mm (straight)
translate([0, 0 * row_pitch, 0])
    precision_sanding_tool(profile="flat", dim=5.0, handle_style="straight", paper_thickness=paper_thickness);

// 2. Flat 10 mm (straight)
translate([0, 1 * row_pitch, 0])
    precision_sanding_tool(profile="flat", dim=10.0, handle_style="straight", paper_thickness=paper_thickness);

// 3. Convex R3 mm (straight, R_sub = 2.75 mm)
translate([0, 2 * row_pitch, 0])
    precision_sanding_tool(profile="convex", dim=3.0, handle_style="straight", paper_thickness=paper_thickness);

// 4. Concave R5 mm (straight, R_sub = 5.25 mm)
translate([0, 3 * row_pitch, 0])
    precision_sanding_tool(profile="concave", dim=5.0, handle_style="straight", paper_thickness=paper_thickness);

// 5. Pointed detail tip (straight, 6.4 -> 1.6 mm)
translate([0, 4 * row_pitch, 0])
    precision_sanding_tool(profile="pointed", dim=1.6, handle_style="straight", paper_thickness=paper_thickness);

// 6. Offset Flat 5 mm (12 mm pitch-offset knuckle clearance, side-printed)
translate([0, 5 * row_pitch + 14.0, 0])
    precision_sanding_tool(profile="flat", dim=5.0, handle_style="offset", handle_bend_dir="pitch", paper_thickness=paper_thickness);
