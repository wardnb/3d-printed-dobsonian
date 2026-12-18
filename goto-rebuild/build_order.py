"""
Build order (2026-12-13): the order the scope goes together in, as stages. reach_check.py tests every fastener with ONLY
the parts of its own stage and the stages listed as present, so "can this screw be got at" is asked at the moment the
screw goes in, not on the finished scope. A part belongs to the FIRST stage whose pattern matches its name; stages are
listed in build order. Within a stage everything is taken as present at once (the order inside a stage is not modelled).
"""
import re

# (stage, pattern, stages already in place when this one is built)
STAGES = [
    ("ground board", r"ground_|feet$|foot_studs|az_track|az_belt_on_rim|pivot_stud|pivot_plate|az_enc_(disc|ring|boss)", []),
    ("rocker carcass", r"rocker_|pivot_housing|trunk_post_horn|az_spring_post", []),
    ("roller blocks", r"alt_roller|alt_axles|alt_lateral|az_roller|az_axles|az_flange", ["rocker carcass"]),
    ("alt drive arm (bench)", r"alt_(arm_plate|pinion|jack|pulley|motor|standoff|pivot_spacer_AB)", []),
    ("az drive arm (bench)", r"az_(arm_plate|pinion|jack|pulley|motor|standoff|pivot_spacer_AB|tail_block|tail_bolt|tail_spacer|brake_striker)", []),
    ("alt drive on the wall", r"alt_(?!bearing|belt)", ["rocker carcass", "roller blocks", "alt drive arm (bench)"]),
    ("az drive on the rocker", r"az_(?!enc_(disc|ring|boss))", ["rocker carcass", "roller blocks", "az drive arm (bench)"]),
    ("electronics", r"elec|battery", ["rocker carcass", "roller blocks", "alt drive on the wall", "az drive on the rocker"]),
    ("cell triangles (bench)", r"cell_(triangles|pads)", []),
    ("cell (bench)", r"cell_(?!collimation|push_screws|bushings|push_plates|plate_screws|disc_springs)", ["cell triangles (bench)"]),
    ("mirror on the cell", r"primary_mirror", ["cell (bench)"]),
    ("mirror box", r"mirror_cage|corner_|cell_(push_plates|plate_screws)", []),      # the push plates go on the board before the cell goes in
    ("finder cradle (bench), then onto the back wall", r"boxfinder_(cradle|adjuster|screws)|box_usb_hub", []),
    ("D bearings on the box", r"alt_bearing|d_strut|track_|alt_belt|trunk_post_axis", ["mirror box"]),
    ("cell into the box", r"cell_", ["cell (bench)", "mirror on the cell", "mirror box", "D bearings on the box"]),
    ("pole pairs (bench)", r"truss_poles|pole_plugs|pair_", []),
    ("secondary holder (bench)", r"secondary_(?!centre_bolt|bolt_stack|push_screws|plate_screws)", []),
    ("cage frame", r"cage_(ring|struts|diagonal|board_rails)", []),
    ("spider", r"quad_", ["cage frame"]),
    ("secondary into the hub", r"secondary_", ["cage frame", "spider", "secondary holder (bench)"]),
    ("cage fittings", r"cage_(?!waypoint_finder)|feather_touch", ["cage frame", "spider", "secondary holder (bench)", "secondary into the hub"]),
    ("finder and eyepiece (field)", r"cage_waypoint_finder|boxfinder_waypoint|eyepiece", ["mirror box", "finder cradle (bench), then onto the back wall", "cage frame", "spider", "secondary holder (bench)", "secondary into the hub", "cage fittings"]),
    ("cables", r"cable_", []),
]
_RX = [(n, re.compile(p)) for n, p, _ in STAGES]
_PRESENT = {n: pr for n, _, pr in STAGES}
ORDER = {n: i for i, (n, _, _) in enumerate(STAGES)}


def stage_of(name):
    for n, rx in _RX:
        if rx.match(name):
            return n
    return None


def present_at(stage):
    """Stages in place while `stage` is being built, itself included."""
    out, todo = set(), [stage]
    while todo:
        s = todo.pop()
        if s not in out:
            out.add(s)
            todo += _PRESENT[s]
    return out
