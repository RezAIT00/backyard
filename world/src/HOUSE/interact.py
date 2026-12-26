# things to do in the house -> world/interact/HOUSE.json (format: world/interact/README.md). Positions measured from the exports (film metres)
import json, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")); T = []
AT = {}; HB = float(os.environ.get("HB", 1.5))
for a in ("SHELL", "LIVING", "KITCHEN", "PROPS", "HALL", "FRONT"):
    f = f"{R}/unreal/export/{a}.json"
    if os.path.exists(f):
        for m in json.load(open(f))["meshes"]:
            if m.get("at"): AT[m["name"]] = [round(m["at"][0] / 100, 3), round(-m["at"][1] / 100, 3), round(m["at"][2] / 100, 3)]
def sit(i, eye, yaw, stand, **k): T.append(dict(id="HOUSE_" + i, type="sit", eye=eye, yaw=yaw, stand=stand, **k))
def lamp(i, at, pos, lm, parts=(), kel=2750, rad=.03, on=False, more=(), **k): T.append(dict(id="HOUSE_" + i, type="lamp", at=at, parts=[p for p in parts if p in AT], lights=[dict(pos=pos, lumens=lm, kelvin=kel, radius=rad, **k)] + [dict(dict(kelvin=kel, radius=rad, **k), **m) for m in more], on=on))
def look(i, parts, text=None, hold=.4):
    miss = [p for p in parts if p not in AT]
    if miss: print("not in an export:", miss); return
    T.append(dict(id="HOUSE_" + i, type="look", parts=parts, at=AT[parts[0]], hold=hold, **(dict(text=text) if text else {})))
def read(i, at, text): T.append(dict(id="HOUSE_" + i, type="read", at=at, text=text))
sit("armchair", [-1.757, -4.178, 1.11], 98, [-1.70, -3.60], pitch=-12)
sit("sofa_a", [-3.05, -3.04, 1.17], 0, [-2.2, -3.50], pitch=-6)
sit("sofa_b", [-3.05, -2.19, 1.17], 0, [-2.2, -1.80], pitch=-6)
sit("lounge", [-2.90, -6.47, 1.13], -40, [-2.15, -6.95], pitch=-6)
sit("desk", [-2.09, -8.24, 1.19], -90, [-1.55, -8.05], pitch=-10)
lamp("floorlamp", AT["LIVING_lamp_shade"], [-2.45, -4.90, 1.40], 700)
lamp("pendant", [2.02, -3.28, 2.0], [2.02, -3.28, 2.02], 800)
lamp("desklamp", [-2.73, -8.97, 1.1], [-2.60, -8.80, 1.28], 450, cone=110, dir=[.15, .1, -1], kel=2900)
lamp("living_light", [-.615, -.17, 1.18], [-1.45, -2.70, 2.46], 1100, ["SHELL_lamp_living"], rad=.10)
# hall and entry have no window of their own worth the name: both lamps burn when you come (HOME 102). Two 100 W bulbs a dome; shadow, or they shine through the walls into the film rooms
lamp("hall_light", [.34, -6.40, 1.18], [-.20, -6.75, 2.34], 3000, ["SHELL_lamp_hall"], kel=3000, rad=.08, on=True, shadow=True, range=4.5, boost=HB)
lamp("entry_light", [1.86, -9.23, 1.18], [1.25, -7.35, 2.33], 3000, ["HALL_lamp_entry"], kel=3000, rad=.10, on=True, shadow=True, range=4.5, boost=HB, more=[dict(pos=[2.72, -5.55, 4.1], lumens=1600, range=3.2)])      # the second one is the lamp of the upper landing, on the same switch; it hangs where nobody can look (child gate)
lamp("study_light", [-.88, -6.54, 1.18], [-2.25, -7.45, 2.33], 900, ["HALL_lamp_study"], rad=.10)
look("postcard", ["PROPS_postcard"], None, .30)
look("mug", ["PROPS_mug"], "Cold.", .32)
look("remote", ["PROPS_remote"], None, .32)
look("phone", ["PROPS_phone"], "Three missed calls, all from the dentist.", .30)
look("jar", ["PROPS_jar"], None, .30)
look("mug_red", ["KITCHEN_mug_red"], None, .32)
look("mug_yellow", ["KITCHEN_mug_yel"], None, .32)
look("mug_study", ["HALL_mug"], "The tea bag is still in it.", .32)
look("globe", ["HALL_globe_1"], "Two of the countries on it no longer exist.", .60)
look("radio", ["HALL_radio_1"], None, .50)
read("map", AT.get("HALL_map_print", [2.19, -6.49, 1.55]), "The town and the creek. Someone has marked this house in pencil.")
read("post", AT.get("HALL_post", [1.35, -5.98, .81]), "Mostly bills. One hand-written envelope.")
read("calendar", AT.get("PROPS_calendar", [1.02, -5.65, 1.5]), "Saturday: mow the lawn.")
os.makedirs(R + "/world/interact", exist_ok=True); json.dump(dict(things=T), open(R + "/world/interact/HOUSE.json", "w"), indent=1); print(len(T), "things")
