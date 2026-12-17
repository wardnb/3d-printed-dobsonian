# Joint register

What holds every joint in the scope, and whether that hardware is in the 3D model. Started 2026-12-12 after Nick
noticed parts that "aren't always attached or are floating".

How to use it:

- `goto-rebuild/assembly_audit.py` proves every solid is connected, through touching solids, to the feet, and
  (`--pairs`) that no two parts share volume without an explanation. It cannot tell a fastened joint from two
  parts that merely touch. This table covers that gap.
- **Drawn** = the fastener is a solid in the model. **Holes only** = the holes are in the DXF or solid but the
  screw is not drawn. **Not drawn** = decided, but neither holes nor screw are in the model. **NOT DESIGNED** =
  nobody has decided how it is held.
- A new part gets a row here before it is cut.

## Not designed (the list that matters)

| Item | What is missing |
| --- | --- |
| Focuser to board | FTF2015 base bolt circle not measured. The placeholder focuser's knobs run into a board rail (the one overlap `assembly_audit.py` still lists): measure the knob shaft's height above the base, its offset from the drawtube axis, the knob diameters and the tip-to-tip length |
| Sizes of bought parts drawn as boxes | Servo II, boost converter, Pocket Powerbox, USB-C PD adapter, battery, microswitch, spring plunger: ASSUMED until in hand |
| Parts with a STEP solid but no dimensioned sheet | Cage posts, node and clevis blocks, focuser rails, spider hub and studs, secondary holder body, cell guard posts, pivot posts, trunk posts, baffle clips. Cut sizes are in the cut plan; hole positions only in the STEP. (Sheets 5-9 of `out/drawings/all_sheets.pdf`, 2026-12-16, cover the drive, strut and base blocks) |

**Pole pair into its cups (found OPEN and fixed 2026-12-13; `pole_insertion.py`).** A pair is rigid, so it enters its
two cups along the bisector of its pole axes, 12.1–12.4° off each cup's axis. The cones allow that; the screw and
washer under each plug nose did not. Three changes to the socket block and clamp:
1. Beside the Ø0.70 apex hole there is a second Ø0.70 hole LEANING along the insertion direction, from the washer's
   seated level up to 1.12" above the apex (`truss_joints.apex_relief`; cut in the same cup fixture by the same
   1/4" tool, it is in the cup G-code). A plain slot was tried first and is not enough: the washer catches the cone
   above the hole. Cone seat left: 79 % of the band, contact round at least 208° at every radius.
2. Gib travel 0.35 → 0.47" (9.5 turns, was 7): at 0.35 the released gib cleared the screw head but still lay over the
   washer's rim.
3. The retainer plate now sits on a 1/2" 6061 spacer (1.6 × 1.3", Ø0.64 hole) and the gib is 1.15" long, flush with
   the face when tight. As first drawn the plate was ON the face behind a 1.20" gib, which could not back out at all.
Clearance of the washer to the hole walls on the way in is 0.030–0.037" all round, the same as the straight hole
had: both feet of a pair have to be guided into their holes within that before the cones take over. If that proves
fiddly, a 1/2" OD spherical washer set gives 0.09". Not modelled: pole bending, the washer rocking on its seat.

Everything else that was on this list is designed and drawn (2026-12-12/13). The cables are solids since 2026-12-13
(`cables.py`; lengths in `out/audit/soft_parts.json`). The shroud is not a solid: its pattern is in the same file.

**"Holes only" below no longer means unchecked.** `reach_check.py` finds every fastener-size hole in every solid, joins
coaxial holes into fastener lines, tests a driver on each empty line at the stage it is built, and stands a head on it
that the motion sweep then carries round. Rows marked **Not drawn** (no hole and no screw in the model) are still
unchecked: they are glued wood joints with screws as clamps, and pulley set screws.

## Tube: mirror end

| Joint | Held by | In the model |
| --- | --- | --- |
| Mirror on the cell | Gravity on nine pads; two edge posts at 225/315°; guard-post tabs 1 mm over the face. Not clamped, by design | Drawn |
| Pads to triangles | #10-32 screw from below, one per pad | Holes only |
| Triangles on pivot posts | 3/8" ball in 90° seats, gravity | Drawn |
| Pivot posts to arm bars and frame | 1/4-20 × 1-3/4 FHCS from below through frame and bar | Holes only |
| Stiffening bars to frame | Epoxy + 16 × #10-32 FHCS from below | Holes only |
| Load posts to frame | Two 1/4-20 per post up through radial slots | Slots only |
| Guard posts to frame | One #10 per post through a radial slot | Slots only |
| Fan to frame | 4 × #6 | Holes only |
| Cell to mirror board | Three 5/16-24 bolts through flanged bronze bushings in the board into steel inserts in the frame, each on two disc springs; three 1/4-20 push screws in flanged brass inserts carry the weight | Drawn (bushing and insert sizes ASSUMED; board opening 10" ASSUMED) |
| Box: boards, spacer tubes, side strips | As DobStuff built it; spacer bolts must be tight | Not drawn |
| Back wings to boards | Glue + Confirmat screws through both boards | Not drawn |
| Stubs in the box | Two 45 mm clamp collars at the top ring + a 1/4" × 2-3/4" dowel pin through the mirror board edge | Drawn |
| D bearings to box | Two 3/8" dowels in drill bushings + six 1/4-20 into threaded inserts (`rocker.BEARING_HOLES`). Bolt heads sit in 5/8" × 0.30" counterbores in the D's OUTER face (`rocker.D_CBORE`, 2026-12-13): the lateral tabs, parking block, home switch and arm plate run 0.05–0.16" off that face, and a proud head came within 0.06" of a tab in the sweep | Holes and counterbores drawn |
| Side struts (two, 2026-12-15): D tip to the box's top ring | 5/8 × 0.058 6061 tube, ends bonded on turned 7/8 plugs mitred to the wood; 1/4-20 × 1-1/2 SHCS through the D from outside (head in a counterbore), 1/4-20 × 1-1/4 SHCS up through the top ring. Ring screw at x ±6.10, z −8.65 from the tube axis, 0.86" in from the ring's modelled back edge along z (the edge comes from the old upper ring: check on the box before drilling). Foot moved 2026-12-16: it was 0.54" outside the ring. Fit AFTER the D is bolted and doweled, tighten the ring end last so the strut does not pull the D over | Drawn (bonded shanks and washers not drawn) |
| D bearing layers | Glue | Not drawn |
| Roller track strips on the D rims | Epoxy, no screws | Drawn |
| Alt belt on the rim | Glued teeth-out | Drawn |
| Light baffle sheet (`mirror_cage_liner`) → mirror cage | stands at the outer edge of the 1/4" groove in the mirror board; flat staples or tacks into the edge of the top ring's 18" hole; cover strip over the seam | not drawn (staples, strip); 2026-12-13. Nothing proud of the sheet: the cell passes 0.21" away |
| Point-stub collars (two) → stub | as the other collars, each with a 0.185" flat facing the tube axis, mid-way between its clamp screws | flat drawn; 2026-12-13. File or mill; 0.30" of wall left |

## Tube: truss

| Joint | Held by | In the model |
| --- | --- | --- |
| Socket block to stub | Bears on the stub end; turned spigot bonded into the stub bore | Drawn |
| Spigot to socket block | Bonded in a register + 1/4-20 × 1-3/4 SHCS from below | Drawn |
| Pole plug in socket cup | 60° cone, pulled down by the gib clamp (gib pin, knob, retainer plate) | Drawn |
| Gib retainer plate and spacer to socket block | Two #8-32 × 1 through the 1/8" steel plate and the 1/2" spacer, 0.56" above the gib bore's axis at ±0.58" (`truss_joints.RET_DT/RET_DY`). Until 2026-12-13 they were on the axis at ±0.55", under the rim of the 1.25" knob, which is captive on the plate: no driver could reach them. Plate now 1.6 × 1.3", stud hole 0.18" below its centre | Holes drawn |
| Plug to pole | Bonded into the bore | Drawn |
| Pole to pair block | Bonded 1.08" deep | Drawn |
| Pair block to cage lower ring | One knob, hung 2-3/4" under the block on a 1/2" extension (straight under the block it was pinched between the poles), on a 1/4-20 stud captive in the block + one 1/4" dowel; the stud screws up into a 1/4-20 Helicoil (1 D) in the ring and ends flush with its top | Drawn; Helicoil hole (17/64) in the ring DXF |

## Tube: upper cage

| Joint | Held by | In the model |
| --- | --- | --- |
| Rings to the four posts | 1/4-20 into each post end, 8 screws | Holes only |
| Diagonal node and clevis blocks | 1/4-20 to the ring; clevis blocks to the post side faces. At 270° the two node-block screws are FLAT HEADS countersunk flush in the lower ring's underside: the 270° pair block seats over them | Holes only |
| Diagonal tubes in their blocks | Ends seated in the blocks, cross-pinned or bonded | Seats drawn; pin or bond not decided |
| Board rails to rings | 1/4-20 into the rail ends, 4 screws | Holes only |
| Focuser board to rails | Four 1/4-20 screws from the rails' outer faces into the board (tapped), board flat on the rails; squaring is done at the focuser base's levelling screws (2026-12-13; was three push-pull pairs) | Drawn |
| Focuser to board | Base screws | NOT DESIGNED (bolt circle unmeasured) |
| Finder cradle blocks to the mirror box (2026-12-13; was the cage rings at 153°) | Angle block on the inner face of each board at 255°, two #10-32 FHCS through the 18 mm board into the block (holes at r 9.5 / 10.2), countersunk flush with a finish washer; bar to blocks 4 × #10 FHCS | Holes drawn, screws not; spacer-tube angles ASSUMED |
| Cradle bar to blocks | #10 FHCS, two per end | Holes only |
| Tilt plate on the bar | Three ball-point set screws, two clamp screws, two yaw screws in the yoke | Drawn since 2026-12-12 |
| Baffle to rings | 0.04" Kydex sheet on eight clips (four per ring), one #6-32 per clip tapped into the ring; sheet riveted or taped to the clips | Drawn; rivets not |
| Finder in the shoe | Bought Synta-style shoe, #8-32 to the plate, reached down the shoe's channel with the finder out | Shoe drawn as a solid block; hole spacing ASSUMED |
| USB hub on the finder cradle bar | Powered 4-port hub (3.5 × 1.2 × 0.8" ASSUMED) on the bar's inner face between the boards, hook-and-loop | Drawn as a box |
| Finder cable | From the axis post down the outer face of the plain D's web (two adhesive clips), through the lightening window below the back wing, under the box's top ring (three clips), down the cradle bar to the hub; 40" | Drawn; clips not |
| Vanes to posts | #10-32 stud through each post, nut outside | Drawn |
| Vanes to hub | Saw slot in the hub wall + two #4-40 pins each | Slot drawn, pins not |
| Secondary holder to hub | 1/4-20 centre bolt on three disc springs; three push screws with balls in vees | Drawn |
| Vee plate to body | Three #8-32 through arc slots; reached with a 9/64 key down the hub bore through three 5/16" access holes in the hub's bottom plate (added 2026-12-13) | Drawn |
| Carrier to body, mirror to carrier | Dowels; RTV pads | Drawn as touching parts |

## Base

| Joint | Held by | In the model |
| --- | --- | --- |
| Tube on the rocker | Gravity on four alt rollers; sideways by the roller-block tabs (0.05" gaps) | Drawn |
| Alt roller blocks to walls | Saddle over the wall top + two 1/4-20 cross bolts, put in from OUTBOARD and tapped into the inboard cheek: there is 0.13" between the block and the mirror box, no room for a nut or a head inboard | Holes only |
| Rollers in blocks | 5/8" shoulder bolts; on the az blocks the head faces OUTBOARD, into the floor cutout's head pocket (it was drawn inboard, 0.1" into the floor, until 2026-12-13) | Drawn |
| Corner gussets (four, 2026-12-15) to wall and floor | Glue on both legs + two #8 × 1-1/2 from outside the wall and two up through the floor, each. Put them in BEFORE the az drive (its cam bracket and spring post cover the front drive-side screws) | Gussets drawn; screws not drawn, pilots in the DXFs |
| Rocker walls, ends, floor | Glue + screws | Not drawn |
| Az roller blocks to floor | Hung through floor cutouts under 1/8" flange plates, four #10-32 into the block cheeks | Plates drawn, screws not |
| Rocker on the ground ring | Gravity on four az rollers; centred by the pivot bolt in an FR6 bearing | Drawn |
| Pivot housing on the floor | Three #6 × 3/4 flat-head wood screws, flush | Holes only (sheet 8) |
| Az track on the ground ring | #8 FHCS, flush | Holes only |
| Ground ring layers and arms | Glue; upper thirds screwed to the arms through four pilots each | Pilots only |
| Hub and arms | Glue + screws | Not drawn |
| Az belt on the ring rim | Glued teeth-out | Drawn |
| Az encoder | Ring disc pressed on the pivot bolt; plate on the disc boss; #8 shoulder screw in the floor | Drawn (sizes partly ASSUMED) |
| Alt drive base plate to the wall | Four 1/4-20 FLAT HEADS, flush (arm plate A runs 0.1" over them); the spring block is screwed on from behind first (two #10-32 flat heads) | Holes only |
| Drive arm on its pivot | Alt: 3/8" stud threaded into the base plate, nyloc outside. Az: 3/8" bolt through the strip. Spacers both sides and between the plates | Drawn |
| Arm plates A and B | Three #10 standoffs; their six screws are FLAT HEADS countersunk flush in the plates' outer faces (plate A runs 0.1" off the base plate, and the motor flange lies over the +3.10 standoff on plate B). In before the motor | Standoffs drawn, screws as holes |
| Motor on plate B | Four #6-32 through the flange | Drawn |
| Pulleys and pinion | Set screws on the shafts | Not drawn |
| Az bracket to the wall | Strip under a 2 × 2 × 1/4 angle (two #10-32), angle to the wall with two 1/4-20 from inside the rocker | Holes only |
| Az extension spring | One hook round the tail spacer, the other in a 3/4 angle on the wall (two #10 flat-head wood screws, put on BEFORE the arm) | Anchor drawn, screws as holes |
| Az arm tail | One 1/4-20 × 1-3/4 SHCS up through striker, plate A, spacer, plate B into the cam follower block | Drawn |
| Lateral tabs (four) on the alt roller blocks | Two #8-32 × 3/8 each into the block's outboard cheek, round the shoulder bolt's head | Holes only |
| Pivot post in the ground hub | 3/8" precision shaft in a reamed 3" × 1/2" 6061 plate under the hub: retaining compound + cross set screw; plate held by four #10 × 1" up into the ply. Nothing on top: the rocker lifts off | Drawn |
| Feet | Three levelling feet, 3/8-16 stud into a threaded insert in the arm, jam nut | Drawn |
| Alt clutch lever | Forked cam on a 1/4" cross pin through the guide rod, which is fixed in the spring block. Grip = a 1/2" bar through both cheeks standing 1.3" outboard of them (as a spacer between the cheeks it sat 0.8" from the D's web at the zenith) | Drawn |
| Az clutch | Eccentric disc on a vertical 3/8" shaft in a bracket whose foot is bolted through the wall (two 1/4-20); it pushes a block screwed on plate B's tail. The handle is clamped on the shaft so that it stands 26° off the wall in both positions (2.2" from the wall at its tip; it lay along the wall 0.45" off it) | Drawn; block screws not |
| Brake rockers | 1/4" shoulder screw: alt into an ear of the base plate, az into a 3/16" strip screwed up into the floor (two #10) | Drawn |
| Brake shoe and pad | Shoe block on two #8 screws through radial slots in the rocker (pad gap adjustment); pad bonded; torsion return spring on the pivot. On az the pad runs on the TOP band of the ring rim with the belt under it (`G["az_pad_z"]`, `G["az_belt_z"]`, 2026-12-13): with the belt on top, lifting the rocker off its post drove the pad into the belt | Drawn |
| Parking lock block | Two 1/4-20 through the drive wall | Holes in the wall DXF; plunger drawn retracted |
| Home switch | Screwed to the lock block | Drawn as a box |
| Servo II, boost (rear end), mini PC, Powerbox, PD adapter (front end) → rocker floor | Lying on the floor inside the rocker: Servo II on four #8 wood screws through the 3/16" holes in its plate (99 × 148 mm pattern) into the floor, the rest on screws or hook-and-loop | Boxes drawn touching the floor; screws not |
| Electronics lids (two) → floor | 1/4" ply lid on four #6-32 standoffs (1-1/8" rear, 1-1/4" front), screws up through the floor | Lids and standoffs drawn, screws as holes |
| Cable holes | Ø0.75 × 2 in the drive wall (y 4.12 and 5.17, 2.97" above the floor), Ø0.6 behind the battery and Ø0.9 under the front horn post in the plain wall, Ø0.5 in the floor at (5.9, −5.3); rubber grommets | Holes drawn and in the DXFs; grommets not |
| Battery | On a 1/2" shelf with two cheeks; four #8 × 1-1/2 from INSIDE the rocker through the plain wall into the cheeks' edges, shelf glued and screwed up into the cheeks; strap | Shelf, cheeks and holes drawn; strap not |

## Cables (solids since 2026-12-13, `cables.py`)

| Cable | Route and what holds it | In the model |
| --- | --- | --- |
| Trunk posts | Two 3/8" standoff posts 2" long on 1/4-20 studs in threaded inserts: one on the plain-side D's outer face ON the altitude axis, one on the plain wall 0.4" past the front horn tip | Drawn; inserts not |
| Rocker lead (USB3 + 12 V) | From the Powerbox along the floor to the plain wall, up its inner face, out through the hole under the horn post, tied to the post, 16" free span to the connectors at the tip of the axis post. The span joins a fixed point to a point on the axis, so it twists 75° and never changes length; cut it 2 % long | Drawn; its slack envelope (1.5" radius at mid-span) is swept |
| Tube trunk | Plugs in at the axis post, down the post, over the D's straight edge, down its inner face, along the corner with the box's top ring, up the 210→150 pole (three hook-and-loop wraps each night), outside the cage's lower ring to the hub | Drawn; wraps and tie mounts not |
| Alt and az motor cables, home switch lead, tray link | From the Servo II across the floor to the drive wall, stacked against the wall in the floor corner (tie mounts), out through the two wall holes beside the drives; the last 6–9" to each motor is a free loop | Drawn; tie mounts not |
| Az encoder lead | Along the floor's underside, up through the floor hole, to the Servo II | Drawn; tie mounts not |
| Battery lead | Through the plain wall behind the battery, down to the floor, to the boost converter | Drawn |
| Heater + NTC lead | Hub to the secondary along a vane edge | NOT drawn (schedule only) |

## Checked by a script, and not

- **Attachment and clashes at one pose:** `assembly_audit.py` (altitude 45°), cables included. A fastener overlap is
  accepted only if the pair is on the reviewed list `audit_fasteners.json`.
- **Reach, at the stage each fastener goes in:** `reach_check.py` with `build_order.py` (22 stages). Every drawn screw
  and every empty fastener hole gets a 4" driver or a 1.2" key along its axis with only the parts of its own stage
  and the stages already in place counted as obstructions. A part drawn over a hole's mouth without its own hole is
  taken as the part the fastener clamps; a part of another assembly that only seats there in the field is not, and
  then the head must be flush (listed in the script's `ACCEPT` with the reason). First runs found: the gib retainer
  screws under their knob, the finder cradle's holes on the pair block's holes, the pad screws under the cell arms
  (the triangles are built up before they go on), the standoff screws under the motor flange.
- **Field controls at every altitude:** the same script gives every knob and lever its finger room on the finished
  scope at 15, 30, 45, 60, 75 and 90°. Knobs need two opposite 60° grips free. The primary's push knobs pass as a
  two-finger grip only: the collimation bolt's spring stack stands 0.1" from each knob's rim on one side.
- **Motion:** `motion_sweep.py`: tube 15–90° every 3° against the base, rocker 360° every 5° against the ground
  board, in drive and with the levers thrown; plus the head stood on every empty hole, the cables, and the free
  cable span's slack envelope.
- **Setup moves:** the same script slides the rocker up off the pivot post, the mirror box down onto the rollers, each
  pole pair into its cups along the pair's bisector, the cage down onto the pair blocks and the cell up out of the
  box. A move fails on any contact that does not exist when seated.
- **Not checked by anything:** rows marked Not drawn (glued wood joints, pulley set screws, tie mounts, the heater
  lead); nuts on the far end of an empty through hole; the order of work inside one build stage; a cable anywhere
  but where it is drawn, tied down; setup moves that are not straight slides. (The gib pins are left out of the
  sweep's pole-pair move; `pole_insertion.py` checks that move with the gibs released.)

## Field setup order (what is undone and done up each night)

1. Ground board down, level with the three feet. Rocker stays on its pivot post (it lifts straight off if needed, in
   either lever position: nothing holds it down but gravity, and the az encoder plate comes off its boss with it).
2. Both clutch levers thrown to hand, so the brakes are on.
3. Mirror box onto the four alt rollers; turn it to the zenith and drop the parking plunger into its bushing.
4. Three pole pairs: cone plugs into the socket cups, six gib knobs.
5. Cage onto the three pair blocks (dowel first), three pair knobs from below.
6. Shroud over the cage's lower ring and down over the box's top ring.
7. Trunk cable: it travels coiled on the cage. Three hook-and-loop wraps down the 210→150 pole, along the corner of
   the box's top ring, up the plain-side D's inner face, over its straight edge, and plug into the rocker lead at
   the post on the altitude axis. The rocker lead stays on the rocker.
8. Finder into its shoe, eyepiece, collimate (three secondary knobs, three primary push knobs).
9. Pull the parking plunger, levers to drive, power on, plate solve.

Take-down is the reverse; the cell lifts out through the top ring only with the truss off.
