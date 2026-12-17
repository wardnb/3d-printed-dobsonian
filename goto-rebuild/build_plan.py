"""
Order of work, from bare stock to first light (2026-12-17, step 2 of "simulate the whole build").  -> ../docs/build_plan.md
Each job: id, title, needs (ids), parts it makes (names in machining_review.R), cure (nights of glue), gate (a measurement nobody has yet), how, check.
The script stops if a job needs something that does not exist, if the order loops, or if a made part in machining_review is in no job.
"""
import json
import sys

import machining_review as mr

J = []


def j(i, title, needs="", parts="", cure=0, how="", check=""):
    J.append(dict(id=i, title=title, needs=needs.split(), parts=[p.strip() for p in parts.split(";") if p.strip()], cure=cure, how=how, check=check))


# ---- measurements: nothing else unlocks the waiting parts
j("M1", "MEASURE the birch thickness, every sheet", how="Calipers, four places a sheet. Set `ply` and re-run before cutting any birch.", check="Sheets within 0.010 of each other, or mark which sheet makes what")
j("M2", "CONFIRM the mirror's focal length (63.2 in assumed, f/3.95 from memory)", how="Torch beside a screen at about 126 in from the mirror: where the returned spot is sharpest, half that distance is the focal length.", check="To 0.1 in. 1 % wrong moves the focus 16 mm, more than the spare travel")
j("M3", "MEASURE the coma corrector's focal plane above its shoulder", how="When it arrives.", check="To 1 mm; then L is fixed")
j("M4", "Claude re-runs the model with M1 to M3; then print the block fixtures", "M1 M2 M3", how="New pole lengths, corner and pair fixtures, rod blocks.", check="All checks OK")
# ---- bench tests: cheap pieces that settle the two assumptions no calculation can
LIM = json.load(open("out/tests/report.json"))["limits"]
A_, B_ = LIM["A"], LIM["B"]
j("X1", "BENCH TEST A: does one corner clamp hold?", "", "Corner clamp test block; Corner clamp plates; Pole plugs", 1,
  "Tap the END of one plug's shank 1/4-20, 0.6 deep, and fit a forged shoulder eye bolt. That hole does no harm later, inside the pole. | Drop both plugs in the cups, slide the plate on, throw the lever as hard as you would in the dark. "
  "| Stand the indicator on the BIRCH next to the block, tip on the plug with the eye bolt. Take up the slack with 5 lb, then zero it. "
  f"| Pull 30 lb on the scale at the end of the 2 x 4. That is {A_['pull_lb']} lb on the plug. Read the indicator, let go, see that it comes back. Do it three times. "
  "| Go to 40 lb on the scale (200 lb on the plug). Keep your head and hands out from under the beam. | Open and close the lever five times. Read where the plug comes back to each time. | Take it apart and look at the lips and cups for dents.",
  f"PASS: moves {A_['pass_in']:.4f} in or less at 150 lb (about {A_['expected_in']:.4f} expected); comes back to zero within 0.0005; no jump on the way to 200 lb; returns within 0.001 after every re-clamp; no dents you can feel. "
  f"FAIL: stop, do not cut the corner blocks, and send Claude the readings. At the limit the poles' share of the drift is {A_['drift_at_pass_mm']:.2f} mm instead of {A_['drift_stiff_mm']:.2f}")
j("X2", "BENCH TEST B: do the collimation screws hold in birch?", "", "Collimation test pieces", 1,
  "Rest the birch on two blocks, strip on top. Bolt up from below through two disc springs (hollow sides facing each other) and hardened washers. | Set the strip level, 0.60 in above the birch, with the two push screws. "
  "| Tighten the bolt until the springs are flat, then back off. Count the turns until it goes slack: about 0.95. Tighten to flat again and back off 3/8 turn. That is the working setting. "
  f"| Indicator foot on the birch beside a push screw, tip on the strip over the bolt. Zero it. Set {B_['weight_lb']:.0f} lb on the strip, read, take it off. Do it three times. You need an indicator that reads 0.0005 or finer. "
  "| Pull the strip sideways with the luggage scale to 15 lb. | Leave it a week. Then count the turns until the bolt goes slack.",
  f"PASS: moves {B_['pass_in']:.4f} in or less (about {B_['expected_in']:.4f} expected); slack at 0.8 to 1.1 turns; no slip at 15 lb sideways; after a week it still takes 0.3 turn or more to go slack. "
  "FAIL: send Claude the readings. The fix is a steel or aluminium plate under the inserts, so do it before the mirror board is cut")
# ---- base
j("B1", "Ground board: cut, glue", "M1", "Ground board: hub, arms, ring, lower ring", 2, "Night 1: hub, arms and upper ring on a flat table. Night 2: lower ring pieces between the arms. Wax paper, weights every 6 in.", "Straightedge across the ring: no gap over 0.02 in")
j("B2", "Rocker carcass: floor, walls, ends, gussets", "M1 T5", "Rocker walls; Rocker floor; Rocker ends, gussets", 1, "WALLS WAIT for the balance point (T5): their height moves 0.76 in per inch of axis. Dry-fit with the D spacing, then glue on the flat ground board; gussets in the same session.", "Wall to wall within 0.02 at both ends and at the roller notches; diagonals equal")
j("B3", "Azimuth: track, pivot, rollers, belt on the rim", "B1 B2", "Azimuth roller blocks; Cam cheeks, track, flange plates, tabs; Pivot plate, bearing housing", 1, "Track screws, then the belt glued teeth-out. Rocker on: slide paper under each roller.", "If a roller turns freely, shim under that flange plate (errors reach 0.06 in; the rocker twists enough for most of it)")
j("B4", "Altitude roller blocks on the walls", "B2", "Altitude roller blocks", 0, "Cross bolts from outside. Side tabs stay OFF until the tube is in.", "A straight bar across the pair: both rollers touch")
j("B5", "Drives, brakes, clutches", "B3 B4 T7", "Drive arm plates; Drive base plate, strip, brake rockers, cam disc, handle; Spring, tail, park, striker, follower blocks, cam bracket, brake shoes and bracket; Wall angle, spring anchor; Spacers, studs, shafts (sheet 9); Cell pads, brake pads", 0, "Arms built on the bench. Parking bushing is drilled in the D last, with the tube at the zenith.", "Belt engages and lifts clear on both axes")
j("B6", "Electronics, battery shelf, cables", "B5", "Battery shelf, cheeks, electronics lids", 0, "", "Both motors run from the Servo II")
# ---- tube
j("T1", "Mirror cell", "", "Cell frame; Cell triangles; Cell load posts; Cell guard posts; Cell stiffening bars; Pivot posts of the cell", 1, "Bars epoxied and screwed. Can start today.", "Frame flat to 0.005 after the glue sets")
j("T2", "Mirror box: panels cut and glued", "M1 T1 X2", "Mirror box sides; Mirror board; Box top ring; Box walls, lid, bottom cover; Box cleats and pads; Finder cradle plates, spacers, yoke", 2, "Do NOT cut the D holes in the sides yet. Night 1: board in the dados, sides, walls, ring. Night 2: the three bushings in epoxy with the bolts through the cell frame as the jig (waxed bolts).", "Diagonals equal; the cell lifts out through the ring")
j("T3", "Cage: rings, posts, rails, diagonals, focuser board, spider, secondary", "", "Cage rings; Focuser board; Cage posts; Focuser rails; Cage diagonals; Spider hub; Spider vanes; Secondary carrier, gluing jig; Secondary body; Vee plate; Alignment bar (a tool); Baffle and clips; Ballast, trunk posts, pointer", 1, "Posts and rails first, rings squared on them, then the diagonals. RTV on the secondary overnight. Rings can be cut today; the board's focuser holes too.", "Rings parallel within 0.005 at all six bars")
j("T4", "Truss: one gluing session with everything standing", "M4 T2 T3 X1", "Corner blocks; Pair blocks; Carbon poles", 2, "Night 1: plugs into the poles. Night 2: box on the floor, corner blocks screwed on with wet epoxy, pair blocks knobbed to the cage, poles into wet pair blocks, three levers down. The scope is its own jig.", "Before the glue: levers close and the cage sits without rocking")
j("T5", "WEIGH the finished tube and find its balance point; re-run", "T4", how="Box on one scale, cage on the other, 51 in apart, with mirror, focuser, eyepiece and a dummy for the Ds.", check="Balance point to 0.15 in. This fixes the D position and the wall height")
j("T6", "Altitude bearings: cut, glue, final rim pass, track strip, belt", "M1 T5", "Altitude D, inner layer; Altitude D, outer layers + final rim pass; Roller strips", 3, "Night 1: layers on the two dowels, rim 0.03 over size. Then one rim pass to size. Night 2: strip. Night 3: belt.", "Rim 14.000 within 0.005 all round on both")
j("T7", "Ds onto the box, side struts, tube into the rocker", "T6 B4", "Side struts", 1, "Drill the box through the D. Bushings in epoxy on waxed dowels. Strut: D end first, then cut the box end to fit. Lower the tube in, THEN fit the side tabs with a 0.05 card each side.", "Tube turns 15-90 deg by hand with no rub")
j("F1", "Take apart, finish, rebuild", "B6 T7", how="Dye and varnish, blast and anodize. Mask every glue face, bore and cup. The corner and pair blocks and plugs are glued in T4: have them blasted and anodized BEFORE that, with the cups, bores and shanks masked.", check="")
j("F2", "First light: collimate, then fill in docs/predictions.md", "F1", how="", check="")


def main():
    ids = {x["id"]: x for x in J}
    bad = [f"{x['id']} needs {n}, which is not a job" for x in J for n in x["needs"] if n not in ids]
    names = {q["part"] for q in mr.R}
    done = [p for x in J for p in x["parts"]]
    bad += [f"in no job: {p}" for p in names - set(done)] + [f"unknown part: {p}" for p in set(done) - names] + [f"made twice: {p}" for p in set(done) if done.count(p) > 1]
    order, seen = [], set()
    while len(order) < len(J) and not bad:
        free = [x for x in J if x["id"] not in seen and all(n in seen for n in x["needs"])]
        if not free:
            bad.append("loop among " + ", ".join(x["id"] for x in J if x["id"] not in seen))
            break
        seen |= {x["id"] for x in free}
        order += free
    if bad:
        print("\n".join(bad)); print("FAULTS"); sys.exit(1)
    night, via = {}, {}
    for x in order:
        b = max(x["needs"], key=lambda n: night[n], default=None)
        night[x["id"]], via[x["id"]] = (night[b] if b else 0) + x["cure"], b
    chain, k = [], order[-1]["id"]
    while k:
        chain.append(k); k = via[k]
    meas = {"M1", "M2", "M3", "M4", "T5"}
    def gates(i, acc=None):
        acc = set() if acc is None else acc
        for n in ids[i]["needs"]:
            if n in meas:
                acc.add(n)
            gates(n, acc)
        return acc
    md = ["# Order of work", "", "Written by `goto-rebuild/build_plan.py`; edit the jobs there. The script checks that every made part is in exactly one job and that nothing is",
          "needed before it exists. Whether a clamp fits or a glue-up can be done in one go is judgement, not simulation.", "",
          f"**{len(J)} jobs. At least {night[chain[0]]} nights of glue curing in a row** ({' > '.join(reversed(chain))}); {sum(x['cure'] for x in J)} altogether, many of them side by side.", "",
          "**Can start before any measurement:** " + ", ".join(f"{x['id']} {x['title'].split(':')[0].lower()}" for x in J if not x["needs"] and x["id"][0] != "M") + ".", ""]
    for x in order:
        g = sorted(gates(x["id"]))
        md += [f"## {x['id']}  {x['title']}", "", f"After: {', '.join(x['needs']) or 'nothing'}" + (f" · waits for {', '.join(g)}" if g else "") + (f" · {x['cure']} night(s) of glue" if x["cure"] else ""), ""]
        md += ([f"- Makes: {'; '.join(x['parts'])}"] if x["parts"] else []) + ([f"- {x['how'].replace(' | ', ' ')}"] if x["how"] else []) + ([f"- **Check:** {x['check']}"] if x["check"] else []) + [""]
    open("../docs/build_plan.md", "w").write("\n".join(md).rstrip() + "\n")
    print("order", [x["id"] for x in order]); print("chain", list(reversed(chain)), night[chain[0]], "nights"); print("OK")


if __name__ == "__main__":
    main()
