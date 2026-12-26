# Desk fan handoff

**Goal:** fan on the desk's back edge blowing across it, with a pot for speed and optional Wi-Fi.

**Status: COMPLETE (2026-12-17).** Everything printed, assembled and working. Mike reports it all works; superglue was used generously.

**Decisions**
- Noctua NF-A20 5V PWM, foam filter, fan on a plate with side cheeks (README has dimensions and the parts table).
- Controller pod (own print, glued into a pocket): XIAO ESP32-S3 + BME280 + one 10k panel pot. No transistor on PWM; passives per `wiring.html`. Fan lead drops into a 12 mm slot open at the top of the +X wall, so the fan is wired and tested outside the box.
- Pot sets fan speed directly (off at the bottom, then 20 to 100%). Auto (temperature) mode, target and speed are also on the web page and API; turning the pot takes control back.
- Wi-Fi login lives in `firmware/desk_fan/src/secrets.h` (git-ignored; template `secrets.h.example`) or is entered on the `DeskFan-Setup` network; stored in NVS. Page at `http://desk-fan.local/`; API `GET /api/status`, `GET /api/history`, `POST /api/control`. No authentication (trusted LAN only).
- Joinery: 4 glued 3.0 mm pins (`pin`) join frame and cheeks; 8 M3 heat-set inserts (ring 4, lid 4); fan through-bolts into captive nuts. Options: `.agents/skills/part-creation/references/joinery.md`.

**As built / lessons**
- Printed holes came out tighter than modelled (cheek hole 3.34 mm vs 3.65 modelled); pin resized to 3.0 mm.
- Fan screws: Mike used M3 in place of M4 (no M4 long enough on hand); the M4 holes and nut pockets are loose for M3. Needed about M4 x 50 (fan 30 + washer 2 + frame 10 + nut 3.2).
- Twelve inserts was too many; the hardware list (with lengths) now sits in the README and should come before printing (rule added to the part-creation skill).
- Print findings are in `.agents/skills/slicing/references/burns.md`: lead-tape pockets bridged along their length (delete them or set bridge direction), and stringing across small pockets in the frame.
- Firmware: BME280 now found on D4/D5 (swapped pins tried automatically) or addresses 0x76/0x77; Wi-Fi failure prints why and lists visible networks.

**Not confirmed (optional follow-ups)**
- Tach rpm vs percent, API from a script, and how low the fan holds at 20% (`MIN_RUN_PCT`, `MULT_FLOOR_PCT` in `main.cpp`).
- Still-open TODO measure values (pot bushing, fan plug width for the slot) if the box is reprinted.
- Uncommitted: all of the above is in the working tree; nothing was committed.
