# 16" f/3.9 GoTo Dob rebuild — parametric model

Parametric CadQuery model of the DobStuff 16" rebuild: 3/8" 6061 upper cage, straight quad spider on the
posts between the rings, self-aligning 3.5" secondary holder, wide-pair 6-pole truss on the mirror cage's
stub tubes, belt-on-rim SiTech drives (GM9413 alt, GM9213 az on the rocker).

Design doc: [`../docs/design.md`](../docs/design.md) (exported) · living doc: https://claude.ai/code/artifact/a2bd133b-cebf-4c55-a572-9a930c1ab10f · project context: [`../CLAUDE.md`](../CLAUDE.md)
3D viewer: https://claude.ai/artifact/J1dg2GqFYWfny88NzJT5gF

## Run

    pip install cadquery numpy matplotlib shapely
    python dob_model.py        # whole scope -> out/*.glb, out/dob16_alt45.step, out/params.json
    python export_cage.py      # upper cage fit checks + DXF/STEP -> out/upper_cage/
    python export_holder.py    # secondary holder, carrier, vee plate, gluing jig, joint fit check -> out/secondary_holder/
    python holder_joint_study.py   # secondary joint: preload window, Hertz, tilt -> out/secondary_holder/joint_study.json
    python export_cell.py      # mirror cell fit checks + DXF/STEP -> out/cell/
    python cell_joint_study.py     # primary joint: disc-spring window, tilt, frame-bending estimate -> out/cell/joint_study.json
    python cage_truss_fe.py        # cage_fe frame standing on the truss poles -> out/upper_cage/cage_truss_fe.json
    python rocker_wall_fe.py       # rocker wall sideways stiffness, sway/yaw modes -> out/rocker/wall_fe.json
    python focuser_board_fe.py     # plate FE of the focuser board -> out/upper_cage/focuser_board_fe.json
    python ground_ring_fe.py       # ground ring under the az rollers: axis lean vs azimuth -> out/rocker/ground_ring_fe.json (~35 s)
    python assembly_audit.py       # after dob_model.py: every solid must be attached, through touching parts, to the feet -> out/audit/attachment.json (~2 min; --pairs lists touching pairs)
    python balance.py              # after dob_model.py: weighs every tube solid, moment about the altitude axis, axis shift still needed -> out/audit/balance.json
    python pole_insertion.py       # can each rigid pole pair enter its two cups; gib travel; cone seat left -> out/truss_joints/pole_insertion.json
    python reach_check.py          # after dob_model.py: driver on every drawn screw and every empty fastener hole at its build stage (build_order.py), finger room at 15-90 deg -> out/audit/reach.json (~5 min)
    python motion_sweep.py         # after reach_check.py: tube 15-90 deg, rocker 360 deg, cables, undrawn heads, five setup moves -> out/audit/motion_sweep.json (~8 min)
    python soft_parts.py           # cable lengths from cables.py's routes and the shroud pattern -> out/audit/soft_parts.json
    python cell_frame_fe.py        # plate FE of the cell frame: tilt + decentre horizon->zenith, rib/thickness variants -> out/cell/frame_fe.json
    python export_rocker.py    # rocker, ground board, bearing layers: fit checks + DXFs + cut layout on 24.4 x 48 AltMill blanks -> out/rocker/
    python cage_fe.py quad     # cage + spider collimation-drift FE
    python truss_fe.py         # truss FE (layouts, joint stiffness)
    python build_site.py       # viewer -> dist/ (GLBs base64 as .txt for the artifact host)

## Files

| File | What |
| --- | --- |
| `dob_model.py` | Whole scope, balance solve, mirror cage, truss, bearings, drives |
| `upper_cage.py` | Rings, posts, rails, focuser board, spiders (quad/Destiny/wire), finder, tools |
| `secondary_holder.py` | Carrier, 45° body, gluing jig |
| `rocker.py` | Rocker, ground board, 14" D bearings (derive numbers, build solids and flats) |
| `cage_fe.py`, `truss_fe.py`, `wire_geo*.py` | Frame FE studies |
| `site/index.html` | three.js viewer template |

## Inputs still assumed (measure)

Box ring back outline (swing radius), weights, carbon tube bore; Feather Touch FTF2015 bolt circle; secondary thickness; cell (silicone-bonded or loose on pads). Full list in `../docs/design.md`.
