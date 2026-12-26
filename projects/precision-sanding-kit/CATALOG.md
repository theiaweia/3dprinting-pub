# Dimensioned Profile Catalog — Parametric Precision Sanding Tool Kit

All dimensions are in **millimetres (mm)** at default settings:
- `overall_length = 120.0 mm` | `handle_width = 12.0 mm` | `handle_height = 9.6 mm`
- `work_length = 20.0 mm` | `paper_thickness = 0.25 mm` | `cyl_flat_ratio = 0.293` (270° support-free cylindrical arc)

Every STL in this catalog was verified **watertight**, **winding-consistent**, **manifold**, and **support-free** (`0.00–0.11 mm²` severe overhang across all 34 tools) via `trimesh`.

---

## Prototype Test Set (6 Tools — `plate_prototype.scad`)

Print footprint: `120.0 × 117.0 × 12.64 mm` | Est. mass: **~52.7 g** PLA | Verified 6/6 isolated bodies.

| Preset ID | Name | Code | Handle (Plane) | Substrate `R_sub` (mm) | PSA Cut Strip (mm) | Abrasive Area (mm²) | Bounding Box `X × Y × Z` (mm) | Design Load | PSA Bend Flag |
|---|---|---|---|---:|---:|---:|---|---:|---|
| `proto_flat_5` | Flat 5 mm | `F5` | Straight | n/a | `5.0 × 20.0` | 100.0 | `120.0 × 12.0 × 11.2` | 25 N | `OK` |
| `proto_flat_10` | Flat 10 mm | `F10` | Straight | n/a | `10.0 × 20.0` | 200.0 | `120.0 × 12.0 × 11.2` | 25 N | `OK` |
| `proto_convex_r3` | Convex R3 | `CX3` | Straight | `2.75` (`R_nom - t`) | `6.5 × 20.0` | 130.5 | `120.0 × 12.0 × 11.2` | 22 N | `OK` |
| `proto_concave_r5` | Concave R5 | `CV5` | Straight | `5.25` (`R_nom + t`) | `9.8 × 20.0` | 196.8 | `120.0 × 12.0 × 12.6` | 35 N | `OK` |
| `proto_pointed` | Pointed Detail | `PT` | Straight | n/a (`6.4 → 1.6`) | `6.4 × 20.0` (tapered) | 77.8 | `120.0 × 12.0 × 11.2` | 10 N | `OK` |
| `proto_offset_flat_5` | Offset Flat 5 mm | `O-F5` | Offset (pitch, 12 mm crank) | n/a | `5.0 × 20.0` | 100.0 | `120.0 × 20.0 × 9.6` | 25 N | `OK` |

---

## Complete Kit Catalog (34 Tools — Plates A & B)

- **Plate A (`plate_full_kit_a.scad`, 16 tools)**: `246.0 × 146.0 × 13.46 mm` | Est. mass: **~140.8 g** PLA | Verified 16/16 bodies.
- **Plate B (`plate_full_kit_b.scad`, 18 tools)**: `246.0 × 221.6 × 13.63 mm` | Est. mass: **~170.2 g** PLA | Verified 18/18 bodies.
- **Total full-kit abrasive coverage (all 34 tools combined)**: **6,471 mm²** (~64.7 cm², less than 11% of a single 9×11" sandpaper sheet!).

### 1. Flat Profiles (Plate A)

| Preset ID | Name | Code | Width (mm) | PSA Cut Strip (mm) | Abrasive Area (mm²) | Bounding Box (mm) | Design Load | Est. Mass | PSA Flag |
|---|---|---|---:|---:|---:|---|---:|---:|---|
| `flat_03` | Flat 3 mm | `F3` | 3.0 | `3.0 × 20.0` | 60.0 | `120.0 × 12.0 × 11.2` | 12 N | 7.8 g | `OK` |
| `flat_05` | Flat 5 mm | `F5` | 5.0 | `5.0 × 20.0` | 100.0 | `120.0 × 12.0 × 11.2` | 25 N | 8.3 g | `OK` |
| `flat_08` | Flat 8 mm | `F8` | 8.0 | `8.0 × 20.0` | 160.0 | `120.0 × 12.0 × 11.2` | 25 N | 9.2 g | `OK` |
| `flat_10` | Flat 10 mm (Proto) | `F10` | 10.0 | `10.0 × 20.0` | 200.0 | `120.0 × 12.0 × 11.2` | 25 N | 9.7 g | `OK` |
| `flat_12` | Flat 12 mm | `F12` | 12.0 | `12.0 × 20.0` | 240.0 | `120.0 × 12.0 × 11.2` | 40 N | 10.3 g | `OK` |
| `flat_20` | Flat 20 mm | `F20` | 20.0 | `20.0 × 20.0` | 400.0 | `120.0 × 20.0 × 11.2` | 40 N | 12.5 g | `OK` |

### 2. Convex Profiles (Plate B) — Compensated `R_sub = R_nom - paper_thickness`

| Preset ID | Name | Code | Nominal `R` (mm) | Substrate `R_sub` (mm) | Arc Span | PSA Cut Strip (mm) | Abrasive Area (mm²) | Bounding Box (mm) | Design Load | Est. Mass | PSA Bend Flag |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---|
| `convex_r01` | Convex R1 mm | `CX1` | 1.0 | `0.75` | 150° | `2.3 × 20.0` | 45.8 | `120.0 × 12.0 × 11.2` | 12 N | 7.6 g | **`HIGH_RISK`** |
| `convex_r02` | Convex R2 mm | `CX2` | 2.0 | `1.75` | 140° | `4.6 × 20.0` | 91.6 | `120.0 × 12.0 × 11.2` | 12 N | 7.9 g | **`CAUTION`** |
| `convex_r03` | Convex R3 mm | `CX3` | 3.0 | `2.75` | 130° | `6.5 × 20.0` | 130.5 | `120.0 × 12.0 × 11.2` | 22 N | 8.3 g | `OK` |
| `convex_r05` | Convex R5 mm | `CX5` | 5.0 | `4.75` | 120° | `10.2 × 20.0` | 204.2 | `120.0 × 12.0 × 11.2` | 22 N | 9.2 g | `OK` |
| `convex_r7p5` | Convex R7.5 mm | `CX7.5` | 7.5 | `7.25` | 110° | `14.2 × 20.0` | 283.2 | `120.0 × 12.0 × 11.2` | 35 N | 10.1 g | `OK` |
| `convex_r10` | Convex R10 mm | `CX10` | 10.0 | `9.75` | 100° | `17.2 × 20.0` | 344.7 | `120.0 × 14.9 × 11.2` | 35 N | 10.8 g | `OK` |

### 3. Concave Profiles (Plate B) — Compensated `R_sub = R_nom + paper_thickness`

| Preset ID | Name | Code | Nominal `R` (mm) | Substrate `R_sub` (mm) | Arc Span | PSA Cut Strip (mm) | Abrasive Area (mm²) | Bounding Box (mm) | Design Load | Est. Mass | PSA Bend Flag |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|---|
| `concave_r02` | Concave R2 mm | `CV2` | 2.0 | `2.25` | 120° | `4.5 × 20.0` | 89.0 | `120.0 × 12.0 × 11.5` | 18 N | 9.0 g | **`CAUTION`** |
| `concave_r03` | Concave R3 mm | `CV3` | 3.0 | `3.25` | 120° | `6.5 × 20.0` | 130.9 | `120.0 × 12.0 × 12.0` | 18 N | 9.6 g | `OK` |
| `concave_r05` | Concave R5 mm | `CV5` | 5.0 | `5.25` | 110° | `9.8 × 20.0` | 196.8 | `120.0 × 12.0 × 12.6` | 35 N | 10.5 g | `OK` |
| `concave_r7p5` | Concave R7.5 mm | `CV7.5` | 7.5 | `7.75` | 100° | `13.3 × 20.0` | 266.2 | `120.0 × 15.2 × 13.2` | 35 N | 11.6 g | `OK` |
| `concave_r10` | Concave R10 mm | `CV10` | 10.0 | `10.25` | 90° | `15.9 × 20.0` | 318.1 | `120.0 × 17.9 × 13.4` | 35 N | 12.4 g | `OK` |
| `concave_r15` | Concave R15 mm | `CV15` | 15.0 | `15.25` | 76° | `20.1 × 20.0` | 401.3 | `120.0 × 22.1 × 13.6` | 35 N | 13.7 g | `OK` |

### 4. Angled V-Edge Profiles (Plate A)

Each angled tool provides two `7.0 × 20.0 mm` flat working faces meeting at the nominal included corner angle (`r_apex = 0.35 mm` printable micro-radius).

| Preset ID | Name | Code | Included Angle | PSA Cut Strips (mm) | Total Abrasive Area (mm²) | Bounding Box (mm) | Design Load | Est. Mass | PSA Flag |
|---|---|---|---:|---|---:|---|---:|---:|---|
| `angled_30` | Angled 30° | `V30` | 30° | `2 × (7.0 × 20.0)` | 280.0 | `120.0 × 12.0 × 12.6` | 20 N | 8.0 g | **`SHARP_EDGE_2STRIP`** |
| `angled_45` | Angled 45° | `V45` | 45° | `2 × (7.0 × 20.0)` | 280.0 | `120.0 × 12.0 × 13.0` | 20 N | 8.3 g | **`SHARP_EDGE_2STRIP`** |
| `angled_60` | Angled 60° | `V60` | 60° | `2 × (7.0 × 20.0)` | 280.0 | `120.0 × 12.0 × 13.3` | 20 N | 8.8 g | **`SHARP_EDGE_2STRIP`** |
| `angled_90` | Angled 90° | `V90` | 90° | `2 × (7.0 × 20.0)` | 280.0 | `120.0 × 12.0 × 13.5` | 20 N | 9.8 g | **`SHARP_EDGE_2STRIP`** |

### 5. Pointed & Rounded-End Profiles (Plate A)

| Preset ID | Name | Code | Tip Geometry | PSA Cut Strip (mm) | Abrasive Area (mm²) | Bounding Box (mm) | Design Load | Est. Mass | PSA Flag |
|---|---|---|---|---|---:|---|---:|---:|---|
| `pointed_1p6` | Pointed Detail | `PT` | `6.4 mm → 1.6 mm` (`R0.8` nose, 52° chin relief to 3.4 mm thick) | `6.4 × 20.0` (trimmed to taper) | 77.8 | `120.0 × 12.0 × 11.2` | 10 N | 8.3 g | `OK` |
| `rounded_end_8` | Rounded End 8 mm | `RD8` | `8.0 mm` wide (`R4.0` semicircular nose, 52° chin relief to 3.8 mm thick) | `8.0 × 20.0` (rounded nose) | 153.1 | `120.0 × 12.0 × 11.2` | 22 N | 9.1 g | `OK` |

### 6. Cylindrical Profiles (Plate A) — Compensated `D_sub = D_nom - 2 × paper_thickness`

Printed horizontally for maximum lengthwise fiber bending strength with a 45°-tangent bottom registration flat (`270°` true compensated cylindrical arc, zero supports). Set `cyl_flat_ratio = 0.05` in Customizer if a near-360° wrap is needed.

| Preset ID | Name | Code | Nominal `D` (mm) | Substrate `D_sub` / `R_sub` (mm) | PSA Cut Strip (mm) | Abrasive Area (mm²) | Bounding Box (mm) | Design Load | Est. Mass | PSA Bend Flag |
|---|---|---|---:|---:|---:|---:|---|---:|---:|---|
| `cyl_d03` | Cylindrical D3 mm | `D3` | 3.0 | `2.50` / `1.25` | `6.5 × 20.0` | 129.6 | `120.0 × 12.0 × 9.6` | 8 N | 6.9 g | **`HIGH_RISK`** |
| `cyl_d05` | Cylindrical D5 mm | `D5` | 5.0 | `4.50` / `2.25` | `11.2 × 20.0` | 223.8 | `120.0 × 12.0 × 9.6` | 15 N | 7.2 g | **`CAUTION`** |
| `cyl_d08` | Cylindrical D8 mm | `D8` | 8.0 | `7.50` / `3.75` | `18.3 × 20.0` | 365.2 | `120.0 × 12.0 × 9.6` | 28 N | 7.9 g | `OK` |
| `cyl_d10` | Cylindrical D10 mm | `D10` | 10.0 | `9.50` / `4.75` | `23.0 × 20.0` | 459.4 | `120.0 × 12.0 × 9.6` | 28 N | 8.5 g | `OK` |

### 7. Angled & Offset Handle Specialty Tools (Plate B)

Any profile in `precision_sanding_tool.scad` can be combined with `handle_style = "angled"` or `"offset"`. Plate B includes 6 high-utility presets:

| Preset ID | Name | Code | Handle Style (Plane) | PSA Cut Strip (mm) | Abrasive Area (mm²) | Bounding Box (mm) | Design Load | Est. Mass | PSA Flag |
|---|---|---|---|---:|---:|---|---:|---:|---|
| `angled_handle_flat_05` | Angled-Handle Flat 5 mm | `A-F5` | Angled 20° (pitch, side-printed) | `5.0 × 20.0` | 100.0 | `116.3 × 36.2 × 9.6` | 25 N | 7.4 g | `OK` |
| `angled_handle_pointed` | Angled-Handle Pointed | `A-PT` | Angled 20° (lateral, sightline) | `6.4 × 20.0` | 77.8 | `116.3 × 36.5 × 11.2` | 10 N | 8.4 g | `OK` |
| `angled_handle_convex_r3` | Angled-Handle Convex R3 | `A-CX3` | Angled 20° (lateral, sightline) | `6.5 × 20.0` | 130.5 | `116.3 × 36.4 × 11.2` | 22 N | 8.3 g | `OK` |
| `offset_handle_flat_05` | Offset-Handle Flat 5 mm | `O-F5` | Offset 12 mm (pitch, 8.0 mm knuckle gap) | `5.0 × 20.0` | 100.0 | `120.0 × 19.9 × 9.6` | 25 N | 7.5 g | `OK` |
| `offset_handle_flat_12` | Offset-Handle Flat 12 mm | `O-F12` | Offset 12 mm (pitch, 8.4 mm knuckle gap) | `12.0 × 20.0` | 240.0 | `120.0 × 20.4 × 12.0` | 40 N | 8.7 g | `OK` |
| `offset_handle_rounded_8` | Offset-Handle Rounded 8 mm | `O-RD8` | Offset 12 mm (lateral, obstacle reach) | `8.0 × 20.0` | 153.1 | `120.0 × 22.0 × 11.2` | 22 N | 9.4 g | `OK` |

---

## PSA Paper Bending Risk Flag Legend

| Flag | Substrate Radius Criterion (`t = 0.25 mm`) | Engineering Guidance |
|---|---|---|
| `OK` | Flat or `R_sub >= 2.5 mm` | Standard C/D-weight paper-backed or cloth-backed PSA rolls conform reliably without peeling. Burnish firmly from center outward. |
| `CAUTION` | `1.5 mm <= R_sub < 2.5 mm` (`CX2`, `CV2`, `D5`) | Stiff coarse (< 180 grit) paper-backed PSA may lift at the edges. Prefer flexible film-backed PSA (e.g., 3M Stikit film, ≥ 320 grit), pre-curl the strip around a dowel before sticking, and burnish edges firmly. |
| `HIGH_RISK` | `R_sub < 1.5 mm` (`CX1` = `0.75 mm`, `D3` = `1.25 mm`) | Standard `0.25 mm` paper-backed PSA **will crack, crease, or spring-back detach**. Use thin flexible film/mylar abrasive (`<= 0.12 mm`, update `paper_thickness = 0.10` in Customizer!) or wrap diagonally with a narrow overlap. |
| `SHARP_EDGE_2STRIP` | V-wedge apex (`V30`, `V45`, `V60`, `V90`) | Do **not** fold stiff PSA sharply over the apex. Apply **two separate `7.0 × 20.0 mm` flat strips**, one on each face, trimmed cleanly flush at the apex. Both faces maintain the exact nominal included angle. |
