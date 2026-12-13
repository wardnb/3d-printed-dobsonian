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
| Small parts with no drawing yet | Brake shoe block, az striker, az cam bracket, parking-lock block, electronics cover, battery shelf: they are solids in the STEP but have no DXF or dimensioned sheet |

Everything else that was on this list is designed and drawn (2026-12-12/13). Cables and the shroud are not solids:
their routes and sizes are in `out/audit/soft_parts.json` (`soft_parts.py`).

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
| D bearings to box | Two 3/8" dowels in drill bushings + six 1/4-20 into threaded inserts (`rocker.BEARING_HOLES`) | Holes only |
| D bearing layers | Glue | Not drawn |
| Roller track strips on the D rims | Epoxy, no screws | Drawn |
| Alt belt on the rim | Glued teeth-out | Drawn |

## Tube: truss

| Joint | Held by | In the model |
| --- | --- | --- |
| Socket block to stub | Bears on the stub end; turned spigot bonded into the stub bore | Drawn |
| Spigot to socket block | Bonded in a register + 1/4-20 × 1-3/4 SHCS from below | Drawn |
| Pole plug in socket cup | 60° cone, pulled down by the gib clamp (gib pin, knob, retainer plate) | Drawn |
| Plug to pole | Bonded into the bore | Drawn |
| Pole to pair block | Bonded 1.08" deep | Drawn |
| Pair block to cage lower ring | One knob, hung 2-3/4" under the block on a 1/2" extension (straight under the block it was pinched between the poles), on a 1/4-20 stud captive in the block + one 1/4" dowel; the stud screws up into a 1/4-20 Helicoil (1 D) in the ring and ends flush with its top | Drawn; Helicoil hole (17/64) in the ring DXF |

## Tube: upper cage

| Joint | Held by | In the model |
| --- | --- | --- |
| Rings to the four posts | 1/4-20 into each post end, 8 screws | Holes only |
| Diagonal node and clevis blocks | 1/4-20 to the ring; clevis blocks to the post side faces | Holes only |
| Diagonal tubes in their blocks | Ends seated in the blocks, cross-pinned or bonded | Seats drawn; pin or bond not decided |
| Board rails to rings | 1/4-20 into the rail ends, 4 screws | Holes only |
| Focuser board to rails | Three push-pull pairs (1/4-20 pull + set-screw push) | Drawn since 2026-12-12 |
| Focuser to board | Base screws | NOT DESIGNED (bolt circle unmeasured) |
| Finder cradle blocks to rings | #10 FHCS through each ring, two per block | Holes only |
| Cradle bar to blocks | #10 FHCS, two per end | Holes only |
| Tilt plate on the bar | Three ball-point set screws, two clamp screws, two yaw screws in the yoke | Drawn since 2026-12-12 |
| Baffle to rings | 0.04" Kydex sheet on eight clips (four per ring), one #6-32 per clip tapped into the ring; sheet riveted or taped to the clips | Drawn; rivets not |
| Finder in the shoe | Bought Synta-style shoe, #8-32 to the plate | Shoe drawn; hole spacing ASSUMED |
| Vanes to posts | #10-32 stud through each post, nut outside | Drawn |
| Vanes to hub | Saw slot in the hub wall + two #4-40 pins each | Slot drawn, pins not |
| Secondary holder to hub | 1/4-20 centre bolt on three disc springs; three push screws with balls in vees | Drawn |
| Vee plate to body | Three #8-32 through arc slots; reached with a 9/64 key down the hub bore through three 5/16" access holes in the hub's bottom plate (added 2026-12-13) | Drawn |
| Carrier to body, mirror to carrier | Dowels; RTV pads | Drawn as touching parts |

## Base

| Joint | Held by | In the model |
| --- | --- | --- |
| Tube on the rocker | Gravity on four alt rollers; sideways by the roller-block tabs (0.05" gaps) | Drawn |
| Alt roller blocks to walls | Saddle over the wall top + two 1/4-20 cross bolts | Holes only |
| Rollers in blocks | 5/8" shoulder bolts; on the az blocks the head faces OUTBOARD, into the floor cutout's head pocket (it was drawn inboard, 0.1" into the floor, until 2026-12-13) | Drawn |
| Rocker walls, ends, floor | Glue + screws | Not drawn |
| Az roller blocks to floor | Hung through floor cutouts under 1/8" flange plates, four #10-32 into the block cheeks | Plates drawn, screws not |
| Rocker on the ground ring | Gravity on four az rollers; centred by the pivot bolt in an FR6 bearing | Drawn |
| Pivot housing on the floor | Screws | Not drawn |
| Az track on the ground ring | #8 FHCS, flush | Holes only |
| Ground ring layers and arms | Glue; upper thirds screwed to the arms through four pilots each | Pilots only |
| Hub and arms | Glue + screws | Not drawn |
| Az belt on the ring rim | Glued teeth-out | Drawn |
| Az encoder | Ring disc pressed on the pivot bolt; plate on the disc boss; #8 shoulder screw in the floor | Drawn (sizes partly ASSUMED) |
| Alt drive base plate to the wall | 1/4" bolts (`drive.wall_holes`) | Holes only |
| Drive arm on its pivot | 3/8" shoulder bolt, spacers, nyloc | Drawn |
| Arm plates A and B | Three #10 standoffs | Drawn |
| Motor on plate B | Four #6-32 through the flange | Drawn |
| Pulleys and pinion | Set screws on the shafts | Not drawn |
| Az bracket to the wall | Angle + screws | Not drawn |
| Pivot post in the ground hub | 3/8" precision shaft in a reamed 3" × 1/2" 6061 plate under the hub: retaining compound + cross set screw; plate held by four #10 × 1" up into the ply. Nothing on top: the rocker lifts off | Drawn |
| Feet | Three levelling feet, 3/8-16 stud into a threaded insert in the arm, jam nut | Drawn |
| Alt clutch lever | Forked cam on a 1/4" cross pin through the guide rod, which is fixed in the spring block | Drawn |
| Az clutch | Eccentric disc on a vertical 3/8" shaft in a bracket whose foot is bolted through the wall (two 1/4-20); it pushes a block screwed on plate B's tail | Drawn; block screws not |
| Brake rockers | 1/4" shoulder screw: alt into an ear of the base plate, az into a 3/16" strip screwed up into the floor (two #10) | Drawn |
| Brake shoe and pad | Shoe block on two #8 screws through radial slots in the rocker (pad gap adjustment); pad bonded; torsion return spring on the pivot | Drawn |
| Parking lock block | Two 1/4-20 through the drive wall | Holes in the wall DXF; plunger drawn retracted |
| Home switch | Screwed to the lock block | Drawn as a box |
| Electronics panel | Four 1/2" standoffs + 1/4-20 bolts at the plain wall's four holes | Drawn |
| Servo II, boost, mini PC, Powerbox on the panel | Screws or straps to the panel | Drawn as boxes touching the panel |
| Electronics cover | Five-sided shell over the panel, open along the bottom edge where the cables leave; two screws into the panel's top edge | Shell drawn, screws not |
| Battery | Stands on a 1/2" shelf on two cleats on the plain wall's outer face; strap | Shelf drawn; strap and shelf screws not |

## Checked by a script, and not

- **Attachment and clashes at one pose:** `assembly_audit.py` (altitude 45°). Since 2026-12-13 a fastener overlap is
  accepted only if the pair is on the reviewed list `audit_fasteners.json` (91 pairs, each looked at); a new one
  fails until it is reviewed and added with `--pairs --accept-fasteners`. The first review found the az roller
  bolt heads inside the floor.
- **Motion:** `motion_sweep.py` turns the whole tube from 15° to 90° every 3° against everything on the base, and
  everything on the rocker through 360° every 5° against the ground board, in drive and again with both clutch
  levers thrown. It reports any pair closer than 0.10" that is not on its list of pairs meant to run close. First
  run found the battery, then drawn on the floor, inside the mirror box's sweep.
- **Reach:** `reach_check.py` tests every drawn screw for a 4" driver or a 1.2" key along its axis, and every knob
  and lever for 0.45" of finger room. First run found the pair-block knobs pinched between the poles, the secondary's
  clocking screws under solid hub plate, and a brake adjusting screw buried under the arm.
- **Not checked by anything:** fasteners that are not drawn (the "holes only" rows above); the order parts go on
  in; cable snagging (cables are a schedule, not solids); poses other than 45° for reach.

## Field setup order (what is undone and done up each night)

1. Ground board down, level with the three feet. Rocker stays on its pivot post (it lifts off if needed: nothing
   holds it down but gravity, and the az encoder plate comes off its boss with it).
2. Both clutch levers thrown to hand, so the brakes are on.
3. Mirror box onto the four alt rollers; turn it to the zenith and drop the parking plunger into its bushing.
4. Three pole pairs: cone plugs into the socket cups, six gib knobs.
5. Cage onto the three pair blocks (dowel first), three pair knobs from below.
6. Shroud over the cage's lower ring and down over the box's top ring.
7. Trunk cable: plug in at the cage hub; it stays clipped at the D and the wall horn.
8. Finder into its shoe, eyepiece, collimate (three secondary knobs, three primary push knobs).
9. Pull the parking plunger, levers to drive, power on, plate solve.

Take-down is the reverse; the cell lifts out through the top ring only with the truss off.
