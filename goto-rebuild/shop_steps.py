"""Shop steps for every made part (names as in machining_review.R). Read by build_shop_guide.py, which stops if a part has none.
s = steps, g = printed guides (shop_guides.py), d = drawing sheets, hold = a reason this part must wait although its job is open."""
S = {}


def p(name, steps, g="", d="", hold=""):
    S[name] = dict(s=[x.strip() for x in steps.strip().split("\n")], g=g.split(), d=d.split(), hold=hold)


# ---------------------------------------------------------------- plate
p("Cage rings", """
Centre the 21 in disc on the table: only 0.25 in of metal is spare outside the ring. Check the corners of travel with the spindle off.
Tape and CA glue the whole disc down. No screws in the rim.
Cut the small parts nested in the middle first (cut plan page), while the disc is still whole.
Drill the small holes, then the arc slots, then the ring's inside edge. Cut the outside edge LAST.
Lower ring: underside up. Countersink the two #10 holes at the 270 position. Ream the three 1/4 dowel holes.
Lower ring: thread inserts go in the three 17/64 holes (STI tap, 1/4-20, one diameter long).
Tap the four small holes in each ring 6-32. Mark the focuser side and the up side on both rings.
""")
p("Focuser board", """
Cut from the middle of a ring disc: holes first, then the 2.75 in opening, outline last.
Tap the four holes round the opening 8-32. Tap the four near the edges 1/4-20.
Try the focuser base on it before you take the tape off.
""")
p("Cell triangles", """
Cut three from the middle of a ring disc.
On the drill press, turn each one over and countersink the centre hole at 90 deg for the 3/8 ball. Stop when the ball sits steady; make all three the same depth.
Countersink the three pad holes on the same face until a 10-32 flat head sits just under flush: the bar is only 0.12 in below.
Tap the Delrin pads 10-32 and screw them on with 3/8 flat heads and a drop of epoxy.
""", hold="Pad holes: first send a photo of the bare back of the mirror, so the pads can go under its glass pucks")
p("Finder cradle plates, spacers, yoke", """
Cut the cradle bar, tilt plate, spacers and yoke. Countersink the bar's outer face.
Drill and tap the edge holes of the yoke and spacers in the vise, 10-32.
Fit the finder shoe to the tilt plate before you drill its two holes: the spacing is assumed.
""")
p("Drive arm plates", """
Four DIFFERENT plates: A and B for each axis. Engrave or scribe the name on each as it comes off.
Outer face up. Drill the small holes, then bore for the bearings. Use a 1/8 bit for the motor slots (0.15 wide).
Creep up on the 0.866 (22 mm) bores: the F608 bearing should push in by hand with no shake.
Countersink, then cut the outlines.
""")
p("Drive base plate, strip, brake rockers, cam disc, handle", """
Cut all six with the front face up. Engrave the names.
The base plate also has two countersinks on the BACK: turn it over for those.
Tap as noted on each drawing. Press the bronze bushings into the two brake rockers.
""")
p("Cam cheeks, track, flange plates, tabs", """
All from the 1/8 x 12 x 48 plate, taped and glued down.
Cut the four track segments with the countersunk face up; every screw head must end up flush or just below.
Break the ends of the track segments lightly: the rollers cross those joints.
Bond 1/16 PTFE on the standing part of each tab, on the side that faces the D.
""", d="8")
p("Cell frame", """
Underside up, screws in the waste at the corners of the 1/2 plate.
All holes, slots, countersinks and counterbores come from this one side.
Drill and ream first, pockets next, outline last with tabs.
Turn it over only to face round the insert holes.
The three 0.272 holes are tap size for solid metal. This plate is cast, so open them to the drill your 5/16-24 insert kit names (often 21/64) and fit steel inserts.
""")
p("Secondary carrier, gluing jig", """
Cut the carrier and the jig bridge from 1/4 plate, the jig base from 1/2 plate.
Tap the three carrier holes 8-32. Ream the dowel hole and leave the short slot as cut: the slot lets the two dowels slip on.
Try the carrier on the holder body before any glue.
""")
p("Corner clamp plates", """
Tape the 3/8 x 2-1/2 bar down, underside up.
Cut the plug slots and the centre slot, then chamfer both plug slots on this same face.
Make ONE first, for test A. Make the other two after it passes.
""", d="2")
# ---------------------------------------------------------------- blocks
p("Corner blocks", """
Do not cut until the pole length is fixed: the G-code stops itself until then.
Face to size, 3.6 x 2.0. Clamp it flat in the vise, top up, long side along X, and mark the side away from you OUT.
Drill the stud hole. Without unclamping, zero on the top face at the left front corner and run the cup program: corner_point.nc for the 90 block, corner_back.nc for the other two.
The program roughs both cups with the 1/4 flat, stops for the 1/8 ball (0.9 in stickout), then finishes both. No printed fixture.
Turn it over, drill and tap the underside. Saw the corner trim of the 210 and 330 blocks last.
Cut ONE and try it with two plugs and a clamp plate, then cut the other two.
""", d="1")
p("Corner clamp test block", """
Saw 3.25 in from the 1-3/4 square bar and face it to 3.20 x 1.75 x 1.70.
Top up in the vise: drill the stud hole 17/64 and fit the 1/4-20 thread insert at the bottom of it.
Zero on the MIDDLE of the top face, long side along X. Run corner_test_cup_left.nc, then corner_test_cup_right.nc (in out/tests). Try them in foam or birch first.
Underside: drill the four #7 holes 0.42 deep and tap 1/4-20.
Epoxy and screw it to a 10 x 10 in piece of scrap 18 mm birch, with four 1/4-20 x 1 screws from below. Leave it overnight.
""", d="14")
p("Push plates", """
Saw three pieces 2.75 long from 1/4 x 2 steel flat bar. File the ends square and break the edges.
Tape the paper drawing on, or print the DXF 1:1. Centre-punch the six holes.
Drill press: 11/32 for the bolt, #7 for the push screw, #21 for the four screws. Clamp the plate; steel grabs.
Tap 1/4-20 and four #10-32, straight through, with oil. Start each tap in the drill press chuck, turned by hand.
Paint or cold-blue them: bare steel rusts.
Fit them AFTER the bushings are set: push screw up through the board, plate on the board's underside, mark and drill the four board holes through the plate if the routed ones do not line up.
Bed each plate in epoxy and pull it up with four #10-32 x 1 flat heads from the top. Wax the push screw so it does not get glued in.
""")
p("Pair blocks", """
Do not cut until the pole length is fixed.
Face to size, drill the top face (stud hole 17/64 for a thread insert, dowel hole reamed 1/4).
Bolt on the printed left fixture and bore; then the right fixture.
Try a real tube end in each bore. It should drop in with a little room for glue.
""")
p("Altitude roller blocks", """
Saw four at 2.3 in from the 1-1/2 x 2 bar. Face to 1.40 wide and 2.20 tall.
Mill the 0.45 slot 1.19 deep with the long 1/4 bit, in shallow passes.
Turn over and mill the 0.73 saddle 0.50 deep. Measure the real birch first: the block has to slide on.
Drill the axle hole 5/8 through the near cheek and 0.08 into the far one; then 27/64 right through the far cheek and tap 1/2-13.
Drill the two cross holes: tap 1/4-20 on the inside cheek, clearance on the outside one. Tap the two 8-32 holes for the side tab.
""", d="4", hold="Saddle width: measure the birch first. The rest can be cut now")
p("Azimuth roller blocks", """
Saw four at 1.6 in. Face to 1.40 wide and 1.50 tall.
Slot and axle hole exactly as on the altitude blocks.
Drill and tap four 10-32 holes, 0.6 deep, in the face away from the slot. Use a flange plate as the template.
""", d="4")
p("Cage posts", """
Saw four a little over 7.5 in. Face them together with the two focuser rails so all six are the same length within 0.003. This is what makes the rings parallel.
Ends: slip the printed cap over the post and drill with a #7 bit, 0.60 deep. Tap 1/4-20, 0.5 deep, both ends.
Inner face: lay the post in the printed trough against the stop. Drill #7 right through at the far hole, and #21 by 0.55 deep at the middle one. Tap the middle hole 10-32.
Mark the end that was against the stop: it goes on the LOWER ring.
""", g="end_cage_post side_cage_post", d="10")
p("Focuser rails", """
Rip the 3/4 x 1-1/4 bar to 1/2 thick. Face to the same length as the posts, in the same clamping.
Ends: printed cap, #7 bit, 0.60 deep, tap 1/4-20.
Trough: drill the two 0.257 holes through both rails. Drill the third hole (#7, tap 1/4-20) in ONE rail only: it holds the brass weight.
""", g="end_focuser_rail side_focuser_rail", d="10")
p("Cell load posts", """
Saw two at 3.95 in from the 5/8 x 2 bar. Mill to 0.60 thick and 3.86 tall.
Clip the two outer corners as drawn, so the cell can lift out of the box.
Tap two 1/4-20 in the bottom and two 8-32 in the face. Screw on the Delrin face with its heads below the surface.
""", d="13")
p("Cell guard posts", """
Saw three at 4.15 in from the 3/4 square bar.
Mill each down to a 1/2 square post, leaving the thin tab at the top.
Drill #21 by 0.60 deep in the bottom, tap 10-32. Glue thin felt or cork under the tab.
""", d="13")
p("Cell stiffening bars", """
Saw three bars 6.2 in and two about 2.7 in from the 1/2 x 3/4 bar. Mitre the short ones to the plan drawing.
Clamp each bar on the frame on its 1/2 edge and drill #21 through the frame's holes into it, 1/2 deep. Tap 10-32.
Roughen both faces, then epoxy and screw on the same day.
Long bars only: mark the top 2.44 in from the inner end (4.14 from the cell's centre) and cut a 90 deg seat there with a countersink in the drill press, until a 3/8 ball stands 0.25 in above the bar.
""")
p("Spring, tail, park, striker, follower blocks, cam bracket, brake shoes and bracket", """
Nine small blocks from offcuts. Sheets 5 to 7 give every face.
Square the blanks in the vise first, then drill. Ream the 1/4 and 3/8 bores: the rods must slide.
Cut the curved edges of the brake shoes from their DXF files, then bond on the cork-rubber pads.
Bag each axis separately with its screws.
""", d="5 6 7")
p("Wall angle, spring anchor", """
Saw 1 in of 2 x 2 x 1/4 angle and a short piece of 3/4 angle. Trim the legs to the sheet.
Drill the wall angle through the bracket strip, with the two clamped together.
""", d="6")
p("Vee plate", """
Steel: light cuts and plenty of oil. Cut the outline and the holes.
Mill the three 90 deg vees with a V bit, all three to the same depth.
Harden and temper AFTER milling. Check it is still flat; rub it on fine paper on glass if not.
""")
p("Secondary body", """
Saw about 2.5 in of the 3 in round bar. Square one end: this is the top.
In the vise with V jaws, drill the top: one #7 hole on the exact centre, 0.60 deep, and three #29 holes 0.25 deep. Tap 1/4-20 and 8-32. Mill the pockets between them.
Saw off most of the 45 deg waste, staying 1/8 in clear.
Bolt the body into the printed wedge through its own threads, from the back. Then screw the wedge to the table.
Mill the sloping face level, in light passes, until it is {wedge_h} in above the table.
Without moving it, drill the carrier holes from sheet 12: zero on the straight edge and midway between the two sides.
Counterbore the three screw holes from the round side on the drill press.
""", g="wedge_secondary_body", d="12")
# ---------------------------------------------------------------- round parts
p("Pole plugs", """
Measure the bore of all six tube ends at least 1 in deep. The shank must be just under the smallest reading.
Chuck the bar in the rotary with the far end on a centre. Rough it, then one fine spiral pass over cone, shoulder, lip and shank.
Make TWO first, with the 1.100 shank, for test A and the tube end already measured. Make the other four after the test passes.
""", d="3", hold="The rotary program is not written yet: measure the height of the chuck's centre above the table and tell Claude. Four of the plugs also wait for the five unmeasured tube ends")
p("Cage diagonals", """
Rough-cut six pieces at 10 in from the 1/2 in rod.
Push a rod through the printed saw sleeve until it shows at both ends. Tighten both bolts. Do not touch them again until both ends are cut.
Saw along each end face of the sleeve. Each cut is left 0.02 in long.
File the ends down, still parallel, until calipers read 7.490 to 7.500 square across the two flats. Never long.
Push the flat end into the drill block until it sits on the floor of the pocket: that also turns the rod the right way. Nip the side screw.
Drill #21 with the collar set 1.18 in up from the drill's TIP. No deeper, or it breaks out of the side. Do both ends.
Tap 10-32 by hand, finishing with a bottoming tap.
""", g="saw_cage_diagonal drill_cage_diagonal", d="11")
p("Side struts", """
Wait until the Ds are on the box: the model may still move by a little.
Clamp the 3/4 in rod in its own sleeve, left or right, and saw both ends without moving it.
File the D end flat. Push it into the D-end drill block; drill #7 with the collar 1.22 in up from the tip. Tap 1/4-20.
Screw that end to the D and check the other end against the box's top ring. File until it sits flat.
Ring-end drill block: #7, collar 1.38 in up from the tip. Tap 1/4-20.
""", g="saw_side_strut_right saw_side_strut_left drill_strut_D_end drill_strut_ring_end", d="7")
p("Spider hub", """
Saw 1.15 in of the 3 in round bar. Mill both faces, the 1.5 in bore and the 2.6 in outside.
Drill the holes in the bottom plate and the three push-screw holes; tap those 1/4-28 in the bottom 0.5 in only.
Saw the four vane slots 0.25 deep. A slot a little wide is fine: epoxy fills it and the pins locate the vane.
Drill the pin holes with each vane sitting in its slot.
""", d="12")
p("Pivot plate, bearing housing", """
Saw slices from stock on hand and face them.
Pivot plate: drill and ream 3/8 square to the face. A loose fit here shows up as pointing error.
Housing: bore 0.875 until the FR6 bearing pushes in by hand.
Drill and tap the 10-32 cross hole in the pivot plate's rim.
""", d="8")
p("Pivot balls of the cell", """
There are no pivot posts: each 3/8 ball sits in a seat cut in the top of its arm bar.
After the bars are glued on, set a ball in each seat and check all three stand 0.25 in above the bar within 0.003.
Deepen a high seat a touch, then bond the balls in.
""", d="13")
p("Spacers, studs, shafts (sheet 9)", """
Leave every rod at the size you bought it. Nothing here needs turning.
Drill the end holes in the printed block: the pocket is marked with the drill.
For the thin spacers, drill the rod deep first, then saw off slices and face them.
Face the six arm standoffs and the two 0.80 spacers together so they match within 0.003.
Cut the 3/8-16 threads on the pivot stud with a die.
""", g="end_round_rods", d="9")
p("Ballast, trunk posts, pointer", """
Ballast: 1.38 in of 1.75 in brass, tapped 1/4-20 through the centre.
Trunk posts: two pieces of 3/8 rod, 2.00 in, one end drilled #7 in the printed block and tapped 1/4-20.
Pointer: 1/16 x 0.70 brass strip, the tip filed to a point.
""", g="end_round_rods", d="11 13")
p("Carbon poles", """
Do not cut until the mirror's focal length and the corrector are both measured.
Wrap the cut line with tape. Clamp the tube in the printed sleeve with the line at its end face.
Cut wet with a diamond or abrasive blade. Wear a P100 mask: carbon dust is harmful.
Two poles come out of each tube. There are two lengths: mark each pole with its position.
""", g="saw_carbon_pole")
# ---------------------------------------------------------------- birch
p("Altitude D, inner layer", """
Cut two. Keep the rim 0.03 in oversize.
Drill the two 3/8 dowel holes and the bolt holes in the same clamping as the outline.
""")
p("Altitude D, outer layers + final rim pass", """
Two DIFFERENT outer layers, drive side and plain side. Outer face up. Cut the counterbores; rim 0.03 oversize.
Glue each to an inner layer on two waxed 3/8 dowels. Clamp overnight.
Put the glued D back on its dowels and take the rim to 14.000 in one pass through both layers.
Plain side, same clamping: engrave the altitude scale with a V bit.
""")
p("Mirror box sides", """
Cut a test dado in scrap and try the mirror board in it.
Inner face up: dado, holes, outline. Turn over on two of the holes for the countersinks.
Leave out the D0.500 and D0.375 BOTTOM layers: those holes are drilled through the Ds after the tube is weighed.
""")
p("Mirror board", "Cut after the dado test on scrap.\nBore the three bushing holes 0.515: the bushings are set in epoxy later, flange on top, with the cell's own bolts as the jig.\nThe three 0.375 holes only pass the push screws and their snap-on tips; the twelve small holes are countersunk on the mirror side for the push-plate screws.")
p("Box top ring", "Top face up. Holes and countersinks first, then the 18 in opening, then the outline.\nTry the cell frame through the opening.")
p("Box walls, lid, bottom cover", "Thin plywood lifts: a screw every 8 in through the waste.\nOuter face up. Drill, countersink, cut out.")
p("Box cleats and pads", "Saw from 18 mm offcuts to the saw list in docs/machining.md.\nLeave out the 0.38 in piece: it is a sliver.")
p("Rocker walls", "Two DIFFERENT walls. Roller notches and their corner reliefs first, then holes, then outline.\nPlain wall: countersinks on both faces. Turn it over on two of the holes.\nTry a finished roller block in every notch before the wall leaves the table.", hold="Wall height waits for the weighed tube")
p("Rocker floor", "Rip to 24.06 wide on the table saw; do not profile the long edges.\nUnderside up: cutouts with their corner reliefs, then the holes and countersinks.\nMeasure the encoder disc before you cut the shallow pocket.")
p("Rocker ends, gussets", "Two ends and four gussets. Nothing critical except square edges.")
p("Ground board: hub, arms, ring, lower ring", "Cut the hub, three arms, three ring thirds and three lower pieces.\nDry-fit the whole ring on a flat table before any glue.")
p("Battery shelf, cheeks, electronics lids", "Cut the shelf underside up with its strap slot, then the cheeks and the two lids.\nDrill the cheeks' edge pilots by hand, 1 in deep.", d="8")
# ---------------------------------------------------------------- other
p("Spider vanes", "Shear four strips of 0.020 stainless a little long.\nClamp all four between two bars and file them to the same length. Cut the relief at the lower inner corner.\nDeburr: these edges cut fingers.")
p("Roller strips", "Roughen one face of each strip and wipe it clean. Trim to length on the rim.\nBond with epoxy AFTER the final rim pass. A strap clamp holds it; no screws.")
p("Cell pads, brake pads", "Slice nine 1/4 in discs of Delrin. Tap or drill as needed for the screw from below, then glue on the cork.\nCut the brake pads from 1/8 cork-rubber.")
p("Alignment bar (a tool)", """
Saw the 1/2 square bar with a 45 deg cut at each end, 13.40 in over the points.
Drill the 1/16 target hole at the exact middle, square to the long face. This hole is what you aim the focuser at.
Each end: 0.201 through, square to the cut, with a 0.34 counterbore that leaves 0.20 under the screw head.
""", d="10")
p("Baffle and clips", "Print eight clips. Cut the Kydex with a knife and straightedge, with slots for the two vanes.\nFit it last: the alignment bar needs it out of the way.")
