// ============================================================================
// Full Kit Plate A — Flat, Angled V, Pointed, Rounded-End & Cylindrical (16 tools)
// ============================================================================
// Arranged in 2 columns (246 x ~175 mm) to fit comfortably on the Bambu Lab X2D
// 256 x 256 mm build plate with zero supports and >= 4 mm part-to-part spacing.
// ============================================================================

include <lib/sanding_kit_lib.scad>

/* [Plate Parameters] */
paper_thickness = 0.25; // [0.10 : 0.05 : 0.50]

/* [Hidden] */
$fn = 48;

col2_x = 126.0; // 120 mm tool + 6 mm gap => 246 mm total X (fits 256 mm X2D bed)

// ---- Column 1: Flat (3, 5, 8, 10, 12, 20), Pointed, Rounded-End ----
translate([0,   0, 0]) precision_sanding_tool(profile="flat", dim=3.0,  paper_thickness=paper_thickness, echo_spec=false);
translate([0,  18, 0]) precision_sanding_tool(profile="flat", dim=5.0,  paper_thickness=paper_thickness, echo_spec=false);
translate([0,  36, 0]) precision_sanding_tool(profile="flat", dim=8.0,  paper_thickness=paper_thickness, echo_spec=false);
translate([0,  54, 0]) precision_sanding_tool(profile="flat", dim=10.0, paper_thickness=paper_thickness, echo_spec=false);
translate([0,  72, 0]) precision_sanding_tool(profile="flat", dim=12.0, paper_thickness=paper_thickness, echo_spec=false);
translate([0,  94, 0]) precision_sanding_tool(profile="flat", dim=20.0, paper_thickness=paper_thickness, echo_spec=false);
translate([0, 116, 0]) precision_sanding_tool(profile="pointed", dim=1.6, paper_thickness=paper_thickness, echo_spec=false);
translate([0, 134, 0]) precision_sanding_tool(profile="rounded_end", dim=8.0, paper_thickness=paper_thickness, echo_spec=false);

// ---- Column 2: Angled V (30, 45, 60, 90) & Cylindrical (D3, D5, D8, D10) ----
translate([col2_x,   0, 0]) precision_sanding_tool(profile="angled", dim=30.0, paper_thickness=paper_thickness, echo_spec=false);
translate([col2_x,  18, 0]) precision_sanding_tool(profile="angled", dim=45.0, paper_thickness=paper_thickness, echo_spec=false);
translate([col2_x,  36, 0]) precision_sanding_tool(profile="angled", dim=60.0, paper_thickness=paper_thickness, echo_spec=false);
translate([col2_x,  54, 0]) precision_sanding_tool(profile="angled", dim=90.0, paper_thickness=paper_thickness, echo_spec=false);
translate([col2_x,  72, 0]) precision_sanding_tool(profile="cylindrical", dim=3.0,  paper_thickness=paper_thickness, echo_spec=false);
translate([col2_x,  90, 0]) precision_sanding_tool(profile="cylindrical", dim=5.0,  paper_thickness=paper_thickness, echo_spec=false);
translate([col2_x, 108, 0]) precision_sanding_tool(profile="cylindrical", dim=8.0,  paper_thickness=paper_thickness, echo_spec=false);
translate([col2_x, 126, 0]) precision_sanding_tool(profile="cylindrical", dim=10.0, paper_thickness=paper_thickness, echo_spec=false);
