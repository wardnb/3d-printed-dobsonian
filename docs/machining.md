# Machining review, part by part

Written by `goto-rebuild/machining_review.py` (2026-12-17); edit the routes there, not here. It is step 1 of three: machining, then build order and
tolerances, then a shop guide. **A setup is one clamping.** The counts are a judgement, not a simulation: no feed, clamp or tool length was tested,
and only the corner and pair blocks have G-code.

**207 made parts, about 340 setups.** 6 of the parts (6 setups) need the rotary axis (Nick, 2026-12-17: no lathe; drill press and rotary on hand).

## Birch

| Part | Qty | From | Machine | Setups each | Held by | Watch |
| --- | --- | --- | --- | --- | --- | --- |
| Altitude D, inner layer | 2 | 18 mm | AltMill | 1 | screws in the waste + tabs | Cut the rim 0.03 oversize |
| Altitude D, outer layers + final rim pass | 2 | 18 mm | AltMill | 2 | screws in the waste + tabs; then the two 3/8 dowels | Glue the layers on the dowels, then one rim pass 1.42 deep with a 1/2 x 1-1/2 bit: the roller strip straddles the glue line. Engrave the scale in that setup |
| Mirror box sides | 2 | 18 mm | AltMill | 2 | screws in the waste + tabs | Two faces: dado inside, bushing seats and countersinks outside. Register the flip on two of the through holes |
| Mirror board | 1 | 18 mm | AltMill | 1 | screws in the waste + tabs | Cut AFTER measuring the dado fit on scrap |
| Box top ring | 1 | 18 mm | AltMill | 1 | screws in the waste + tabs |  |
| Box walls, lid, bottom cover | 4 | 6 and 12 mm | AltMill | 1 | screws in the waste + tabs | Thin ply lifts: screws every 8 in |
| Box cleats and pads | 9 | 18 mm offcuts | saw | 1 | hand | Saw list below: until this review they were on no cut list |
| Rocker walls | 2 | 18 mm | AltMill | 2 | screws in the waste + tabs | Countersinks on both faces of the plain wall. Roller notches now have corner reliefs |
| Rocker floor | 1 | 18 mm | saw, AltMill | 1 | screws in the waste + tabs | 24.06 wide from a 24-3/8 strip: rip it, do not profile it |
| Rocker ends, gussets | 6 | 18 mm | AltMill | 1 | screws in the waste + tabs |  |
| Ground board: hub, arms, ring, lower ring | 10 | 18 mm | AltMill | 1 | screws in the waste + tabs |  |
| Battery shelf, cheeks, electronics lids | 5 | 12 and 6 mm | AltMill | 1 | screws in the waste + tabs | Cheeks: pilots in the back edge by hand |

## Aluminium plate

| Part | Qty | From | Machine | Setups each | Held by | Watch |
| --- | --- | --- | --- | --- | --- | --- |
| Cage rings | 2 | 1/4 x 21" disc (bought) | AltMill | 1 | tape + CA on the spoilboard | Only 0.25 in of disc outside the ring: cut the ring LAST, after the small parts and the arc slots, never screw the rim |
| Focuser board | 1 | ring centre | AltMill | 1 | tape + CA on the spoilboard |  |
| Cell triangles | 3 | ring centre | AltMill, drill press | 2 | tape + CA on the spoilboard | Ball seat countersunk from the other face |
| Finder cradle plates, spacers, yoke | 5 | ring centre, 1/2 plate | AltMill, drill press | 2 | tape + CA on the spoilboard | Yoke and spacers: tapped holes in the edges |
| Drive arm plates | 4 | ring centre | AltMill | 1 | tape + CA on the spoilboard | Motor slots 0.15 wide: 1/8 bit. Four different plates: engrave the name |
| Drive base plate, strip, brake rockers, cam disc, handle | 6 | ring centre | AltMill | 1 | tape + CA on the spoilboard | Base plate only: countersinks on both faces |
| Cam cheeks, track, flange plates, tabs | 14 | 1/8 x 12 x 48 plate | AltMill | 1 | tape + CA on the spoilboard | Track screws now sit beside the roller path, not under it |
| Cell frame | 1 | 1/2 x 17 x 18 (bought) | AltMill | 2 | screws in the waste + tabs | Holes, slots, countersinks and counterbores all from the underside; second setup only to face the insert holes |
| Secondary carrier, gluing jig | 3 | ring centre, 1/2 plate | AltMill | 1 | tape + CA on the spoilboard |  |
| Corner clamp plates | 3 | 3/8 x 2-1/2 bar | AltMill | 1 | tape + CA on the spoilboard | Chamfer the plug slots on the same face |

## Blocks

| Part | Qty | From | Machine | Setups each | Held by | Watch |
| --- | --- | --- | --- | --- | --- | --- |
| Corner blocks | 3 | 2-1/4 square (bought) | AltMill | 3 | vise | Top up: stud hole, then both leaning cups in one 3D program with the block flat (no fixture since 2026-12-18). Underside taps. Corner trim last. Waits for L |
| Pair blocks | 3 | 1-3/4 square (bought) | AltMill | 4 | vise, then two printed fixtures | Waits for L |
| Altitude roller blocks | 4 | 1-1/2 x 2 bar | AltMill, drill press | 4 | vise | Slot 1.19 deep: 1/4 x 1-1/2 bit. Near cheek 0.625, far cheek 27/64 tapped 1/2-13. The arched top is looks only |
| Azimuth roller blocks | 4 | 1-1/2 x 2 bar | AltMill, drill press | 3 | vise | As above, no saddle |
| Cage posts | 4 | 3/4 square (bought) | saw, drill press | 3 | printed end caps and side trough, in the drill press vise | All six posts and rails the same length within 0.003: gang them and face the ends together. End taps: printed drill guide |
| Focuser rails | 2 | 3/4 x 1-1/4 (bought) | saw, AltMill, drill press | 4 | vise for the mill; printed end cap and side trough to drill | Rip to 1/2 |
| Cell load posts | 2 | 5/8 x 2 bar: NOT BOUGHT | saw, AltMill, drill press | 3 | vise | Were nested as 1/2 plate parts by mistake |
| Cell guard posts | 3 | 3/4 square (bought) | AltMill, drill press | 2 | vise |  |
| Cell stiffening bars | 5 | 1/2 x 3/4 bar | saw, drill press | 2 | vise | Drill through the frame as a template. 90 deg ball seat in the top of each arm bar at r 4.14 |
| Spring, tail, park, striker, follower blocks, cam bracket, brake shoes and bracket | 9 | offcuts on hand | AltMill, drill press | 2 | vise |  |
| Wall angle, spring anchor | 2 | bought angle | saw, drill press | 2 | vise |  |
| Vee plate | 1 | 3/16 O1 | AltMill | 2 | vise | Steel: light cuts. Harden after milling |
| Secondary body | 1 | 3 round (bought) | saw, AltMill, drill press | 3 | vise with V jaws for the top, then the printed wedge, bolted through the body's own threads | Drill and tap the top first: those threads hold it on the wedge for the 45 deg face |
| Corner clamp test block | 1 | 1-3/4 square (bought), the last 3.4 in | AltMill, drill press | 2 | vise | Straight cups: no tilted fixture and no final pole length. First run of the cup G-code |
| Push plates | 3 | 1/4 x 2 steel flat bar, 9 in (to buy) | saw, drill press | 1 | vise | Steel: sawn and drilled, not routed. Tapped 1/4-20 and 4 x #10-32. The DXF is a 1:1 drilling pattern |

## Round parts

| Part | Qty | From | Machine | Setups each | Held by | Watch |
| --- | --- | --- | --- | --- | --- | --- |
| Pole plugs | 6 | 1-3/8 round (bought) | rotary axis | 1 | chuck + centre | The clamp lip and 60 deg cone in one setup |
| Cage diagonals | 6 | 1/2 round: NOT BOUGHT | saw, drill press | 3 | printed saw sleeve, then the printed drill block | Saw both ends without turning the rod: the flats must be parallel. Holes 0.38 deep at most |
| Side struts | 2 | 3/4 round: NOT BOUGHT | saw, drill press | 4 | printed saw sleeve (left and right), then two printed drill blocks | Cut the ring end to fit on the scope: its flat is turned 49 deg from the other |
| Spider hub | 1 | 3 round (bought) | AltMill, drill press, hand | 3 | vise with V-jaws | Bore and outline can be milled, no lathe. Vane slots: hacksaw up to 0.035 wide is fine, epoxy fills it and the pins locate |
| Pivot plate, bearing housing | 2 | slices of stock on hand | AltMill | 1 | vise | Bores can be milled |
| Pivot balls of the cell | 3 | 3/8 steel balls (to buy) | hand | 1 | bonded into the arm bars | No post since 2026-12-17: the seat is cut in the bar |
| Spacers, studs, shafts (sheet 9) | 16 | rod | saw, drill press | 2 | printed rod block on the drill press | No turning: leave the rod at its bought diameter (3/4 for 0.70, 5/8 for 0.60), drill the bore on centre, face the ends square and gang parts that must match in length. Threads on the pivot stud: 3/8-16 die |
| Ballast, trunk posts, pointer | 4 | brass, 3/8 rod | saw, drill press | 2 | vise |  |
| Carbon poles | 6 | Rock West 45562 (bought) | saw | 1 | printed saw sleeve | Abrasive or diamond blade, wet, mask. Waits for L |

## Other

| Part | Qty | From | Machine | Setups each | Held by | Watch |
| --- | --- | --- | --- | --- | --- | --- |
| Spider vanes | 4 | 0.020 stainless strip | hand | 1 | between two bars | Shear and file |
| Roller strips | 2 | 1/16 x 5/8 bar | hand | 1 | strap clamp on the rim | Bond after the final rim pass |
| Cell pads, brake pads | 11 | Delrin, cork | saw, drill press | 1 | hand |  |
| Alignment bar (a tool) | 1 | 1/2 square (to buy) | saw, drill press | 3 | vise | Never left on the scope |
| Baffle and clips | 9 | Kydex, ASA | hand, 3D printer | 1 | hand |  |

## Saw list: box cleats and pads (18 mm offcuts)

| Size, in | Qty |
| --- | --- |
| 0.38 x 0.71 x 0.71 | 1 |
| 0.71 x 0.71 x 3.51 | 2 |
| 0.71 x 0.71 x 7.78 | 1 |
| 0.71 x 0.71 x 7.91 | 2 |
| 0.71 x 1.15 x 20.26 | 1 |
| 0.71 x 1.50 x 3.00 | 2 |

## Bar stock

| Bar | Length bought | Needed, with saw cuts |
| --- | --- | --- |
| 1-3/4 square | 20 in | 19.9 in |
| 3/4 x 1-1/4 | 36 in | 21.0 in |
| 3 round | 6 in | 4.6 in |
| 2-1/4 square | 12 in | 11.5 in |
| 3/4 square | 48 in | 43.7 in |
| 1-1/2 x 2 | 18 in | 16.6 in |
| 1-3/8 round | 48 in | 25.3 in |
| 1/2 round, 12 in | 12 in | 3.4 in |
| 1/2 round, 72 in | 72 in | 60.7 in |
| 3/4 round | 24 in | 19.4 in |
| 5/8 x 2 | 12 in | 8.1 in |

## Faults found by this review (2026-12-17), all fixed in the files

| Fault | Fix |
| --- | --- |
| The roller notches in the rocker walls and the four floor cutouts had square corners. A 1/4" bit leaves them round, and the square-ended blocks have 0.02" of room: the altitude blocks would have stood about 0.06" high, the azimuth blocks would not have gone in | Corner reliefs in both wall files and the floor file; `seats()` tests the walls the way the bit cuts them |
| The two mirror-cell load posts (2.00 × 0.60 bar, 3.86 tall) were nested as 1/2" plate parts, and no stock for them was on the list | File removed; 5/8 × 2 × 12" bar added to the buy list |
| The azimuth rollers ran over the five screw heads in every track segment | #6 screws beside the roller path, inside and outside by turns |
| The D's bolt holes left 0.005" all round, but glued-in wood inserts wander about 0.015" (ASSUMED) | Holes 0.281"; the two dowels locate, the bolts only clamp |
| The altitude roller blocks' cross bolts left 0.07" of metal to the cheek's edge | Moved to the middle of the saddle: 0.12" |
| Drawing sheet 4 called the axle hole 5/8" right through a cheek that also has to be tapped 1/2-13 | Callout corrected |
| The buy list had the old side-strut tube length (6.98", now 5.63") and tools for the retired gib clamps; the box cleats were on no cut list | Corrected; saw list above |

Leave out the smallest cleat (0.38" long): it is a sliver left by the strut screw's clearance.

## Process steps that were written nowhere

- **D rims:** two glued layers never line up to a thousandth, and the 5/8" roller strip straddles the joint. Cut both 0.03" oversize, glue on the dowels, then take the rim to size through both layers in one pass.
- **D to box:** do not trust two separately drilled patterns for the drill bushings. Cut their seats 0.015" over size, put the waxed dowels through the D into the bushings, and let epoxy set them in place.
- **Posts and rails:** gang all six and face the ends together; their equal length is what makes the rings parallel.
- **Cage rings:** small parts and slots first, the ring's inside edge next, its outside edge last.
- **Offcuts cover all the small drive blocks:** nothing to buy for them.

## Simplifications

1. **Done 2026-12-17 (Nick: "Sure"; no lathe): cage diagonals are six solid 1/2" rods and the side struts two solid 3/4" rods**, sawn at an angle and tapped, in place of tubes with sixteen turned, glued plugs. Cage drift 0.004 mm (was 0.006); diagonals 1.09 lb; struts 0.36 lb each; tube yaw on the rocker 15.9 Hz at 15° (was 15.6). Only the six pole plugs are still turned, on the rotary.
2. **Open:** roller blocks with a plain chamfer instead of the arched top saves a shaped pass on eight blocks. Looks only.

## Not checked here

Feeds, clamp positions and tool reach (except the corner and pair blocks); how the birch moves; order of work and glue-ups (step 2); stacked errors (step 2).
