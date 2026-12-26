# Physical tests: workbench anchor bracket

Predictions from the dry run of 2026-12-26 (`results.json`): PETG Basic, 2 walls, 15 % grid, 0.3 mm layers, printed flat (as in `bracket.bambu.3mf`). The safety factor scales with 1 / load (linear model), so a predicted break load is the case load x its safety factor. Material numbers are datasheet values (`analysis/materials.csv`, not yet verified by us), so expect +-30-50 %.

## Planned

| # | Test | Setup | Predicted break | Where and how |
|---|---|---|---|---|
| 1 | Down on the VHB pad ("lean") | Wall plate screwed snug (not hard) to a 2x4 clamped upright; hang weight from the middle of the outer tower top (x about 136 mm), or pull down with a luggage scale | about 130 N (13 kg): 200 N x 0.64 | outer tower root, at the notch (x about 104 mm, y about -19), on a top or bottom face edge; bending along the layers |
| 2 | Pull away from the wall | Same mount; luggage scale hooked on the outer tower's rail face (inside the notch), pulling straight away from the wall | about 220 N (22 kg): 300 N x 0.73 | same spot as 1 |
| 3 | Wall screw tightening | Screw into a stud offcut with a torque screwdriver, raising the torque in steps | about 1.1 N m: 2 N m x 0.55 | countersink, layers sliding (interlayer shear) around the seat |

Test 3 is the surprise: a firm hand driver can exceed it. The clamp force uses T / (0.2 d), a rough rule for wood screws, so this one is the least certain.

The brackets are already printed (Mike, 2026-12-26), with the settings above (2 walls, 15 % grid, PETG). Their service record is the first real data: how they were screwed in, what the bench has been through (shoves, heavy loads, racking), any cracks, creaks or movement. Note: these predictions are from the first (wrong) load model; the current ones are in results.json (part alone and the 2-bracket system).

## Results

(none yet: record date, load at break, where, a photo, and whether it broke along a layer line or stretched and whitened)
