# Measured values (as built)

Running log of measurements taken from the real scope. Each entry says how it was obtained. Values go into
`goto-rebuild/dob_model.py` only once the row is marked confirmed; until then they are "read from photo".

## Altitude bearing (one of two), 2026-10-18, photos with a Stanley tape

| Item | Value | How | Status |
| --- | --- | --- | --- |
| Straight edge, end to end incl. clamp block | 24.8" | tape close-up, hook on the block end | confirmed |
| Pivot/pilot hole on the straight edge | 12.4" from the block end, at the edge | tape close-up | confirmed; this is the arc centre |
| Height, outer apex of arc to outer straight edge | 13.25" and 13 3/8" | tape close-ups | superseded: inconsistent with the radius from the centre hole, taken at a slant |
| Arc band radial width | 3.0" | tape, apex | read from photo |
| Straight bar width | 1.8" | tape close-up | read from photo |
| Cutout | from 3.0" to 11.45" below the apex | tape | read from photo |
| Clamp block | wooden split clamp on the straight edge at one end, 1.25" bore perpendicular to the edge in the D plane, bore centre about 2.4" from the end, knob on a saw slot | photo | read from photo |
| Face holes | three small through holes near the apex, mid inner edge, and corner | photo | read from photo |
| Rim | textured black laminate (Ebony Star type) band 11/16" wide on the edge of the main ply | Nick, tape | confirmed |
| Lip | a 3/16" ply strip glued to the outer face with a slightly larger radius, overhanging the laminate; Dennis's lateral guide so the bearing stays on the rocker pads. Nick: "didn't work that well for me" | photos + Nick | confirmed |
| Thickness | 7/8" overall at the rim: 18 mm (11/16", 0.709") Baltic birch main D plus a 3/16" lip ply on the outer face | Nick, tape | confirmed |

**Radius: resolved.** Measured from the pilot hole on the straight edge, the distance to the outer edge of the
laminate is 12 3/16" and to the outer edge of the lip is 12 3/8", constant all the way round, so the hole is the
arc centre and sits on the straight edge at mid-chord (lip diameter 24.75" matches the 24.8" edge). The earlier
13.25" and 13 3/8" height readings were taken off-apex or at a slant and are superseded.

| Running radius (laminate on PTFE) | 12 3/16" (12.19") |
| --- | --- |
| Lip radius | 12 3/8" (12.375") |
| Altitude axis | on the bearing's straight edge, at its midpoint |

The rebuild's 14" radius is a design choice and stands.

**Ply stock.** The laminate band at 11/16" says the main D is 18 mm (0.709") Baltic birch, which is what the
model's `ply` parameter already assumes; the 7/8" overall includes the lip. Confirm on the top ring.

**Design note from the lip.** The as-built bearing relied on an overhanging 1/4" ply lip on the outer face to keep
the bearing tracking on the pads, and it did not track well. The rebuilt bearings should get positive lateral
location that does not depend on a lip: for example a thrust pad bearing on the inner face of each D, or pads
with a shoulder. The drive-side rim already needs its belt and encoder bands held at fixed axial positions, so
the lateral constraint belongs in the same place.

## Rocker and ground board, 2026-10-18, photos

| Item | Value | How | Status |
| --- | --- | --- | --- |
| Construction | two side panels with the cradle arc and three lightening holes, a floor, one end panel (the other end open), ply throughout | photo | confirmed |
| Altitude pads | four small white PTFE pads, one at each end of each cradle arc, on the top edge of the sides | photo | confirmed |
| Small block with a wingnut on one side's top edge | purpose not yet known (bearing retainer or pad carrier?) | photo | ask |
| Azimuth encoder | on the floor at the centre bolt, bracket to the floor | photo | confirmed |
| Underside | a band of textured laminate on the rocker's underside as the azimuth running surface | photo | confirmed |
| Ground board | D-shaped plywood plate, three rubber feet, aluminium centre pivot disc, marked "DobStuff 7-22" | photo | confirmed |
| Inside width between side panels | 22.25" | Nick, tape | confirmed |
| Inside depth, front to back | 23" | Nick, tape | confirmed |
| Side panel thickness | 11/16" (18 mm Baltic birch, same stock as the bearings) | Nick, tape | confirmed |
| Side panel height, floor surface to tip | 16" | Nick, tape | confirmed |
| Side panel height, floor surface to the bottom of the dip | 11 7/8" | Nick, tape | confirmed |
| PTFE pads, centre to centre on one side | 15 3/8" | Nick, tape | confirmed |
| Floor surface to pad centre | 14 3/4" | Nick, tape | confirmed |
| Derived: pad half-angle from the vertical | 39.1° (bearing R 12 3/16") | computed | |
| Derived: altitude axis above the rocker floor | 24.2" | computed | |
| End panels | short panel 3" tall, tall panel 12" tall | Nick, tape | confirmed; from Nick's assembled photo the 12" panel with three holes is on the side the struts lean toward, i.e. the focuser end (to confirm) |
| Azimuth encoder | Renishaw magnetic encoder (Nick's recollection) on a slotted aluminium bar, coupled to the centre pivot; part number still to read off the head | Nick, photo | confirmed |
| Small block with wingnut on a side panel | Nick's own earlier encoder experiment, not part of the kit, no longer needed | Nick | ignore |
| Ground board, foot to the far edge through the pivot | 19" | Nick, tape | confirmed |
| Ground board, foot centre to pivot centre | 10" | Nick, tape | confirmed |
| Ground board shape | roughly square with three corners cut, a flat on the fourth side; pivot disc is aluminium | photo | confirmed |
| Azimuth encoder | Astro Devices "HD Sensor": a small RLS-style magnetic chip (module marked M1, RJ-type connector J1) in a 3D-printed housing, reading a 2" magnetic ring (serial about 305057) in a printed carrier. These are the Nexus DSC Pro high-resolution kits; Astro Devices' installation guides quote 311,296 steps/rev for the ring variants. Output format (quadrature or serial) and SiTech input compatibility unverified | Nick, photos, web | identified; spec to confirm |
| Azimuth running surface on the rocker underside | white textured laminate disc, rough cut, about 22 3/4" dia, nearly full disc (3/8" centre hole only) | Nick, tape | confirmed |
| Centre pivot bolt | 3/8" | Nick | confirmed |
| Azimuth bearing detail | the laminate disc is on the rocker floor's underside; the ground board carries three square PTFE pads at the 10" foot radius (the pads, not the feet, are the bearing), an aluminium pivot disc under the centre hole, and the bolt is a 3/8" stud up through the ground board | photos | confirmed |

## Original DobStuff upper ring (secondary end), 2026-10-18, photos

The original single plywood ring. Superseded first by Nick's 3D-printed cage (retired) and now by the aluminium
cage in the model, so these are for the record only; nothing in the rebuild depends on them.

| Item | Value | How | Status |
| --- | --- | --- | --- |
| Identification | ring with three lobes at roughly 120°, each lobe with a pair of small screw holes (strut end blocks mount here); pairs of small holes around the ring for spider and focuser bracket | Nick, photo | confirmed |
| Inside diameter | 18" | Nick, tape | confirmed |
| Front to back including the lobe point | 23 3/8" | Nick, tape | confirmed |
| Ring width between lobes | about 3" | photo | read from photo |
| Thickness | 18 mm ply assumed | | not needed |

## Mirror box (cage), 2026-10-18, photos

| Item | Value | How | Status |
| --- | --- | --- | --- |
| Construction | shield-shaped top ring and mirror board, six aluminium spacer tubes, a black tube baffle inside, a narrow vertical ply strip on each side between the rings where the bearings bolt (not a full side panel) | photos | confirmed |
| Strut holes | three 45 mm holes through the top ring and the mirror board; seen from above they sit at about 30° and 150° from the bearing axis and at 270° on the point, i.e. the model's 120° pattern with one tube on the plane square to the bearings | photo from above | read from photo; confirm with hole-to-hole and hole-to-flat distances |
| Bearing attachment | studs through the side strips, bearing goes on with knobs/wingnuts | photo | confirmed |
| Strings | two eye hooks on the top ring | photo | confirmed |
| Mirror | 16" with centre spot, sits in the baffle tube; cell is a round plywood plate with three large round openings showing the grey sandwich back, hung on three spring knobs through the mirror board | photos | confirmed |
| Feet | black rubber feet on the mirror board so the box stands mirror-down | photo | confirmed |
| Top ring inside diameter | 18" (model assumed 17.25) | Nick, tape | confirmed |
| Top ring outside, across the flats to the point | about 22 to 23" | tape photos | read from photo |
| Top ring thickness | about 3/4" (18 mm) | tape photo | read from photo |
| Strut hole chords, centre to centre | 18.5" (all three) | Nick, tape | confirmed |
| Derived: strut hole circle radius | 10.68" if equilateral (superseded: the STEP pilots put the back holes at r 10.625" and the point hole at r 10.25", 18.0" from each back hole) | computed | superseded 2026-10-19 |
| Strut hole angles | one hole on the plane square to the bearings (the point), the other two 30° off the bearing axis: the model's (90, 210, 330) pattern | overhead photo | confirmed |
| Box height, inside, mirror board top face to top ring bottom face | 11 3/8" | Nick, tape | confirmed |
| Box height, overall | 11 3/8" + two 18 mm boards = about 12 13/16" (photo read 12 5/8) | computed | |
| Spacer tubes | SEVEN short tubes, 1 1/4" OD, 11 3/8" long: three at the back of the box and two on each side near the front (model assumed six at 1" OD, 60° apart) | Nick, tape | confirmed |
| Spacer tube positions | on a circle just inside the ring's outer edge. In the model frame (bearings at 0/180, point hole at 270, back holes at 30/150): three across the back between the 30° and 150° holes at roughly 60/90/120; two per side toward the front at roughly 200/240 and 300/340, the pair nearest the point carrying the string eye bolts | overhead photo | read from photo, good to about 10° |
| Point of the top ring | faces the front (eyepiece side); the string eye bolts flank it | photo | likely, confirm when assembled |
| Long struts | **45 mm OD x 40 mm ID aluminium (1.772" x 1.575", 2.5 mm wall)**, 50 1/2" long (cut down from the original DobStuff length when the printed cage replaced the single ring), plain tube ends (no fittings). Earlier tape/eyeball readings of 1 5/8 and 1 3/4 superseded | Nick, calipers 2026-10-19 | confirmed |
| Strut hole diameter | 45 mm (the 1 5/8" tape reading was wrong; a caliper photo with the outside jaws in the hole reads 43.5 mm, which is 45–46 mm once the jaw tips are added) | Nick, calipers 2026-10-19 | confirmed |
| Top ring top face to mirror face | about 7" (the 3 3/4" photo reading was the tape bending over the baffle, not the glass) | Nick | confirmed, roughly |
| Mirror face to the bottom of the cell (the triangle) | about 3" (glass 1.65" + disc + pads). The model's `cell_depth` of 3.5 counts down to the mirror board; with the springs it is about 7" top ring to mirror face + 3" cell = 10" from the top ring to the cell bottom, leaving about 1 3/8" of spring and board gap above the 11 3/8" inside height | Nick | confirmed, roughly |
| Mirror | 16", centre spot, held in a black baffle tube | photo | confirmed |

## Cell, 2026-10-18, photo

| Item | Value | How | Status |
| --- | --- | --- | --- |
| Mirror | Hubble sandwich, open edge: two glass plates with round glass spacer pucks visible between them | photo | confirmed |
| Stack, top to bottom | mirror; a thin plywood disc about the mirror's diameter (the round plate with three openings seen from behind); the 3/4" ply triangle; springs on 1/4" studs through the mirror board | photo | confirmed |
| Collimation studs | 1/4" (1/4-20 assumed) with compression springs | Nick, photo | confirmed, thread to check |
| Bond | glued (Nick, 2026-10-30); earlier no silicone was visible at the edge | Nick | confirmed glued; dab size and thickness unknown, measure the shear with a dial indicator. Earlier note: settle it when the cell comes out for the push-pull conversion (lift the glass with the box face-up and a helper, or look for RTV blobs through the disc openings from behind) |
| Pads | not visible; whether the disc sits on nine pads on the triangle or directly on it is unknown | | photo from below through the triangle |

## Effect on the model (dob_model.py re-run 2026-10-18 with the values above)

| Check | Assumed | Measured |
| --- | --- | --- |
| Truss pole length, wide pairs | 30.1" | 38.5" |
| Truss drift horizon to zenith, wide pairs, ideal joints | 0.046 mm | 0.086 mm |
| Same with 20,000 lb/in base joints (narrow pairs) | 0.25 mm | 0.48 mm |
| Mirror face below the altitude axis (balance solve) | 14.6" | 14.3" |
| Eyepiece height at zenith | 60.6" | 62.3" |
| Nested transport height | 19.8" | 13.5" |
| Altitude axis above the rocker floor | 24.7" | 25.9" |

The one real consequence: the box's top ring is 7" below the altitude axis, not 1" above it as assumed, so truss
sockets on stubs at the ring put the base nodes 7" lower and the poles grow from 30" to 38.5". Truss drift roughly
doubles; the total budget is still about 0.3 mm against 0.5 mm. Raising the sockets on taller stubs does not help
(a 7" cantilever of 1 5/8" tube was put at 7,600 lb/in; with the measured 45 × 2.5 mm tube it is about 16,000 lb/in, still in series with the joints). Options are to accept it, go to 1.25"
aluminium or carbon poles, or bridge the sockets to the new bearings. Decision pending.

**Bearing attachment, as built.** The D bearings are located by the long struts: each strut passes through the clamp
block on the bearing's straight edge, so the struts tie the bearings to the box. The struts go away in the rebuild, so
the bearing mounting is a new design regardless (the dowelled 14" D's in the decisions table). The ring's flat-to-flat
width cannot be taped with the bearings on; the width across the two bearings' outer faces gives it.

## Retired 3D-printed upper cage, 2026-10-18, photo

Two printed rings (segmented, shield-shaped like the DobStuff ring) on threaded-rod posts, the Destiny 3-vane
curved spider, and the Feather Touch on a printed focuser board; carried on the 50.5" DobStuff struts. Retired in
favour of the aluminium cage in the model; the spider and focuser carry over.

**cagev11.f3d on main is not the cage.** Opened in the Autodesk Viewer: it holds two small bodies only, "mirror"
(3.6" x 4.4" x 3.6", a tilted secondary) and "eye" (3" x 3.5" x 4.5"), an optical-layout study. The printed cage
design (v12) is not in the repo, so the strut bore has to come from a tape round a strut.
| Point hole centre to the tip of the point | 1 13/16" | Nick, tape | confirmed |
| Derived: tube axis to the point tip (swing radius input) | 12.125" (STEP tip; 10.25 + 1.81 = 12.06 by tape) | computed | agrees two ways |

**Nick's STEP files (2026-10-18).** `wooden_cage.step` is the ORIGINAL DOBSTUFF UPPER RING (secondary cage), not the mirror
box: 3/4" thick, 18" ID, flats at ±10.75", 12.125" centre to the tip (Nick taped 23 3/8" tip to back on the real ring, the
STEP gives 22.9"). `cage.step` is the retired printed upper cage: two rings of the same shield outline 6.8" apart, three 8"
curved posts between them, a focuser board and holder. Both carry 0.26" vertical holes at the same three strut positions
(29.5°/10.62", 150.5°/10.61", 270°/10.24"), which is how the 50.5" struts attached: a 1/4" bolt down through the ring into
each strut end (Nick's recollection, to confirm). The struts pass straight through both box rings, so the box's strut holes
sit at the same positions. Both files are kept in `docs/` (`wooden_cage.step`, `printed_cage.step`).
| Box width across the side strips' outer faces, no bearings | 21 11/16" | Nick, tape | confirmed |
| Bearing position, as built | the D rides on the PTFE pads on TOP of the rocker side panels, lip hanging outside the panel; the bearing plane is over the panel (about 11.5" from the tube axis), not inside the 22 1/4" rocker width, which only clears the 21 11/16" box | Nick | confirmed |

**Truss decision (2026-10-18):** 1.25" x 0.062" roll-wrapped carbon poles, wide pairs. FE at 38.5": 0.042 mm ideal
joints (1" Al 0.086, 1.25" Al 0.070), lateral mode 88 Hz. With 20,000 lb/in base joints 0.32 mm, so joint quality
is the whole game; the plugs get bonded into the pole bore. Mirror face 13.9" below the axis, eyepiece 63.5" at zenith.

## Upper ring from `wooden_cage.step`, 2026-10-19 (and what carries over to the box)

Nick's STEP of the original DobStuff upper ring, taken as accurate. The mirror box rings share the ID, the point and the flats; the back outline is assumed to match until measured. Read with CadQuery (`importers.importStep`, circular edges). Angles in the
model frame: bearings on 0/180°, point hole at 90°.

| Item | Value | Status |
| --- | --- | --- |
| Outline | 18" ID, 3/4" thick. Flats on the bearing sides at ±10.75" running from the bearing axis to 6.49" behind it; front quadrants are r 10.75" arcs; point tip 12.125" from the centre; the back is one r 15.7" arc centred 4.96" ahead of the ring centre, 10.75" out at the back centre and 12.56" at the two back corners. The bearing strips (21 11/16" across) are flush with the flats | from the STEP |
| Strut bolt holes (0.26") | back at r 10.625" (210° and 330°), point at r 10.25" (90°). Back to back 18.5", back to point 18.0". The printed cage has the same three holes, and the straight struts through the box fitted both, so the box's 45 mm holes sit at these positions | upper-ring and printed-cage STEPs; 18.5" taped on the box, 18.0" to tape |
| Other 0.26" holes | six at r 9.875": 20/40, 140/160, 260/280. Upper-ring hardware (string eyes, spider), not the box spacers; the box has seven spacers per Nick's count and the overhead photo | from the STEP |
| 1" holes | two at r 10.25", 25° either side of the back (205° and 335°); purpose unknown | from the STEP |
| Edge vs 45 mm holes | on this outline the back holes sit in the back corners (r 12.56"): 0.6" of ply to the flat, 1.6" to the back arc. No conflict (an earlier note assumed a round back). Holds for the box if its back matches | resolved for the upper ring |
| Effect on the model | `mcage_tube_radii=(10.25, 10.625, 10.625)`, `mcage_point_radius=12.125`; poles 38.15" to the point socket and 38.20" to the back sockets; pair blocks at 30° and 150° are mirror images; truss FE unchanged (0.042 mm). The outline is drawn (`shield_y`) and the swing radius uses the 12.56" back corners, so the axis is 27.0" up and the eyepiece 63.6". Box back shape ASSUMED = upper ring; measure tip-to-back-edge and tip-to-back-corner on the box | applied, back shape to confirm |

## Cell, 2026-10-30, photos (box on its side, and a close-up under the cell)

| Item | Value | How | Status |
| --- | --- | --- | --- |
| Mirror support | the sandwich sits on the 3/4" Baltic birch triangle's pads with a thin dark layer between (glue, possibly over a felt or rubber pad); Nick: the mirror is glued | close-up photo, Nick | confirmed: the glue is the ONLY attachment (no clips, no edge stops, no sling; Nick 2026-10-30); layer thickness and pad area to measure |
| What the back shows | the light birch "disc" seen through the mirror board's round opening is the cell triangle with three round cooling holes (the glass back shows through them) | photo | confirmed |
| Collimation | three 1/4" studs from the triangle corners down through holes in the mirror board, each with a stack of coil springs (about 1" tall) between the triangle and the board, a washer on the board, and a three-lobe wing knob on the back | photos | confirmed |
| Sideways location of the cell | nothing but knob/washer friction and stud bending; the stud's clearance in the board hole decides how far the cell can shift at the horizon | photos | to measure: hole diameter vs stud |
| Knob positions | about 11, 3–4 and 7 o'clock looking at the back with the box on its side; their angle to the three strut stubs is not readable from this photo | photo | to measure |


## Carbon truss tubes (Rock West 45562, 3 × 72"), 2026-11-09, calipers

| Item | Value | How | Status |
| --- | --- | --- | --- |
| Tube 1 bore (ID) | 1.10–1.12" around the bore, mostly 1.115–1.119 (spec 1.125) | Nick, calipers, one end | applied in the cloud session (commit 3b91171): `P["truss_pole_id"]` 1.117, plug shank `P["plug_shank_d"]` set to the MINIMUM reading, 1.100 |
| Other five tube ends, ID | | calipers, inside jaws ≥ 1" deep, two orientations 90° apart | OPEN: needed before the plugs are turned (shank must enter every end) |
| OD, each tube | | calipers at both ends and the middle, two orientations | OPEN: sets the pair-block bore (`joint_machining.BORE_D` = OD + 0.004, 1.244 assumed); re-run `joint_machining.py` after |
| Length, each tube | | tape | OPEN: confirms two 35.9" poles per tube |
| Wall | | from OD − ID | derived |


## Focuser base (2026-12-13)

Feather Touch FTF2015BCR on a Starlight BA20FL flat base with levelling screws (Nick's photos + Starlight's product page): four #8-32 UNC mounting holes on a 2.75" square centre to centre, draw tube opening 2.75", base 2 oz per the page. The focuser body is held in the base by brass thumbscrews. Not yet measured: knob diameters and position, base outside size and thickness, focuser weight. The old cage is torn down (2026-12-13); the red printed adapter plate and printed secondary holder are retired.

Knobs (Nick, 2026-12-13): coarse 1.75" dia, fine 1.25" dia.
Coarse knob 0.75" above the base (Nick, 2026-12-13; base top face to the nearest edge of the knob, CONFIRMED).
Base plate 3/16" thick (Nick, 2026-12-13).
Width across both knobs, tip to tip: about 6-1/8" (Nick, 2026-12-13, by eye). In the model.
Drawtube top above the TOP of the base plate: 2.75" racked in, 4.75" racked out, so 2.0" of travel (Nick, 2026-12-13). The model has 1.405" above the BOARD and 1.5" travel ("spec", evidently the low-profile figure): real racked-in height above the board is 2.94". NOT yet in the model: it breaks the L = 12.5" focal-plane decision (ES corrector cannot reach focus). Options put to Nick 2026-12-13.
Focuser with its BA20FL base and screws, without the red printed plate: 974 g = 2.15 lb (Nick, 2026-12-13, confirmed; model assumed 3.0 lb). To apply: P["focuser_lb"] in dob_model.py and the feather_touch rule in balance.py.

- 2026-12-13 Feather Touch drawtube: about 3.5" long ("looks like"), end 3/4" inside the base plate racked in. Read as 3/4" below the base's TOP face (2.75 above + 0.75 below = 3.5). If it was from the underside the tube is 3.69" and sits 0.19" lower; either way it is outside the beam.
- 2026-12-13 Mirror box with mirror and old cell: 38.4 lb (Nick). To confirm: Ds and strut tubes off? scale type. Model: box 14.6 + mirror 23.1 = 37.7 lb WITHOUT the old cell (est. 2-3 lb).
  Photos same day: weighed WITHOUT the strut tubes and Ds; on it: black plastic light baffle (full cylinder inside the spacer tubes, top ring to mirror board), three rubber feet on the back of the mirror board, two screw hooks with fender washers on the top ring, three wing knobs, old ply triangle (three cooling holes) with the mirror. Back opening of the mirror board is a large circle (consistent with ~10 in). Side strip has a stud sticking out (old D mount). Next: lift the mirror + triangle out and weigh it and the empty cage separately.
- 2026-12-13 Mirror debonded from the old triangle (white silicone, wire-cut). Bare mirror 23.0 lb with a little silicone left (model 23.1, Hubble spec). So cage + baffle + feet + hooks + old triangle and hardware = 38.4 - 23.0 = 15.4 lb.
- 2026-12-13 Old ply triangle with its three studs and nuts: 1000 g = 2.2 lb (photo: truncated triangle, three cooling holes, studs at the three corners; springs and knobs not on it). So cage + baffle + feet + hooks (+ springs/knobs if they were on) = 13.2 lb; model bare cage 14.6.
- 2026-12-13 Mirror board (Nick + overhead photo into the empty cage): the three old stud holes are 6.5" from centre and in line with the strut holes (90/210/330) = exactly the new cell's bolt positions (`cell.C` bolt circle r 6.5): drill them out for the bushings. From the photo, scaled on those holes (perspective, +/-0.3"): board opening ~10.3" dia (model 10, ASSUMED); board looks clean at r 7.7 on the three lines; baffle ~17.4" inside at the board, with an overlapped, taped seam whose inner flap stands inward near the 0 deg side. Top-ring screws (spacer tubes) read off the photo at about 30, 60, 120, 150, 240, 270, 300 deg (+/-4): the model has 20 and 160 for the two front-side ones (`mcage_spacer_angles`), the back three agree. Not changed in the model yet.
- 2026-12-13 Baffle: a flat plastic sheet rolled inside the cage, standing in a groove 17.5" in diameter (Nick). CONFLICT: the lift-out cell is clipped to r 8.75 = 17.5" (frame y -4.5..-4.0 and the two load posts up to the mirror face reach exactly r 8.75; guard posts 8.52): zero clearance to the baffle. To decide: re-seat the baffle further out against the spacer tubes, or clip the cell to r ~8.5 and re-run export_cell / cell_frame_fe. Need: baffle-to-spacer-tube gap, sheet length or seam overlap, sheet thickness.
- 2026-12-13 Top ring: wood between the point (front) strut hole and the ring ID = 5/16" (Nick). Model 0.36" (hole centre r 10.25 from the STEP pilots; 5/16 gives r 10.20 for a true 45 mm hole, within tape error: not changed). Any 45 mm clamp collar (wall ~0.5") therefore overhangs the ring ID by ~0.18": the flat on the point stub collars is needed (Nick: "game with the flat side").
- 2026-12-13 Top ring: wood between each back strut hole and the ring ID = about 13/16" (Nick) -> hole centre r ~10.70 (model 10.625 from the STEP pilots; the 2026-10-18 tape note also said 10.7). With the front at ~10.20 (model 10.25) the real pattern may be ~0.05-0.07" off the model at each hole: measure the three hole-to-hole chords with calipers or a steel rule before fixing pole lengths and joint angles.
- 2026-12-13 CORRECTION (Nick): the front hole is "more like 3/8" from the ring ID, not 5/16 -> hole centre r ~10.26, matching the model (10.25, 0.36" of wood). Collar overhang ~0.12" as first computed; flat still needed.
- 2026-12-13 Mirror board, old stud hole to its strut hole, centre to centre (Nick): front 3-3/8", back 4-1/4" and 4-3/16". With the strut holes at r 10.26 / 10.70 (from the top-ring edge readings) the studs are at r ~6.9 (front) and ~6.5 (back): a circle of r ~6.6 centred ~0.27" toward the point from the ring-ID centre. UNCONFIRMED: check groove edge to each stud hole before reusing the holes for the new cell bolts (plug and re-drill on centre if real).
- 2026-12-13 STRUT HOLE RADII FROM THE MIRROR CENTRE (Nick, stated plainly after my confusion): the three stud holes are each 6.5" from the centre; strut hole centres are 6.5 + 3-3/8 = 9.875" (front/point) and 6.5 + 4-1/4 = 10.75" (back; back right 10.69"). MODEL HAS 10.25 / 10.625 (`mcage_tube_radii`, from the pilot holes in wooden_cage.step = the original UPPER ring, origin unverified). Not yet reconciled with 3/8" and 13/16" of wood to the top ring's ID, which fit the model radii if that 18" hole is concentric with the studs; they fit Nick's radii only if the hole's centre is ~0.3" behind the stud centre. NOT changed in the model: affects stub positions -> truss geometry, pole lengths, cup angles, wedge fixtures, collars (front collar would reach r 8.5), cell lift-out through the top ring. Needs a straight-down photo survey of both boards before any of that is fixed.
- 2026-12-13 CORRECTION (Nick: "I must have mis-measured"): strut hole centres are 10.25" (front) and 10.75" (back) from the centre. Front = model. Back: model 10.625; three readings now agree on ~10.70-10.75 (this one, 13/16" of wood to the ring ID -> 10.70, the 2026-10-18 tape note 10.7; the 18.5" back-to-back chord fits 10.70, not 10.625). The top ring's hole is therefore concentric with the mirror after all; the lift-out worry in the previous entry is withdrawn. Model back radii to be set to 10.70 and everything re-run; exact value from calipers or the photo survey before the poles are cut.
- 2026-12-13 SiTech Servo II mounting plate about 160 x 115 mm = 6.3 x 4.5" (Nick). Model had the unit as 5.0 x 2.6 x 1.25" ASSUMED on a 10.5 x 7.2" panel: it no longer fits that layout. Need: height, hole pattern in the plate, connector faces.
- 2026-12-13 SiTech Servo II about 21 mm (0.83") thick (Nick; model 1.25" ASSUMED).
- 2026-12-13 SiTech plate mounting holes: 99 x 148 mm rectangle (Nick; read as the hole pattern on the 115 x 160 plate, 8 mm and 6 mm from the edges). Hole diameter not given.
- 2026-12-13 Mini PC is a MeLE Quieter with the N100 (Nick) = Quieter 4C, 131 x 81 x 18.3 mm; ~4-5 W idle, 12-15 W loaded (from reviews, not measured). Power estimate visual ~19 W -> ~12 h on 20 Ah. Nexus DSC: left off the scope for now (Nick).
- 2026-12-13 SiTech plate mounting holes are 3/16" (Nick): #8 or #10 screws into the rocker floor.
- 2026-12-13 SiTech Servo II: all connectors on one long edge ("bottom", Nick). On the rocker floor that edge faces the drive wall (+x).
- 2026-12-17 Mirror focal ratio: "I believe the measured focal length was 3.95 or so" (Nick, from memory) -> 63.2" for a 16.0" mirror. Model changed from f/3.9 (62.4"). Still to confirm to 0.1" before the poles are cut.
