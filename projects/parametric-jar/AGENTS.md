# Handoff & Operating Contract — `projects/parametric-jar`

## Goal

A flexible, future-proof parametric jar/container studio for the Bambu Lab X2D:
- **Zero-server standalone HTML configurator (`index.html`)** to dial in size, mechanical closure, crisp outer texture, removable insert, and per-part color routing, exporting either a **starter X2D `0.16mm High Quality` `.3mf`** or **raw watertight binary STLs (`.zip`)** + `config.json`.
- **Matching `build123d` CAD source (`parametric_jar.py`)** for analytical `.step` export and repo-wide `make check`.

## Intended Workflow (How User + Agent Work Together Here)

1. **Explore & generate in `index.html`** (double-click in Finder, zero server, works offline):
   - Pick a known-size preset or dial custom dimensions, closure, pattern, insert, and per-part Color 1 / Color 2 assignment (e.g., `Body + Lid = Color 1`, `Insert = Color 2`).
   - Three flexible export options:
     - **Download Bambu X2D .3mf** — starter project pre-set to `Bambu Lab X2D 0.4 nozzle` + `0.16mm High Quality @BBL X2D` (`15% gyroid`, `3` walls, Left direct-drive nozzle, single or split-by-color plates).
     - **Download STLs (.zip)** — raw watertight binary STLs + `config.json` to drop into any Bambu Studio project.
     - **Save JSON / Copy JSON** (and **Load JSON** to re-open later) — hand the saved `config.json` (or paste it in chat) to the agent to generate **exact analytical B-Rep `.step` + `.stl` + `.3mf`** via:
       `uv run python projects/parametric-jar/parametric_jar.py --config <file.json> --export-3mf`
2. **Assign real spools & tweak in Bambu Studio**:
   - Pick whatever filaments are loaded in the AMS now or in the future; adjust plate arrangement, speeds, or per-object settings as desired; save the `.3mf` (usually in `~/Downloads/`).
3. **Hand the saved `.3mf` to the agent for pre-print verification**:
   - Agent runs `.agents/skills/slicing/scripts/inspect_3mf.py <file>`, `printer_state.py`, and `layer_callouts.py` (following the `slicing` skill), verifies nozzle routing (Left direct-drive nozzle for parts; Right Bowden for supports only), checks walls/infill/overhangs/layer callouts, and flags any surprises before hitting Print.
4. **Log real print feedback**:
   - After printing a fit coupon or jar, record thread feel, filament used, and any clearance tweak in `README.md` and `.agents/skills/slicing/references/log.md`.

## Standing Rules for This Project

1. **Zero Python server.** Never add or require a local web server. `index.html` must stay a single double-click, offline-capable HTML file.
2. **Future-proof generic filaments only.** Never hard-code the user's current personal spool inventory into `index.html`. Keep generic X2D material baselines (`PLA`, `PLA Matte`, `PLA Silk`, `PETG`, `PETG Matte`, `ASA`) so any future filament works cleanly in Bambu Studio.
3. **Per-part color routing.** `Body`, `Lid`, and `Insert` must each be independently assignable to Color 1 or Color 2 (including `Body + Lid = Color 1, Insert = Color 2`), with automatic 1- vs 2-filament `.3mf` slot configuration and optional `Split Plates by Color (Zero Purge)`.
4. **Closures (Mike, 2026-12-24: wants a full jar generator, more closures welcome, with pros/cons):** `screw`
   (1-4 starts), `bayonet`, `snap`, `slip`. Each has pros/cons/best-for in `CLOSURES` in index.html; add new ones there.
   Every closure must pass the numeric fit check (seated gap = Fit gap; insertion/turning path checked) before shipping.
5. **Crisp patterns, matched to the examples.** Patterns are cut in (OD fixed), meshed on a grid whose lines/diagonals
   lie on every crease (`planPattern` + `Shell.band`). New patterns need: watertight + winding-consistent with trimesh,
   and a visual check against the example jar they imitate. A faceted (shape) pattern carries onto the lid.
6. **`parametric_jar.py` is approximate now.** It maps the HTML names onto its older geometry (`studio_to_python`); snap/slip are HTML-only. Keep `make check` passing; porting the new engine to build123d is open.

## Current Feature Set (2026-12-24 rewrite)

- **4 closures:** screw (1-4 starts), bayonet (3 lugs, click, end stop, 0.4 mm cinch), snap-on, slip-on.
- **14 patterns:** smooth, flutes, twisted grooves, crosshatch, diamond knurl, fine knurl, quilted, honeycomb (groove
  width = thin scales), hex studs (flat-top, bevelled), hex crystal, low-poly, voronoi, gem bands, polygon (3-12 sides, twist). Polygon and gem carry
  onto the lid. **Silhouettes:** straight, barrel, tapered.
- Mike (2026-12-24): no maze/puzzle closure, only outside designs from the puzzle-box examples.
  Size / depth / angle sliders; separate lid pattern (except faceted).
- **19 presets**, most modelled on the example jars Mike sent (see README table).
- **8 inserts** (unchanged from Gemini's version).

## Status

- 2026-12-24: engine rewritten (Claude). Test harness (scratch, recreate if needed): run the page's script in node with a
  stub `document`, build every preset and pattern x closure, export STLs, check with trimesh (163 meshes watertight,
  winding-consistent, no zero-area faces); closure fit checked radially over the neck (screw 0.20 everywhere; bayonet
  drop-in 0.20, click -0.15; snap push-on = grip setting). Headless Chrome screenshots via `?preset=...&view=...`.
- **Physical Print Status:** nothing printed yet.

## Stress analysis (2026-12-27, Claude; loads proposed, not confirmed)

Pocket Jar size (56 x 30 inside), smooth wall, screw 3-start / bayonet / snap, lid and body separately: `analysis/<closure>-<part>/`, side by side on `analysis/index.html` (`stress.py compare parametric-jar`). Geometry from this page run headless: `node scripts/stress_variants.mjs` writes `build/stress/*.stl` and a .3mf per closure with the page's print settings. Mike's loads: twisting the lid hard (3 N m) and dropping it. Twist: the screw thread turns it into about a 270 N clamp that pries the lid top off its skirt along a layer seam (lid 3.7); the bayonet barely notices (lid 38, neck ledge root 10.5); a snap lid only turns. Drop: compared at the same 100 N impact on the lid edge (7 to 10 for every part); not converted to a drop height (edge crushing and floor softness are not modelled).

## Open Risks & Next Steps

- **First print is the test:** print the 5 mm Fit Coupon for each closure in use (screw 3-start, bayonet, snap) and log
  the feel (`README.md` + `slicing/references/log.md`). Snap grip 0.25 is a guess: PETG first.
- Bayonet lugs are 1.2 mm deep x 40 deg; untested for strength. Facets + screw: the lid's flats only line up when the
  thread bottoms out at the modelled angle (bayonet always lines up).
- Not built yet: hinged and magnetic lids; build123d port of the new engine.
- **User-tweaked `.3mf` loop:** When the user brings a Bambu Studio `.3mf` built from these exports, run `inspect_3mf.py` + `layer_callouts.py` right away.
