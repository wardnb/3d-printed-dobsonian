# Check report

Written by `goto-rebuild/check_all.py` (limits in `check_limits.py`). A pass means the model meets the limit, not that the part has been built.

**42 scripts, 33 reports swept, 43 limits: ALL PASS.**


## Holds collimation

| Check | Result | Limit | |
| --- | --- | --- | --- |
| Drift horizon to zenith, all terms one way, every assumption at its bad end, collimated at 45 deg | 0.408 mm | under 0.5 | pass |
| The same, 95 % of 20,000 random scopes, not re-collimated | 0.434 mm | under 0.5 | pass |
| Mirror box: difference between the three mesh sizes | 0.008 mm | under 0.012 | pass |
| Corner joint stiffness by hand, against the 100,000 it must reach | 237,962 lb/in | over 150,000 | pass |
| Pair block: the load stays this far inside the block's edge | 0.34 in | over 0.2 | pass |

## Strength

| Check | Result | Limit | |
| --- | --- | --- | --- |
| Corner clamp pull per pole over the 46 lb lift on a whole corner | 8.15 x | over 3 | pass |
| Corner clamp plate, peak stress (6061 yields at 40) | 20.2 ksi | under 26.7 | pass |
| Clamp stud stress (grade 8 proof 120) | 23.6 ksi | under 60 | pass |
| Altitude roller on its strip, 3 g jolt (yields at 276) | 152 MPa | under 276 | pass |
| D bolts and dowels, 3 g jolt, worst one | 124 lb | under 200 | pass |
| Secondary: ball on vee | 349 ksi | under 360 | pass |
| Primary joint: spring window, top over bottom | 3.03 x | over 2 | pass |

## Stiffness and shake

| Check | Result | Limit | |
| --- | --- | --- | --- |
| Tube yaw on the rocker, slowest at any altitude | 15.6 Hz | over 12 | pass |
| Tube sway, slowest | 31.3 Hz | over 25 | pass |
| Windup against the altitude drive at 15 deg | 0.0173 arcsec per in-lb | under 0.06 | pass |
| Azimuth axis swing from the ground ring | 1.85 arcmin | under 3 | pass |
| Finder tilt against the tube, 15 to 90 deg | 0.02 arcmin | under 1 | pass |

## Drives and balance

| Check | Result | Limit | |
| --- | --- | --- | --- |
| Altitude gearbox torque margin, heaviest eyepiece | 5.3 x | over 3 | pass |
| Azimuth gearbox torque margin | 20.5 x | over 3 | pass |
| Altitude brake margin, heaviest eyepiece | 2.45 x | over 2 | pass |
| Altitude brake margin, heaviest eyepiece and 2x extender | 1.64 x | over 1.4 | pass |
| Belt will not skip on its pinion | 1.8 x | over 1.3 | pass |
| Balance study uses the same tube weight as the model | 0 lb | under 0.2 | pass |
| Axis position still to correct | 0.06 in | under 0.1 | pass |
| Tube stays nose heavy with the lightest normal load | 28.4 in-lb | over 12.2 | pass |
| Clutch lifts the pinion, in belt tooth depths (0.030 in each) | 4.15 x | over 2 | pass |

## Goes together

| Check | Result | Limit | |
| --- | --- | --- | --- |
| Screws go in: cage rings to posts and rails, ring 0.281, end taps through a printed guide | 99.9 % of 20,000 builds | over 99 | pass |
| Screws go in: cage diagonals, ring 0.221, taps through a printed guide | 100 % of 20,000 builds | over 99 | pass |
| Screws go in: D bolts 0.281, inserts drilled through the D | 100 % of 20,000 builds | over 99 | pass |
| Screws go in: corner block to the box ring (0.281) | 100 % of 20,000 builds | over 99 | pass |
| Screws go in: az flange plate to its block (0.213) | 100 % of 20,000 builds | over 99 | pass |
| Screws go in: drive arm standoffs (0.201) | 99.3 % of 20,000 builds | over 99 | pass |
| Tube drops between its side tabs (birch measured first): failures | 0 % | under 0.5 | pass |
| Screws that bottom out or barely catch | 0  | under 1 | pass |
| Focus moved by shop errors, 95 % | 0.784 mm | under 2 | pass |
| Mirror and cell lift out with room to spare | 0.25 in | over 0.2 | pass |
| G-code: deepest cut into a finished block | 0.0001 in | under 0.003 | pass |
| Knobs stay in the secondary's shadow | 0.101 in | over 0.05 | pass |

## Moves and can be reached

| Check | Result | Limit | |
| --- | --- | --- | --- |
| Collisions over the full travel | 0  | under 1 | pass |
| Screws or knobs no tool or hand can reach | 0  | under 1 | pass |
| Parts held by nothing | 0  | under 1 | pass |
| Parts drawn through each other | 0  | under 1 | pass |
| Solids in the model with broken geometry | 0  | under 1 | pass |

## What no calculation can settle

| Unknown | Why it matters | What settles it |
| --- | --- | --- |
| Focus with the coma corrector | Spare in-travel is +10, 0 or -9 mm depending on a height its maker does not publish | Measure it on arrival, then fix L |
| Focal length | 63.2 in is from memory; 1 % wrong moves the focus 16 mm | Torch test to 0.1 in before any pole is cut |
| Corner clamp stiffness | Needs 100,000 lb/in; hand figure 237,962 | Bench test A |
| Push screw thread and tip | Both stiffnesses are assumed; even with the plate's glue line gone the term is 0.044 mm | Look for a dent on the rest button after first collimation |
| Balance point | Model is good to about +/-0.6 in | Weigh the finished tube before the D holes and rocker walls |
| Birch thickness | 3.8 % of builds jam if it is not measured first | Calipers, every sheet |
| Not in any model | Focuser drawtube play, heat, wind, glue-up warp, the feeds | First light and scrap cuts |
