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
