# Stacked shop errors: what matters and what does not

From `goto-rebuild/tolerance_study.py` (2026-12-17; 20,000 simulated builds, results in `out/audit/tolerance.json`). Every shop error in it is **ASSUMED**;
parts are rigid except the poles. Not in it: warp in glue-ups, birch moving with the weather, mistakes.

## Hold these

| What | Why | How close |
| --- | --- | --- |
| Mirror focal length | f/3.95 (63.2 in) from Nick's memory, "or so" (2026-12-17); 0.02 in the f-number is 8 mm of focus. Each 1 % moves the focus 16 mm; the corrector has +10 to -9 mm to spare. The poles would come out the wrong length | Measure to 0.1 in **before cutting poles** |
| Corrector focal plane | Same budget | 1 mm |
| Birch thickness | Six layers add up across the tube. Unmeasured, about 4 tubes in 100 would not drop in between the side tabs and the rollers could run at the strip's edge; measured, none | Measure, set `ply`, re-run |
| Balance point | Fixes where the Ds bolt on and how tall the rocker walls are | 0.15 in |
| Equal length of the four posts and two rails | Rings parallel | 0.003 |
| D rim | Runs on the rollers | 0.005 round |

## Do not fuss over these

- **Pole length to 0.01 in:** the cage ends up about 0.04 in off centre and 1 mrad tilted at worst-of-20, which collimation takes out. Poles out by this much move the focus under 1 mm with everything else added.
- **Pole angle:** a fixture 0.3 deg out makes a pole miss its cup by 0.19 in; 6 lb of hand push seats it.
- **Altitude axis level:** about 5 arcmin out. Pointing software takes it.
- **Azimuth rollers:** one of the four can be 0.06 in off the others. The rocker twists enough for most of it (its stiffness is a guess); shim if one turns freely.

## Changed because of this

| Found | Fixed |
| --- | --- |
| Cage rings on posts and rails: with 0.257 holes and end taps drilled to a mark, no build went together | Ring holes 0.281 (diagonals 0.221) and a printed drill guide: 99.9 % |
| Cell bolts: three bronze bushings pressed into CNC holes would bind in 99 of 100 | Holes 0.515; bushings set in epoxy with the cell's own bolts as the jig |
| D drill bushings pressed into CNC holes: 1 in 4 fits | Set in epoxy on the dowels, through the D |
| The box sides were to be drilled for the Ds before the weighing that decides where the Ds go | Those holes wait: drill them through the D after weighing |
| Corner-block screws (1-1/4) bottomed in their holes at any birch thickness, so they would not have clamped | 1 in screws |
| Side-strut screws bottomed in thin birch; the D-end head stood 0.01 proud, 0.05 from a side tab | 1-3/8 with no washer (D end), 1-1/4 with two washers (box end) |
