# AGENTS.md: dyson-rug-clip

**Goal:** a clip for a household Dyson Gen5detect Absolute floor head so Ruggable washable rugs stop getting
sucked into the roller. Script: `rug_clip.py` (build + verify).

**Decisions**
- Own design. Rev A/B (strap under the sole with sprung jaws, Printables 566511 idea) dropped for the low-profile
  layout Mike showed (photos of a Gen5detect clip and an Etsy V15 clip; no files, nothing copied).
- Rev D front: outer fingers in the notches (outside, flush; locate side to side at 45 mm), middle finger
  through the 20 mm opening hooks the inside ledge (crush ribs). The ledge can't be measured, so three front
  coupons (4/5/6 mm).
- Mike wants curves, not 90 deg corners, at the hooks (strength, snug fit with play), referencing the V10
  clip's back curve. Rev G's reading (whole hooks as curled J's with angled arms) was wrong: he said undo.
  What he meant: the back catch's inside (throat) corners -> a sideways Y with a round crotch (Rev H).
  Rev J (flat-stop slots) was wrong: Mike wants the round curves. Rev K keeps them and moves them out so the
  lips' rounded corners (LIP_EDGE_R, assumed 1 mm) seat on them, plus SNUG 0.1 per end. Mike prints PETG.
- Mike can click faces/edges in SolidCraft and say "this"; read the selection with inspect_design. The
  exported STEP is in print orientation (on its side): print (x, y, z) = design (x + ~0.35, -z + c, y + 22.4). The plate is flat for the first test
  (Mike thought the bow went the wrong way); revisit a curve after the test print.
- Rev E back: tab outside + catch (1.2 mm) over the inside of the back lip. Mike insists both ends hold
  mechanically (Rev D's spring-only back was wrong). Fitting works by bowing the plate, which shortens it;
  verify() checks the bow (< FIT_BOW_MAX) and bending strain.
- Printed on its side: layer lines along the travel direction. Mike wants both sides to match, so no 45 deg
  print-only slants (removed in Rev I); tree supports under the upper finger and the middle hook instead.
- Mike wants every corner radiused, windows included (crack starters), and floor-side edges rounded (snag).
- Mike: front and back hooks are judged by what fits; Rev L's front hook fit the back lip, so Rev M copied it.
  Plate should be stiff (Rev L 2 mm felt floppy; Mike chose 3 mm) and bow gently outward: one smooth curve,
  inside face 2.1 mm out at the apex (a deep 8 mm trough was proposed first; Mike wanted the gentle curve).
- Mike likes HTML artifact viewers: the page (link in README) has the 3D view, a to-scale section and a
  ledge-depth what-if. Its data comes from the session scratchpad export script; regenerate on changes.

**Status (2026-12-24):** Rev M printed (PETG): extremely close; wobbled (~2 mm short) and the brush rubbed lightly at the front window's +Y tip. Rev N: 2.5 mm longer at the back (LEN_ADD), local 1.5 mm outward bulge at x = -12 (RUB_X); apex unchanged (inside face 2.1 mm out). 
**Rev N printed and fits perfectly** (snug, no rub; Mike, 2026-12-24).

**Stress analysis (2026-12-27, first look, loads proposed, not confirmed):** `make stress P=dyson-rug-clip`, page `analysis/index.html`.
Mike: in use it sees the head riding on it, rug edges snagging it, and frequent fitting; the front holds only by the crush-rib
preload (modelled fixed: optimistic). With a 3 kg ride plus 2 kg drag, the weak spot is the middle hook's side corners where its stem
meets the plate (the whole 45 mm plate feeds through the 19.6 mm hook): SF about 1.6-1.8 against 2, about 1.4 at half bonding;
no setting helps (the 3 mm plate is solid walls already), so a fix is geometry there (round the corner where the hook sides meet the
plate, or widen the hook). Snags: 7-8x. Fitting: hand calc 3.0 % strain vs PETG 3.5 % single-use; taken off often, so expect whitening
there first over time. Orientation: on its side is as strong as any direction with good bonding. Mesh 1.0 mm (needs <= T/3).
Sweep surprise: 3 kg pulling one finger tip toward the floor gives 0.36, failing at the same middle-hook side corner (layers pulled apart), not in the finger: don't pry it off by the fingers.

- Front skin ~2 mm by eye: coupons 1.5/2.0/2.5 settle it.
- Fitting a 3 mm plate: 3.4 % strain (Rev L 2.8 % on the same model) and much more force. If it won't go on or
  whitens, go 2.5 mm (2.9 %).
- The windows leave only 5 mm side rails and a 4 mm bar mid-span: they, not T, set the stiffness there.
- Curve floor face 5.1 mm below the sole: may drag on the rug.
- LIP_EDGE_R (1 mm) is a guess; if the clip is loose or won't seat, that is the number to change.
- 45 mm notch span measured as "basically"; the snug width (44.8) may need +-0.2.

**Plate:** `make_3mf.py` -> build/rug_clip_petg.3mf (PETG, tree supports build plate only, 5 mm brim).

**Next:** done unless it wears or loosens in use. Save Mike's Studio project as `dyson_clip.bambu.3mf` (record the print settings in the README) and commit when asked. Artifact page still shows Rev L.
