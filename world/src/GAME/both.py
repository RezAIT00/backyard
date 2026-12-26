"""both.py    the HOME tests of a finished game for the package with two places: its start menu has one row more (The house, The store, Places, Settings ...), so one Down more each time the start page is used. Writes both_NAME.json from home_NAME.json (game_accept.sh takes them when the package holds the store)"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
for n, ts in (("home_exe", (1.2,)), ("home_set1", (1.2,)), ("home_set2", (1.2, 4.0))):
    d = json.load(open(f"{H}/{n}.json")); d["cues"] = sorted(d["cues"] + [dict(t=t, key="Down", say="one row more") for t in ts], key=lambda c: c["t"])
    json.dump(d, open(f"{H}/{n.replace('home', 'both')}.json", "w"), indent=0); print(n, len(d["cues"]))
