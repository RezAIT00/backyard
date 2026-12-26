"""home_settings.py    writes the two key tests of the settings page of a finished game: home_set1.json turns every row once, walks with the new values and leaves by "Quit"; home_set2.json starts again and looks whether the values were kept"""
import json, os
H = "C:/Backyard"; C = []; t = [1.0]
def k(key, wait=.35, **a): C.append(dict(t=round(t[0], 2), key=key, **a)); t[0] += wait
def shot(n, wait=.5): C.append(dict(t=round(t[0], 2), shot=n + ".png", say=n)); t[0] += wait
def write(n): json.dump(dict(out=f"{H}/checks/GAME/home{n}", cues=C), open(f"{H}/world/src/GAME/home_{n}.json", "w"), indent=0); print(n, len(C), "cues", round(t[0], 1), "s"); C.clear(); t[0] = 1.0
shot("01_start"); k("Down"); k("Down"); k("Enter", .8); shot("02_settings_before")
for i in range(17):
    k("Right", .7)
    if i in (0, 2, 5, 11, 16): shot(f"03_row{i:02d}")
    k("Down", .3)
shot("04_settings_all"); k("Escape", .8); shot("05_start_again"); k("Enter", 3); shot("06_stood_up"); k("W", 2.6, hold=2.0); shot("07_walked"); k("Escape", .8); shot("08_pause"); k("Down"); k("Down"); k("Enter", .8); shot("09_settings_in_game"); k("Escape", .8); k("Up", .4); shot("10_on_quit"); k("Enter", 1); write("set1")
shot("01_start"); k("Down"); k("Down"); k("Enter", .8); shot("02_settings_kept"); k("Escape", .8); k("Down"); k("Down"); k("Down"); k("Enter", .8); shot("03_how_to_move"); k("Escape", .8); k("Enter", 3); k("W", 3.0, hold=2.5); shot("04_walk"); k("Escape", .8); k("Down"); k("Down"); k("Down"); k("Down"); k("Enter", 1.5); shot("05_back_on_the_path"); k("Escape", .8); k("Up", .4); k("Enter", 1); write("set2")
