# Handoff — `projects/precision-sanding-kit`

## Goal

Parametric, one-piece, assembly-free **Precision Sanding Tool Kit** in **OpenSCAD + BOSL2** designed for PSA sandpaper rolls on the **Bambu Lab X2D** (`0.4 mm` nozzle, `0.16–0.20 mm` layers, zero supports).

## Key Design Decisions

1. **OpenSCAD + BOSL2 (`lib/sanding_kit_lib.scad`)**: Requested explicitly as the primary parametric system; imports repo `lib/common.scad` (`BOTTOM_CHAMFER`, `hole_d()`, `LINE_W`, `BED`) and `lib/BOSL2/std.scad`. Library lives in `lib/` subfolder so top-level `make scad-check` only runs on runnable `.scad` entry points (`precision_sanding_tool.scad`, `plate_*.scad`).
2. **Semantically matched 52-vertex `skin()` lofting**: All 7 working profiles (`flat`, `convex`, `concave`, `angled`, `pointed`, `rounded_end`, `cylindrical`) share a 5-zone cross-section topology (`bottom flat → side walls → top working surface`) blended with $C^2$ `smootherstep` so every tool is one continuous watertight VNF with zero loft twist and zero severe overhangs (`0.00 mm²` on all 6 prototypes).
3. **Dual support-free orientation strategy**:
   - Face-up (`N = +Z`) for all straight & lateral-bent tools: handle height `9.6 mm` (LCM multiple of `0.16` & `0.20 mm`), working surface proud at `11.2 mm` (`+1.6 mm` workpiece clearance), 52° self-supporting chin relief on planar noses.
   - Side-lying (`N = +Y`) for pitch-angled and pitch-offset `flat` tools (`O-F5`, `O-F12`, `A-F5`): provides `8.0 mm` knuckle/workpiece clearance with zero supports and crisp vertical sanding walls.
4. **Abrasive compensation & bend-radius flagging**: Default `paper_thickness = 0.25 mm` (`convex: R - t`, `concave: R + t`, `cylindrical: D - 2t` with 270° support-free 45°-tangent flat). Flags `CX1`/`D3` (`HIGH_RISK`), `CX2`/`CV2`/`D5` (`CAUTION`), and `V30–V90` (`SHARP_EDGE_2STRIP`).
5. **Two-plate X2D complete kit**: 34 catalog tools split cleanly across `plate_full_kit_a.scad` (16 tools, `246 × 146 mm`, ~141 g) and `plate_full_kit_b.scad` (18 tools, `246 × 222 mm`, ~170 g), plus `plate_prototype.scad` (6 tools, `120 × 117 mm`, ~53 g).

## Current Status

- **2026-12-25 (review fixes, Claude):** `make scad-check` was failing on every plate with a curved tool (BOSL2 `subdivide_path` asserts when the input has more points than the target; Rev 0.6/0.7 arcs did). `_sample_open_polyline` now uses the same arc-length resampler as `sampleOpenPolyline()` in index.html; all 4 .scad render (6/16/18/1 tools, watertight; volumes within 0.3 % of the page's). Telemetry tile "Design Load / SF" (guessed loads on the handle section, not the tip) replaced by "Bed Contact" (real first-layer area). Support sweep (13 profiles x 9 handle combos, page geometry): straight and Left/Right (lateral) tools are all support-free; Pad Below/Above (pitch, printed on the side) needs support for angled V < 90 (175-236 mm2 at 60-75 deg), convex/concave (11-24 mm2 at 47-53 deg) and rounded_end (5.6 mm2 flat roof). The exporter's needsSup only catches V < 85 and arcs > 110. Mike (2026-12-25): keep Below/Above for every profile; the .3mf turns on tree supports (build plate only) per tool when `overhangArea()` measures > 1 mm2 past 46 deg (exactly those 24 combos; the 34-tool catalog kit gets none), and the page warns under the print recommendation. Published: `.public` marker added; the mirror now also ships `lib/common.scad`, and the public README says how to get BOSL2.
- **2026-12-25 (Rev 0.7 — Unified 4-Direction Offset/Angle `Below / Above / Left / Right` Across ALL 8 Profiles)**:
  - Fixed the mismatch where `Pad Below (-\_)` / `Pad Above (_/-)` previously fell back to lateral XY shift on `convex`, `concave`, `angled`, `rounded_end`, `cylindrical`, and `pointed_cyl`.
  - Upgraded semantic cross-sections to 64-vertex asymmetric topology (`2 + 16 + 28 + 16 + 2`) with a unified side-rolled pitch section generator (`sideRolledSection` / `_side_rolled_section`) so **all 8 profiles** support true vertical `Pad Below (-\_)` & `Pad Above (_/-)` pitch offsets/angles AND true horizontal `Left (←)` & `Right (→)` lateral offsets/angles across `index.html`, `lib/sanding_kit_lib.scad`, and `precision_sanding_tool.scad`.
  - Replaced separate `Bend Dir` + `Offset Side` rows in `index.html` with a single 4-button **Working Surface Direction** grid (`Pad Below -\_`, `Pad Above _/-`, `Left ←`, `Right →`) + matching 9-option Batch Combinator + auto-enabled `Working Pose` preview + auto tree-support per-object override in `.3mf` only when side-printed overhang exceeds safe limits (e.g., acute `V30–V60` or `> 110°` side-rolled curves).
  - Verified 8/8 cases (`OD-CX5`, `OU-CX5`, `OL-CX5`, `OD-CV5`, `OD-V60`, `OD-RD8`, `OD-D8`, `OD-DP8`) across STL, OpenCASCADE AP214 STEP, standalone vanilla OpenSCAD, X2D `.3mf` (`inspect_3mf.py`), and visual renders.
- **2026-12-25 (Rev 0.6 — Layout Fix, Pointed Cylinder, and Independent Curve Arc Span)**:
  - Fixed bottom-deck text clipping in `index.html` by changing `.main` to `grid-template-rows: minmax(280px, 1fr) auto` with `max-height: 44vh; overflow-y: auto` on `.bottom-deck` and comfortable SVG `viewBox="0 0 540 168"`.
  - Added 8th profile family **`pointed_cyl`** (Pointed / Conical Cylinder, `DP5`, `DP8`, `DP10` presets + Batch Combinator family) with independent **Base Diameter (`3–14 mm`)** and **Tip Diameter (`1.2–6.0 mm`)** sliders, PSA frustum area calculation, and concentric root/tip 2D SVG cross-section.
  - Added independent **`curve_arc_deg`** control (`30°–180°` convex / `30°–160°` concave + quick chips `Auto / 60° / 90° / 120° / 150° / 180°`) and expanded radius ranges (`Convex R1–R25`, `Concave R2–R30`) with auto-height safety (`eff_apex = max(work_z_top, sag + 2.4)`) across `index.html`, `lib/sanding_kit_lib.scad`, and `precision_sanding_tool.scad`.
  - Verified 9 extreme new cases (`DP5/8/10`, `CX5×60°/180°`, `CX15×150°`, `CV5×60°`, `CV15×140°`, `CV25×80°`) across STL (`0.00 mm²` overhang), OpenCASCADE AP214 STEP (`is_valid=True`), standalone vanilla OpenSCAD (`wt=True`), and X2D `.3mf` (`inspect_3mf.py` clean).
- **2026-12-25 (Rev 0.5 — Interactive Kit Builder / Combinator + Native Bambu Lab X2D `.3mf` Exporter)**:
  - Upgraded `index.html` (~220 KB, still 100% self-contained zero-server HTML) with an interactive **Kit Builder & Batch Combinator** (`+ Add This Tool`, 8 starter recipes, `Family × Handle Style × Copies` batch generator, per-item qty/edit/remove, and true bounding-box-aware multi-plate X2D `256 × 256 mm` auto-packer with Plate 1 / Plate 2 / ... viewport tabs).
  - Embedded Bambu Lab X2D preset bundle (`PLA Basic/Matte`, `PLA-CF`, `PETG Basic/Matte`, `ASA`, `TPU 95A`) and native multi-plate **Bambu Lab X2D `.3mf` exporter** (`0.4 mm` Left direct-drive nozzle, `0.16 mm` / `0.20 mm`, Gyroid infill, `Avoid crossing walls`, zero supports, smart per-object Top Surface Ironing & 5-wall Arachne overrides, `plate_N.json` bboxes, and 512×512 `plate_N.png` thumbnails).
  - Audited 4 generated `.3mf` files (single `OD-F20`, 8-tool cleanup kit, 2-plate custom PETG combo kit, and 3-plate 34-tool full kit) with `.agents/skills/slicing/scripts/inspect_3mf.py` + XML/collision/bed-bounds checks: 100% pass, zero collisions, zero rotation tilt, Left nozzle confirmed.
- **2026-12-25 (Rev 0.4 — Bi-Directional `-\_` / `_/-` Knuckle-Clearance Offset & Block Mode)**:
  - Added `handle_offset_side` (`below` = `-\_` trowel/knuckle-guard, `above` = `_/-` overhead reach) across `lib/sanding_kit_lib.scad`, `precision_sanding_tool.scad`, and `index.html` (including STL, STEP AP214, and standalone SCAD exporters).
  - Expanded flat block ranges (`width 2–35 mm`, `work_length 12–60 mm`, `overall_length 95–180 mm`, `handle_offset 6–34 mm`), added pitch-offset support for `pointed`, added `Knuckle-Clear Block 20×35 (-\_)` (`OD-F20`, `21.35 mm` open knuckle clearance) & `Offset-Down Flat 12` presets, and added a **Working Pose** 3D toggle in `index.html` (rotates trowel upright onto the workpiece plane in preview while always exporting flat on `Z = 0` for zero-support printing).
  - Re-verified 37/37 STLs, 4/4 OpenCASCADE AP214 STEPs, 4/4 standalone SCADs, and repo `precision_sanding_tool.scad` (`wt=True`, `Genus=1`, `0` warnings).
- **2026-12-25 (Rev 0.3 — Portable HTML CAD Studio added)**:
  - Added zero-server, zero-dependency single-file HTML configurator (`index.html`, ~55 KB) with live WebGL 3D viewport (PSA overlay + workpiece clearance plane + X2D bed plates), 2D compensated cross-section SVG, Custom Plate builder, and native offline exporters for **Binary `.stl`**, **ISO-10303-21 AP214 `.step`**, **Standalone Zero-Dependency `.scad`**, **`.zip`**, and **`.json`**.
  - Verified headless via Node.js + Python: 35/35 JS binary STLs watertight & winding-consistent (`CX3 R_sub=2.7493 mm`, `CV5 R_sub=5.2478 mm`), 6/6 AP214 STEPs (`flat_05`, `convex_r03`, `concave_r05`, `cyl_d05`, `offset_handle_flat_05`, 6-solid `plate_prototype`) imported as `is_valid=True` solids in OpenCASCADE (`build123d.import_step`), and 3/3 standalone zero-dependency `.scad` exports compiled cleanly in vanilla OpenSCAD without `OPENSCADPATH`.
- **2026-12-25 (Rev 0.2)**:
  - Complete library, Customizer master model, 34-tool catalog, 6-tool prototype plate, 2 full-kit plates, automated exporter/validator (`scripts/export_kit.py`), renders, `CATALOG.md`, and `README.md` completed.
  - All 6 prototypes, 34 individual STLs, and 3 plate STLs verified watertight, winding-consistent, manifold, within X2D bed, zero part collisions (`6/6`, `16/16`, `18/18`), and checked with `layer_callouts.py` at `0.16 mm`.
  - Compensated circle fits verified on exported STLs: `CX3` = `2.7492 mm` (target `2.7500 mm`), `CV5` = `5.2488 mm` (target `5.2500 mm`).
- **Physical Print Status**: **Nothing printed yet.** Prototype test plate (`build/stl/plates/plate_prototype.stl`) is ready to slice and print first.

## Print Gotchas

- **Measure PSA roll thickness first** with calipers before printing the full kit; if different from `0.25 mm`, update `paper_thickness` and re-run `scripts/export_kit.py --mode all`.
- **Variable layer height (`0.08–0.12 mm`)** strongly recommended on top `4 mm` of curved/cylindrical profiles (`CX*`, `CV*`, `D*`) to minimize stair-stepping under PSA paper.
- **Top surface ironing** helps flat pads (`F*`, `PT`, `RD8`), but disable on curved pads (`CX*`, `CV*`, `D*`, `V*`).
- **Seam placement** on pitch-side tools (`O-F5`, `O-F12`, `A-F5`): place Z-seam on `-Y` back face, away from the `+Y` vertical sanding wall.
- **Dry filament + Avoid crossing walls**: layers `57–61` (`z = 9.00–9.60 mm`) have engraved markings and grit pads; stringing in wet PETG will clutter the small lettering.

## Open Risks & Next Steps

1. **Print `build/stl/plates/plate_prototype.stl`** in PLA Basic/Pro (`0.4 mm` Left nozzle, `0.16 mm` layers, 4 walls, 25% Gyroid, no supports) and execute the 6 physical tests in `README.md`.
2. **Inspect user's sliced `.3mf`**: once sliced in Bambu Studio, run `.agents/skills/slicing/scripts/inspect_3mf.py` on the saved `.3mf` in `~/Downloads` before printing Plates A & B.
3. **Iterate & log**: adjust `paper_thickness`, `pad_t`, `handle_height`, or text size based on physical prototype feel, log findings in `README.md` and `.agents/skills/slicing/references/log.md`, then export final Plates A & B.
