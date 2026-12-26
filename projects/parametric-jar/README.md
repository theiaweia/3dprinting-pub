# Parametric Jar & Container Studio (Bambu Lab X2D)

Standalone, zero-server HTML configurator ([index.html](index.html)) + matching `build123d` CAD source ([parametric_jar.py](parametric_jar.py)) for support-free, mechanically locking 3D-printable jars and inserts.

## Quick Start (Zero Server)

Double-click [index.html](index.html) in Finder (or `open projects/parametric-jar/index.html`):

1. Pick a **Known Size** preset (or adjust Inner Diameter / Inner Height / Wall Perimeters freely).
2. Choose one of **4 mechanical closures** (V4 Knuckle, 45° Trapezoidal, 3-Start Quick-Twist, or Bayonet Twist-Lock — no push-fit).
3. Pick a silhouette (straight, barrel, tapered) and one of **14 outside patterns** (with Size, Depth and Angle, plus a lid pattern) and one of **8 drop-in Inserts**.
4. Assign **Color 1 / Color 2 independently per part** (`Body`, `Lid`, `Insert` — e.g. click **Insert Accent** for Body + Lid in Color 1 and Insert in Color 2!).
5. Export or roundtrip:
   - **Download Bambu X2D .3mf** — starter project pre-configured for `Bambu Lab X2D 0.4 nozzle` + `0.16mm High Quality @BBL X2D` (`15% gyroid`, `3` walls, Left direct-drive nozzle, single or split-by-color plates). Pick your exact AMS spools in Bambu Studio!
   - **Download STLs (.zip)** — raw watertight binary STLs + `config.json` to drop into any Bambu Studio project and tweak freely.
   - **Save JSON / Load JSON / Copy JSON** — save your exact parameters, reload anytime, or feed straight into `parametric_jar.py --config <file.json> --export-3mf` to generate **exact analytical B-Rep `.step` + `.stl` + `.3mf`** files!
   - **5 mm Fit Coupon .3mf** — fast ~8 min closure test ring pair.

Generate analytical `.step` + `.stl` + `.3mf` directly from any saved HTML `config.json`:

```bash
uv run python projects/parametric-jar/parametric_jar.py --config ~/Downloads/jar_..._config.json --export-3mf
```

## Closures (4, all support-free; pros and cons shown in the app)

Measured from the example jars (2026-12-24): Container, pocket_container, Schraubschatulle and the cotton-pad jar all
use **3- or 4-start** threads, so "knuckle", "quick-twist" and "trapezoidal" are one closure (Screw) with a starts setting.

| Closure | How it works | Pros | Cons | Best for |
|---|---|---|---|---|
| **Screw** (`screw`, 1-4 starts) | 45 deg flank thread, flat crest, depth 0.3 x pitch (0.6-1.2), 40 deg run-in/out | Most secure, closest to airtight (add a TPU ring), 3-4 starts close in ~½-¾ turn | Slowest, tallest neck, stiff until worn in | Pocket/travel jars, powders |
| **Bayonet** (`bayonet`) | 3 lid lugs (40 deg) drop through gaps between 3 neck ledges (60 deg) and turn under them; ledge underside drops 0.4 mm to pull the lid down; end-stop rib; 0.35 mm click bump | ¼ turn + click, lid always stops in the same place (facets/patterns line up), shorter neck | Lugs carry the load (weaker than a thread), not airtight, click wears in PLA | Pill boxes, one-handed daily jars |
| **Snap-on** (`snap`) | Bead on the neck, bead in the lid, overlap = "Snap grip" (0.10-0.50) | Fastest, lowest neck | Lid must stretch: PETG not PLA; not airtight | Desk/kitchen jars opened all day |
| **Slip-on** (`slip`) | Plain lid over the neck at the Fit gap | Cleanest look, simplest print | Friction only: comes off if tipped | Shelf canisters (Both_Jars style) |

Not yet: hinged flip lids (better on square boxes) and magnetic lids (magnets + print pause).
All fits are checked numerically: seated gap = the Fit gap everywhere; bayonet drops in freely and the only tight spot
on the turn is the 0.15 mm click; snap's tightest point on the way on = the grip setting.

## Silhouette

Straight, Barrel (bulges out, capped at height/4.5 so the underside stays <= 45 deg) or Tapered (narrows upward).
The outside only ever grows past the normal OD, so walls keep their thickness; the lid follows the curve.

## Outside Patterns (14)

Cut into the wall (the OD never grows), with a 45 deg run-in at each end of the band. Each pattern is meshed on a grid
whose lines and quad diagonals lie on its creases (every quad is split round a centre vertex), so edges are crisp with
no stair-stepping. Defaults are the measured values of the example jars:

| Pattern | Like | Default size / depth / angle |
|---|---|---|
| Smooth (`smooth`) | | |
| Flutes (`flutes`) | cotton-pad jar, Both_Jars | 6 mm ribs, 1.0 deep |
| Twisted grooves (`twisted`) | Threaded_Pattern_Jar, Nadelbox | 10.8 mm spacing, 1.4 deep, 38 deg |
| Crosshatch (`crosshatch`) | POJEMNICZEK1 | 7.3 mm diamonds, 1.2 deep, 62 deg |
| Diamond knurl (`knurl`) | Container, Schraubschatulle | 9 mm pyramids, 1.8 deep |
| Fine knurl (`fine_knurl`) | pocket_container, screw_top_d50 | 2.2 mm, 0.7 deep |
| Polygon (`facets`) | (Mike's request) | 6 sides (3-12); flats at the round wall radius; the lid is faceted too and lines up flat-to-flat; Twist (deg per 100 mm) carries through the lid |
| Honeycomb (`honeycomb`) | honeycomb vases, hex container | 12 mm raised hex tiles, V-grooves, groove width slider (12 % = thin hex scales); depth capped so walls facing down stay at 45 deg |
| Hex crystal (`hexcrystal`) | | 9 mm faceted hex domes, 1.3 deep |
| Low-poly (`lowpoly`) | | 7 mm random flat facets, up to 1.8 deep (flat-shaded) |
| Voronoi (`voronoi`) | Voronoi vases (most common on MakerWorld) | 12 mm cells, rounded grooves 14 % of the cell |
| Hex studs (`hexstuds`) | Maze Puzzle Box - Honeycomb (outside) | Flat-top hexes as bevelled studs, 12 mm point to point, 1.8 deep; the wall under each stud's flat bottom edge kept at 45 deg (~500k triangles on a 50 x 60 jar) |
| Quilted (`quilted`) | 小瓶子 | 7 mm scooped diamonds, sharp ridges, 1.0 deep |
| Gem bands (`gem`) | Puzzle Box - Low Poly | 8-sided rings, 16 mm bands, each turned half a side; lid carries on |

## Optional Drop-In Inserts (8 + None, `FIT_SLIDE` Clearance)

- **Radial Dividers** (2 / 3 / 4 / 6 wedge compartments + center pull stem)
- **7-Day Pill Carousel** (`pill_7day`, weekly 7-compartment wheel + pull stem)
- **Lift-Out Tray** (`lift_tray`, upper sorting cup + flared pull knob)
- **Cotton Pad Cradle** (`pad_dispenser`, dual U-shaped thumb access slots)
- **Desiccant Floor** (`desiccant_floor`, perforated silica-bead vent disc)
- **Battery Grid** (`battery_grid`, hex-packed AA or AAA organizer)
- **SD / MicroSD Caddy** (`sd_caddy`, dedicated full-size SD + microSD slot block)
- **Coin Tubes** (`coin_tubes`, US Quarter stacked wells)

## Known-Size Presets & Sources

Every preset is fully editable in the UI or CLI:

| Preset | Inner D x H (mm) | Closure | Pattern | Like |
|---|---:|---|---|---|
| `v4_pocket` | 56 x 30 | Screw, 3-start | Diamond knurl | Container.3mf |
| `cotton_pads` | 62 x 72 | Screw, 4-start | Flutes | Travel_Container_for_cotton_pads (62 mm ID, pads up to ~60 mm) |
| `twist_jar` | 56 x 66 | Screw, 2-start | Twisted grooves 38 deg | Threaded_Pattern_Jar |
| `tall_stash` | 64 x 100 | Screw, 3-start | Crosshatch | POJEMNICZEK1 |
| `edc_puck` | 52 x 12 | Screw, 3-start | Fine knurl | pocket_container |
| `needle_tube` | 26 x 55 | Screw, 2-start | Twisted grooves 20 deg + 4-way divider | Nadelbox_Verbessert |
| `hex_jar` | 50 x 60 | Bayonet | Faceted, 6 | |
| `honey_jar` | 60 x 60 | Screw, 3-start | Honeycomb | |
| `twist_hex` | 56 x 80 | Bayonet | Polygon 6, twist 40 deg/100 mm | twisted hexagon vase |
| `little_bottle` | 24 x 40 | Screw, 2-start | Barrel + quilted | 小瓶子 |
| `hex_scales` | 64 x 75 | Screw, 3-start | Thin honeycomb | hex container all sizes |
| `gem_jar` | 64 x 60 | Bayonet | Gem bands, 8 sides | Puzzle Box - Low Poly (outside only) |
| `barrel_twist` | 52 x 60 | Screw, 3-start | Barrel + twisted grooves | Maze4 (outside only) |
| `hex_stud_jar` | 50 x 60 | Screw, 3-start | Hex studs | Maze Puzzle Box - Honeycomb (outside only) |
| `pill_capsule` | 28 x 38 | Bayonet | Fine knurl | |
| `snack_jar` | 80 x 70 | Snap-on | Flutes | |
| `shelf_canister` | 90 x 110 | Slip-on (press fit) | Flutes, smooth lid | Both_Jars_with_lids |
| `aa_battery_vault` | 50 x 55 | Bayonet | Faceted, 8 + AA grid | IEC AA 14.5 x 50.5 |
| `hardware_bin` | 70 x 42 | Screw, 2-start, 4 mm pitch | Crosshatch + lift tray | |

## Hardware List

None — 100% 3D-printed, fastener-free, support-free.

## Starter Print Settings (X2D)

- **Printer:** `Bambu Lab X2D 0.4 nozzle` (Textured PEI Plate)
- **Process:** `0.16mm High Quality @BBL X2D` (untested on first print — test with the 5 mm Fit Coupon first)
- **Layer height:** `0.16 mm` (first layer `0.20 mm`)
- **Walls / Infill:** `3` walls, `15% gyroid`, `aligned` seam, `0` supports (lid exports top-down on `Z = 0`)
- **Filaments:** Generic X2D material baselines (`PLA`, `PLA Matte`, `PLA Silk`, `PETG`, `PETG Matte`, `ASA`) mapped to Left direct-drive nozzle (`filament_maps = 1` or `1 1`) — assign your actual AMS spools in Bambu Studio.

## Revision Log

- **2026-12-23 (v1):** Initial `build123d` engine, presets, closures, patterns, inserts, and X2D `.3mf` packager.
- **2026-12-24 (v1.1):** Removed Python server; built standalone watertight JS `.3mf` exporter inside `index.html`.
- **2026-12-24 (v2.1):** Community-inspired upgrade: added 3 new textures (**Honeycomb**, **Basketweave**, **Ceramic Waves** → 15 total), 3 new inserts (**7-Day Pill Carousel**, **SD/MicroSD Caddy**, **US Quarter Coin Tubes** → 8 total), tactile **0.28 mm click-detent** on Bayonet Click-Lock, **Save / Load / Copy Config JSON** in `index.html`, and `--config <file.json>` direct analytical `build123d` STEP/STL/3MF roundtrip in `parametric_jar.py`. Visually audited all new meshes & verified full JSON → STEP roundtrip.
- **2026-12-24 (v3, Claude):** Rewrote the pattern and closure engine. Closures: Screw (1-4 starts; replaces knuckle /
  trapezoidal / quick-twist), Bayonet, new Snap-on and Slip-on, with pros/cons in the app. Patterns cut to 7 that match
  the example jars (measured: counts, depths, helix angles), plus Faceted (lid follows the body). New watertight shell
  builder (rings stitched by angle, crease-aligned pattern grid), sharper lighting, cutaway by clipping plane. All presets
  and every pattern x closure (40) checked watertight with trimesh; fits checked numerically. `parametric_jar.py` maps the
  new names onto its older geometry (approximate; snap/slip are HTML-only). Why: Mike: three screw closures and one
  click made no sense, the patterns looked nothing like the examples, the renders were poor, and a faceted jar's lid
  was still round.
- **2026-12-24 (v3.1):** Added Honeycomb, Hex crystal, Low-poly and Voronoi; Faceted renamed Polygon with a twist that
  continues through the lid; presets Honeycomb Jar and Twisted Hex. 235 meshes watertight. Why: Mike: missing the cool
  patterns (polygon, hexagon).
- **2026-12-24 (v3.2):** Silhouettes (straight / barrel / tapered, lid follows); patterns Quilted and Gem bands;
  honeycomb groove-width slider (thin hex scales); 4 presets from Mike's second batch of examples (outside designs only:
  Mike does not want a maze closure). 283 + 40 meshes watertight, all fits unchanged.
- **2026-12-24 (v3.3):** Hex studs (flat-top bevelled hex studs) from the honeycomb puzzle box; preset Hex Stud Jar.
