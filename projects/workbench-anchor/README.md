---
status: active
---

# Workbench anchor brackets

Project: brackets to stop the workbench wobbling by anchoring it to the wall. Starting from a premade design; considering slotted screw holes for adjustability.

## Reference design

[Seville UltraHD Workbench Anchor Bracket](https://makerworld.com/en/models/126638-seville-ultrahd-workbench-anchor-bracket) by ProjectSkyDroid on MakerWorld, released 2024-01-06. Licence CC BY-NC-SA. Designed for the Seville Classics UltraHD adjustable workbench (Sam's Club). Author prints in PETG, 0.2 mm layers, 6 walls, 25% infill, about 81 g and 2.4 h each.

`reference/sevelle-table-anchor.stl` is the downloaded file (not committed; `*.stl` is ignored). It is 185.2 x 193.0 x 20.0 mm and prints flat. Two fit on one 256 x 256 mm plate when one is rotated 180 degrees and the pair is interlocked (about 6 mm gap between footprints).

## Measurements

All distances from the wall face. Recorded values are measured; the rest are `TODO measure` and the script holds placeholders.

| Item | Value |
|---|---|
| Wall to tabletop edge | 30 to 33 mm |
| Wall to near face of rail | about 44 mm |
| Rail width, wall to table | 59 mm, consistent |
| Wall to far face of rail | about 103 mm |
| Wooden lip (tabletop edge to rail) | 11 to 14 mm |
| Rail drop below tabletop underside | 16 mm |
| Wall | drywall; anchor into a stud |
| Stud position along the bench (where it falls relative to the bracket) | TODO measure |
| Tabletop thickness | TODO measure |
| Rail: is there a lip or flange, any holes | TODO measure |
| Tabletop screw | Hillman Power Pro exterior wood screw, 8 x 1-3/4" (44.5 mm), flat head, star drive. Head diameter still TODO measure (script uses nominal 8.4 mm) |
| Wall screw | same Hillman 8 x 1-3/4" (44.5 mm). Through the 8 mm plate and about 12.7 mm drywall leaves about 24 mm in the stud |
| Floor | carpet, so the bench can shift when tightened; slots give the slop |

## Design

`bracket.py` builds a new bracket on the reference's layout; `make check` builds it. Outputs `build/bracket.stl` (one) and `build/plate.stl` (two stacked, 166 x 249 mm). The part prints flat on its 30 mm face so every load runs along the layers.

- **Wall plate:** 8 mm thick and 119.5 mm tall, with two countersunk slots running up and down the wall (10 mm of height adjustment each; the screw position across the width is fixed, centred). One slot sits above the brace root and one below it, so the screws straddle where the brace lands. The slot roof is flat over those 10 mm when printed flat, so it is a short bridge.
- **Inner tower:** a solid block from the wall to 41 mm, 3 mm short of the rail. Unscrewed: the lip is only 11 to 14 mm, too narrow to hit reliably with the bench on carpet. A push toward the wall compresses into the wall instead of bending the arm.
- **Notch:** 65 mm wide (the 59 mm rail plus 3 mm of slop each side) and 19 mm deep for the 16 mm rail. The rail captured here is what stops the bench racking.
- **Outer tower:** 60 mm long behind the rail. Its table face is the VHB tape pad (about 60 x 30 mm). A countersunk slot, long along the wall and entered from the arm underside, takes a backup tabletop screw if the tape fails.
- **Brace:** a shallow brace (about 29 degrees) from the wall plate, 55 mm down, to the arm underside right under the start of the outer tower, so the tower's load goes straight into it. The corners around it are filleted 4 mm. The wall slots sit either side of its root (the script asserts this).
- 3 mm fillets at the tower roots and 4 mm around the brace. Plate and arm are 8 mm (reference 5).


## Print settings

Slicer: Bambu Studio on the X2D. The saved `bracket.bambu.3mf` beside this file (LFS) is the source of truth for exact values; this table is the summary. Update both whenever settings change.

| Item | First print (read from the saved project) |
|---|---|
| Model | v0.8, `build/plate.stl` (two brackets stacked), flat on the 30 mm face |
| Printer / nozzles | X2D, 0.6 mm on both nozzles |
| Material | Bambu PETG Basic, left (main) nozzle |
| Process | 0.30 mm Standard @BBL X2D 0.6 nozzle |
| Layer height | 0.3 mm |
| Walls | 2 |
| Infill | 15%, grid |
| Supports | Auto tree (hybrid), threshold angle 45, branch distance 5, branch diameter 3. Interface layers in Bambu Support For PLA/PETG; base in the part's PETG. Nothing painted |

Supports are only truly needed under the 4 wall-slot roofs (flat, about 10 mm). Auto supports flagged every hole at the default 30 degrees, so the threshold was raised. If you want even less, switch to manual/painted supports on those 4 roofs only. The support interface filament is the interface field, not the base.

Earlier fit-test print in PLA fit all along the table and could not be broken by hand, which is why the first PETG print goes ahead with light settings. These settings are lighter than I would choose for a structural part (3 to 4 walls and 25 to 30% infill with a 0.6 mm nozzle; the reference design used 6 walls, 25% on a 0.4 mm nozzle).

### If it breaks or flexes: how to beef it up

Work down the list, one change per reprint, and log it in the revision log below.

1. **Slicer only.** Walls 2 to 4 (then 6), infill 15% to 30 to 40% (gyroid or cubic). Walls matter more than infill. Keep it flat on the 30 mm face so loads run along the layers.
2. **Find where it failed.** Screw pulling through the wall slot: use a washer under the head or a wider countersink. Tape letting go: use the backup tabletop screw. Tower cracking at its root: raise `ROOT_FILLET`. Brace cracking at a corner: raise `BRACE_FILLET`.
3. **Material.** PLA-CF is stiffer for indoor structural parts and works in the 0.6 mm nozzle (docs/materials.md). PETG is tougher and less brittle, so only switch if stiffness is the problem.
4. **Geometry** (parameters at the top of `bracket.py`): `WALL_T` and `ARM_T` (8 mm) up to 10 to 12, `TRUSS_W` (10 mm) up. Check the plate still stacks on the bed (`make check` asserts this) and the wall slots still clear the brace root.
5. **More fastening.** More wall screws into the stud, or a second bracket at another stud.

## Revision log

- v1.0: added `bracket_flat` (`build/bracket_flat.stl`): same 30 mm width, 8 mm plate and arm, brace, wall slots and backup tabletop slot, but no towers, so the arm top is the table face (flat under the bench). Not printed.
- v0.9: first PETG print of v0.8 (0.6 mm nozzle, 0.3 mm layers, 2 walls, 15% grid infill, auto tree supports at 45 degrees). Not yet fitted to the bench.

- v0.8: brace lengthened to land under the outer tower (shallower, about 29 degrees, same 55 mm drop so the plate still stacks); 4 mm fillets on the inside corners around it.
- v0.7: screws set to Hillman 8 x 1-3/4" (#8, nominal head 8.4 mm); `#8` row in `lib/common.py` updated.
- v0.6: wall slots turned 90 degrees to run vertically (height matters more than sideways position); brace run cut to 55 mm and plate lengthened to 119.5 mm to fit.
- v0.5: wall plate lengthened to 114.5 mm so the lower wall slot sits below the brace root; backup countersunk tabletop slot restored in the outer tower.
- v0.4: tabletop screw dropped in favour of VHB tape; outer tower lengthened to 60 mm and bracket widened to 30 mm for a bigger pad; wall slots now countersunk and running along the wall (the old vertical slots met the brace root and bridged badly).
- v0.3: inner tower runs the full distance to the wall; plate and arm 8 mm; 3 mm root fillets.
- v0.2: screws changed from M4 to decking screws (#10 placeholder in `lib/common.py`).
- v0.1: dropped the inner tabletop screw (11 mm lip too narrow); inner tower is now a stop.
- v0: first parametric version with measured rail values; tabletop thickness and screw sizes still placeholders. Not printed.

## License

CC BY-NC-SA 4.0. The layout is based on the [Seville UltraHD Workbench Anchor Bracket](https://makerworld.com/en/models/126638-seville-ultrahd-workbench-anchor-bracket) by ProjectSkyDroid (CC BY-NC-SA); the dimensions and model here are our own.

## Stress analysis

`analysis/index.html`: the bracket on its own (it takes every load, including a full bench twist) and as one of two brackets on a 7 ft bench. Forces are estimates in kg of push; material values are datasheet averages. Rerun locally with `make stress P=workbench-anchor`.
