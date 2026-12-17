# Order of work

Written by `goto-rebuild/build_plan.py`; edit the jobs there. The script checks that every made part is in exactly one job and that nothing is
needed before it exists. Whether a clamp fits or a glue-up can be done in one go is judgement, not simulation.

**21 jobs. At least 9 nights of glue curing in a row** (T1 > T2 > T4 > T5 > T6 > T7 > B5 > B6 > F1 > F2); 16 altogether, many of them side by side.

**Can start before any measurement:** X1 bench test a, X2 bench test b, T1 mirror cell, T3 cage.

## M1  MEASURE the birch thickness, every sheet

After: nothing

- Calipers, four places a sheet. Set `ply` and re-run before cutting any birch.
- **Check:** Sheets within 0.010 of each other, or mark which sheet makes what

## M2  CONFIRM the mirror's focal length (63.2 in assumed, f/3.95 from memory)

After: nothing

- Torch beside a screen at about 126 in from the mirror: where the returned spot is sharpest, half that distance is the focal length.
- **Check:** To 0.1 in. 1 % wrong moves the focus 16 mm, more than the spare travel

## M3  MEASURE the coma corrector's focal plane above its shoulder

After: nothing

- When it arrives.
- **Check:** To 1 mm; then L is fixed

## X1  BENCH TEST A: does one corner clamp hold?

After: nothing · 1 night(s) of glue

- Makes: Corner clamp test block; Corner clamp plates; Pole plugs
- Tap the END of one plug's shank 1/4-20, 0.6 deep, and fit a forged shoulder eye bolt. That hole does no harm later, inside the pole. Drop both plugs in the cups, slide the plate on, throw the lever as hard as you would in the dark. Stand the indicator on the BIRCH next to the block, tip on the plug with the eye bolt. Take up the slack with 5 lb, then zero it. Pull 30 lb on the scale at the end of the 2 x 4. That is 150 lb on the plug. Read the indicator, let go, see that it comes back. Do it three times. Go to 40 lb on the scale (200 lb on the plug). Keep your head and hands out from under the beam. Open and close the lever five times. Read where the plug comes back to each time. Take it apart and look at the lips and cups for dents.
- **Check:** PASS: moves 0.0015 in or less at 150 lb (about 0.0006 expected); comes back to zero within 0.0005; no jump on the way to 200 lb; returns within 0.001 after every re-clamp; no dents you can feel. FAIL: stop, do not cut the corner blocks, and send Claude the readings. At the limit the poles' share of the drift is 0.14 mm instead of 0.08

## X2  BENCH TEST B: do the collimation screws hold in birch?

After: nothing · 1 night(s) of glue

- Makes: Collimation test pieces
- Rest the birch on two blocks, strip on top. Bolt up from below through two disc springs (hollow sides facing each other) and hardened washers. Set the strip level, 0.60 in above the birch, with the two push screws. Tighten the bolt until the springs are flat, then back off. Count the turns until it goes slack: about 0.95. Tighten to flat again and back off 3/8 turn. That is the working setting. Indicator foot on the birch beside a push screw, tip on the strip over the bolt. Zero it. Set 80 lb on the strip, read, take it off. Do it three times. You need an indicator that reads 0.0005 or finer. Pull the strip sideways with the luggage scale to 15 lb. Leave it a week. Then count the turns until the bolt goes slack.
- **Check:** PASS: moves 0.0010 in or less (about 0.0004 expected); slack at 0.8 to 1.1 turns; no slip at 15 lb sideways; after a week it still takes 0.3 turn or more to go slack. FAIL: send Claude the readings. The fix is a steel or aluminium plate under the inserts, so do it before the mirror board is cut

## T1  Mirror cell

After: nothing · 1 night(s) of glue

- Makes: Cell frame; Cell triangles; Cell load posts; Cell guard posts; Cell stiffening bars; Pivot posts of the cell
- Bars epoxied and screwed. Can start today.
- **Check:** Frame flat to 0.005 after the glue sets

## T3  Cage: rings, posts, rails, diagonals, focuser board, spider, secondary

After: nothing · 1 night(s) of glue

- Makes: Cage rings; Focuser board; Cage posts; Focuser rails; Cage diagonals; Spider hub; Spider vanes; Secondary carrier, gluing jig; Secondary body; Vee plate; Alignment bar (a tool); Baffle and clips; Ballast, trunk posts, pointer
- Posts and rails first, rings squared on them, then the diagonals. RTV on the secondary overnight. Rings can be cut today; the board's focuser holes too.
- **Check:** Rings parallel within 0.005 at all six bars

## M4  Claude re-runs the model with M1 to M3; then print the block fixtures

After: M1, M2, M3 · waits for M1, M2, M3

- New pole lengths, corner and pair fixtures, rod blocks.
- **Check:** All checks OK

## B1  Ground board: cut, glue

After: M1 · waits for M1 · 2 night(s) of glue

- Makes: Ground board: hub, arms, ring, lower ring
- Night 1: hub, arms and upper ring on a flat table. Night 2: lower ring pieces between the arms. Wax paper, weights every 6 in.
- **Check:** Straightedge across the ring: no gap over 0.02 in

## T2  Mirror box: panels cut and glued

After: M1, T1, X2 · waits for M1 · 2 night(s) of glue

- Makes: Mirror box sides; Mirror board; Box top ring; Box walls, lid, bottom cover; Box cleats and pads; Finder cradle plates, spacers, yoke
- Do NOT cut the D holes in the sides yet. Night 1: board in the dados, sides, walls, ring. Night 2: the three bushings in epoxy with the bolts through the cell frame as the jig (waxed bolts).
- **Check:** Diagonals equal; the cell lifts out through the ring

## T4  Truss: one gluing session with everything standing

After: M4, T2, T3, X1 · waits for M1, M2, M3, M4 · 2 night(s) of glue

- Makes: Corner blocks; Pair blocks; Carbon poles
- Night 1: plugs into the poles. Night 2: box on the floor, corner blocks screwed on with wet epoxy, pair blocks knobbed to the cage, poles into wet pair blocks, three levers down. The scope is its own jig.
- **Check:** Before the glue: levers close and the cage sits without rocking

## T5  WEIGH the finished tube and find its balance point; re-run

After: T4 · waits for M1, M2, M3, M4

- Box on one scale, cage on the other, 51 in apart, with mirror, focuser, eyepiece and a dummy for the Ds.
- **Check:** Balance point to 0.15 in. This fixes the D position and the wall height

## B2  Rocker carcass: floor, walls, ends, gussets

After: M1, T5 · waits for M1, M2, M3, M4, T5 · 1 night(s) of glue

- Makes: Rocker walls; Rocker floor; Rocker ends, gussets
- WALLS WAIT for the balance point (T5): their height moves 0.76 in per inch of axis. Dry-fit with the D spacing, then glue on the flat ground board; gussets in the same session.
- **Check:** Wall to wall within 0.02 at both ends and at the roller notches; diagonals equal

## T6  Altitude bearings: cut, glue, final rim pass, track strip, belt

After: M1, T5 · waits for M1, M2, M3, M4, T5 · 3 night(s) of glue

- Makes: Altitude D, inner layer; Altitude D, outer layers + final rim pass; Roller strips
- Night 1: layers on the two dowels, rim 0.03 over size. Then one rim pass to size. Night 2: strip. Night 3: belt.
- **Check:** Rim 14.000 within 0.005 all round on both

## B3  Azimuth: track, pivot, rollers, belt on the rim

After: B1, B2 · waits for M1, M2, M3, M4, T5 · 1 night(s) of glue

- Makes: Azimuth roller blocks; Cam cheeks, track, flange plates, tabs; Pivot plate, bearing housing
- Track screws, then the belt glued teeth-out. Rocker on: slide paper under each roller.
- **Check:** If a roller turns freely, shim under that flange plate (errors reach 0.06 in; the rocker twists enough for most of it)

## B4  Altitude roller blocks on the walls

After: B2 · waits for M1, M2, M3, M4, T5

- Makes: Altitude roller blocks
- Cross bolts from outside. Side tabs stay OFF until the tube is in.
- **Check:** A straight bar across the pair: both rollers touch

## T7  Ds onto the box, side struts, tube into the rocker

After: T6, B4 · waits for M1, M2, M3, M4, T5 · 1 night(s) of glue

- Makes: Side struts
- Drill the box through the D. Bushings in epoxy on waxed dowels. Strut: D end first, then cut the box end to fit. Lower the tube in, THEN fit the side tabs with a 0.05 card each side.
- **Check:** Tube turns 15-90 deg by hand with no rub

## B5  Drives, brakes, clutches

After: B3, B4, T7 · waits for M1, M2, M3, M4, T5

- Makes: Drive arm plates; Drive base plate, strip, brake rockers, cam disc, handle; Spring, tail, park, striker, follower blocks, cam bracket, brake shoes and bracket; Wall angle, spring anchor; Spacers, studs, shafts (sheet 9); Cell pads, brake pads
- Arms built on the bench. Parking bushing is drilled in the D last, with the tube at the zenith.
- **Check:** Belt engages and lifts clear on both axes

## B6  Electronics, battery shelf, cables

After: B5 · waits for M1, M2, M3, M4, T5

- Makes: Battery shelf, cheeks, electronics lids
- **Check:** Both motors run from the Servo II

## F1  Take apart, finish, rebuild

After: B6, T7 · waits for M1, M2, M3, M4, T5

- Dye and varnish, blast and anodize. Mask every glue face, bore and cup. The corner and pair blocks and plugs are glued in T4: have them blasted and anodized BEFORE that, with the cups, bores and shanks masked.

## F2  First light: collimate, then fill in docs/predictions.md

After: F1 · waits for M1, M2, M3, M4, T5
