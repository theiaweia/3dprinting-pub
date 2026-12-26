# Parametric Precision Sanding Tool Kit

Original, one-piece, assembly-free parametric precision sanding instruments engineered in **OpenSCAD + BOSL2** for **pressure-sensitive adhesive (PSA) sandpaper rolls** and optimized for the **Bambu Lab X2D** (`0.4 mm` nozzle, `0.16–0.20 mm` layers, zero supports).

> **Physical Validation Status:** **Not yet printed or physically tested.** All 6 prototype tools, 34 catalog tools, and 3 build plates have been rendered, visually inspected, and quantitatively verified in software (`trimesh` watertight/manifold, compensated radius circle-fit `< 0.002 mm`, `0.00 mm²` overhang on prototypes, zero plate collisions). Print the 6-tool **Prototype Plate** first and log physical results below before printing Plates A and B.

---

## Repository Layout

| File / Path | Purpose |
|---|---|
| [index.html](index.html) | **Single portable offline HTML CAD Studio** — double-click in Finder (zero server, zero CDN JS) to configure any tool or X2D build plate in 3D and export **Binary `.stl`**, **ISO AP214 `.step`**, **Standalone Zero-Dependency `.scad`**, **`.zip`**, and **`.json`** |
| [lib/sanding_kit_lib.scad](lib/sanding_kit_lib.scad) | Reusable parametric OpenSCAD geometry library (imports `lib/BOSL2/std.scad` & `lib/common.scad`) |
| [precision_sanding_tool.scad](precision_sanding_tool.scad) | Master Customizer-ready model — configure any profile, dimension, handle style & paper thickness |
| [plate_prototype.scad](plate_prototype.scad) | 6-tool initial test plate (`F5`, `F10`, `CX3`, `CV5`, `PT`, `O-F5`) — `120 × 117 mm`, ~53 g |
| [plate_full_kit_a.scad](plate_full_kit_a.scad) | Full Kit Plate A (16 tools: Flat, Angled V, Pointed, Rounded-End, Cylindrical) — `246 × 146 mm`, ~141 g |
| [plate_full_kit_b.scad](plate_full_kit_b.scad) | Full Kit Plate B (18 tools: Convex, Concave, Angled & Offset handles) — `246 × 222 mm`, ~170 g |
| [presets/tools.json](presets/tools.json) | Machine-readable preset manifest for prototype & complete catalog |
| [scripts/export_kit.py](scripts/export_kit.py) | Automated STL exporter, multi-angle renderer, contact-sheet builder & `trimesh` validator |
| [CATALOG.md](CATALOG.md) | Full dimensioned table of all 34 tools, compensated radii, PSA strip sizes, areas & bend flags |
| `build/` (gitignored) | Generated STLs (`build/stl/{prototype,individual,plates}/`), PNG renders (`build/renders/`), and `validation_report.json` |

---

## Quick Start & Customization

### 0. Single Portable Offline HTML Studio (Recommended — Zero Server)
Double-click [index.html](index.html) directly in Finder (no Python server, no internet required):
- **Configure individual tools**: Pick any of the **36 catalog presets** (including `Knuckle Blk` `OD-F20` `20×35 mm` `-\_` trowel block), customize every dimension, switch between **`Pad Below (-\_)`** (knuckle clearance over large flat parts) and **`Pad Above (_/-)`** (overhead reach), and toggle **Working Pose**, **PSA Overlay**, and **Clearance Plane** in the live WebGL viewport.
- **Build custom kits & combinations**:
  - Click **`+ Add This Tool`** to add any custom configuration to your kit (with per-tool `− / qty / +` for multi-grit sets).
  - Load any of **8 starter kit recipes** (`Prototype (6)`, `3D Print Cleanup (8)`, `Knuckle-Guard Flat Blocks (6)`, `Miniature & Detail (8)`, `Curved & Fillet Master (12)`, `Plate A (16)`, `Plate B (18)`, `Full Complete Kit (34)`).
  - Use the **Batch Combinator (`Family × Handle Style × Copies`)** to drop entire custom combinations (e.g. `Flat Blocks × Offset -\_ × 2 grits`) directly into your kit; the auto-packer lays everything out collision-free across `256 × 256 mm` X2D plates (`Plate 1`, `Plate 2`, …).
- **Export directly from the browser**:
  - **`.3mf` (Bambu Lab X2D)** — ready-to-slice single-tool or multi-plate project pre-configured for `Bambu Lab X2D 0.4 nozzle` (Left direct-drive nozzle, `0.16 mm` High Quality / `0.20 mm` Standard, `4+` walls, `25%` Gyroid, `Avoid crossing walls`, zero supports, smart per-object Top Surface Ironing on flat pads & 5-wall Arachne on narrow/curved/offset tips, plus bed thumbnails).
  - **`.stl`** — watertight binary STL (single tool or active plate)
  - **`.step`** — valid ISO-10303-21 AP214 `MANIFOLD_SOLID_BREP` solid (verified via OpenCASCADE `build123d.import_step()`)
  - **`.scad`** — 100% standalone zero-dependency OpenSCAD source with Customizer sliders (works in vanilla OpenSCAD without BOSL2)
  - **`.zip`** — individual STLs for every tool in the kit + `kit_config.json`

### 1. Interactive OpenSCAD Customizer
Open [precision_sanding_tool.scad](precision_sanding_tool.scad) in OpenSCAD (ensure `OPENSCADPATH=<repo>/lib` or open via CLI) and use the Customizer panel:
- **`profile`**: `flat`, `convex`, `concave`, `angled`, `pointed`, `rounded_end`, `cylindrical`
- **`profile_dim`**: nominal width / radius / angle (°) / diameter (mm)
- **`paper_thickness`**: default `0.25 mm` — automatically compensates `convex` (`R - t`), `concave` (`R + t`), and `cylindrical` (`D - 2t`)
- **`handle_style`**: `straight`, `angled` (20°), `offset` (12 mm crank)
- **`handle_bend_dir`**: `auto` (pitch/knuckle clearance for `flat`, lateral/sightline clearance for curved & specialty tips), `pitch`, or `lateral`
- **`include_grit_pad`** / **`include_hang_hole`** / **`custom_label`** / **`cyl_flat_ratio`**

### 2. Automated Export, Rendering & Validation
```bash
# Prototype 6-tool set + prototype plate + renders + trimesh validation
uv run python projects/precision-sanding-kit/scripts/export_kit.py --mode prototype

# Complete 34-tool kit + all 3 X2D plates + contact sheets + validation_report.json
uv run python projects/precision-sanding-kit/scripts/export_kit.py --mode all --workers 6
```

### 3. Single Custom Tool via OpenSCAD CLI
```bash
OPENSCADPATH=lib openscad --backend=manifold \
  -D 'profile="convex"' -D 'profile_dim=5' -D 'paper_thickness=0.15' \
  -D 'handle_style="angled"' \
  -o projects/precision-sanding-kit/build/custom_cx5.stl \
  projects/precision-sanding-kit/precision_sanding_tool.scad
```

---

## Engineering & Design Rationale

1. **One-Piece, Hardware-Free, Zero-Support Architecture**
   - Every tool lies horizontally along `X` on `Z = 0` so continuous extruded perimeters run unbroken from handle butt through the tapered neck into the working tip — maximizing cantilever bending strength along the load path (no weak Z-layer shear across narrow necks).
   - Every cross-section is built from **semantically matched 52-vertex zones** (bottom flat → 45° bottom chamfer → side walls → working surface) lofted with BOSL2 `skin()` using a $C^2$ quintic blend (`smootherstep`). This eliminates loft twisting, notch stress concentrations, and downward overhangs (`0.00 mm²` overhang on all 6 prototypes).
2. **Workpiece & Visibility Clearance Without Supports**
   - **Face-up tools (`N = +Z`)**: The chamfered-octagonal handle sits `9.6 mm` tall (`12.0 mm` wide, flat-bottomed anti-roll, aligned to `0.8 mm` = LCM of `0.16` and `0.20 mm` layers), while working surfaces stand `+1.6 mm` proud (`Z = 11.2 mm`, or `12.6–13.6 mm` for concave/angled). With `0.25 mm` PSA paper, the handle clears a flat workpiece by **`1.85 mm`** along its entire length.
   - **Pitch-angled & pitch-offset flat tools (`N = +Y`)**: Printed flat on their side with the working width along `Z`, cranking the handle `12 mm` away from the `+Y` vertical sanding wall to provide **`8.0 mm` of true knuckle clearance** inside flat pockets with **zero supports**.
   - **Chin relief**: Planar tips (`flat`, `pointed`, `rounded_end`) include a self-supporting **52° underside chin bevel** (`38°` overhang) relieving nose thickness down to `3.4–4.8 mm` for tight pocket entry.
   - **Rounded-end pocket geometry**: Uses a planar semicircular paddle (`K = 0` Gaussian curvature) rather than a doubly curved hemisphere (`K > 0`), because flat PSA roll stock cannot conform to a spherical dome without creasing.
3. **Abrasive Thickness Compensation & Minimum Bend Radius**
   - **Convex**: $R_{\text{sub}} = R_{\text{nom}} - t_{\text{paper}}$ (circle-fit verified on `proto_convex_r3`: `2.7492 mm` vs `2.7500 mm`, max radial error `0.0009 mm`).
   - **Concave**: $R_{\text{sub}} = R_{\text{nom}} + t_{\text{paper}}$ (circle-fit verified on `proto_concave_r5`: `5.2488 mm` vs `5.2500 mm`, max radial error `0.0016 mm`).
   - **Cylindrical**: $D_{\text{sub}} = D_{\text{nom}} - 2 t_{\text{paper}}$ with a 45°-tangent bottom seam flat (`270°` exact compensated arc, zero droop).
   - **Flagged profiles**: `CX1` (`R_sub = 0.75 mm`) and `D3` (`R_sub = 1.25 mm`) are flagged `HIGH_RISK` for `0.25 mm` paper-backed PSA; `CX2`, `CV2`, and `D5` are flagged `CAUTION`; `V30–V90` are flagged `SHARP_EDGE_2STRIP` (use two separate flat strips meeting flush at the apex).
4. **Load-Driven Neck Sizing**
   - `calc_neck_spec()` assigns each profile an anticipated peak hand load (`8 N` for `D3`, `10–12 N` for `PT`/`F3`/`CX1–CX2`, `20–25 N` for medium tools, `35–40 N` for wide flat/convex/concave) and sizes the reinforced neck transition to maintain flexural stress `<= 13 MPa` (`SF >= 3` in FDM PLA/PETG along XY layers). Ultra-narrow `CX1`/`CX2` tips add a lower flared stiffening rib below the upper `5 mm` working blade.
5. **Markings, Grit Pad & PSA Registration**
   - Recessed `0.60 mm` bold profile/dimension code (`F5`, `CX3`, `CV5`, `O-F5`, etc.) on the `8.8 mm` flat handle top.
   - Recessed `32 × 6.2 × 0.48 mm` grit identification pad sized for 6 mm label tape, masking tape, or recessed Sharpie writing (protected from finger rub).
   - Subtle `0.28 mm` rounded witness line at `X = 100 mm` marks the exact `20.0 mm` PSA strip boundary.
   - Optional `4.0 mm` pegboard/lanyard hole (`hole_d(4.0)` from `lib/common.scad`).

---

## Recommended Bambu Lab X2D Print Settings

Use the **Left (direct-drive) nozzle (`0.4 mm`)** for all tools; **no supports** and **no brim** needed on clean PEI (830–1,086 mm² bed contact per tool). Always use **Gyroid** infill (never Grid).

| Tool Category | Layer Height | Walls (`0.42 mm` line) | Top / Bottom Shells | Infill | Surface Finishing & Slicer Tweaks |
|---|---:|---:|---:|---:|---|
| **Flat, Pointed, Rounded-End (`N = +Z`)** | `0.16 mm` (or `0.20 mm` for `F12`/`F20`) | **4** (`1.68 mm`) | 6 top / 5 bottom | 25% Gyroid | Enable **Top Surface Ironing** (topmost surface only, 10–15% flow, 30 mm/s) for ultra-smooth flat PSA adhesion; **Monotonic** top pattern; **Avoid crossing walls** (keeps recessed text clean). |
| **Pitch-Offset & Pitch-Angled Flat (`N = +Y`)** | `0.16 mm` | **5** (`2.10 mm`) — thin `4 mm` blade prints 100% solid | 5 / 5 | 25% Gyroid | Place **Z-seam on Back (`-Y`)** away from the `+Y` vertical sanding face! Outer wall speed `<= 60 mm/s` for glass-smooth vertical PSA wall. |
| **Convex (`R1–R10`), Concave (`R2–R15`), Cylindrical (`D3–D10`)** | `0.16 mm` base + **Adaptive/Variable Layer Height (`0.08–0.12 mm`)** on top `4 mm` curved layers! | **5** (`2.10 mm`) on `R1–R3`, `D3–D5`; **4** on larger radii | 6 / 5 | 25% Gyroid | **Arachne** wall generator (handles narrow `CX1` & `D3` cleanly). Do **not** iron curved surfaces. Lightly swipe printed curved faces with 400-grit before applying PSA if any stair-stepping is felt. |
| **Angled V-Edge (`V30–V90`)** | `0.16 mm` (or `0.12 mm` for crisp ridge) | **4–5** | 6 / 5 | 25% Gyroid | **Arachne** wall generator; slow outer wall (`50 mm/s`) near the upper V-ridge layers (`70–85`) to prevent apex overheating/curling. |

### Material Guidance

| Material | Role | Specific Notes |
|---|---|---|
| **PLA / PLA Pro / PLA+ (Primary)** | High-rigidity precision sanding | Highest flexural modulus (~3.0–3.5 GPa) keeps flats dead-flat and narrow tips (`F3`, `CX1`, `D3`) stiff. Good PSA acrylic adhesive bond after wiping with 70% IPA. Avoid friction overheating on power-sanding (hand use only!). |
| **PLA-CF** | Maximum stiffness (optional) | Even stiffer for `F3`, `PT`, `D3`, `O-F5`; matte micro-textured surface may slightly reduce initial PSA tack — lightly scuff/seal or test on prototype first. Left `0.4 mm` hardened nozzle only. |
| **PETG (Alternative)** | Tougher, impact-resistant, higher heat resistance (~75 °C) | Less brittle than PLA if dropped; slightly more flex on narrow `D3`/`F3` necks (bump to 5–6 walls / 35% Gyroid). **Dry spool thoroughly** before printing or recessed markings will string. |
| **TPU 95A (Optional Compliant Variants)** | Cushion/contour sanding on curved moldings | Print **Left direct-drive nozzle ONLY** (never Right Bowden!). Best suited to `Convex R5–R10`, `Concave R5–R15`, `Flat 8–20`, and `Rounded-End`. Use **3–4 walls, 15–20% Gyroid** for gentle tip compliance, or **6 walls / 40% Gyroid** if handle feels too soft. Note: PSA adhesive bonds less tenaciously to some TPU formulations than to PLA — clean with IPA and press firmly. |

### Bambu Studio Preview Layer Callouts (`layer_callouts.py`, `0.16 mm` layers)

Zero flat roofs or bridges exist on any plate (`0` overhangs > 48°). Scrub these layers in Preview before hitting Print:
- **Layer 1 (`z = 0.16 mm`)**: Verify clean first-layer lines on narrowest footprints (`D3`, `CX1`, `F3`) and confirm `>= 4 mm` gap between adjacent tools.
- **Layers 57–61 (`z = 9.00–9.60 mm`)**: Recessed marking floors (`z = 9.00 mm`) and recessed grit pad (`z = 9.12 mm`) closing up to the handle top (`z = 9.60 mm`). Confirm **Avoid crossing walls** prevents travel strings across the engraved letters.
- **Layers 66–71 (`z = 10.40–11.20 mm`)**: Concave trough floors (`z = 10.40 mm`), flat working pads (`z = 11.20 mm`), and convex apex terraces. Verify variable layer height kicks in smoothly across curved faces and ironing covers only the flat working pads.
- **Layers 72–85 (`z = 11.36–13.63 mm`)**: Concave upper rims and angled V-wedge apexes (`V30–V90`). Check for clean Arachne perimeter closure at the ridge.

---

## Prototype Review & Iteration Log

- **Rev 0.1 (Prototype visual & trimesh audit)**:
  - *Caught*: Chin-relief extrusion in `_build_planar_tip_face_up` was translated `-30 mm` in Y while `center=true`, slicing off the `+Y` half of `F5`, `F10`, and `PT` and creating a non-manifold edge on `proto_flat_5`.
  - *Caught*: Arc-length perimeter resampling across mismatched polygon shapes caused subtle neck twisting (`4.8–13.6 mm²` overhang on `Z = 0.26–0.68 mm`).
  - *Caught*: OpenSCAD `acos()` returns degrees; cylindrical strip width calculation subtracted degrees from radians.
- **Rev 0.2 (Current — Verified in Software)**:
  - Replaced uniform perimeter resampling with **52-vertex semantically matched cross-section zones** and unified all 7 profiles into a single continuous `skin()` VNF with centered chin-relief intersection.
  - Result: **6/6 prototypes** and **34/34 catalog tools** watertight, manifold, `0.00 mm²` overhang on all prototypes (`<= 0.11 mm²` on `D8`/`D10`), compensated radii verified within `< 0.002 mm`, and all 3 plates verified zero-collision (`6/6`, `16/16`, `18/18`).

---

## Anticipated Failure Modes & Recommended Physical Test Protocol

Because no tools have been physically printed yet, run these structured tests on the **6-tool Prototype Plate (`plate_prototype.scad`)** before printing Plates A & B:

| # | Anticipated Failure Mode | How to Test on the Prototype Set | Pass Criterion / Mitigation if Failed |
|---|---|---|---|
| **1** | **PSA peeling or edge-lift on curved pads** (`CX3`, `CV5`) due to layer stair-stepping or elastic spring-back | Wipe pads with 70% IPA, cut exact strips (`6.5 × 20` on `CX3`, `9.8 × 20` on `CV5`), burnish from center outward, wait 15 min, then perform 50 firm sanding strokes on scrap PLA/wood. | Zero edge lifting after 50 strokes. If lifting occurs: enable `0.08 mm` adaptive layers on top 4 mm, lightly wet-sand pad with 600-grit, or switch to thinner film-backed PSA. |
| **2** | **Flat pad top-surface ridge telegraphing** through thin PSA paper | Apply 400-grit PSA to `F5` and `F10` (test one ironed, one un-ironed) and sand a flat primed test coupon. | Uniform scratch pattern across full width. If nozzle lines telegraph, enable top-surface ironing or print on smooth plate/light 400-grit lap. |
| **3** | **Excessive flex or neck creep** on narrow `O-F5` swan-neck or `PT` tip under heavy finger pressure | Apply 15–25 N downward sanding pressure on `O-F5` and 10 N on `PT`; inspect deflection and listen for creaking. | `< 0.5 mm` tip deflection under working load, zero cracking. If `O-F5` flexes, increase walls to 5–6 or increase `pad_t` in `sanding_kit_lib.scad`. |
| **4** | **Compensated radius mismatch** due to actual PSA roll thickness differing from `0.25 mm` | Measure your actual PSA sandpaper roll with calipers (typically `0.18–0.35 mm`) and check `CX3` & `CV5` with radius gauges after applying paper. | Matches `R3` / `R5` gauge cleanly. If your roll differs by `> 0.05 mm`, update `paper_thickness` in `plate_full_kit_*.scad` and re-export. |
| **5** | **Recessed marking legibility / grit pad usability** | Inspect `F5`, `F10`, `CX3`, `CV5`, `PT`, `O-F5` text at arm's length; apply 6 mm label tape and test Sharpie in the grit recess. | All codes crisp and legible without post-processing; tape sits recessed below top rim. |
| **6** | **Workpiece clearance & ergonomics** | Sand a large flat plate with `F10` and `O-F5`, a 10 mm dowel with `CV5`, and an internal 90° corner with `PT` and `CX3`. | Handle never scrapes workpiece; finger pinch feels natural over 5 minutes of continuous sanding. |
