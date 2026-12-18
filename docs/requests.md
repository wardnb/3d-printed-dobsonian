# Open items log (was: requests from the local session to the cloud session)

Until 2026-12-12 the local session wrote requests here for a cloud session that owned the model code. Nick
dropped the split on 2026-12-12: the local session on beast now edits the model and regenerates
`goto-rebuild/out/`; the cloud session (found again the same day) must not. This file stays as the log of open
items. Newest first. Mark a line `[done <date>]` when it lands; keep done items until the next tidy.

## 2026-12-12 — open items

- 2026-12-18: **check loop, second pass** (Nick: "Loop some more and find things to improve"). (1) The mirror sat 0.9 in higher above its frame than needed (a leftover from matching the OLD box): pivot balls now sit in the arm bars, pivot posts and their screws deleted; cell frame term 0.094 -> 0.056 mm, edge posts 0.021 -> 0.010, whole budget 0.33 -> 0.26 straight sum; box 0.9 in shorter. The full check then found the pad screw heads had no room over the bars: now flush flat heads. Second run ALL PASS. NOT yet confirmed by Nick. (2) Push screw: no catalogue 1/4-20 swivel pad under 1/2 in has a published rating; McMaster 91925A115 chosen, bench-load one to 210 lb; board holes 0.375. (3) Wind, by hand: 10 mph on the shroud is about 31 in-lb about the altitude axis, which is the lightest eyepiece's bias plus friction (19 + 12), so a gust can cross the alt backlash (about 32 arcsec) with a light eyepiece; not in any script. (4) Checked by hand and fine: pivot ball in its 6061 seat 14 ksi (24 at 3 g), az rollers 92 MPa, tipping 3x against a 5 lb push at the eyepiece.
- 2026-12-17: **push plates** (Nick: "Can we just mitigate the collimation screws in birch?" ... "do it"): three 1/4 x 2 x 2.75 steel plates under the mirror board carry the push-screw threads and the bolt springs; brass inserts and bench test B (job X2, sheet 16) removed; full check ALL PASS after one fault (cell and box models had the board top 0.0075 in apart). Found on the way: a ball-point push screw is ~3x over the contact limit at the working preload, so the buy list now asks for swivel flat-pad screws. OPEN: find a catalogue swivel-pad 1/4-20 screw rated over 210 lb and check its length; plate thread and tip stiffness are assumed.
- 2026-12-18: **corner-block cups cut flat** (Nick: "Yes"): `joint_machining.py` cuts both leaning cups of a corner block as a 3D tool path with the block flat in the vise; the four corner wedge fixtures and the cups' relief holes are gone (flat floor 0.22 above the apex). Two missing taps (#6-32, 1/4-28) added to the buy list. Looked at, not done: roller on its shoulder bolt beside a plain block (no 1.19 in slot; needs a check of the off-centre load on the wall); more balance bias against wind (wait for the weighed tube).
- 2026-12-17: **whole check loop** (Nick: "loop through the testing simulations and evaluations until you're getting perfect results"): `check_all.py` + `check_limits.py` -> `docs/check_report.md`. Fixed on the way: missing relief hole in two corner blocks, a NaN in the cage-on-truss study, box drift that changed with the mesh, tight holes (corner block 0.281, az flange 0.213), joint stiffness overstated, "halves at 45 deg" wrong. Two bench tests (X1, X2) are in the shop guide. **Waiting on Nick: height of the rotary chuck's centre above the table, so the pole plug program can be written; test A needs two plugs.**
- 2026-12-17: **machining review done** (`docs/machining.md`; step 1 of 3 of simulating the whole build). Solid-rod cage diagonals and side
  struts drawn the same day (Nick: "Sure"; no lathe, has a drill press and the rotary). To buy: 6061 1/2 round 72", 3/4 round 24",
  5/8 x 2 flat 12". Step 2 done the same day: `docs/build_plan.md` (order of work, `build_plan.py`) and `docs/tolerances.md` (`tolerance_study.py`). Waiting on Nick: mirror focal length to 0.1 in (model now f/3.95 = 63.2 in, "or so"), birch thickness, corrector focal plane. Step 3 done the same day: phone shop guide (link in CLAUDE.md) and 13 printed guides (`goto-rebuild/out/shop_guides/`), none printed or tried yet
- DONE 2026-12-13 (Nick: "Ok do it"): **balance re-solved from the solids** (`balance.py`). The lumped list in
  `dob_model.py` was 18.6 lb short (focuser, socket blocks, gib clamps, collars, baffle, hub, cable, shroud, heavier
  cell): tube 92.9 lb, was 137 in-lb top-heavy. Axis moved 0.66" toward the sky (mirror face 13.12" below it),
  solved for +15 in-lb with the lightest eyepiece. Everything downstream re-run: rocker 16.5" tall, alt gearbox
  margin 3.4× with the heaviest eyepiece, brake margin 1.4×, D joint 3 g bolt load 187 lb, audits and sweeps OK.
  **Before drilling the box: weigh the box with mirror, one D, and the eyepiece loads, then re-run.**
- DONE 2026-12-13 (Nick: "Let's address this", the four things no check covered): **(1) fasteners that are only
  holes:** `reach_check.py` now finds every fastener-size hole from the solids, tests a driver on each empty one and
  stands a head on it for the sweep; **(2) cables** are solids (`cables.py`) with a designed altitude crossing (two
  2" posts, free span on the axis) and are swept, slack included; **(3) order:** `build_order.py` stages, reach is
  tested at the stage a fastener goes in, and `motion_sweep.py` slides the five setup moves; **(4) every altitude:**
  knobs and levers are checked at 15–90°. Faults these found, all fixed in the model: gib retainer screws under their
  captive knob (moved 0.56" up; socket Op2 G-code, plate DXF and drawing sheet regenerated); finder cradle's
  lower-ring holes on the pair block's stud and dowel holes (cradle to 153°); az brake pad caught the belt when the
  rocker was lifted off (pad band above the belt now, az drive 0.2" lower); D-to-box bolt heads proud beside the
  lateral tabs (counterbored); alt lever grip 0.8" from the D's web at the zenith (grip bar outboard); az handle
  along the wall (re-clocked 26° out). Flush flat heads are now REQUIRED at the arm-plate standoffs, the 270° node
  block and the cradle's ring screws; roller-block cross bolts are tapped into the inboard cheek.
  The setup-move check also found that **a pole pair could not slide into its two cups**; fixed the same day
  (Nick: "Yes"): leaning relief hole beside each apex hole, gib travel 0.47", retainer plate on a 1/2" spacer
  (the gib had nowhere to back out to). `pole_insertion.py` is the check; detail at the top of `docs/joints.md`.
  Still open: FTF2015 measurements; electronics sizes; six small-part drawings; balance re-solve; countersink notes
  on the DXFs; the primary's push knobs sit 0.1" from the bolt spring stacks (two-finger grip only: look at it on
  the bench); what `docs/joints.md` lists under "Not checked by anything".
- DONE 2026-12-13 (Nick: "let's knock out the rest of this"): brake and clutch **detail plates as DXFs**
  (`out/drive/`: rockers, alt base plate, cam cheeks, az cam disc and handle; in the cut plan, they fit the bought
  discs); brake adjustment moved to slots under the shoe, return spring added; **parking bushing position** checked
  against the D's holes (0.4" of wood to the rim dowel); **electronics cover** and PD adapter drawn;
  **`reach_check.py`** (tool and hand access) and its three fixes (pair knobs dropped 2-3/4", access holes in the hub
  for the clocking screws, brake adjuster); motion sweep also run with the **levers thrown**; audit's fastener rule
  replaced by a **reviewed list**, whose review found the az roller bolt heads in the floor (fixed);
  **`soft_parts.py`**: cable schedule and shroud pattern; field setup order in `docs/joints.md`.
- Still open: FTF2015 measurements (Nick, today); real sizes of the bought electronics; drawings for six small
  blocks (see the register); balance re-solve after weighing (cell +2 lb low, baffle +0.3 lb high); SiTech motor
  cable length (the route needs ~61").
- DONE 2026-12-12 (Nick: "Let's tackle these open items"), all in the model, audit and sweep passing:
  **pair-block stud** screws into a 1/4-20 Helicoil in the ring; **pivot post** = 3/8" precision shaft in a plate under
  the hub; **levelling feet** on 3/8-16 studs; **case pins** 1/4"; **baffle** moved to `upper_cage.baffle()` at r 8.38
  on eight clips with vane slots; **clutch levers, brakes, parking lock, home switch** drawn on both axes (`drive.py`,
  numbers in predictions R11/R11a); **electronics panel** on the plain wall; **battery** on a shelf on the plain wall
  (it does not fit on the floor); **`motion_sweep.py`** (altitude 15–90°, azimuth 360°).
- Still open after that: FTF2015 knob and base measurements; cables; shroud; electronics cover and wiring; brake and
  clutch detail parts and their DXFs; the parking bushing hole in the D; tool reach / assembly order (no script);
  the audit's fastener rule. The baffle adds ~0.3 lb at the top end: include it when the balance is re-solved.
- DONE 2026-12-12 (Nick: "Yes"): **cell frame stiffened in `cell.py`** — 1/2 × 3/4" 6061 bars on edge on top of the
  three arms (r 1.7–7.9) and a mitred brace from each 210/330 arm to the foot of its load post, epoxy + 16 × #10-32
  FHCS from below; pivot posts 0.90" long, standing on the bars, held by a 1/4-20 FHCS from below. FE 0.094 mm
  (was 0.31). Stock plate kept. To buy: 36" of 1/2 × 3/4 bar, the screws, epoxy (in the cut plan).
- DONE 2026-12-12: **ground ring doubled in `rocker.py`** — three segments glued UNDER the ring between the arms
  (no height change; arms/hub now drawn at the real 18 mm), upper thirds re-clocked so their joints are at mid-span.
  FE lean 0.5–0.8′, swing 0.9–1.5′ (was 3.6′ / 6.8′). The segments nest in the spare corners of the bearing 3 and 4
  blanks: no extra birch.
- DONE 2026-12-12: **attachment audit** (`assembly_audit.py`) and **joint register** (`docs/joints.md`). The audit
  passes: 286 solids all attached, no unexplained clash. Still open from it (see the register's NOT DESIGNED
  list): electronics box mount and layout; cam levers, brakes, parking lock; baffle and shroud fixing; focuser
  base screws and whether the FTF2015 knobs clear the board rails (measure); what the pair-block stud threads
  into; cables; pivot stud fixing; feet. Not yet scripted: tool reach / assembly order, and motion sweeps with
  the finder, focuser and cables.
- **Balance not re-solved for the heavier cell.** `cell.report()` now gives 6.95 lb; `dob_model.py` still solves the
  balance with `cell_lb=4.9`. Left alone: +2 lb at 15.9" below the axis is ~33 in-lb tail-heavy, or the axis moves
  ~0.3" toward the mirror if re-solved, which moves the D-bearing holes on the box. Re-solve once, after the real
  parts are weighed, before drilling the box for the D bearings.
- Focuser board (`focuser_board_fe.py`): 0.05 mm as drawn, acceptable; 3/8" would give 0.015. No action unless the
  budget gets tight.
- Audit finished 2026-12-12: cage + truss combined 0.080 mm (`cage_truss_fe.py`), rocker walls fine
  (`rocker_wall_fe.py`), drive arms / floor / D rim sideways small by hand. Only the socket-block joints still rest
  on an assumed stiffness (bench test). Rule added to CLAUDE.md: no part is cut without a model behind its stiffness.
- Tube sideways location: only the roller-block tabs (0.05" gaps), so up to ~25′ of yaw play between tabs. Consider
  making one D the datum (closer tab gap on one side) when the roller blocks are next touched.
- Carried over from the cloud session's list (2026-11-11), status unknown: the Zoro/McMaster tooling order (Sowa
  101022 × 2, taps, drills, reamers, dowels, cutting fluid); carbon tube OD and the other five tube ends; az
  encoder disc thickness, boss and hub bore.
- AltMill (not the scope, but it gates all the cutting): SuperLongBoard failed at an E-stop (5 V regulator
  inductor), the gControl PC died later the same day. New board and power supply on the way (Nick, 2026-12-12).
  Before powering the new board: check the E-stop and accessory wiring for a short; put a USB isolator between
  the new MeLE and the controller.

## 2026-12-11 — secondary holder: three knobs in radial vees, sprung centre bolt (Nick: "do it")

**[done 2026-12-12]** In the model, CLAUDE.md, predictions (C16, C17), BUY and `out/secondary_holder/` (vee-plate DXF,
`joint_section.png`, `joint_study.json`). As built in the model it differs from the text below: push screws 1/4-28 at
r 1.05, 0/120/240° (not 90/210/330), running the full height of the hub wall with 3/4" knobs on top; hub bore 1.5";
body top lowered to y 2.22; hanging weight 1.86 lb, so the window is 27–45 lb, ±0.44 turn, back off 5/8 turn,
1/16 turn = 0.9 mm at focus. The study moved to `goto-rebuild/holder_joint_study.py`. Original request: change the hub-to-holder joint in `secondary_holder.py` / `upper_cage.py` (quad hub) and carry
it into the Secondary holder row of CLAUDE.md, the design doc, `docs/predictions.md`, `BUY`, the DXFs and the
drawings. Same idea as the primary request below: nothing to lock during normal collimation.
Study: `local/secondary_preload.py` → `local/secondary_preload.json` (pure python; masses and CG were read from
`secondary_holder.build()` on 2026-12-11: mirror 0.77 lb, carrier 0.27, body 0.85, + 0.10 ASSUMED for heater and
hardware = 1.99 lb hanging, CG 1.74" below the joint and 0.51" off the axis).

What changes:

1. **The 1/4-20 centre retainer becomes the only pull**, on **3 × DIN 2093 14 × 7.2 × 0.5 disc springs in
   series** (l0 0.90 mm; dimensions from memory of the DIN table, check the sheet) with a spherical washer pair so
   it does not bind as the holder tilts. **The three #10-32 pull screws and their arc slots in the hub go away.**
2. **Three push screws with 1/4" hardened ball ends, each in a radial 90° vee with FLAT hardened flanks** (three
   vees at 120° = Kelvin clamp: the holder is located sideways and in rotation without friction, and returns to
   the same place after removal). A 1/4" ball does not fit a #10-32 screw: use 1/4-28 or 1/4-32 screws at
   r ~1.05 (check the edge distance in the 2.6" hub) or a pressed ball on a #10 cup point. Knobs on top.
3. **Clocking moves to a set-once vee plate**: a hardened (O1) or insert-carrying plate with the three vees,
   bolted to the body top through ±4° arc slots; set at first collimation, then locked.
4. **Pocket the body** (0.85 lb solid as drawn): halving it drops the preload floor from 32 to 27 lb.

| Quantity | Value | Note |
| --- | --- | --- |
| Preload floor | 32 lb (27 with the body pocketed) | no ball below 25 % of its share at 3 g at any altitude; sideways/normal < 0.5 in the vee |
| Preload ceiling | 50 lb | Hertz ≤ 350 ksi on a 1/4" ball against a flat flank |
| Fine range, one screw, centre bolt untouched | ±0.53 turn = ±6 mm at focus (±0.69 turn pocketed) | one screw moves the centre by a third |
| Snugging rule | centre bolt until the stack is flat, back off 1/2 turn | 0.54 turn = mid-window |
| Knob torque | ~0.5 in-lb | ~15 lb per screw |
| Sensitivity, 1/16 turn | #10-32 or 1/4-32 0.75 mm at focus; 1/4-28 0.86; M5 × 0.5 0.47 | 2 × tilt × L 12.5" |
| Joint tilt term, horizon → zenith | ~0.035 mm at focus | set by the screws in the hub plate, 5e4 lb/in ASSUMED; the as-drawn joint has the same screws, and `cage_fe` treats the joint as rigid, so this is a new predictions row either way |

**Rejected by the numbers:** dowel-pin vees (3/16" ball on 1/8" pins 639 ksi, 1/4" ball on 3/16" pins 516 ksi at
the top of the spring window) and a 3/16" ball on flat flanks (no usable window under 350 ksi). A 5/16" ball on
flat flanks would allow the full 32–71 lb window (±1.35 turn) if there is room for it.
Bench check: one ball/vee pair under 50 lb in the arbor press or with a hanging weight, look for a brinell mark.

## 2026-12-11 — telescope computer bought

**[done 2026-12-12]** Added to `BUY` and `docs/drive_bringup.md` §1. Nick ordered 2026-12-11 (Amazon): two **MeLE SE Grade
Quieter 4C, N100, 16 GB / 512 GB SSD** (ASIN B0HFHW3TBQ, $352.99 each when checked), fanless, 131 × 81 × 18.3 mm,
203 g. One is the telescope's mini PC (SiTechExe / ASCOM / plate solving, in the electronics box on the rocker); the
other is for the CNC (gSender, with a 24" Edgequora touch monitor), so the two are interchangeable spares.
Power per the MeLE listings: USB-C PD 3.0 input, 12–20 V, 24–36 W minimum, ~7 W typical, so on the scope's 12 V
bus it needs a **12 V-input USB-C PD adapter (≥ 36 W), still to buy**; a bare 12 V lead will not work. Ports: 2 ×
USB-A 3.2, 1 × USB 2.0, GbE, Wi-Fi 5, 2 × HDMI. To check on arrival: Windows 11 Pro installed and activated (the
SE Grade listing did not say so; SiTechExe needs Windows), and cold start below 0 °C.

## 2026-12-11 — collimation: disc-spring preload, push screw as the adjuster (Nick: "model it and incorporate it into the plan")

**[done 2026-12-12]** In `cell.py`, CLAUDE.md, predictions (C14, C15, C18), BUY and `out/cell/`. Differences from the
text below: push screws at r 7.7" (outboard of the bolts on the same arms) on hardened rest buttons flush in the frame
underside, so 1/16 turn = 0.43 mm, the horizon unloads 9.0 lb and the tilt term is 0.018 mm (0.009 rigid); the bolt
keeps its STEEL insert in the frame (it is no longer the adjuster, so bronze there buys nothing); brass flanged insert
in the board for the push screw; 1.5" knobs (2" fouls the bolt's disc springs). The study moved to
`goto-rebuild/cell_joint_study.py` and now also estimates the frame's bending: ~0.15 mm at focus, unverified, the new
top open item for the cell. Original request: change the cell's collimation joint in `cell.py` and carry it into the Mirror cell row of
CLAUDE.md, the design doc, `docs/predictions.md`, `BUY` and the drawings. Nick wants the adjustment to feel smooth
without giving up stiffness; he agreed to this on 2026-12-11 on condition that reliability and accuracy hold.
Study: `local/collimation_preload.py` → `local/collimation_preload.json` (pure python, reads only
`out/cell/fit_report.json`; move it into `goto-rebuild/` if you want it with the other studies).

What changes (the layout stays push-pull at r 6.5, 90/210/330°, no coil springs):

1. **Disc-spring stack under each 5/16-24 bolt head: 2 × DIN 2093 18 × 8.2 × 0.8 in series** (l0 1.30 mm; the
   dimensions are from memory of the DIN table, check the supplier's sheet), on a hardened washer over the
   bushing flange. The bolt is snugged once and left; the 1/4-20 push screw, which carries the weight and is
   always loaded one way, becomes the adjuster.
2. **Push screws ball-tipped, bearing on hardened steel pads let into the frame underside** (bare cast plate
   would dent and creep). Their position on the frame arm is not in `cell.py` yet: please place them (the
   study assumes they act at the bolt circle).
3. **Bronze threads:** rolled-thread steel screws in bronze threaded inserts, in the frame for the bolts
   (instead of the steel inserts) and in the board for the push screws. The board insert must be **flanged on
   the frame side**: the push load (up to ~200 lb) tries to drive it out of the back of the board.
4. Damping grease on the threads (Nyogel 767A or similar), 2" or larger knobs on the push screws.

Numbers from the study (29.1 lb cell + mirror; mirror CG 4.26" above the board top, from the cell report):

| Quantity | Value | Note |
| --- | --- | --- |
| Unloading of the 90° point at the horizon | 10.6 lb at 1 g | overturning moment / 9.75" lever |
| Preload floor | 65 lb | larger of: no lift-off at 3 g + 25 % (40 lb); friction alone holds the cell sideways at μ 0.15 ASSUMED (65 lb) |
| Preload window, 2 × 18 × 8.2 × 0.8 | 65–203 lb (90 % of flat) | Almen-László |
| Fine range without touching the bolt | 0.026" of push-screw travel = ±2.1 mm at focus | |
| Friction hold at mid-window | 2.2 × the sideways load | 1.33 × with 16 × 8.2 × 0.6, which is why the stiffer washer |
| Push-screw torque at mid-window | ~7 in-lb | K 0.2; less with bronze + grease |
| Joint tilt term, horizon → zenith | 0.025 mm at focus vs 0.013 for the rigid lock | k_push = k_bolt = 1e5 lb/in ASSUMED |
| Same, k_push 3e4 / 3e5 | 0.066 vs 0.020 / 0.008 vs 0.006 | the push path (insert in ply) is the input that matters |
| Board swelling 1 % moisture (0.002") | preload changes ~11 lb | a rigid lock goes slack or crushes the ply |
| Sensitivity, 1/16 turn | push 1/4-20 0.51 mm, 1/4-28 0.36 mm, bolt 5/16-24 0.42 mm (matches M3) | |

Things to settle in the model: (a) neither the rigid nor the sprung joint compliance is in the error budget
today (`mcage_fe` attaches the cell at the studs); add it as a predictions row with the push-path stiffness
flagged ASSUMED and a bench measurement (indicator on the frame corner, known load). (b) Failure mode to guard:
a push screw backed off past the window leaves that point without preload and the cell can rock near the
horizon. Snugging rule for the docs: tighten the bolt until the stack is flat, back off 3/8 turn (0.41 turn =
mid-window for this stack; the window runs from 0.1 to 0.7 turn off flat), and re-snug after any push-screw
move of more than ~1/4 turn. (c) Lift-out: the
push screws still hold collimation with the bolts out; reinstalling means re-snugging three bolts by the rule.
(d) Bench check before the frame is cut: one bolt + stack + push screw in a scrap of the 18 mm birch, measure
the preload window by turns and the push-path stiffness.

## 2026-11-04 — wedge fixtures

- **Status (no action needed), updated after the README landed:** the eight fixtures from the regenerated STLs
  (with the hold-down holes) are sliced and queued on trident1 (`gcodes/dob_fixtures/`, `*_v2holes_*`): ASA,
  0.2 mm, 4 walls, 30 % cubic (the README's floor; 20 % was my first cut), 5 top / 5 bottom layers, 6 mm brim,
  chamber 50 °C, slicer shrink compensation 99.5 % (a typical ASA figure, not measured on this spool: the
  README's caliper check against `block_fence_corner_xyz` still applies and will say whether 99.5 was right).
  About 6.0 h and 193 g per pair fixture, 6.9 h and 226 g per socket fixture, ~52 h and 1.7 kg for the set.
  Slicing tool: `local/slice_trident.py` (`--fset` for filament overrides).
  **Printing log:** `fixture_pair_30_L` printed 2026-11-08 18:19 → 00:58 (6 h 16 min print, 78.8 m of ASA), looks
  right on camera (slab, fences, datum post, three hold-down holes); post-print checks per the README still to do.
  `fixture_pair_30_R` printed 2026-11-09 02:20 → 08:57 (6 h 17 min, 79.1 m) at Z −0.07 total (Nick's call after the
  first layer looked best at −0.07 on the coupon); brim flat, no lift. Both pair_30 fixtures done.
  Getting there took four days: brittle silk PLA fragments in the AFC tubes/toolhead (air-print on 11-04, stuck
  toolhead sensor 11-06), a Bowden that popped off the toolhead and fed ~1 m of ASA into the chamber, then two
  first-layer failures on 11-08 (lines not fusing on textured PEI). What fixed adhesion: plate washed, bed 110 °C
  (files resliced as `*_bed110.gcode`, both layers), Z offset −0.06 total (PRINT_START forces −0.03 absolutely
  before the prime line, so the extra −0.03 is baby-stepped live after priming), chamber 50 °C. A 40 × 40 × 0.6 mm
  ASA coupon (`coupon_40x40x0p6_ASA_firstlayer.gcode`) is on the printer for first-layer checks. Remaining six
  (pair_150_L/R, socket_back_L/R, socket_point_L/R) use the same settings at −0.07, one per plate.
  **2026-11-09 reslice:** after pair_30_R showed infill show-through on the top face and banding on the block
  walls, the Orca presets on beast were changed (filament flow 0.95 → 0.975, min layer time 3 → 8 s, top shell 5 →
  7 layers / 1.4 mm; later the same day gap fill on top/bottom solid layers, for small voids beside the screw-hole
  walls seen on pair_150_L's bottom). The six remaining fixtures were resliced with them: `*_flow975_top7.gcode`
  (pair_150_L) and `*_flow975_top7_gapfill_ibf75.gcode` (the other five; internal bridge flow 1 → 0.75 added
  21:50 after pair_150_L's base top came out rippled on the infill pitch: the first solid layer over the cubic
  infill extruded ~37 % more than the solid layers above it and every layer rode those ridges). Per-fixture:
  pair_150 212 / 209 g, 6 h 26–29; socket_back 247 g, 7 h 22–27; socket_point 243 g, 7 h 14–19. `fixture_pair_150_L` started 2026-11-09 17:55
  (bed 110, Z −0.07, new brush-refill + prime-line macro: only a hair on the nozzle after the wipe, nothing
  dragged into the prime line); finished 2026-11-10 00:58 (6 h 38 min, 84.3 m), brim flat, no lift; the base top
  is rippled on the infill pitch (hence the ibf75 reslice above), which does not touch the block seats. Three
  fixtures done, five to go. **Filament:** the lane-3 iSANMATE ASA had 443 g
  before pair_150_L, so it covers pair_150_R (~20 g spare) and no more; the four socket fixtures need ~985 g of
  new ASA (two 1 kg spools, or one plus the 235 g Zyltech matte ASA from the shelf as an AFC runout lane).
  Before each start: `python3 ~/trident/forge/forge.py health` (exit 1 = don't start) and `forge.py spool`.
  `fixture_pair_150_R` printed 2026-11-10 07:23 → 14:25 (6 h 39 min, 83.3 m; same recipe, file `*_gapfill_ibf75`,
  PA 0.066 from layer 2), brim flat, no lift. **All four pair fixtures done**; the four socket fixtures remain and
  wait on new ASA (lane 3 reads 9 g; Zyltech matte 235 g on the shelf is short of a 243–248 g socket print).
  **Pressure advance (found 2026-11-10):** all four fixtures so far ran Klipper's stale global PA 0.037 (tuned for
  the old 0.6 nozzle) because PRINT_START only sets PA when the slice passes `PA=`, which my files did not; the
  symptom is a row of small gaps where first-layer fill lines start at the walls. Set live to 0.066 (this spool's
  measured value) on pair_150_R at Z 0.09. `slice_trident.py --pa X` now adds it to the PRINT_START line; the four
  socket files get resliced with the new spool's PA (Zyltech ASA matte 0.054; an unmeasured spool 0.055) when it is loaded.
  `fixture_socket_point_R` started 2026-11-11 14:54 (file `*_gapfill_ibf75_pa054`, PA 0.054 on the PRINT_START line):
  Nick loaded the Zyltech ASA matte (235 g, Spoolman estimate) in lane 2 and chose to start without weighing it; lane 3
  (9 g) is set to run out into lane 2 (`SET_RUNOUT LANE=lane3 RUNOUT=lane2`, spool recorded with `forge spool set 2 1`).
  ~244 g on the machine against 242.3 g sliced plus the lane-change purge, so it may run out in the last layers; the
  other three sockets need new ASA regardless. **Cancelled 2026-11-11 17:57 after a layer shift** (Nick saw it; a
  few mm sideways somewhere below Z 7.8 mm, 2 h 37 min in, 40 m extruded). The lane 3 → lane 2 runout change at
  16:29 itself went cleanly (PA and Z offset held). No Klipper errors logged. Trident session's read: the shift is
  between the 16:53 and 17:23 frames, upper layers moved +X and +Y together, which on CoreXY is Klipper's stepper_x
  motor losing steps (pulley grub screws, belt tension/teeth, or a hot driver in the 50 °C chamber), not a crash;
  Nick to check that motor's pulley and both belts by hand before the next start; no slicer change.
  Lane 2 now ~176 g: a socket reprint (242 g) needs new ASA. Fixtures done: four pair; to print: all four sockets.
- **[done 2026-11-04]** Z is now touched off on the block top above the feature (`block_top_z_at_feature_xy`, also in each `.nc` header); X/Y stay on the post with a caliper check against `block_fence_corner_xyz` (block side faces all lean ~13°, so there is no touchable vertical block face). Reasoning in `out/joint_machining/print/README.md`. **Request: let the operator touch off on the BLOCK, not the fixture's datum post.** Printed ASA shrinks
  about 0.4–0.8 % (PLA 0.2–0.4 %), so the fence-to-post distance on a 170–180 mm fixture is off by up to ~0.5 mm, and
  `feature_xyz_from_post_corner` (3.2–4.1" from the post) inherits ~0.3–0.6 mm (0.012–0.025") of that in X/Y. The block
  itself is machined aluminium and its corners are exact. Please either (a) add the machine XYZ of a
  touchable block corner (the top-face high corner, or the corner in the fence angle) relative to the post
  corner to `report.json` and the `.nc` headers, so Nick can probe the block and shift the WCS, or (b) move
  the G-code WCS zero to that block corner outright. (b) is simpler at the machine. Z too: the block's top
  face high corner is a better Z reference than the printed post top.
- **[done 2026-11-04]** Three Ø0.27" vertical through-holes added in the flat slab corners (`holddown_holes_xy_0p27`); STLs regenerated. Already-printed fixtures: drill at the listed XY or clamp the slab edges. **Question:** how is each fixture held to the AltMill spoilboard? The STLs have the two 1/4-20 heat-set
  holes for strap clamps over the block, but no through-holes or clamp lips for the fixture's own base slab
  (0.40" thick, leans 13° on its side faces). If the intent is clamps on the slab edges, say so; otherwise
  two or three Ø0.27" through-holes in the slab (clear of the block footprint) would let it screw to the
  spoilboard. Not reprinting the fixtures over this: holes can be drilled afterward if they are added to the
  model later, but it would be good to agree before the first one is used.

- **[done 2026-12-13]** Balance study (`balance_study.py`) and D top holes moved to follow the box (bushing was breaking out of the side panel after the axis move). Open for Nick: weigh box + mirror, eyepiece loads, a birch strip, a carbon tube, a strut tube, focuser; decide on a ballast adapter and trim-plate place; Ds and rocker walls wait for the tube weighing.

- **[done 2026-12-13]** Finder + USB hub moved from the cage to the belly side of the mirror box (255°); balance re-solved; focuser base pattern set to the real 2.75" square. Open for Nick: confirm the box's spacer-tube angles near 240/270°; ballast adapter / stronger brake (heaviest eyepiece peaks at 97 in-lb); bolt the focuser board solid and use the base's levelling screws?; antique look (viewer mock-up offered).

- **[done 2026-12-13]** Real Feather Touch in the model (height, travel, base, knobs, 2.15 lb); L provisional 13.2"; secondary stays 3.5" (Nick). Open: corrector to buy and measure → final L → poles and wedge fixtures; drawtube projection below the base; solid focuser board? (bending now 0.085 mm on three points); ballast mount to draw.
- **[done 2026-12-13]** Focuser board bolted solid (Nick accepted): 0.014 mm. Viewer has a Finish toggle (As drawn / Antique): a colour study only; spoked D, altitude scale, shroud, handles are not drawn.
- **[open 2026-12-13]** ES HR coma corrector ordered (Nick). When it arrives: measure H (focal plane above the barrel shoulder, helical at 13.5 mm), barrel length, weight → fix L → pole cut length, wedge fixture angles, balance.
- **[open 2026-12-13]** The ES corrector ordered is HRCC02-01 (visual kit, no camera adapters). Nick wants camera use too: when it arrives, remove the helical, check the body thread (M54 x 0.75 per an unverified summary; gender unknown) against the adapters he owns; buy an M54-to-M48 ring if none fits. Spacing 55 mm from the ES adapter face (adapter thickness ~4 mm unverified).
- **[done 2026-12-13]** Antique finish adopted (Nick). Spoked D drawn and checked (one spoke each side at 38 deg; stiffer than the plain windows). Mirror debonded and weighed 23.0 lb; cage 13.2 lb by subtraction; balance re-solved (tube 95.9 lb, face 11.25 in below the axis); battery shelf dropped 0.6 in; trunk cable follows the box top. Open: weigh the empty cage directly after it has dried indoors + balance point; photo of the mirror back (pucks) and edge thickness; mirror board opening and old stud holes; battery on the rocker or on the ground (asked, not answered); altitude scale, shroud, handles not drawn; mirror may need recoating (Nick).
- **[open 2026-12-13]** Baffle groove 17.5 in dia = the lift-out cell's clip radius (8.75): no clearance. Waiting on Nick: gap from baffle to the spacer tubes, seam overlap, sheet thickness. Options: baffle out to the spacer tubes, or cell clipped to r 8.5 (re-run cell checks).
- **[open 2026-12-13]** Strut hole radii: front 10.25 confirmed; back ~10.70-10.75 measured three ways vs 10.625 in the model. Set 10.70, re-run the truss chain; confirm with calipers or a straight-down photo before cutting poles. (The 9.875 front reading was a mis-measurement.)
- **[done 2026-12-13]** Baffle liner drawn at 18 in; point-stub collar flats; ring holes re-centred on the tube axis (model bug); back strut holes 10.70; spacer angles from the photo; viewer antique rule fixed (cage boards were satin). All checks OK. Back fixture tilt 13.84 -> 13.91 deg; pole lengths 36.61 / 36.68 (unchanged to 0.01).
- **[done 2026-12-13]** Electronics moved inside the rocker onto the floor at the two ends, wiring inside, outside panel removed; battery 20 Ah stays on its outside shelf; Nexus off. Floor clearance map: finder strip 0.58 in at the centre. Still wanted: Servo II hole size and connector edges; sizes of boost, Powerbox, PD adapter.
- **[done 2026-12-15: `bearing_lateral_fe.py`, predictions B7; then side struts and corner gussets added the same day (Nick: "What can we do to stiffen" / "Yes"): yaw 9.6 -> 16 Hz at 15 deg]** Sideways (out-of-plane) stiffness of the D + side panel joint: no model; Nick reports the old Ds twisted and did not ride reliably. Model before cutting the Ds.
- **[done 2026-12-16]** Small-block drawings (sheets 5-9, `drawings_small.py`) and countersink / counterbore / blind-hole layers on the DXFs (`dxf_ops.py`). Drawing the parts found errors, none cut yet: floor DXF lacked the four az roller cutouts; battery shelf, lateral tabs, az spring anchor, az bracket and tail had nothing holding them; 1/4" cross pin through a 1/4" rod; proud bolt heads under the alt arm and spring block; an arm-plate standoff hole ran out through the plate edge; brake-shoe taps 0.01" from the edge; the side strut's D-end screw broke out of the plug.
- **[done 2026-12-17]** Parts with a STEP solid but no dimensioned sheet: sheets 10-13 cover the cage, hub, secondary body and cell posts.
- **[done 2026-12-17]** New mirror box adopted (Nick: "Ok, let's do it"), drawn into the model with one-lever corner clamps; see CLAUDE.md "New mirror box".
- **[open 2026-12-17]** Corner-block cup fixtures and G-code are written and checked (`joint_machining.py`) but PROVISIONAL: they wait for L. Bench test of one corner; real lever, latch and foot sizes; hand truck. The four pair fixtures printed in November were for L = 12.5 and do not fit L = 13.2.
- **[done 2026-12-17]** Faults found while finishing (nothing had been cut): cup G-code was 1/16" too high (ball centre used for the tip); a rapid move inside the cup; cage diagonals had no fasteners; the secondary's lower dowel missed the body and its carrier screws were under the mirror; no holes for the cell posts' screws, the vane pins or the trunk posts' inserts. All fixed, drawn and checked.
- **[done 2026-12-17]** Ballast weight, altitude scale and pointer drawn. Old-box joint code removed (`truss_joints.py`, `pole_insertion.py`); joints viewer rebuilt (`build_site_joints.py`).
- **[done 2026-12-17]** Secondary-to-focuser alignment checked (Nick asked how it lines up). Found and fixed, nothing cut: push-screw knobs stood 0.02 in above the hub (now 0.12), centre bolt on the buy list was 1-3/4 and bottomed before clamping (now 1-1/2), alignment bar caught a 0.09 in sliver of each post and had no screw holes (bar moved to x 6.45, #10-32 tap in all four posts). Height range 0.08 up / 0.12 down, checked in `export_holder.py`. Design doc steps rewritten.
