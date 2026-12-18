"""Builds the cut-plan page (out/cut_plan/index.html) from out/cut_plan/plan.json. Run after cut_plan.py."""
import json
import os

from shapely.geometry import LinearRing

plan = json.load(open("out/cut_plan/plan.json"))


def slim(rings):
    out = []
    for r in rings:
        lr = LinearRing(r).simplify(0.008)
        out.append([[round(x, 2), round(y, 2)] for x, y in lr.coords])
    return out


for o in plan["options"]:
    for s in o["sheets"]:
        s["label"] = s["label"].replace('.0"', '"')
        s["stock"] = slim(s["stock"])
        for p in s["parts"]:
            p["rings"] = slim(p["rings"])
for o in plan["half"]:
    for s in o["sheets"]:
        s["stock"] = slim(s["stock"])
        for p in s["parts"]:
            p["rings"] = slim(p["rings"])

BARS = [
    # Midwest and OnlineMetals prices checked 2-3 Nov 2026 (plates and the 3" round / 1-3/4 square from Midwest, the rest from OnlineMetals) (their per-piece cut fee is ~$7.50, so fewer, longer pieces win; a 72" piece of
    # 3/4" square costs less than a 48" one). 6061-T6 throughout.
    dict(id="sq34", stock="6061 square bar 3/4\" × 3/4\"", order="48\"", cuts="4 × 7.50\" + 3 × 4.15\"", parts="Upper cage posts; cell guard posts milled down to 1/2\" square"),
    dict(id="fl34x114", stock="6061 flat bar 3/4\" × 1 1/4\"", order="36\"", cuts="2 × 7.50\"", parts="Focuser rails ripped to 1/2\" × 3/4\" (sheet 10); the node and clevis blocks are gone since 2026-12-17, so ~20\" is spare"),
    dict(id="rd12", stock="6061 round bar 1/2\"", order="12\"", cuts="short pieces", parts="Alt lever grip and brake pivot spacer (the cell's pivot posts were dropped 2026-12-17: the balls sit in the arm bars)"),
    # cell stiffening bars (2026-12-12, cell_frame_fe.py): not yet ordered
    dict(id="fl12x34", stock="6061 flat bar 1/2\" × 3/4\"", order="36\"", cuts="3 × 6.20\" + 2 × 2.75\" (mitre to fit)", parts="Cell frame stiffening bars, on edge on top of the 1/2\" frame: one per arm, two braces to the load posts; epoxy + #10-32 FHCS from below"),
    dict(id="tube58", stock="6061-T6 drawn round tube 5/8\" OD × 0.058\" wall", order="72\"", cuts="none", parts="SPARE, already bought: the cage diagonals and side struts are solid rods since 2026-12-17"),
    dict(id="rd12long", stock="6061 round bar 1/2\"", order="72\"", cuts="6 × 10.0\"", parts="Upper cage diagonals (sheet 11): solid, both ends sawn 38.5° off square and tapped #10-32. NOT YET ORDERED"),
    dict(id="rd34", stock="6061 round bar 3/4\"", order="24\"", cuts="2 × 9.6\"", parts="Side struts, D tip to box (sheet 7): solid, ends sawn and tapped 1/4-20. NOT YET ORDERED"),
    dict(id="brass", stock="Brass round 1-3/4\" and strip 1/16 × 3/4\"", order="1-1/2\" and 3\"", cuts="1 × 1.38\"; 1 × 2.2\"", parts="Ballast weight, 1.0 lb (sheet 11); altitude pointer. Not yet ordered"),
    dict(id="fl58x2", stock="6061 flat bar 5/8\" × 2\"", order="12\"", cuts="2 × 3.95\"", parts="Mirror cell load posts (sheet 13; face to 0.60). NOT YET ORDERED: until 2026-12-17 they were nested by mistake as 1/2\" plate parts"),
    dict(id="smallal", stock="Drive blocks (sheets 5-8): nothing to buy, all come out of stock on hand", order="none", cuts="from the spare 8\" of 1-3/4 square: park block 2.4, az brake shoe 0.95, az cam bracket 0.85, bearing housing 0.4; from the spare 20\" of 3/4 × 1-1/4: spring 1.5, tail 0.7, striker 0.7, follower 0.5, alt brake shoe 1.6; az brake bracket from the leftover 3/16 O1 (annealed)", parts="Small machined blocks; every size is on drawing sheets 5-8"),
    dict(id="angles", stock="6061 angle: 2 × 2 × 1/4 and 3/4 × 3/4 × 1/8", order="1\" and 2\"", cuts="1 × 1.00\"; 1 × 1.40\"", parts="Azimuth arm's wall angle; azimuth spring anchor. Not yet ordered"),
    dict(id="rods", stock="Ground steel rod 3/8\" and 1/4\"; 1/2\" brass rod", order="12\" each", cuts="3/8: 1.91 + 1.42; 1/4: 3.12; brass: 1.30 + 0.25", parts="Altitude arm pivot stud, azimuth cam shaft, altitude guide rod, clutch grip (sheet 9). Not yet ordered"),
    dict(id="rd3", stock="6061 round bar 3\"", order="6\"", cuts="2.5\" + 1.15\" + 0.6\"", parts="Secondary holder body (45° face milled); spider hub (turned to 2.6); azimuth pivot plate (3\" dia × 1/2)"),
    dict(id="sq214", stock="6061 square bar 2 1/4\" × 2 1/4\"", order="12\"", cuts="3 × 3.70\"", parts="Corner blocks on the mirror box (faced to 3.6 × 2.0 × 1.7)"),
    dict(id="sq134", stock="6061 square bar 1 3/4\" × 1 3/4\"", order="20\"", cuts="3 × 3.70\"", parts="Truss pair blocks (faced to 1.6 × 1.6); the socket spigots are gone, so ~8\" is spare"),
    dict(id="rd138", stock="6061 round bar 1 3/8\"", order="48\"", cuts="6 × 4.1\"", parts="Pole plugs (the 1.375\" lip is the bar's own surface; sheet 3) if made in-house; skip if the turning service supplies material"),
    # roller bearings (2026-11-07, roller_study.py): not yet ordered
    dict(id="bar1520", stock="6061 rectangular bar 1 1/2\" × 2\"", order="18\"", cuts="4 × 2.20\" + 4 × 1.50\"", parts="Alt roller blocks (2.2 tall, saddle over the wall) and four az roller blocks (1.5, roller down, hung through the floor at its corners); faced to 1.4 wide"),
    dict(id="fl116x58", stock="6061-T6 flat bar 1/16\" × 5/8\"", order="2 × 48\"", cuts="2 × ~40\" (trim on the rim)", parts="Alt roller tracks, bent around the D rims and epoxy-bonded (elastic at R 14: strap-clamp while curing)"),
    dict(id="pl18", stock="6061 plate 1/8\" × 12\" × 48\"", order="1", cuts="4 × 90° ring segments (r 12.25–13.25, 18.7 × 4.6 each) + 4 flange plates 2.4 × 3.0", parts="Az roller track ring on the ground ring (joints at 45°+k·90°, off the birch joints); az block flange plates (DXFs in out/rocker/)"),
]
OTHER = [
    dict(id="st14x2", stock="Steel flat bar 1/4\" × 2\"", order="12\"", cuts="3 × 2.75\"", parts="Push plates under the mirror board"),
    dict(id="delrin1", stock="Delrin (acetal) rod 1\"", order="6\"", cuts="9 × 0.25\"", parts="Cell pads"),
    dict(id="delrin18", stock="Delrin sheet 1/8\"", order="small offcut", cuts="2 × 0.5\" × 1.4\"", parts="Edge gusset faces"),
    dict(id="cork", stock="Cork sheet 1/16\"", order="6\" × 6\"", cuts="9 × 1\" discs", parts="Pad faces"),
    dict(id="ss020", stock="301/302 stainless strip 0.020\" × 1.5\"", order="36\"", cuts="4 × 8.5\"", parts="Quad spider vanes"),
    dict(id="carbon", stock="Roll-wrapped carbon tube, Rock West 45562: 1.125\" ID × 1.240\" OD × 72\", unidirectional", order="3 × 72\" (ORDERED 3 Nov, ~$564 delivered)", cuts="35.04\" ×2 and 35.10\" ×4 at L = 13.2, f/3.95 (PROVISIONAL, do not cut), two per tube (pair-block bond trimmed to 1.08\" so a pair fits in 72\")", parts="Truss poles. Also priced: Clearwater 1.125-1.253-TW-72 $164 ea (twill skin, $535 shipped), DragonPlate FDPT1.125*1.25*72 $169.43 ea."),
]

# Everything else to buy (2026-10-31). when: "now" = drawn and fixed; "measure" = wait for a measurement or the part it
# fits; "test" = wait for the friction test; "later" = not designed yet. n = quantity the line total multiplies.
def B(id, item, n, spec, when, src=""):
    return dict(id="buy:" + id, item=item, n=n, spec=spec, when=when, src=src)


BUY = [
    dict(group="Truss and joints", items=[
        B("turn", "Turning job: pole plugs (only if not made in-house)", 1, "6 plugs from out/corner_clamp/pole_plug_x6.step (sheet 3), 6061; skip if the rotary-axis trial plug seats well. Shank 1.100\" for the first tube measured: measure the other five bores first", "measure", "local shop / Xometry"),
        B("pin14x34", "Steel dowel pin 1/4\" × 3/4\"", 3, "Pair block locating dowels (reamed 0.250\")", "now", "McMaster"),
        B("cornerlever", "Ratcheting clamp lever, 1/4-20 female, ~2-1/2\" handle (Kipp / Vlier type) + 1/4-20 threaded rod + washers", 3, "Corner clamps: one lever per corner pulls both poles down through a 3/8\" plate. Stud in a steel thread insert in the block", "test", "McMaster"),
        B("bar38", "6061 flat bar 3/8 × 2-1/2 × 13\"", 1, "Three corner clamp plates (corner_clamp_plate DXF); 1/4\" was too weak", "now", "OnlineMetals"),
        B("cornerscr", "1/4-20 × 1\" button-head screws", 12, "Corner blocks to the box's top ring from below (10 used), with epoxy", "now", "McMaster"),
        B("pairknob", "1/4-20 knob Ø0.9\" on a 1/2\" × 2-3/4\" extension (1/4-20 male-female standoff or turned 6061) + 1/4-20 stud", 3, "Pair-block knobs: hung 2-3/4\" under the block, because straight under it the knob is pinched between the two poles (reach_check.py, 2026-12-13)", "now", "McMaster"),
        B("epoxy", "Structural epoxy + gun + nozzles", 1, "3M DP420 or DP460 (50 ml cartridges, 3): plugs in poles, poles in pair blocks, corner blocks on the ring, and the 1/16\" roller track strips on the D rims", "now", ""),
    ]),
    dict(group="Upper cage, spider, finder", items=[
        B("cage14", "1/4-20 stainless FHCS / SHCS assortment", 1, "~20 screws: 8 ring-to-post, 4 focuser rails, 4 focuser board screws; buy 5/8\" and 3/4\" lengths", "now", "McMaster / Bolt Depot"),
        B("cage10", "#10-32 stainless assortment", 1, "~42: 12 diagonal ends (10 SHCS + 2 FHCS, 1/2\" long), 4 vane tension studs (+ nuts, washers), 4 finder cradle FHCS through the mirror box boards (#10-32 x 1-1/4) + cradle screws", "now", ""),
        B("setscr", "#10-32 ball-point set screws", 6, "Finder tilt plate (3) and yaw yoke (2) + spare", "now", "McMaster"),
        B("shoe", "Synta-style metal finder shoe", 1, "For the Waypoint (WO slide base); drill the tilt plate to the shoe you get", "now", ""),
        B("shroud", "Light shroud: four-way stretch black Lycra, about 1.25 yd of 60\" width + 4 yd of 1/2\" elastic", 1, "Sock from the cage's lower ring to the box's top ring (soft_parts.py): cut 58\" round the top, 64\" round the bottom, 42\" long (10 % under size), elastic hems; the top must go round the OUTSIDE of the ring, not the pair blocks", "later", ""),
        B("cables", "USB3 cables 0.75 m (rocker lead) + 2 m (tube trunk) with a coupler; powered USB3 hub (now on the finder cradle on the mirror box); USB3 1 m finder cable + 0.3 m camera patch lead; 2-conductor 18 AWG (12 V) and 22 AWG (heater) 3 m each with an inline connector pair; two 3/8 x 2 in aluminium standoffs + two 1/4-20 threaded inserts (trunk posts); adhesive tie mounts; 3 hook-and-loop wraps", 1, "Rocker lead: panel -> post under the plain wall's front horn tip -> 16 in free span -> connectors at the tip of a post on the plain-side D at the altitude axis (the span twists, its length never changes). Tube trunk: from there over the D's straight edge, up a pole, to the hub on the cage's lower ring. All drawn as solids (cables.py) and swept; lengths in out/audit/soft_parts.json; SiTech motor cables need 60 and 52 in: check the supplied length", "later", ""),
        B("baffle", "Black Kydex or ABS sheet 0.04\" × 8 × 20\" + 8 × #6-32 × 3/4 screws", 1, "Cage baffle opposite the focuser (upper_cage.baffle): bent to r 8.38, ±65°, on eight printed clips (four per ring, #6-32 tapped in the rings); two slots from the sky edge pass the 45° and 315° vanes", "later", ""),
        B("rollpin", "3/32 × 3/8\" stainless roll pins", 1, "8, two per spider vane in the hub (sheet 12)", "now", "McMaster"),
        B("secscr", "#8-32 × 1/2\" SHCS (3) + 1/8 × 1/2\" dowel pins (2)", 1, "Secondary body to carrier, from the body side (sheet 12)", "now", "McMaster"),
        B("helicoil", "Helicoil kit 1/4-20, 1 D inserts (STI tap, 17/64 drill)", 1, "Three in the cage's lower ring for the pair-block studs: a thread used at every setup must not be cut straight into cast plate", "now", "McMaster"),
    ]),
    dict(group="Optics", items=[
        B("sec", "3.5\" minor axis secondary", 1, "1/10 wave or better, enhanced coating; its thickness sets the holder (0.70\" ASSUMED)", "now", "Antares / Protostar / Hubble"),
        B("escc", "Explore Scientific HR coma corrector 2\" (HRCC02-01)", 1, "Always in the train", "now", ""),
        B("ext1", "2\" extension tube, 1\"", 1, "Only for the Paracorr or no-corrector use", "later", ""),
        B("ds14", "Disc spring DIN 2093 14 × 7.2 × 0.5 (l0 0.90 mm) + 1/4\" spherical washer pair + 1/4-20 × 1-1/2 SHCS (not longer: it would bottom)", 6, "Secondary centre bolt (Schnorr 002 800 or Belleville D147205): 3 springs in series (+ spares), the only pull; snug = flat, back off 5/8 turn", "now", "McMaster"),
        B("alignbar", "1/2\" square 6061 bar, 14\" + 2 × #10-32 × 5/8 SHCS", 1, "Alignment bar for squaring the focuser (sheet 10); a tool, not left on the scope", "now", ""),
        B("push28", "1/4-28 × 1-1/2\" screws + 3/4\" knurled knobs + 1/4\" G25 chrome-steel balls", 3, "Secondary push screws: drill a 118° seat in each tip and bond the ball (retaining compound) AFTER the screw is through the hub, the ball does not pass the thread; knobs must stay ≤ 3/4\" (shadow)", "now", "McMaster"),
        B("o1", "O1 ground flat stock 3/16 × 3 × ~6\"", 1, "Secondary vee plate: three radial 90° vees, harden 58–60 HRC (out/secondary_holder/vee_plate_3-16-O1.dxf). Make a test vee first and load it to 45 lb", "now", "McMaster"),
        B("heater", "Kapton heater ~2\" + 10k NTC", 1, "Secondary dew heater on the Pegasus RCA output", "now", ""),
        B("rtv", "Neutral-cure RTV silicone", 1, "Secondary bonding pads (not acetic: it attacks the coating)", "now", ""),
    ]),
    dict(group="Mirror cell", items=[
        B("padscr", "#10-32 × 3/8\" flat head screws (82°)", 9, "Cell pads onto the triangles, heads flush underneath (the arm bar is 0.12\" below)", "now", "McMaster"),
        B("ball38", "3/8\" chrome-steel ball", 6, "Triangle pivots (3 + spare)", "now", "McMaster"),
        B("bolt516", "5/16-24 hex bolt, ~2-1/4\" (measure the board first)", 3, "Collimation pull bolts: snugged once on the disc springs (flat, back off 3/8 turn), no knob; 1/2\" socket", "now", ""),
        B("ds18", "Disc spring DIN 2093 18 × 8.2 × 0.8 (l0 1.30 mm) + hardened 5/16 washers", 10, "Two in series under each bolt head (6 + spares); order by part number: Schnorr 005 400 or Belleville D188208, carbon steel. The standard 18 mm spring has a 9.2 bore and is the wrong one (cell_joint_study.py)", "now", "McMaster / Century Spring"),
        B("bush516", "Flanged SAE 841 bronze bushing, 5/16\" ID", 3, "In the mirror board around the collimation bolts", "measure", "McMaster"),
        B("ins516", "5/16-24 steel thread insert", 3, "In the cell frame if it is cast plate", "now", ""),
        B("ribscr", "#10-32 × 3/4\" FHCS (16) + structural epoxy (3M DP420 / JB Weld)", 1, "Cell stiffening bars: bonded AND screwed from below (countersunk flush in the frame underside); the pivot balls sit in seats in the arm bars", "now", "McMaster"),
        B("push14", "McMaster 91925A115: 1/4-20 × 2-5/8\" swivel-tip set screw, removable 5/16\" steel tip (10° swivel, 1/8\" hex) + 1.5\" knobs threaded 1/4-20 through + jam nuts", 3, "The collimation adjusters: carry the weight, always loaded one way, up to about 210 lb each. They thread up through the steel push plates; snap the tip on above the mirror board before the cell goes in. No catalogue lists a load rating for a pad this small (checked 2026-12-17: McMaster, Carr Lane, Vlier, TE-CO), so load ONE to 210 lb on the bench (bathroom scale under the drill press quill) and look at the tip before fitting. A ball point would see about 1,000 ksi and flatten. Damping grease (Nyogel 767A)", "now", "McMaster"),
        B("pplate", "Low-carbon steel flat bar 1/4 × 2\", 12\" + 12 × #10-32 × 1\" flat-head screws", 1, "Three push plates, 2.75\" each, bedded in epoxy under the mirror board: the push screw threads into the plate and the bolt's disc springs bear on it, so the preload never crosses the birch", "now", "hardware store / McMaster"),
        B("restbtn", "Hardened rest button, 1/2\" head × 1/4\" high, 1/4\" press shank (Carr Lane type)", 3, "Let flush into the frame underside at r 7.7\" under each push screw; sizes ASSUMED, check the catalogue and set cell.C pad_*", "now", "Carr Lane / McMaster"),
        B("fan80", "80 mm 12 V fan + finger guard", 1, "Under the hub, #6 screws", "measure", ""),
        B("wiresaw", "Debonding line (braided fishing line or 0.010\" piano wire)", 1, "Saw through the 9 old glue dabs", "now", ""),
    ]),
    dict(group="Birch, bearings, rocker, ground board", items=[
        B("birch", "Baltic birch 18 mm, 5 × 5 ft — BOUGHT 2026-11-07, ~$460 for three sheets ripped to 24-3/8\" strips", 3, "D bearings, rocker, ground board. Measure the real thickness with calipers before cutting (model uses 0.71\"; 18 mm birch runs 17.5–18.2) and put it in P[\"ply\"]", "now", "bought"),
        B("r10", "R10-2RS or R10-ZZ ball bearing (5/8 × 1-3/8 × 11/32)", 9, "Roller wheels: 4 alt + 4 az + spare (roller_study.py: 21–34 lb each, Hertz ≤ 130 MPa at 3 g on 6061). ZZ shields drag ~1/5 of 2RS seals", "now", "McMaster / VXB"),
        B("sb58", "5/8\" × 1\" shoulder bolt, 1/2-13 thread, 18-8", 8, "Roller axles; the far cheek of each block is tapped 1/2-13", "now", "McMaster"),
        B("fr6", "FR6-2RS flanged bearing (3/8 × 7/8 × 9/32) + 3/8 × 1-1/2 shoulder bolt", 1, "Zero-play az pivot in a 6061 housing on the floor; 5/16-18 steel insert in the ground hub", "now", "McMaster"),
        B("thandle", "3/8-16 T handles (or lifting eye bolts), 5.5\" rod", 2, "Screw into the cell frame's lugs at 60/240° to lift the mirror + cell out through the top ring; removed for observing", "later", "McMaster"),
        B("boxply", "Baltic birch: ONE MORE 5 × 5 sheet of 18 mm, a 2 × 4 ft piece of 6 mm, a 20 × 20\" piece of 12 mm", 1, "New mirror box: 18 mm sides, mirror board, top ring; 6 mm front and back walls and bottom cover; 12 mm lid. DXFs box_* and case_* in out/rocker", "now", ""),
        B("boxhw", "Box hardware: #8 × 1-1/2 (20) and #6 × 1 (28) flat-head wood screws, 2 draw latches, 4 turn buttons, 4 rubber feet 3/4 × 3/8\", foam weatherstrip, 3/8\" closed-cell foam", 1, "Lid latches, bottom cover, foam ring that stops the mirror lifting", "now", ""),
        B("truck", "Folding hand truck, 100+ lb, big wheels, + strap", 1, "Moves the closed box; nothing bolted to the box that could hit the rocker", "later", ""),
        B("xbolt", "1/4-20 × 2\" bolts + nyloc nuts", 8, "Alt roller block cross bolts, through both cheeks and the wall", "now", ""),
        B("trackscr", "#6 × 3/4\" stainless flat-head wood screws (az track segments, flush, beside the roller path) + #10 × 1\" wood screws (flange plates)", 1, "24 of the #6, 16 of the #10 (flange plates: #10-32 × 3/4 machine screws into the block cheeks, 16)", "now", ""),
        B("ptfe", "Virgin PTFE sheet 1/16\"", 1, "Lateral tab faces (4) on the alt roller blocks, 0.05\" off the D; 3 × 3\"", "now", ""),
        B("brake", "Brake parts, per axis: cork-rubber pad 1/8 × 1/4 × 1-1/2\", foot spring ~250 lb/in × 1/2\" long (3/8\" die spring), 1/4\" shoulder screw + bronze bushing", 2, "Drawn 2026-12-12 (drive.py): a 1/4\" 6061 rocker beside the rim; the arm's tail pushes its foot through the spring when the clutch is thrown, the other end lifts the shoe onto the rim's bare outer band (alt) or the ring rim under the belt (az). 14–16 lb on the shoe = 100–120 in-lb hold at μ 0.5 ASSUMED; adjust by sliding the shoe block in the rocker's two radial slots to a 0.06\" feeler gap (0.01\" = 6 % of the hold); a light torsion spring on the pivot holds the shoe off in drive. Rockers are in the cut plan (1/4\" plate); shoe block and striker from scrap", "later", "McMaster"),
        B("park", "Hand-retractable spring plunger 3/8-16, 1/4\" nose, lock-out type + 1/4\" ID drill bushing + lever microswitch", 1, "Zenith parking lock on the drive wall (block past the alt arm pivot); the bushing goes in the D's outer face 13.45\" from the axis; the switch drops into a dimple beside it = SiTech HOME", "later", "McMaster"),
        B("dowel38", "Steel dowel pin 3/8\" + drill bushing 3/8\" ID × 1/2\" OD", 4, "D bearing to box (2 per side)", "now", "McMaster"),
        B("strutscr", "1/4-20 × 1-3/8\" SHCS (2) + 1/4-20 × 1-1/4\" SHCS (2) + four 1/16\" washers (two under each 1-1/4)", 1, "Side struts: the long ones through the D from outside (head in a counterbore), the short ones up through the box's top ring", "now", ""),
        B("gussetscr", "#8 × 1-1/2\" flat-head wood screws", 16, "Four corner gussets in the rocker: two from outside the wall, two up through the floor, each; glue does the work", "now", ""),
        B("bolt14", "1/4-20 bolts + threaded inserts for ply", 12, "D bearing to box side (6 per side)", "now", ""),
        B("feet", "Levelling feet: Ø2\" pad on a 3/8-16 stud + jam nut + 3/8-16 threaded insert for ply", 3, "Ground board feet at r 14\", under the arms; hard pads, not rubber", "now", ""),
        B("pivotpost", "3/8\" hardened precision shaft × 4-1/8\" + retaining compound (Loctite 638) + #10-32 set screw", 1, "Az pivot post: reamed into a 3\" × 1/2\" 6061 plate screwed under the ground hub (four #10 × 1\"). No head on top: the box passes 0.2\" over the bearing housing", "now", "McMaster"),
        B("glue", "Wood glue (Titebond III)", 1, "Laminating the D layers and the ground ring's second layer (three segments under the ring between the arms; glue the butt ends to the arm sides tight) (no laminate: the rollers run on aluminium tracks)", "now", ""),
    ]),
    dict(group="Drives (two identical modules)", items=[
        B("belt9", "GT2 9 mm open belt, 5 m", 1, "Glued teeth-out on the alt rim (~23\") and around the 30\" ground ring (~95\")", "now", ""),
        B("pin20", "GT2 20T flangeless pinion, 8 mm bore, ≥ 9 mm wide", 3, "2 + spare. Hub ≤ 12.5 mm dia (hubless long-toothed type, or turn/file a 16 mm hub down): on the alt rim it runs 0.04\" under the roller track strip", "now", ""),
        B("p16", "GT2 16T, 6 mm belt, 1/4\" (6.35 mm) bore, set screw", 2, "On the gearmotor: shaft measured Ø0.245 = 1/4\" with a flat (not 6 mm)", "now", ""),
        B("p32", "GT2 32T + 152 mm loop (2:1)", 2, "Buy both ratio sets; they are cheap", "test", ""),
        B("p48", "GT2 48T + 170 mm loop (3:1)", 2, "", "test", ""),
        B("shaft8", "8 mm ground shaft, 100 mm + shaft collars", 2, "Jackshafts", "now", ""),
        B("f608", "F608ZZ flanged bearing", 4, "", "now", ""),
        B("m6fh", "#6-32 × 3/4 socket-head screws + nyloc nuts", 8, "Motor flange to plate B through the four free Ø0.15 holes on the 1.63\" square (the countersunk set is the gearbox's own screws)", "now", ""),
        B("shoulder", "3/8\" shoulder bolt + flanged bronze bushing 3/8 × 1/2", 2, "Arm pivots", "now", ""),
        B("smallscr", "Small drive hardware: 1/4-20 × 1-3/4 SHCS (1), 1/4-20 × 1/2 FHCS (2), 1/4-20 × 1 and × 1-1/4 flat heads (assorted), #8-32 × 3/8 (8) and × 1/2 set (1), #10-32 × 3/4 FHCS (2) and × 1/2 (2), M2 × 8 (2), 1/8 × 5/8 hardened dowel, 3/8-16 nyloc (2)", 1, "Tail bolt, tail block, wall bolts, lateral tabs, spring block, strip to angle, home switch, clutch lever pin, arm pivot: see sheets 5-9", "now", "McMaster"),
        B("smallwood", "1/2\" birch offcut 8.2 × 9 (shelf + 2 cheeks), 1/4\" ply 9 × 13 (two lids); #8 × 1-1/2 (4), #6 × 1-1/4 (4), #10 × 3/4 flat (2), #6 × 3/4 flat (3) wood screws", 1, "Battery shelf, electronics lids, spring anchor, bearing housing", "now", ""),
        B("stand10", "#10-32 standoff 0.80\"", 6, "Between arm plates A and B", "now", ""),
        B("springs", "Clutch springs (alt compression ~19 lb, az extension)", 1, "Rate them once the brackets are detailed", "later", ""),
        B("cam", "Clutch hardware: 1/4\" rod + cross pin (alt); 3/8\" shaft × 2\" + two bronze bushings (az)", 1, "Drawn 2026-12-12. Alt: forked lever (two 1/8\" cheeks, cam r 0.42, 0.13 eccentric) on the guide rod, thrown 128° = 0.195\" at the tail. Az: the same cam as a disc on a vertical shaft in a bracket on the wall, handle on top. Levers, cam disc and bracket are shop-made from plate; ~3.5 lb at the handle", "later", "McMaster"),
    ]),
    dict(group="Encoders and electronics", items=[
        B("enc", "Az encoder: the owned Astro Devices HD ring assembly on the pivot bolt (311,296 steps), reader plate under the floor; NO alt encoder (plate solving, 2026-11-08)", 0, "Nothing to buy beyond one anchor screw; floor relief pocket set by the disc thickness. Home microswitch at the zenith park on the Servo II HOME input, ~$5", "later", ""),
        B("power", "12.8 V LiFePO4 20–30 Ah + 12→24 V boost ≥ 6 A for the SiTech only", 1, "One 12 V bus (Pegasus cuts out above ~14 V); the boost feeds the SiTech/motors. Battery + boost on the rocker floor (docs/drive_bringup.md)", "now", ""),
        B("bench", "Bench: 2 × SiTech motor cables (modular + barrel; the motors have SiTech adapter boards), 12 V ≥ 5 A supply, USB-B cable, 3/8 bolt + nylon washers (test-rim pivot)", 1, "Stage 0–2 of docs/drive_bringup.md; the old DobStuff D bearing is the test rim", "now", ""),
        B("pc", "Mini PC: MeLE SE Grade Quieter 4C, N100, 16 GB / 512 GB, fanless — ORDERED 2026-12-11 (two: scope + CNC, interchangeable spares)", 1, "SiTechExe / ASCOM / plate solving, in the electronics box on the rocker. On arrival: confirm Windows 11 Pro is installed and activated, test a cold start below 0 °C", "now", "bought"),
        B("battery", "12.8 V LiFePO4, 20 Ah (about 181 × 77 × 170 mm) + strap", 1, "On a 1/2\" ply shelf on the plain wall's outer face, rear half. It does NOT fit on the rocker floor: the mirror box sweeps down to 1.5\" above the floor (motion_sweep.py). Check the real size against the 3.5 × 7.6\" shelf", "later", ""),
        B("panel", "Electronics lids: two 1/4\" ply lids (5.4 × 7.6\" and 8.8 × 4.6\") + eight #6-32 standoffs (four 1-1/8\", four 1-1/4\") + #8 screws; five rubber grommets (two 3/4\", one 7/8\", one 5/8\", one 1/2\" hole); adhesive cable tie mounts", 1, "Electronics lie on the rocker floor inside, at the two ends (Servo II + boost rear, PC + Powerbox + PD adapter front), a lid over each group; sizes ASSUMED except the Servo II and the PC", "later", ""),
        B("pd", "12 V-input USB-C PD adapter, ≥ 36 W (12–20 V out)", 1, "The MeLE takes USB-C PD only (12–20 V, 24–36 W min, ~7 W typical): a bare 12 V lead will not power it", "now", ""),
        B("trunk", "USB3 + 12 V trunk, enclosure, connectors", 1, "Electronics box not laid out yet", "later", ""),
    ]),
    dict(group="Cutting tools, workholding and shop consumables (2026-11-09: everything needed to cut the whole build)", items=[
        # --- aluminium end mills (ER20 collets 1/8, 1/4, 3/8, 1/2: check the AltMill's set) ---
        B("em14al", "1/4\" single-flute (O-flute) upcut carbide for aluminium, 1\" CL, ×3", 3, "The workhorse on a router: cage rings, cell frame/triangles, arm and base plates, roller blocks, spider blocks, focuser board, az track. One flute keeps the chip load right at 8–24k rpm (0.002\"/tooth = 36 ipm at 18k) and clears the slot; a 3-flute would need 50–145 ipm and welds when the feed drops", "now", "Amana 51411 / SpeTool / Datron-style"),
        B("em14long", "1/4\" 2-flute carbide for aluminium, 1-1/2\" LOC × 4\" (GS Tooling/Sowa Green 101022, $35.89 at Zoro 2026-11-09)", 2, "Corner-block cup roughing (1.4\" deep), roller-block axle slot 1.19 deep, F608 bores, AND the pair-block Ø1.244 bores (no 1/2\" end mill or collet needed). Kodiak's equivalent is $69", "now", "Zoro"),
        B("em18ball", "1/8\" 2FL ball carbide, ≥ 1.5\" reach (reduced neck)", 2, "Corner-block cup 60° cone finish spiral to the apex 1.4\" down; one spare: they snap", "now", ""),
        B("em18flat", "1/8\" 2FL flat carbide, ≥ 1.5\" reach, ×3", 3, "#8-32 tap drills in the blocks, #10 holes and slots in plates, small pockets; spares", "now", ""),
        B("em38al", "3/8\" 2FL carbide for aluminium, 1\" LOC (optional)", 1, "Faster roughing of the 1/2\" cell frame and 1-1/2 × 2 roller-block bar", "later", ""),
        B("chamfer", "90° carbide V-bit / chamfer mill, 1/2\" dia, 1/4\" shank", 1, "The 0.06\" cosmetic chamfers on every block and plate edge (last pass) and spot drilling", "now", ""),
        B("csk82", "82° countersink, 3/8\" body, 1/4\" shank (3- or 6-flute)", 1, "#8 and #10 flat-head screws: ring-to-post FHCS, az track #6 FHCS, finder cradle. 90° V-bits are the wrong angle for FHCS", "now", ""),
        B("round14", "1/4\" radius corner-rounding end mill, carbide", 1, "Top edges of the three corner blocks (R 0.25). Or leave it out and chamfer them like everything else", "later", ""),
        # --- birch ---
        B("comp14", "1/4\" compression bit, 1\" CL, 1/4\" shank, ×2", 2, "Profiling the 18 mm birch (walls, floor, D bearings, ring thirds, mirror box): clean top and bottom edges in 2 passes", "now", "Amana 46170 / SpeTool"),
        B("down14", "1/4\" downcut spiral, ×2", 2, "Pockets, notches and the D lightening windows (keeps the face clean); one spare", "now", ""),
        B("down18", "1/8\" downcut spiral", 1, "Small holes/pilots in birch, the encoder plate relief pocket", "now", ""),
        B("fors", "1/2\" brad-point or Forstner bit", 1, "Drill-bushing seats in the box sides and the D", "now", ""),
        B("st12", "1/2\" straight or spiral bit, 1-1/2\" or longer cutting length, 1/2\" shank", 1, "The last pass round each D rim after its two layers are glued, so the roller and belt run on one true surface 1.42\" thick; also the 2\"-deep roller block faces", "now", ""),
        # --- drills, taps, reamers (hand/drill press unless noted) ---
        B("tapset", "Taps: #6-32, #8-32, #10-32, 1/4-20, 1/4-28, 5/16-18, 3/8-16, 1/2-13 (plug/bottoming) + tap wrench", 1, "#6-32 baffle-clip holes in the cage rings, 1/4-28 secondary push screws in the hub (#3 drill), #10 spider studs/standoffs, 1/4-20 everywhere (corner blocks, pair knobs, cross bolts), 5/16-18 pivot insert, 3/8-16 lifting lugs, 1/2-13 roller-block cheeks", "now", ""),
        B("drills", "Tap/clearance drills: #29, #21, #7, F, 5/16, 27/64, 17/64, 0.201 stub (for the 0.29 bushing), 1/4, 3/8, 13/32", 1, "Number/letter set covers it", "now", ""),
        B("reamers", "Chucking reamers: 0.2495\" (press) and 0.2510\" (slip) for 1/4\" dowels; 0.3745\" for the 3/8\" D dowels; 5/8\" (0.6250) for the roller axles", 1, "Pair-block dowels press in the block (0.2495) and slip in the cage ring (0.2510); 5/8 shoulder bolts want ≤ 0.001 clearance in the block cheeks, or helix-bore to 0.627 and skip the reamer", "now", "McMaster"),
        B("inserts14", "Threaded inserts: 1/4-20 brass EZ-Lok for wood (×30), 5/16-24 steel Keensert/Heli-Coil kit (×3), 5/16-18 steel insert (×1), 1/2-13 Heli-Coil (optional, roller block cheeks if 6061 threads gall)", 1, "D-to-box bolts (12), cell push screws (3), fixture/misc; cell collimation bolts in cast plate", "now", "McMaster"),
        # --- workholding ---
        B("vise", "Low-profile 3\" or 4\" CNC vise (fixed jaw ≤ 2.5\" tall) + parallels + soft jaws stock", 1, "Corner blocks (stud tap, underside), pair-block top holes, roller blocks, plates. Bolts to the spoilboard inserts", "now", "Sienci / Amazon 4\" low-profile"),
        B("clamps", "Spoilboard T-track hold-down kit + 1/4-20 hold-down bolts, strap clamps (×6, ≤ 0.35\" tall over the block) + 1/4-20 × 1-1/2 SHCS, cam clamps (×4)", 1, "Fixtures (two straps each), plate blanks, birch blanks; the printed fixtures have the 2 heat-set inserts each", "now", ""),
        B("tapeca", "Blue painter's tape (2\") + thin CA glue + activator; double-sided CNC tape", 1, "Holding the 21\" ring discs, arm plates and the 1/8\" track ring flat on the spoilboard with no clamps in the tool path", "now", ""),
        B("spoil", "3/4\" MDF spoilboard sheet + 1/4-20 threaded inserts (×30)", 1, "A fresh surfaced spoilboard before the rings: flatness sets the 1/4\" ring's thickness uniformity", "now", ""),
        # --- rotary ---
        B("vortex", "Vortex rotary: 4-jaw chuck + tailstock live centre (if not already in the kit), 1-3/8 round stock stubs", 1, "Pole plugs (6) as continuous spirals; a 60° centre drill for the tailstock end", "now", "Sienci"),
        # --- measuring and finishing ---
        B("meas", "Dial test indicator 0.0005\" + magnetic base; 1-2-3 blocks (pair); gauge pins 0.250 / 0.625 / 1.100 (or a pin set 0.251–0.500); thread pitch gauge", 1, "Tram the fixtures and vise, check cup apex depth and bore sizes, verify the plug shank against the measured 1.10 bore before bonding", "now", ""),
        B("finish", "Deburring tool + blades, needle files, Scotch-Brite, 1/4-20 and 10-32 thread chasers", 1, "Every edge before bead blasting; chasing threads after anodize", "now", ""),
        B("cool", "Aluminium cutting fluid (A9 / WD-40 Specialist) in a spray bottle; air blast nozzle; chip brush; shop vac with a cyclone", 1, "Mist or air blast on every aluminium cut (dry 6061 at router rpm welds to the tool whatever the flute count); set feeds from chip load (≥ 0.001\"/tooth, aim 0.002) not by feel; vacuum off the birch", "now", ""),
        B("hsi", "1/4-20 heat-set inserts (8) + 1/4-20 × 1-1/2 SHCS (8)", 1, "The four printed pair-block fixtures (2 each); the corner blocks need no fixture since 2026-12-18", "now", ""),
        B("fil", "ASA filament, 2 kg", 1, "4 pair-block wedge fixtures (~0.9 kg) and the 13 shop guides; the November prints were for the old pole angles", "now", ""),
        B("loctite", "Loctite 243 (blue) + 263 (red)", 1, "Pivot studs, set screws", "now", ""),
        B("ppe", "Safety glasses, hearing protection, nitrile gloves for epoxy, respirator cartridges for the shroud/anodize prep", 1, "", "now", ""),
    ]),
]


def inch(o):
    if isinstance(o, str):
        return o.replace('"', "\u2033")
    if isinstance(o, list):
        return [inch(x) for x in o]
    if isinstance(o, dict):
        return {inch(k): inch(v) for k, v in o.items()}
    return o


# prices Nick saw at Midwest Steel Supply (cast tool & jig plate), 2026-10-31; keys = page line ids
SEEN = {
    "carbon": ["170.99", "3", "$170.99 (72\"; + $51.30 ground; Clearwater $164, DragonPlate $169.43)", "3 Nov", "Rock West"],
    "sq34": ["33.26", "1", "$33.26 (48\"; Midwest $63.50 for 72\", Metals Depot ~$40)", "3 Nov", "OnlineMetals"],
    "fl34x114": ["47.15", "1", "$47.15 (36\"; Midwest $75.31 for 30\")", "2 Nov", "OnlineMetals"],
    "rd12": ["4.50", "1", "$4.50 (12\"; Midwest $29.00)", "2 Nov", "OnlineMetals"],
    "tube58": ["20.50", "1", "$20.50 (72\", 0.058 wall; Midwest $37.84 for 0.065)", "2 Nov", "OnlineMetals"],
    "rd3": ["88.42", "1", "$88.42 (6\"; OnlineMetals $127.59 for 12\")", "2 Nov", "Midwest"],
    "sq214": ["80.75", "1", "$80.75 (12\"; Midwest $87.63)", "2 Nov", "OnlineMetals"],
    "sq134": ["88.03", "1", "$88.03 (20\"; OnlineMetals $109.45 for 24\")", "2 Nov", "Midwest"],
    "rd138": ["91.84", "1", "$91.84 (48\"; Midwest $117.08 for 40\")", "2 Nov", "OnlineMetals"],
    'A:1/4" plate 21.5" × 21.5"': ["170.74", "2", "$170.74 each at 2, $168.24 at 3"],
    'B:1/4" circle 21" dia': ["141.39", "2", "$141.39 each at 2, $138.89 at 3 (3 Nov; was $144.54 on 31 Oct)", "3 Nov"],
    'HR:1/2" plate 17" × 18"': ["148.41", "1", "$148.41 for 1, $140.91 each at 2"],
}
data = inch(dict(plan=plan, bars=BARS, other=OTHER, buy=BUY, seen=SEEN))
tpl = open("site_cutplan/template.html").read()
html = tpl.replace("/*__DATA__*/null", json.dumps(data, separators=(",", ":")))
os.makedirs("out/cut_plan", exist_ok=True)
open("out/cut_plan/index.html", "w").write(html)
print("wrote out/cut_plan/index.html", len(html) // 1024, "kB")
