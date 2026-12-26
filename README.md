# 3dprinting-pub

3D-printing projects for a Bambu Lab X2D: parametric CAD in Python ([build123d](https://github.com/gumyr/build123d)), notes, and browser tools.

**Website:** https://theiaweia.github.io/3dprinting-pub/

## Projects

- [Desk Fan](projects/desk-fan/)
- [Dyson Rug Clip](projects/dyson-rug-clip/)
- [Parametric Jar Studio](projects/parametric-jar/)
- [Precision Sanding Kit](projects/precision-sanding-kit/)
- [Workbench Anchor Bracket](projects/workbench-anchor/)

Each project with part scripts also has `downloads/` (STL, STEP and plain 3MF, rebuilt on every update) and may have `analysis/` (a stress analysis page: view-only here; open it from a local copy to edit).

## Running the CAD scripts

The scripts import `lib/common.py` (shared fits and helpers). With build123d installed:

```
PYTHONPATH=lib python projects/<name>/<script>.py
```

OpenSCAD projects include `lib/common.scad` and [BOSL2](https://github.com/BelfrySCAD/BOSL2) (not copied here). Put BOSL2 in `lib/BOSL2` and run with the library path:

```
git clone https://github.com/BelfrySCAD/BOSL2 lib/BOSL2
OPENSCADPATH=lib openscad -o out.stl projects/<name>/<file>.scad
```

Each project's README has its measurements, print settings and revision history. Its `AGENTS.md` is the working handoff (decisions, status, risks).

## License

Two licenses by kind of file (details in `LICENSE`): designs, models, downloads, images and docs are CC BY-NC-SA 4.0 (credit, non-commercial, share alike); code (.py, .scad, .js and page scripts) is GPL-3.0-or-later. Copies published before 2026-12-26 were MIT. The workbench anchor bracket's layout is based on ProjectSkyDroid's Seville UltraHD anchor bracket (MakerWorld 126638, CC BY-NC-SA). The parametric jar and sanding kit pages embed Bambu Lab X2D profile data from Bambu Studio (AGPL-3.0), so those two pages are AGPL-3.0.

This repository is generated automatically from a private working repo; changes made here are overwritten.
