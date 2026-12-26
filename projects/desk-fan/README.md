# Desk fan

Project: fans along the back of the desk, blowing across the desk's length to sweep heat from the compute gear, printer and monitors toward the room's door/window exit. **Status: complete (2026-12-17).** Printed, assembled, working; see AGENTS.md for as-built notes.

## Heat sources

Minisforum mini PC, MacBook Pro, Raspberry Pi 5, DGX Spark, Bambu X2D (chamber to 65 C), three ~38 in 4K monitors. Office reaches about 85 F.

## Fans on hand

| Fan | Frame (mm) | Airflow (vendor claim) | Power / connector | Hole pitch |
|---|---|---|---|---|
| Thermalright TL-C14C | 140 x 140 x 25 | 75.8 CFM @ 1500 RPM, 26.4 dB (retailer listing, unverified) | 12 V, 4-pin PWM | TODO measure (caliper) |
| Thermaltake Pure 20 CL-F015-PL20BL-A | 200 x 200 x 30 | 129.6 CFM @ 800 RPM, 28.2 dBA | 12 V, 0.2 A, 3-pin, start 9 V | TODO measure (caliper) |

Counts on hand: one of each.

## Candidate purchase (quiet, native USB power)

| Fan | Frame (mm) | Airflow / noise (Noctua page) | Power | Hole pitch |
|---|---|---|---|---|
| Noctua NF-A20 5V PWM (chosen) | 200 x 200 x 30 (32 with pads) | 86.46 CFM, 18.1 dB(A) @ 800 RPM max | 5 V only (start 4 V, max 5.5 V), 0.13 A typ / 0.17 A max, 0.85 W max, 4-pin PWM | 170 x 170, 154 x 154, 110 x 180 mm (Noctua spec) |

5V model (Noctua spec sheet 25.10.2023): 0% PWM = stopped, 40% = 300 rpm, 60% = 510, 80% = 675, 100% = 800 (all +/-10%); rated 5 V (4.0-5.5 V, starts at 4.0 V), 0.17 A, 0.85 W, 370 g; wires black GND, yellow +5 V, green RPM (open collector, sinks 1-5 mA, 5.5 V max), blue PWM; 4-pole motor; connector A2543-4PIN, cable 200 mm (500 mm with included extension). Ships with a USB Type-A power adaptor cable, OmniJoin adaptor set, NA-EC1 extension, 4x NA-AV3 anti-vibration mounts, fan screws. Locked-rotor and polarity protection built in.
| Noctua NF-A20 PWM (12 V) | 200 x 200 x 30 (32 with pads) | 86.46 CFM, 18.1 dB(A) @ 800 RPM; 59.33 CFM, 10.7 dB(A) with included L.N.A. (550 RPM) | 12 V rated, **starts at 11 V**, max 13.2 V, 0.07 A typ / 0.08 A max, 4-pin PWM | 170 x 170, 154 x 154, 110 x 180 mm (Noctua spec) |

12 V model: 350 RPM at 0% PWM, 310 RPM at 20%, connector A2543-4PIN, cable 200 mm (500 mm with included extension), 4x NA-AV3 + 4x NA-AV4 anti-vibration mounts.

Never run the 5V model at 12 V; it is damaged by typical 12 V sources. The 12 V model will not start on a reduced voltage (start 11 V), so a buck-converter speed pot will not work; use PWM or the L.N.A. for speed.

## Notes

- Airflow figures are free-air vendor numbers; real flow against a duct or shroud is lower.
- TODO: mounting style (clamp, desk-edge, wall), power plan (shared 12 V supply, PWM or voltage control), desk length.

## Design (desk_fan.py)

One assembled model for now (`desk_fan_assembly.stl`), to be split into printable parts later. `fan_reference.stl` is the fan envelope for viewing and clash checks; do not print it.

- Layout: fan between the MacBook (intake side) and the minipc/Pi stack, blowing right to left toward the Spark and the open end of the desk.
- Stack along the airflow: filter ring | mesh | frame with grille | NA-AV3 pads (2 mm) | fan.
- Fan bolted to the frame with 4 screws at the 154 mm pattern, through TPU washers, into captive hex nuts in pockets on the frame's intake face (nuts go in before the ring; no inserts for the fan).
- Grille (8 spokes, 2 rings) sits flush with the frame's intake face so the foam rests on it and cannot be pulled into the blades.
- Filter: washable open-cell foam (10 PPI reticulated, 1/4 in), cut as a 206 mm disc, border squeezed 20% between the ring and the frame by 4 corner standoffs and M3 screws into inserts. Nylon mesh dropped: foam traps through its depth, is washable, and sits softly on the grille.
- Damping: gasket groove on the fan face (foam/silicone strip), NA-AV3 pads at the screws, foot recesses in the base underside.
- Base is a 6 mm plate below the opening (nothing in the airflow path but the grille), with two 80 mm side cheeks beyond the frame holding the stack, tilted 5 degrees up. Two shallow pockets in the plate underside, fore and aft of the stack and between the feet, take lead tape for weight.

## Printed parts (2026-12-16 split)

| Part | File | Material | Notes |
|---|---|---|---|
| Base + cheeks | `base` | PLA to start, ASA if it ever sits in sun | Plate 109.5 x 220 x 8 with tilted groove for ring and frame, ledge under the fan, pod pocket, tape pockets, 4 foot recesses. Print plate-down. |
| Frame | `frame` | same | Print intake face (grille) down. Fan screws pass through with captive M4 nuts on the intake face; M3 inserts on the intake face and in both side edges (the side pockets take glued pins instead). |
| Pins | `pin` | same | Print 6 lying down, 3.0 x 10.3 mm. Frame to cheeks: through the printed cheek hole into the frame pocket. Pocket is 0.4 mm per side loose, so use gel or epoxy, not thin CA. |
| Filter ring | `filter_ring` | same | Print flat, standoffs up. |
| Controller box and lid | `controller_box`, `controller_lid` | same | Box floor-down, lid face-down. Box is glued into the base pocket. |
| TPU gasket | `tpu_gasket` | TPU 85A | One ring, sits in the frame's gasket groove (replaces the foam strip). |
| TPU washers | `tpu_washer` | TPU 85A | Print 4, spacers between frame and fan at the screws (replace the NA-AV3 pads). |
| TPU fan strip | `tpu_fan_strip` | TPU 85A | One strip on the base ledge; the fan's bottom edge rests on it. |
| TPU feet | `tpu_foot` | TPU 85A | Print 4, pressed into the underside recesses (replace the cabinet bumpers). |

Views (never printed): `desk_fan_assembly` (separate bodies in place), `desk_fan_exploded`, `fan_reference`, `controller_review`.

Assembly order: glue the pod box into its pocket; insert the heat-set inserts; screw the ring and foam to the frame; set the TPU gasket and strip; drop the ring and frame into the groove between the cheeks; a glued `pin` through each cheek hole into the frame's side pocket (no inserts there); fan on the TPU washers and the strip with M4 screws.

## Open measurements

- Confirm with calipers on the real fan: round opening (`FAN_OPEN_D` = 192 from Noctua's CAD) and hole diameter (CAD says 4.3 mm, M4 clearance, at the 154 pitch).
- Foam thickness (`FOAM_T`), gasket strip cross-section (`GASKET_W`, `GASKET_D`), foot diameter (`FOOT_D`).
- Which side of the fan is the intake (check the airflow arrows on the frame) and how the NA-AV3 pads seat at the screws.
- Lead tape width and thickness (`LEAD_L`, `LEAD_W`, `LEAD_D`); how much weight the stand needs is found by test, not calculated.
- Gap between the MacBook and the minipc along the desk (base length `BASE_L`).

## Revision log

- 2026-12-07: first model, assembled; not yet printed.
- 2026-12-07: controller box and lid added to the assembly on the +Y cheek (bottom face on the cheek, lid outward, BME280 wall facing the intake). Ear screw holes are filled by the fused cheek; add insert pockets in the cheek when the model is split.
- 2026-12-07: filter changed from clamped nylon mesh (tongue and groove) to a foam disc held by corner standoffs.
- 2026-12-16: controller redone as a compact pod (now 40 x 44.4 x 23 mm, one pot) fused to the +Y cheek, ears removed; XIAO USB-C port clamped between a floor pad and a lid rib. No clashes with pot, XIAO or sensor. Antenna space and firmware not done.
- 2026-12-16: aesthetic pass: frame and ring corners R10 (concentric with the clamp screws, inset now 10), base corners R16, cheeks 70 mm tall with the rear top corner eased R28, pod corners R5. No airflow dimension changed.
- 2026-12-16: controller pod moved from the +Y cheek to the plate's front +Y corner (ahead of the ring, 3.95 mm clear). Pod relaid out: sensor faces forward, XIAO rotated 90 deg so USB-C faces the outer side, pot knob on top. Plate now 109.5 mm long (front grown to carry the pod, rear trimmed to 38 mm).
- 2026-12-16: BME280 now held by two glued pegs through its mounting holes (3 mm holes, 10.37 mm apart along the long side) against the front wall's inner face, with a window over the chip; replaces the snug pocket. TODO measure: hole-to-edge distance (2.5 assumed) and the chip size for the window (8 mm assumed).
- 2026-12-16: split into printable parts (base+cheeks, frame, ring, pod box and lid) plus TPU gasket, washers, fan strip and feet. Plate 6 to 8 mm (min 3.4 mm under the groove). Cheeks stand a 0.3 mm slide fit from the frame; frame is held by 2 M3 per side. Fan now rests on a TPU strip on a ledge instead of hanging from the screws; plate feet reduced to 4 corner feet. No overlaps between parts (checked pairwise). Nothing printed yet.
- 2026-12-16: fan screws changed from M4 heat-set inserts to through-holes with captive hex nut pockets on the intake face (stronger, fan swaps do not load the plastic). Screw size is still the M4 placeholder.
- 2026-12-16: XIAO retention: added side lips and two far-end stop blocks to the cradle (before, only rails and the USB-C lid rib held it, with nothing stopping it being pushed back by a plug). Stops sit at the board's corners so the pot wires keep the middle clear. TODO: check the U.FL connector and shield can do not touch the lid rib or stops on the real board.
- 2026-12-16: XIAO cradle reworked: the long-edge rails and side lips were covering the castellated pads (no soldering access), so they are gone. Now two short end supports under the middle of the board (2 mm clear at each edge) plus a full-width backstop past the far end. Hot glue over the board after wiring and testing.
- 2026-12-16: pod widened 36 to 40 mm so the corner posts leave 3 mm beside each XIAO long edge (they were touching the board edge over the last 6 mm at the USB end, blocking pads). Plate now 113.4 mm long; pod still 4.1 mm clear of the ring; no overlaps.
- 2026-12-16: fan dimensions taken from Noctua's spec sheet and public CAD: opening 190 to 192 mm, holes 4.3 mm at 154 pitch (M4 through-bolt confirmed), tach pull-up 10 k to 2.2 k (spec wants 1-5 mA), firmware minimum speed 20% to 40% (lowest point in the spec table). CAD and PDF stay in Downloads, not in the repo.
- 2026-12-16: OCR of the spec sheet (page 5) confirmed: PWM input high 3.3-6 V, low 0-0.4 V, 18-30 kHz, duty range 20-100%; tach 2 pulses/rev, sink 1-5 mA, 5.5 V max; hole spacing 154 +/- 0.7, holes 8 x 4.30 mm. Direct 3.3 V PWM drive is therefore within the fan's own spec.
- 2026-12-07: base block (30 mm, stack sunk 24 mm) blocked the lower airflow; replaced with a 6 mm plate, side cheeks and lead tape pockets. Airflow tube check: only the grille is inside the opening's path.

## Electronics

Controller (revised 2026-12-16): one 10k panel pot (target temperature) plus the BME280, soldered direct to the XIAO; the KY-040 encoder is dropped (never bought). Wi-Fi is optional: the fan runs from the pot and sensor alone. Original plan was: Seeed XIAO ESP32-S3 (on hand) running `firmware/desk_fan/desk_fan.ino` (Arduino-ESP32 core 3.x, untested on hardware). KY-040 encoder for speed and an auto-mode toggle; BME280 module for temperature-based speed (keep it on a short lead away from the XIAO to avoid self-heating; check chip ID 0x60, 0x58 means a BMP280 was sent); PWM at 25 kHz straight to the fan's PWM wire (Noctua fans take 3.3 V logic; no transistor); tach read back over serial. Powered from the same USB-C 5 V as the fan.

TODO measure for the enclosure: XIAO ESP32-S3 board (about 21 x 17.8 mm per the maker, verify), encoder board and knob, USB-C port position.

`controller_box.py`: box and lid. BME280 sits in a pocket in the -X end wall with its face flush outside and a window behind it to the wire bay; the XIAO bay with the USB-C cutout is at the far +X end so its heat stays away from the sensor. Encoder shaft goes through the lid. Four corner M3 insert bosses for the lid; two mounting ears on the -Y side (M3) to attach to the stand's cheek, not yet matched on the stand. All board dimensions are TODO measure placeholders.

### Measured 2026-12-16 (calipers)

- Pot (16 mm class, marked WL): can 16.39 mm dia, 15 mm tall; bushing 6.84 mm across threads; shaft 5.8 mm; knob 12 x 15 mm (which is diameter still to confirm). Bushing length and lug height TODO measure. One pot on hand.
- XIAO ESP32-S3: 22 x 18 mm, board 1.25 mm, USB-C top 4.5 mm above the board bottom. BME280 board: 15.5 x 12.5 x 1.6 mm, two mounting holes 2.9 mm dia, 10.37 mm centre to centre. Flat Wi-Fi antenna on a U.FL lead: size TODO measure.

Passives (from the parts kit): 330 ohm in series on the PWM wire, 2.2 k tach pull-up to 3V3, 0.1 uF on the pot wiper, 100-470 uF plus 0.1 uF across the fan's 5 V. Wiring diagram: `wiring.html` (draft from the firmware pin map; firmware rewritten for the pot, PlatformIO project in `firmware/desk_fan`, uncompiled and untested on hardware).

## Hardware list (lengths worked out from the CAD stack-ups)

| Qty | Item | Where | Length reasoning |
|---:|---|---|---|
| 4 | M4 screw | fan to frame | fan 30 + washer 2 + frame 10 + nut 3.2 = 45.2, so M4 x 50 (Noctua's own screws fit if long enough). Printed holes are 4.3 mm |
| 4 | M4 hex nut | frame nut pockets | 7 mm across flats, 3.2 mm thick |
| 4 | M3 screw | ring to frame | ring 3 + foam gap 5.1 + 4 mm into the insert = 12, so M3 x 12 |
| 4 | M3 screw | pod lid | lid 3 + 5 mm insert, so M3 x 8 (x 6 is the shortest that still grips) |
| 8 | M3 heat-set insert | 4 frame (ring), 4 box corners (lid) | 4.0 mm hole, 5 mm deep |
| 4 | glued pins (printed) | frame to cheeks | `pin`; the frame's 4 side pockets are not used for inserts |
| 1 | 10 k linear panel pot + nut | lid | bushing length over the lid still TODO measure |
| 1 | BME280, XIAO ESP32-S3 | pod | hot glue over the XIAO |
| | gel superglue, solder, wire, heat-shrink, the passives above | | |

Heat-set inserts are the slowest step: 8 is the count to beat; options for fewer are in `.agents/skills/part-creation/references/joinery.md`.

## Shopping list (Amazon)

Buy: Noctua NF-A20 5V PWM; FOAMMART 10 PPI reticulated foam, 1/4 in; golf lead tape, 1/2 in x 60 in, 2 g per inch (adhesive; cut to fit the underside pockets); HANGLIFE heat-set insert kit (M3); M4 hex nuts and M4 screws for the fan; GY-BME280 module (3.3 V); M3/M4 socket-head screws; 

Have: XIAO ESP32-S3, USB-C cable and charger.

Dropped: foam gasket tape and cabinet bumpers (replaced by printed TPU parts), nylon mesh, DS18B20 probe, ESP32-C3 SuperMini, USB PD/boost fan controllers, grip tape.

Nothing is bought yet. Every dimension tied to a part not in hand is a placeholder (see the TODO measure markers in `desk_fan.py` and `controller_box.py`); do not print until the real values are in.
- 2026-12-17: fan lead slot added to the pod: 12 mm wide (`FAN_SLOT_W`, TODO measure the plug), open to the top in the +X wall (fan side), bottom 3 mm above the floor, so the fan is wired and tested outside, then the plug drops in and the lid closes it. Firmware now serves a web page and JSON API over Wi-Fi (`http://desk-fan.local/`; `GET /api/status`, `GET /api/history`, `POST /api/control`). The knob and the network share one target and the last to act wins; Wi-Fi login is entered once on the fan's own setup network, never in the code. Compiles; untested on hardware.

- 2026-12-17: everything is already printed, so the four frame-to-cheek side screws are replaced by glued `pin`s that fit the printed holes (cheek hole modelled 3.65 but printed 3.34 mm, frame pocket 4.0 x 5.0 mm); no inserts for those. Inserts left: 4 (ring) plus 4 (pod lid). Joinery options: `.agents/skills/part-creation/references/joinery.md`.

- 2026-12-17: the pot sets the fan speed directly (off at the bottom, then 20 to 100%); a web or API call takes over until the knob is turned again. Auto (temperature) mode is chosen from the web page or API, target default 78 F. Firmware scans I2C at boot and tries the BME280 at 0x76 and 0x77 (first bench reading was nan F).
