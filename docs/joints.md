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
| Electronics box on the rocker | Mount is two placeholder strips; box size, position, cable exits and the 12→24 V boost are not laid out |
| Alt and az cam levers, brake shoes, zenith parking lock, home switch | The alt lever is a placeholder block that overlaps the 32T pulley and a standoff in the model |
| Light baffle and shroud | The baffle is a shell with no fixing; it needs slits for the 45° and 315° vanes; the shroud is not modelled at all |
| Focuser to board | FTF2015 base bolt circle not measured. The placeholder focuser's knobs run into a board rail: measure knob position and diameter |
| Pair-block knob thread | The 1/4-20 stud passes through the 1/4" lower ring; what it threads into (clinch nut, insert, or the block above at 150° and 270°) is not decided |
| Cables | USB3 + 12 V trunk, dew heater lead through the spider, motor and encoder cables: none are modelled, so no sweep can check them |
| Pivot stud in the ground hub | How the 3/8" bolt is fixed in the hub (nut and washer under it, in the 0.75" under the board) is not drawn |
| Feet | Three Ø2" feet under the arms: type and fixing not chosen |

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
| Pair block to cage lower ring | One knob on a 1/4-20 stud + one 1/4" dowel | Drawn; thread above the ring NOT DESIGNED |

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
| Finder in the shoe | Bought Synta-style shoe, #8-32 to the plate | Shoe drawn; hole spacing ASSUMED |
| Vanes to posts | #10-32 stud through each post, nut outside | Drawn |
| Vanes to hub | Saw slot in the hub wall + two #4-40 pins each | Slot drawn, pins not |
| Secondary holder to hub | 1/4-20 centre bolt on three disc springs; three push screws with balls in vees | Drawn |
| Vee plate to body | Three #8-32 through arc slots | Heads drawn; they do not reach the body in the model |
| Carrier to body, mirror to carrier | Dowels; RTV pads | Drawn as touching parts |

## Base

| Joint | Held by | In the model |
| --- | --- | --- |
| Tube on the rocker | Gravity on four alt rollers; sideways by the roller-block tabs (0.05" gaps) | Drawn |
| Alt roller blocks to walls | Saddle over the wall top + two 1/4-20 cross bolts | Holes only |
| Rollers in blocks | 5/8" shoulder bolts | Drawn |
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
| Electronics box | Placeholder strips | NOT DESIGNED |

## Not yet checked by any script

- **Reach and assembly order.** Can each screw be reached with a tool, and can each part go on in sequence? The
  gib-knob problem found on 2026-11-08 was this kind of fault. Nothing tests it.
- **Motion with everything installed.** Bearings against the rocker are swept at 15/45/90°, and the az drive
  through 360°. The audit itself runs at one pose (altitude 45°). The finder, focuser, cables and brake are not
  swept.
- **Fastener overlap rule.** The audit accepts any shared volume where one of the two parts is a fastener or
  shaft, because most holes are not drawn. A screw running into the wrong part would pass.
