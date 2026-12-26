"""ends.py    what the player sees and meets at every end of an area: placed 5 m before the edge, looks out (picture), runs against it for 5 s (picture: does he stop softly, does the line come), looks at where he stands. -> ends_HOME.json, ends_STORE.json for walk.sh keys"""
import json
R = "C:/Backyard"; F, S = -.27, -.25
E = dict(HOME=[("east_pave", 14.5, -17.65, F, 0), ("east_road", 14.5, -23.25, F, 0), ("east_far", 14.5, -28.55, S, 0), ("west_pave", -14.5, -17.65, F, 180), ("west_road", -14.5, -23.25, F, 180), ("west_far", -14.5, -28.45, S, 180)],
         STORE=[("east_store", 136.4, -287.3, -5.2, 6), ("east_road", 136.4, -280, -5.2, 6), ("east_bank", 136.4, -273.6, -5.2, 6), ("west_store", 103.2, -291.3, -5.2, 186), ("west_road", 103.2, -283.8, -5.2, 186), ("west_bank", 103.2, -276.6, -5.2, 186), ("alley", 105.2, -290.6, -5.2, -90), ("square", 136, -274.5, -5.2, 84)])
for n, L in E.items():
    c = [dict(t=1., shot="00_menu.png", say="menu"), *([dict(t=1.2, key="Down")] if n == "STORE" else []), dict(t=1.5, key="Enter"), dict(t=3.9, shot="00_start.png", say="start")]; t = 4.3
    for q, x, y, z, w in L:
        c += [dict(t=t, place=[x, y, z, w]), dict(t=t + .1, look=[w, -3]), dict(t=t + 2.6, shot=q + "_a.png", say=q + " before"), dict(t=t + 2.7, key="LeftShift", hold=4.5), dict(t=t + 2.75, key="W", hold=4.4), dict(t=t + 6.6, shot=q + "_b.png", say=q + " pushed")]; t += 7.4
    c.append(dict(t=t, say="end")); json.dump(dict(out=f"{R}/checks/GAME/ends/{n}", cues=[dict(k, t=round(k["t"], 2)) for k in c]), open(f"{R}/world/src/GAME/ends_{n}.json", "w"), indent=0); print(n, round(t), "s")
