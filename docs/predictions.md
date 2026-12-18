# Predictions register: what the models say, and how to check them

Every number the simulations have produced that a measurement on the real scope can confirm or refute. Fill the
**Measured** column as tests happen (date + value + how); a prediction that misses by more than its stated uncertainty is a
reason to look at the model's assumptions, listed with each item. Units: focal-plane motion in mm (0.5 mm is the coma budget
for the whole scope), angles in arcsec (") or arcmin (′), stiffness in lb/in. "0→90" means the change as the tube goes from the
horizon to the zenith. Last model run: 2026-12-12 (collimation joints).

Conventions for the tests: collimate at 45°, then read at 15°, 45° and 90°; a Barlowed laser or a Cheshire with a reticle
eyepiece gives focal-plane shift directly (1 mm at the focal plane of this f/3.9 ≈ 0.4° of secondary tilt-equivalent — read
the return spot on the collimator's target in mm). A dial indicator on the cage ring against a fixed reference measures ring
motion; a star drift or plate-solve series measures pointing.

## 1. Collimation drift (focal-plane motion of the primary's focus vs the eyepiece)

| ID | Prediction | Value | Assumptions / notes | Model | How to measure | Measured |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | Upper cage v3 + quad spider, drift 0→90 | 0.004 mm (0.004 after collimating at 45°; re-run 2026-12-17 with solid 1/2 rod diagonals ending at their own screws); focuser-board tilt 0.12 mrad at the horizon | Rings 1/4" slotted 6061, four 3/4" posts, six solid 1/2 inverted-V diagonals, finder cradle at 150°; cage rigidly supported at the pair blocks; focuser load 3 lb + eyepiece | `cage_fe.py` | Laser in the focuser, cage on a rigid stand (or on the finished truss with the truss term subtracted); return spot at 0/45/90 | |
| C2 | Same cage, old 3/8" post-only design (for reference) | 0.024 mm | | `cage_fe.py tri` | n/a | |
| C3 | Truss alone (six carbon poles, ideal joints), drift 0→90 | 0.038 mm (0.027 after collimating at 45°) with the designed 1.25 × 0.062 tube; 0.032 after 45° with the bought 1.24 × 0.058 tube; cage sag at the horizon 0.032 mm | Rock West 45562: 1.24 OD × 0.058 wall, E 13.3 Msi, poles 37.30/37.35" node to node; cage and box rigid | `truss_fe.py` | Laser at 0/45/90 with the cage mounted; dial indicator on the cage ring vs a floor reference | |
| C4 | Truss with 20,000 lb/in base joints (what a clamp block would do) | 0.29 mm drift (0.21 after 45°); 0.92 mm at 5,000 lb/in | Shows the joints dominate: this is why the cones are preloaded with drawbolts | `truss_fe.py` | If measured truss drift is ≫ C3, suspect joint play; test by pushing the cage sideways and watching the indicator return | |
| C5 | Cage on truss with real joints, drift 0→90 (2026-12-17) | **0.099 mm (0.070 after collimating at 45°); rigid joints 0.072.** Corner joints at 1e5 lb/in 0.138, 5e4 0.205, 2e4 0.407. Pair blocks hardly matter. The earlier "≥ 50,000 lb/in costs ≤ 0.03 mm" was WRONG: it costs 0.13 | By hand: corner about 238,000 lb/in (cone band, uneven contact, birch under the block in series), pair block 320,000; all ASSUMED until test A. RIGID: box, ring around the block, tube-to-plug glue | `joint_stiffness.py` | **Bench test A** in the shop guide: ≤ 0.0015 in at 150 lb | |
| C6 | Mirror box, extra drift 0→90 | **0.02–0.027 mm (three mesh sizes, grid lines through the bolts, 2026-12-17); 0.049 with birch 25 % softer.** The 0.03–0.06 quoted before was a coarse mesh; the DobStuff box was ~0.2 | Ply E 1.2–1.3 Msi ASSUMED; RIGID: glue lines, cell frame, corner blocks | `box_shell_fe.py` | Laser with everything assembled minus C1 + C5 | |
| C7 | Corner clamp: pull per pole, plate stress | 375 lb at 15 lb on a 2-1/2" lever (46 lb uplift at 1 g); plate 19 ksi peak, 0.011" lift at its tips | Thread friction 0.20 and hand force ASSUMED; plate edge load even round the half circle; RIGID: block, stud, ring glue | `corner_clamp.py` | Bench: one corner, luggage scale on the pole, indicator at the cone; look for marks on the lips | |
| C8 | Primary mirror lateral shift at the horizon in the new cell | 0.021 mm (lift-out posts; 0.008 with the earlier tapered gussets) | Two 0.6 × 2.0" edge posts at 225/315°, 28,000 lb/in, set touching; 23 lb mirror | `cell.py report()` | Dial indicator on the mirror's edge (through the box) horizon vs zenith; was 0.2–0.8 mm possible on the old spring-knob cell | |
| C9 | Collimation-bolt bushing play at the focal plane | ≤ 0.05 mm | 5/16 bolt in SAE 841 bushing, 0.001–0.002" clearance, r 6.5" bolt circle | geometry | Push the cell sideways with the box horizontal; indicator on the mirror edge | |
| C10 | Whole-scope drift 0→90 (2026-12-17, new box) | **0.26 mm if every term adds one way; 95 % of 20,000 random scopes under 0.36; every assumption at its bad end 0.49 (2026-12-18, mirror lowered 0.9 in on its frame; before: 0.33 / 0.44 / 0.59). After collimating at 45°: ×0.71 (NOT half): 0.18 / 0.26 / 0.34.** Limit 0.5 | Ranges per term in the script. NOT in it: focuser drawtube play, corrector and eyepiece fit, heat, wind | `error_budget.py` | Barlowed laser at 15/45/90 after collimating at 45°; repeat after three cage off/on cycles | |
| C11 | Secondary mirror tilt from spider vane thermal change, 20 °C drop | ≈ 0 (vane tension falls 2.6 lb, geometry unchanged) | 0.020" stainless vanes, 4 studs | hand calc | Laser spot at dusk vs 2 h later, tube stationary | |
| C13 | Truss lateral natural frequency (1 lb at the cage CG) | 93 Hz carbon; 74 Hz if 1.25" Al; 35 Hz with 20,000 lb/in joints | Cage and box rigid | `truss_fe.py` | Rap the cage and time the wobble on a star at high power (or phone accelerometer on the cage); ≥ 50 Hz means the joints are doing their job | |
| C14 | Primary collimation joint (sprung bolts, push screws threaded in steel push plates under the board, 2026-12-17), tilt term 0→90 | 0.011 mm (0.007 for a rigid lock) | Push path 172,000 lb/in in series: screw column 643,000, plate bending 793,000, thread 1e6 ASSUMED, swivel-pad tip 5e5 ASSUMED. 0.044 mm with the glue line gone and soft thread and tip (38,000), 0.008 at the stiff end. RIGID: birch under the bonded plate, rest button, frame, board bending. Glue line 97 psi peak, plate 11.7 ksi. A ball-point tip would see ~1,000 ksi: use a swivel pad | `cell_joint_study.py` | On the scope: indicator on a frame corner, horizon vs zenith; look for a dent on the rest buttons | |
| C15 | Primary joint preload window by turns | flat at 221 lb; window = 0.1–0.7 turn of the 5/16-24 off flat (65–203 lb); 3/8 turn = mid | DIN 2093 18 × 8.2 × 0.8 × 2 in series; size and loads CONFIRMED 2026-12-17 in a Schnorr-type catalogue table (Schnorr 005 400, Belleville D188208). Buy by part number, carbon steel: the standard 18 mm spring has a 9.2 bore, and stainless is ~18 % softer | `cell_joint_study.py` | Bench: tighten to flat, back off, feel where the cell goes loose (should be near 0.7 turn) | |
| C16 | Secondary joint tilt term 0→90 | 0.035 mm (0.016 if the screws are 2e5 lb/in) | 1/4-28 push screws in the hub, 5e4 lb/in ASSUMED; 1.86 lb hanging 1.64" below the balls | `holder_joint_study.py` | Laser return spot with the cage on a rigid stand, minus C1 | |
| C17 | Secondary joint: preload window and ball contact | 27–45 lb; snug = flat then back off 5/8 turn of the 1/4-20; Hertz 350 ksi at 45 lb | 1/4" ball on flat O1 flanks at 58–60 HRC; 3 × DIN 2093 14 × 7.2 × 0.5 (confirmed 2026-12-17: Schnorr 002 800, D147205) | `holder_joint_study.py` | Bench: one ball/vee at 45 lb in the arbor press, look for a mark under a loupe | |
| C18 | Cell frame bending, 0→90 (mirror tilt + decentre from the leaning load posts, as vectors) | **0.056 mm since 2026-12-18** (tilt 0.015, decentre 0.045: the pivot balls sit in the arm bars, so the mirror's centre is 2.51 in above the frame, was 3.41; edge posts 57,700 lb/in, was 27,900). Before: 0.094 (tilt 0.016, decentre 0.083): 1/2" plate + 1/2 × 3/4" bars on the three arms and braces to the load posts. Bare 1/2" plate was 0.31; 3/4" plate 0.092 | Kirchhoff plate FE of the frame outline, pinned at the push points; mirror weight into the posts 3.4" above the plate. RIGID: load posts, pivot posts, triangles, mirror board. Pad friction ignored; bars taken as bonded + screwed (no slip) and as a T section over the full arm width | `cell_frame_fe.py` | Indicator on a triangle pivot and on a load-post top vs the board, horizon vs zenith | |
| C19 | Focuser board bending, 0→90 | **0.014 mm: board bolted solid at four points (2026-12-13; modelled as pinned there, so conservative)**; 0.085 on the three push-pull points (focal plane 4.2" above the board at L = 13.2, real 2.75" screw square); was 0.05 mm at the focal plane (0.015 with a 3/8" board) | 1/4" 6061 board pinned at its three push-pull points; 6 lb at 3.5"; base screws on a 3.0" square ASSUMED; focuser base stiffening ignored | `focuser_board_fe.py` | Indicator on the drawtube vs a ring, horizon vs zenith | |
| C20 | Azimuth axis lean from the ground ring sagging between feet | **0.5–0.9′ lean, swinging 1.0–1.7′ every 30° of azimuth (123 lb on the rollers since 2026-12-13; was 0.5–0.8′ / 0.9–1.5′ at 104 lb), as drawn since 2026-12-12** (two glued 18 mm layers; range = butt joints perfect … carrying nothing); ring sag 0.002–0.003". One layer was 3.6′ / 6.8′ / 0.012" | Beam ring fixed at three feet, E 1.3e6 / G 0.11e6 psi ASSUMED; 104 lb on four rollers (rocker 30 lb ASSUMED). RIGID: rocker floor and walls, feet, ground | `ground_ring_fe.py` | Digital level on the rocker floor, read every 15° of azimuth | |
| C21 | Cage on truss in one model, 0→90 | 0.069 mm (0.049 after collimating at 45°); sideways mode ~51 Hz (2026-12-17) | `cage_fe` frame on six 1.24 × 0.058 carbon poles (E 13.3 Msi); RIGID: mirror box, pair block-to-ring joint, focuser board, pole end joints, diagonal end screws | `cage_truss_fe.py` | Laser/Cheshire return at horizon vs zenith with the box clamped | |
| C22 | Rocker wall sideways stiffness; tube sway / yaw on the rocker | 1,000–2,400 lb/in per roller block; sway 20–32 Hz, yaw 17–19 Hz (93 lb tube, blocks 9.35" above the floor, 2026-12-13) | 18 mm birch plate, floor edge hinged–clamped, E 1.3e6 ASSUMED; RIGID: floor, D bearings (superseded by B7, which adds the Ds, struts, gussets and a floor that bends), rollers (no slip); tube yaw inertia ASSUMED | `rocker_wall_fe.py` | Tap the eyepiece end, count the ring-down on a phone accelerometer | |
| C12 | Hub sag (secondary centre, gravity) at 0° / 90° | 0.008 / 0.009 mm (v3; the v2 post-only cage was 0.07–0.08) | | `cage_fe.py` | Not separately measurable; included in C1 | |

## 2. Finder (Waypoint plate-solving guide scope) pointing

| ID | Prediction | Value | Assumptions / notes | Model | How to measure | Measured |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | Waypoint tilt relative to the main axis, 0→90, adjustable cradle at 150° | 0.70′ (≈ 0.5′ after syncing at 45°) | 1/4 × 1.0" bar on 1/2" angle blocks, 1/4" tilt plate, 515 g finder | `cage_fe.py finder` | Plate-solve the Waypoint and the main camera (or a centred star) at 15/45/90; difference of the two solved centres | |
| F2 | Same with a riser on the upper ring (rejected) | 2.2′ | Twists the 1/4" ring | `cage_fe.py finder` | n/a | |

## 3. Altitude bearing and D-to-box joint (`bearing_fe.py`, plane-stress FE of the D and the box side)

| ID | Prediction | Value | Assumptions / notes | Model | How to measure | Measured |
| --- | --- | --- | --- | --- | --- | --- |
| B1 | **New box side panel (2026-12-17): 0.0174 at 15°, 0.0071 at 45° (slipped 0.095 at 15°); 3 g bolt 123 lb; yaw ~16 Hz, sway ~32 Hz with the solid 3/4 rod struts (end joints 3.3e4 lb/in ASSUMED) and 3" gussets (`box_bearing_fe.py`).** Old box: Tube windup vs the alt pinion per in-lb of drive torque, 15° / 45° / 90°, bolts tight (spoked D since 2026-12-13: 0.053 at 15°, 0.019 at 45°; figures here are the plain-window D) | 0.058 / 0.021 / 0.008 "/in-lb | Box side = 3" strip + back wing; 2 dowels + 6 bolts; ply E 1.2 Msi in-plane | `bearing_fe.py` wing_clamped | Lock the motor (or hold the pinion), hang 5 lb at the eyepiece (≈ 320 in-lb) and read the eyepiece/laser shift: expect ~19" at 15°, ~7" at 45° | |
| B2 | Same with bolts slipped (dowels only) | 0.133 / 0.059 / 0.045 "/in-lb | | `bearing_fe.py` wing_slipped | If B1 reads ≈ 2× prediction, the bolts have slipped: re-torque | |
| B3 | Tube rotation vs pinion from gravity alone over the 15→90 sweep (repeatable, pointing-model term) | 25" | | `bearing_fe.py` | Shows as a smooth altitude-dependent pointing term in the SiTech model | |
| B4 | Rim read-head sees gravity term 15→90 | 3.3" → −1.1" (≈ 4" range) | | `bearing_fe.py` | Plate-solve vs tape encoder over the sweep (needs the tape) | |
| B5 | Fastener load at 1 g / 3 g jolt (max single bolt or dowel) | ~62 lb / 187 lb (93 lb tube, 2026-12-13; was 49 / 146 at 74 lb). Friction holds 187 lb only if each 1/4-20 clamps ≥ ~620 lb at μ 0.3: torque them, and the dowels are the backstop | | `bearing_fe.py` | n/a; the 3 g case is why the 2-bolt design was dropped (403 lb) | |
| B6 | Point loads from rollers vs 0.8" pads change B1 | < 1% | | `bearing_fe.py` 2026-11-07 run | n/a | |
| B7 | Tube shake on the rocker, D joint + side struts + walls with corner gussets in series (drawn 2026-12-15) | **Yaw 16–17 Hz at 15–45°, 14–15 Hz at 90°; sway 33–37 Hz; yaw 0.25–0.28 "/in-lb at 15°** (before the struts and gussets: 9.6 Hz, 14.5 Hz, 0.77). With strut joints 4× softer 14.5 Hz at 15°. Walls with gussets 4,560 (sway) / 6,440 (yaw) lb/in per block, were 1,440 / 4,160. Gravity moves the rim < 0.5 mil. Worst bolt pull, no preload: 1.1 lb per lb of side force at one rim point. Stand-in for the OLD kit joint: ~4 Hz | Range = panel edges clamped–hinged. RIGID: box boards, roller blocks, gussets, glue lines, ground ring, az rollers. ASSUMED: strut with its end joints 1.55e4 lb/in (foot moved onto the ring 2026-12-16) sideways, birch E 1.3 Msi, no transverse shear, tube yaw inertia, side load carried by roller friction | `bearing_lateral_fe.py`, `rocker_base_fe.py` | One D and strut on the clamped box: 5 lb sideways at the rim's front tip, expect < 1 mil (6–7 mil with the strut off). Assembled: tap the cage sideways, phone accelerometer | |

## 4. Rollers, friction and drives (`roller_study.py`, `drive.py`)

| ID | Prediction | Value | Assumptions / notes | Model | How to measure | Measured |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | Alt friction torque | ~12 in-lb (27 lb per roller since the 2026-12-13 weight re-solve) (was ~145 with PTFE/Ebony Star at μ 0.12) | Seal drag 10 N·mm per 2RS bearing ASSUMED (ZZ ~1/5); tab rub on a 2° slope | `roller_study.py` | Luggage scale at the eyepiece (63.6" from the axis): expect ~0.2 lb to start the tube moving when balanced; the old design would have needed ~2.3 lb | |
| R2 | Az friction torque | ~7 in-lb (was ~183) | Four rollers, 26 lb each; rocker 28 lb ASSUMED | `roller_study.py` | Luggage scale at the rocker edge (r 13.7"): expect ~0.5 lb to start | |
| R3 | Alt drive torque at the rim | **93 in-lb with the heaviest eyepiece (12 friction + 81 imbalance) → 13 oz-in at the gearbox, 3.4× margin; 27 in-lb with the lightest (2026-12-13; was 36 in-lb / 8.8× with a flat 25 in-lb imbalance).** Brake hold 100 in-lb + 12 friction vs 81: 1.4×; one more pound at the eyepiece (+37) and the tube creeps with the clutch thrown | Imbalance 25 in-lb ASSUMED; 45 oz-in continuous rating from a parts listing | `roller_study.py` | Motor current while tracking and slewing (Kt ≈ 5.6 oz-in/A → ~0.06 A at the output torque above, through 19.7:1 and 2:1) | |
| R4 | Az drive torque | ~17 in-lb (with 10 in-lb wind ASSUMED) → 20× margin | | `roller_study.py` | Motor current | |
| R5 | Alt train stays preloaded (no backlash crossing at transit) | friction 11 < imbalance 25 | Requires a deliberate 20–30 in-lb nose-heavy bias | `roller_study.py` | Track a star through transit at high power; no jump expected. With the bias removed (balanced), expect a ~32" jump | |
| R6 | Gearbox backlash on the sky | ~32" (≈ 1° at the gearbox output / 112) | Pittman GM9413 spec backlash ASSUMED ~1° | ratio | Reverse the alt drive by hand-controller and measure the dead band in motor counts (0.28"/count) | |
| R7 | Slew rate at 24 V | 12–13°/s both axes | 284 rpm no-load at the gearbox output, 2:1 belt, 112:1 / 120:1 rim ratio | motor data | Stopwatch a 90° slew | |
| R8 | Roller contact stress | 75 MPa alt (130 at 3 g), 82 MPa az | 6061 yield 276 MPa | `roller_study.py` | Inspect the strips after the first season for tracks or brinelling; none expected | |
| R9 | Rim strip support stiffness under a roller | ~120,000 lb/in | Birch in-plane E 7 GPa ASSUMED | `roller_study.py` | Not directly; shows up in B1 if far off | |
| R10 | Pinion spring preload needed against ratcheting | ~6 lb (19 lb spring fitted) | Rim force ~3 lb | `drive.py` | Slew against the hand pushing the tube: the pinion should not skip teeth | |
| R11 | Brake hold with the pinion lifted | ~100 in-lb alt (1.6 lb at the eyepiece), ~120 in-lb az. As drawn 2026-12-12: 14.3 lb (alt) / 16 lb (az) on the shoe from 25–26 lb at the rocker's foot; holds ±12 % more one way than the other (the shoe is slightly self-energising) | Shoe μ 0.5 ASSUMED; foot spring 250–265 lb/in compressed 0.10" ASSUMED (0.01" of setting = 10 % of the hold); main spring 22 lb at the tail with the cam thrown ASSUMED | `drive.brake_numbers()` | Luggage scale at the eyepiece with the brake on, both directions | |
| R11a | Clutch lever | Cam stroke 0.195" at the tail (0.189" needed for a 0.12" pinion lift + 0.03" clearance); ~47 lb on the cam, ~3.5 lb at the 2.6" handle | Cam friction μ 0.15 ASSUMED | `drive.cam_numbers()`, `drive.brake_numbers()` | Feeler gauge between the pinion and the belt with the lever thrown; spring scale on the handle | |
| R12a | Balance in practice (2026-12-13) | Moment 15–90°: 20→10 in-lb lightest load, 84→10 heaviest; zenith 10 in-lb < friction 11.7. Model places the axis to ±0.6" (RSS); two-scale test ±0.13". Trim to provide ±24 in-lb. Hand push, brake on, heaviest eyepiece 0.7 lb down / 5.3 up | RIGID tube; friction and brake μ constant; all focuser loads and weight bounds ASSUMED | `balance_study.py` | Two-scale test of the finished tube; luggage scale at the cage at 15/45/75/90° with the Ds clamped on, before drilling | |
| R12b | Finder on the mirror box (2026-12-13) | Finder tilt 15→90° 0.35′ (1/4 × 1" bar; 0.10′ at 3/8"); sight cone clear, 1.5" to the shroud; tube 93.2 lb, mirror face 11.79" below the axis, +15/+83 in-lb along, +50 across; moment peaks 97 in-lb at 30° with the heaviest eyepiece | RIGID: boards, angle blocks, tilt plate, shoe, finder; bar pinned at the blocks; spacer-tube angles and all weights ASSUMED | `finder_box_fe.py`, `balance.py`, `balance_study.py` | Plate-solve offset finder vs main at 20° and 80° | |
| R12 | **2026-12-17, new box: 100.6 lb, face 10.65" below the axis, +14 / +45 in-lb along, +33 across (`balance.py`).** Before: Tube weight / balance | **92.9 lb (re-solved from the solids 2026-12-13; the old 74.3 lb list left out the focuser, socket blocks, gib clamps, collars, baffle, hub, cable, shroud and had the cell at 4.9 lb).** Mirror face 13.12" below the axis: +15 in-lb top-heavy with the lightest eyepiece load (1.5 lb ASSUMED), +81 with the heaviest (3.3 lb); 1 lb at the eyepiece = 37 in-lb; eyepiece 64.0" at zenith | Every density ASSUMED; box 14.6 lb and mirror 23.1 lb NOT weighed; shroud 0.8 lb | `balance.py` (solids) checks `dob_model.py` (lumps) | Weigh the box with mirror, one bearing, the cage; check the tube balances with the lightest eyepiece | |

## 5. Mirror support figure (`cell_support_fe.py`, Morley plate FE)

| ID | Prediction | Value | Assumptions / notes | Model | How to measure | Measured |
| --- | --- | --- | --- | --- | --- | --- |
| M1 | Surface error of the 9-point flotation layout, zenith | 1.0 nm RMS / 4.6 nm P-V (power removed) | Plate rigidity D ≈ 4e5 N·m ASSUMED for the sandwich; equal pad loads; pads at 0.431 R and 0.670 R | `cell_support_fe.py` | Star test / Roddier at the zenith vs 45°; any trefoil or astigmatism change is support, not figure | |
| M2 | 3-point support, for comparison | 8.3 nm RMS | | `cell_support_fe.py` | n/a | |
| M3 | Collimation bolt sensitivity | 1/16 turn ≈ 0.4 mm at focus | 5/16-24 thread, r 6.5" | geometry | Count turns between two laser readings | |

## 6. Optics and focus (`dob_model.py checks.coma_corrector_fit`)

| ID | Prediction | Value | Assumptions / notes | Model | How to measure | Measured |
| --- | --- | --- | --- | --- | --- | --- |
| O1 | ES HR corrector reaches focus at L = 12.5" | spare in-travel 12–31 mm depending on the unpublished focal-plane height (57–76 mm bracketed) | FL 62.4" (f/3.9) from Hubble's listing, not the test report | `dob_model.py` | Focuser position at focus with the ES + Panorama 28; compare to the model's 1.4" + spare | |
| O2 | Corrector nose into the incoming beam | ≤ 0.46" (≈ 0.6% light) | | `dob_model.py` | Look down the tube from the eyepiece side at 90°; none visible expected | |
| O3 | Fully illuminated field with the 3.5" secondary | 0.30" diameter | | `dob_model.py` | Flat-frame vignetting with the ASI533 | |
| O4 | Obstruction | 21.9% by diameter | | `dob_model.py` | n/a | |
| O5 | Paracorr 2 / no corrector needs a 1" extension | 4 mm spare without, 29 mm with | | `dob_model.py` | Only if a Paracorr is used | |

## 7. Pointing and tracking

| ID | Prediction | Value | Assumptions / notes | Model | How to measure | Measured |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | Motor-encoder resolution on the sky | 0.28"/count both axes | 500 CPR × 4 × 19.7 × 2 × 112 (alt) | ratio | SiTech reports counts; compare to a plate-solved slew | |
| P2 | Magnetic tape encoder | ~1.1"/count, ±6" cyclic error with a ~19′ period, ~2" hysteresis | AS5311-class head on 2 mm-pole tape | datasheet | Plate-solve series vs tape readings | |
| P3 | Lowest altitude with the front roller still under the rim | 15° | D chord offset 3.62" | `rocker.py` | Point at 15°; the rim must still cover the front roller | |
| P4 | Az pivot play effect | 69" per 0.005" of play | | `roller_study.py` | Push the rocker sideways with the brake on; plate-solve before/after | |

## 8. Weights and sizes the model carries (checked on the scale, not simulated)

| ID | Item | Model value | Measured |
| --- | --- | --- | --- |
| W1 | Upper cage metal (rings, posts, diagonals, board, rails) | 9.3 lb (12.2 lb with focuser, finder cradle, spider) | |
| W2 | Each D bearing (two 18 mm layers) | 6.6 lb | |
| W3 | New mirror cell | 6.2 lb (lift-out version with handle lugs; rest buttons and bolt heads counted) | |
| W4 | Drive arm plates per axis | 0.43 lb | |
| W5 | Tube total (everything that tilts) | 92.9 lb (`out/audit/balance.json` has every part) | |
| W6 | Rocker (birch, drives, electronics) | 28 lb ASSUMED | |
| W7 | Rocker height / eyepiece height at zenith / nested transport height | 16.5" / 64.0" / 13.5" | |

## Known weaknesses of the models (where to expect the largest misses)

1. Every plywood modulus is assumed (1.2 Msi in-plane; 7 GPa edge-loaded under the roller strips). Birch varies ±20% and
   more across the grain, so the box (C6) and joint (B1) terms could be 30% off either way.
2. The corner joints are the biggest unknown in the whole budget: about 238,000 lb/in by hand, 100,000 needed (bench test A). The push screws no longer sit in birch (steel push plates, 2026-12-17), so bench test B is dropped.
   If the truss drift (C3/C5) measures several times the prediction, the joints — not the poles — are the cause.
3. Friction numbers hang on seal drag (R1, R2) and μ (brake). A spin test of one R10 by hand settles the first; the luggage scale the rest.
4. The mirror's plate rigidity (M1) is a guess for a sandwich; the layout is forgiving (3-pt vs 9-pt differs 8×, so even a 2× error leaves margin).
5. Nothing dynamic has been modelled except the truss lateral mode (93 Hz with the carbon poles, 74 Hz with 1.25" aluminium, 35 Hz if the base joints were only 20,000 lb/in — so a rap on the cage is a cheap joint-stiffness test: a slow wobble means soft joints); damping time after a focuser touch is unknown.
6. Thermal: only the spider vanes were checked. Carbon poles (≈ 0 CTE) against the aluminium cage rings and the ply box will move
   focus with temperature by roughly the aluminium parts' expansion only (~0.1 mm per 10 °C over the 20" cage); not yet modelled.

## Recording a test

Put the result in the Measured column as `YYYY-MM-DD value (method)` and, if the model was wrong by more than the stated
assumptions allow, add a line to `docs/measurements.md` and a note in the Decisions table of `CLAUDE.md` saying which
assumption moved. Keep the model honest: change the input (ply E, seal drag, joint stiffness), re-run the script, and
re-export this register rather than editing a predicted number by hand.
