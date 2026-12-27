// ============================================================================
// Prototype Test Plate — 6 Ergonomic Sanding Tools (Bambu Lab X2D, 0 Supports)
// ============================================================================
// Includes: OD-F5, OD-F10, AL-CX3, OD-CV5, AD-PT, AD-DP5 (all Angled/Offset!)
// Fits comfortably on a single 256x256 X2D bed with zero supports.
// ============================================================================

include <lib/sanding_kit_lib.scad>

/* [Prototype Plate Parameters] */
paper_thickness = 0.25; // [0.10 : 0.05 : 0.50]

/* [Hidden] */
$fn = 48;

// 1. Offset-Down Flat 5 mm (-\_ knuckle clear, 0 supports)
translate([0, 0, 0])
    precision_sanding_tool(profile="flat", dim=5.0, handle_style="offset", handle_bend_dir="pitch", handle_offset_side="below", handle_offset=16.0, paper_thickness=paper_thickness);

// 2. Offset-Down Flat 10 mm (-\_ knuckle clear, 0 supports)
translate([0, 32, 0])
    precision_sanding_tool(profile="flat", dim=10.0, handle_style="offset", handle_bend_dir="pitch", handle_offset_side="below", handle_offset=18.0, paper_thickness=paper_thickness);

// 3. Offset-Down Concave R5 mm (-\_ knuckle clear, 0 supports)
translate([0, 66, 0])
    precision_sanding_tool(profile="concave", dim=5.0, handle_style="offset", handle_bend_dir="pitch", handle_offset_side="below", handle_offset=16.0, paper_thickness=paper_thickness);

// 4. Angled-Left Convex R3 mm (20 deg sightline reach, 0 supports)
translate([130, 0, 0])
    precision_sanding_tool(profile="convex", dim=3.0, handle_style="angled", handle_bend_dir="lateral", handle_offset_side="above", handle_angle=20.0, paper_thickness=paper_thickness);

// 5. Angled-Down Pointed detail tip (20 deg crevice reach, 0 supports)
translate([130, 44, 0])
    precision_sanding_tool(profile="pointed", dim=1.6, handle_style="angled", handle_bend_dir="pitch", handle_offset_side="below", handle_angle=20.0, paper_thickness=paper_thickness);

// 6. Angled-Down Pointed Cylinder D5->1.6 cone (20 deg slot/hole reach, 0 supports)
translate([130, 88, 0])
    precision_sanding_tool(profile="pointed_cyl", dim=5.0, tip_dim=1.6, handle_style="angled", handle_bend_dir="pitch", handle_offset_side="below", handle_angle=20.0, paper_thickness=paper_thickness);
