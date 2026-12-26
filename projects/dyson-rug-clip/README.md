# Dyson rug clip (Gen5detect)

Stops washable rugs (Ruggable) being sucked into the brush bar of the Dyson Gen5detect Absolute floor head
(the Digital Motorbar-style head with the gold "Hair removal vanes" roller and two red combs on the front sole).
Our own build123d design of the idea in ironyUSA's public-domain *Dyson Animal V10 Ruggables (suction reducer)*,
Printables 566511. That one is sized for the V10 Animal head and does not fit this head.

Rev N (current, **fits**; Rev M plus 2.5 mm length and more front clearance) is held mechanically at both ends and bows gently out of the brush's way. A 3 mm plate starts
flush with the sole at the front hook and runs in one smooth curve out and back to the tab level under the back
stem and lip; the inside face is 2.1 mm outward of the sole at its lowest point (floor face 5.1 mm below; Mike).
Front: the front bar's edge is a 2 mm plastic skin with two 6.5 mm deep notches, `---|_|--|_|---`. Two outer
fingers (2 mm) sit in the notches flush with the sole and locate side to side; the middle finger goes through the
20 mm opening between them and hooks over the skin (2.2 mm gap, 0.4 mm crush rib, concave R2 seat for the skin's
rounded corner). Back: a sideways Y, the catch over the lip and the tab under it meeting in one round crotch;
5.2 mm gap with a 0.4 mm crush rib, copied from Rev L's front hook, which fit the back lip well.
Two hexagon windows, R2 corners, rounded rims.
Fit: slide the front on, pull the middle of the curve out (toward the floor) ~5 mm so the clip shortens and the
back catch (2.3 mm past the lip edge) clears, swing it over the lip, let go. Bending strain ~3.4 % (`fit_bow()`,
inextensible-bow model; Rev L needed 2.8 % on the same model and fitted). The 3 mm plate takes noticeably more
force to bow than Rev L.

## Measurements (Mike, calipers, 2026-12-24)

| What | Value | Note |
|---|---|---|
| Opening, front lip edge to back lip edge | 60 mm | `SPAN` |
| Opening length along the roller | 225 mm to bearing cover, 230 to end | |
| Back lip thickness | ~5 mm | hard to measure; Rev L's front hook (5.2 gap, 0.4 rib) fits it well |
| Sole to bristle tops | ~5 mm | Rev L's plate (2 mm into the opening) wore at the front hexagon at once |
| Bumps on the sole near the opening | none | |
| Clear centre between the red combs | ~63 mm | estimated from a photo, not measured |
| Front-bar notches, inside to inside | 25 mm | "basically 25"; the centre block |
| Front-bar notches, outside to outside | 45 mm | |
| Notch length, opening edge to its end | ~8 mm | |
| Notch depth from the sole face | 6.5 mm | drawing; fingers stay flush (2 mm) |
| Opening between the notches (into the head) | 20 mm | 2.5 mm walls either side |
| Front skin the middle finger hooks | ~2 mm | by eye; front coupons 1.5/2.0/2.5 |

## Print settings

`make_3mf.py` writes `build/rug_clip_petg.3mf` (not committed): one X2D plate with the clip and the three front
test pieces, on their sides as exported. Bambu PETG Matte, 0.4 nozzle, 0.16 mm layers (first 0.2), 4 walls,
40 % gyroid, Textured PEI. Tree supports in PETG (no PLA interface), build plate only, for the upper finger and
the middle hook. 5 mm outer brim: each part stands 45 mm tall on a 7 to 9 mm footprint.
Print the test pieces first if you like (they are on the same plate); set FRONT_WALL_T to the one that grips.
Layer callouts at 0.16 mm: roofs at layers 80-81 (middle hook underside) and 221-222 (upper finger underside),
both to be held by tree supports; window tops overhang ~60 deg at layers 241-246 (rounded apex, 5 mm^2,
unsupported, slight sag acceptable); first layer 173 mm^2 for the clip, 29 mm^2 per test piece.
About 6 g for the clip. Not yet printed.
Viewer page: https://claude.ai/artifact/NvkAai2BhunufmyUftAV9x (private; republish from the session
scratchpad page when the design changes).

## Revision log

| Date | Rev | Change |
|---|---|---|
| 2026-12-24 | A | First version: 60 mm span, 5 mm lip, 0.5 mm grip, 3 mm strap, 30 mm wide. Not printed. |
| 2026-12-24 | B | Mike: flat bottom and square ends would catch the rug. Underside is now a 512 mm rocker arc, 3.2 mm at the centre thinning to 1.2 mm, with a rounded nose and rounded plan corners; 1.5 mm round on the long bottom edges; window rims rounded (0.8 floor side). Lower jaw 1.5 mm at the pinch. Not yet printed. |
| 2026-12-24 | C | Redesign, low profile (Mike: a clip someone printed for the Gen5detect sits flush and clips into the front notches). 2 mm bowed plate; tongues in the 25/45 mm notches; back hook with crush ribs; hook coupons for the lip thickness. Not yet printed. |
| 2026-12-24 | D | Front locks mechanically (Mike): middle finger through the 20 mm opening hooks the inside; outer fingers in the notches. Back hook replaced by a preloaded tab plus bead (both ends can't be hooks: they'd need opposite slides to fit). Front coupons replace hook coupons. Not yet printed. |
| 2026-12-24 | E | Mike: the back must hold mechanically too. Bead and preload replaced by a catch over the inside of the back lip (tab underneath kept); fitted by bowing the plate to shorten it. |
| 2026-12-24 | F | Mike: curve the clip roots like the Printables clip (no 90 deg corners) and test flat first. Plate flat and flush (bow removed), S-curve to the back tab; R2 curved roots and rounded crowns on both hooks. |
| 2026-12-24 | G | Curved sprung J hooks tried and rejected by Mike ("Undo"); reverted to Rev F. Script kept only in the session scratchpad. |
| 2026-12-24 | H | Mike (picked the throat edge in SolidCraft): back catch's two 90 deg inside corners become a sideways Y with a round crotch; lip held at two points (catch on top, tab below). |
| 2026-12-24 | I | Mike: front hook's inside corner gets the same round crotch as the back (stops 1 mm above the sole so the plate keeps a real front edge; stem moved back). The 45 deg print-only slants on the upper finger and middle hook removed so both sides match; needs tree supports. |
| 2026-12-24 | J | Mike: the head's edges are radiused and would sit deeper in the round crotches (Rev H/I let the clip shift ~2.5 mm). Throats are now snug slots: flat stop 0.05 mm from each lip edge, R0.8 inside corners; back catch gap 0.15 -> 0.05, overlap 1.2 -> 1.8. PETG. |
| 2026-12-24 | J | Snug flat-stop slots tried; Mike wanted the round curves kept. Reverted. |
| 2026-12-24 | K | Mike: the lips' edges are rounded, so the round crotches sat ~1.4 mm too far in and the clip would be loose. Back crotch moved out to seat the lip's two rounded corners; front gets a concave R2 seat for the ledge's top corner; SNUG 0.1 per end; back catch 2.3 mm past the edge. |
| 2026-12-24 | L | Mike: round the hexagon window corners (crack starters) and their outside edges (snag). R2 plan corners, 0.8 / 0.5 mm rim rounds. |
| 2026-12-24 | L test fit | Printed in PETG. Back catch (5.05, no rib) and all front coupons (4/5/6) loose. Rev L's front hook fits the back lip well. The front is a 2 mm skin with 6.5 mm notches, not a block. Brush wore the front hexagon at once; plate felt floppy. |
| 2026-12-24 | M | Back catch gap 5.2 + 0.4 rib (as the hook that fit); front hook for a 2 mm skin (coupons 1.5/2/2.5); fingers stay 2 mm. Plate 3.0 mm (Mike: stiffer) in one smooth curve, inside face 2.1 mm outward at the apex (Mike; replaced a deeper trough tried first). Fit strain 3.4 % on the new fit_bow model (Rev L 2.8 %); BEND_MAX 3.5 %. |
| 2026-12-24 | M test fit | Printed (PETG). Extremely close. Wobbles when fitted (~2 mm slack in length); minor brush rub on the inside face at the front window's +Y tip (x ~ -12). |
| 2026-12-24 | N | Back Y and tab moved back 2.5 mm (`LEN_ADD`; Mike: 2-2.5). Local bulge 1.5 mm outward at x = -12 (`RUB_X`, `RUB_CLR`), faded to zero before mid-span; inside face there -0.7 (was +0.6), apex still -2.1. Fit strain 3.0 %. |
| 2026-12-24 | N test fit | Printed (PETG). Fits perfectly: snug, no wobble, no brush rub (Mike). |
