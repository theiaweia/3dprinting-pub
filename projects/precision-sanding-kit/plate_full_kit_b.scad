// ============================================================================
// Full Kit Plate B — Convex, Concave, Angled-Handle & Offset-Handle (18 tools)
// ============================================================================
// Arranged in 2 columns (246 x ~215 mm) to fit comfortably on the Bambu Lab X2D
// 256 x 256 mm build plate with zero supports and >= 4 mm part-to-part spacing.
// ============================================================================

include <lib/sanding_kit_lib.scad>

/* [Plate Parameters] */
paper_thickness = 0.25; // [0.10 : 0.05 : 0.50]

/* [Hidden] */
$fn = 48;

col2_x = 126.0;

// ---- Column 1: Convex (R1, R2, R3, R5, R7.5, R10) & Concave (R2, R3, R5) ----
translate([0,   0, 0]) precision_sanding_tool(profile="convex",  dim=1.0,  paper_thickness=paper_thickness, echo_spec=false);
translate([0,  18, 0]) precision_sanding_tool(profile="convex",  dim=2.0,  paper_thickness=paper_thickness, echo_spec=false);
translate([0,  36, 0]) precision_sanding_tool(profile="convex",  dim=3.0,  paper_thickness=paper_thickness, echo_spec=false);
translate([0,  54, 0]) precision_sanding_tool(profile="convex",  dim=5.0,  paper_thickness=paper_thickness, echo_spec=false);
translate([0,  73, 0]) precision_sanding_tool(profile="convex",  dim=7.5,  paper_thickness=paper_thickness, echo_spec=false);
translate([0,  94, 0]) precision_sanding_tool(profile="convex",  dim=10.0, paper_thickness=paper_thickness, echo_spec=false);
translate([0, 115, 0]) precision_sanding_tool(profile="concave", dim=2.0,  paper_thickness=paper_thickness, echo_spec=false);
translate([0, 134, 0]) precision_sanding_tool(profile="concave", dim=3.0,  paper_thickness=paper_thickness, echo_spec=false);
translate([0, 154, 0]) precision_sanding_tool(profile="concave", dim=5.0,  paper_thickness=paper_thickness, echo_spec=false);

// ---- Column 2: Concave (R7.5, R10, R15), Angled-Handle (3) & Offset-Handle (3) ----
translate([col2_x,   0, 0]) precision_sanding_tool(profile="concave", dim=7.5,  paper_thickness=paper_thickness, echo_spec=false);
translate([col2_x,  22, 0]) precision_sanding_tool(profile="concave", dim=10.0, paper_thickness=paper_thickness, echo_spec=false);
translate([col2_x,  47, 0]) precision_sanding_tool(profile="concave", dim=15.0, paper_thickness=paper_thickness, echo_spec=false);

// Parallel nested angled-handle tools (20 deg bend nests cleanly at 20 mm Y pitch!)
translate([col2_x,  96, 0]) precision_sanding_tool(profile="flat",    dim=5.0, handle_style="angled", handle_bend_dir="pitch",   paper_thickness=paper_thickness, echo_spec=false);
translate([col2_x, 116, 0]) precision_sanding_tool(profile="pointed", dim=1.6, handle_style="angled", handle_bend_dir="lateral", paper_thickness=paper_thickness, echo_spec=false);
translate([col2_x, 136, 0]) precision_sanding_tool(profile="convex",  dim=3.0, handle_style="angled", handle_bend_dir="lateral", paper_thickness=paper_thickness, echo_spec=false);

// Nested offset-handle tools (12 mm crank nests cleanly at 22 mm Y pitch!)
translate([col2_x, 166, 0]) precision_sanding_tool(profile="flat",        dim=5.0,  handle_style="offset", handle_bend_dir="pitch",   paper_thickness=paper_thickness, echo_spec=false);
translate([col2_x, 188, 0]) precision_sanding_tool(profile="flat",        dim=12.0, handle_style="offset", handle_bend_dir="pitch",   paper_thickness=paper_thickness, echo_spec=false);
translate([col2_x, 210, 0]) precision_sanding_tool(profile="rounded_end", dim=8.0,  handle_style="offset", handle_bend_dir="lateral", paper_thickness=paper_thickness, echo_spec=false);
