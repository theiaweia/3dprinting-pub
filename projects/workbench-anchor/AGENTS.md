# AGENTS.md: workbench anchor brackets

Design, measurements and print settings: README.md. This file is the handoff.

## Status

- 2026-12-26: stress-analysis dry run (`analysis/`: loads.json, results.json, index.html, tests.md; run with `make stress P=workbench-anchor`). All holds, loads and forces are Claude's proposals, none confirmed by Mike. With the saved print settings (PETG, 2 walls, 15 % grid, 0.3 mm), the outer tower root by the notch is the weak spot (lean 200 N: SF 0.64; pull-away 300 N: SF 0.73) and the wall countersinks are marginal when screws are driven at 2 N m (SF 0.55). 6 walls raises the worst case to about 1.05. Material numbers are datasheet values, not yet tested.
- 2026-12-26 (target 2, proposed): no print setting reaches it. Sliced per part: as saved 73 g / 76 min (SF 0.64), 6 walls 119 g (1.05), 40 % infill 105 g (1.11). The fix is geometry at the outer tower root by the notch (thicker or a bigger fillet), or loads smaller than proposed.

- 2026-12-26 root-fillet study (`ROOT_FILLET`, both tower roots; 1.6 mm cells; lean 200 N / pull-away 300 N): sharp 90 deg 0.38 / 0.45 (and lower as cells shrink: a crack starter), 3 mm (current) 0.57 / 0.66, 6 mm 0.67 / 0.79, 9 mm 0.79 / 1.09. At 9 mm the lean case's weak spot moves to the backup screw slot through the arm under the outer tower. Above 3 mm the rail's bottom corner bears on the fillet instead of the flat tower face (6 mm: 0.8 mm off the face, 9 mm: 2.3 mm; the 3 mm slop still lets it in). bracket.py not changed.

- 2026-12-26 load model corrected by Mike: the bench is fixed to both tower tops (rail carries nothing); bench forces act through both tops as one rigid part, in the plane of the tops (away, toward, left, right) and down for heavy loads. Proposed forces 300 N each. Result (2 mm cells): in-plane away/toward SF about 30-40 (the solid inner tower goes straight to the wall); sideways 1.44; heavy load 3.6; heavy + sideways 1.16 at the inside corner where the wall plate meets the arm (outer face). Recommendation: 6 walls passes (2.25, +46 g, +33 min); 40 % infill 1.95. Wall screw seats at 2 N m stay the weak point (0.4-0.6, mesh sensitive). Earlier results above used the wrong load path. Artifact: https://claude.ai/artifact/6ovZBDYh1HB2ZZc46dE5HX

- 2026-12-26 bench geometry from Mike: 7 ft bench, two brackets at the thirds (711 mm apart); depth TODO measure (610 mm assumed). Per bracket (proposed): half of a 30 kg whole-bench shove (15 kg) in any direction in the plane of the tops, 30 kg down, combinations, and a sideways shove at a front corner (half along the wall plus 26 kg push or pull from the bench twist). Worst: heavy + sideways SF 1.92 at the plate/arm inside corner; 3 walls passes (2.37, +12 g, +10 min per bracket), 25 % infill 2.50. Wall screw seats at 2 N m still 0.55: drive them snug, not hard. Twist as a torque on one bracket was replaced: the two brackets resist a bench twist as a push-pull pair. Forces shown in kg on the page.

- 2026-12-26 single-bracket cases (Mike: model individual brackets and torque), group 'one bracket alone' beside 'both brackets'; 2 mm mesh (run 136 s). Both brackets: 3 walls passes (2.33, +12 g, +10 min). One bracket alone: sideways 30 kg 1.44, + 30 kg down 1.16, whole bench twist 180 N m (30 kg at the front corner x 0.61 m) 0.40, no setting fixes it (40 % infill 0.54); the twist peak sits by the bench-tied top and wall-held back corner (least reliable spot; finer meshes read about 0.5-0.6). Results and recommendations are now reported per scenario group.

- 2026-12-27 orientation study (Mike: layer orientation matters, CNC Kitchen's 45 deg article): 118 print directions scored, 7 picks sliced by Studio (one copy, supports on). Flat (as sliced) is already the strongest way up for both scenarios, with datasheet and weak layer bonding: no direction beats it by 5 %. The 45 deg tilts score lower (system 1.75-1.81 vs 1.94; 1.07-1.21 vs 1.91 with weak bonding), balance on an edge and cost 170-186 g / 344-384 min vs 77 g / 86 min. Why: the bench loads bend the plate and arm in the plane of the layers. Same run with the layer-shear strength recalibrated (0.85 x across-layer, was 0.6): part alone twist 0.49 (was 0.40), system worst 1.94 (3 walls 2.34), half bonding hurts less (system worst 1.91, was 1.58); 7 cases switch to failing through the layers at half bonding.

## Next steps

- Mike: confirm or change the loads on the analysis page; say whether the printed bracket is installed and what it has survived.
- Physical tests in `analysis/tests.md`.
- If the tests agree: more walls (and possibly a larger fillet at the outer tower root) before reprinting.
