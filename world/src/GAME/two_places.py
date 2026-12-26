"""two_places.py    writes the test of the two places: two_a.json (HOME: start page, begin, walk, Places -> The store), two_b.json (STORE after the change: stands there, walks, pause, Places -> The house), two_c.json (HOME again, walks, Quit). Start with two_a.json on Test_HERO_HOME"""
import json
H = "C:/Backyard"
class T:
    def __init__(s): s.c, s.t = [], 1.0
    def k(s, key, wait=.4, **a): s.c.append(dict(t=round(s.t, 2), key=key, say=key, **a)); s.t += wait; return s
    def shot(s, n, wait=.6): s.c.append(dict(t=round(s.t, 2), shot=n + ".png", say=n)); s.t += wait; return s
    def write(s, n, after=None): json.dump(dict(out=f"{H}/checks/GAME/two/{n}", cues=s.c, **(dict(after=f"{H}/world/src/GAME/two_{after}.json") if after else {})), open(f"{H}/world/src/GAME/two_{n}.json", "w"), indent=0); print(n, len(s.c), round(s.t, 1), "s")
a = T().shot("01_start").k("Enter", 3).shot("02_house").k("W", 3, hold=2.5).shot("03_walked").k("Escape", .8).shot("04_pause").k("Down").k("Enter", .8).shot("05_places").k("Up").k("Up").shot("06_on_the_store").k("Enter", 8); a.write("a", "b")
b = T().shot("01_arrived").k("W", 3, hold=2.5).shot("02_walked").k("LeftShift", 0, hold=4).k("W", 4.4, hold=4).shot("03_ran").k("Escape", .8).shot("04_pause").k("Down").k("Enter", .8).shot("05_places").k("Up").k("Up").shot("06_on_the_house").k("Enter", 8); b.write("b", "c")
c = T().shot("01_back_home").k("W", 3, hold=2.5).shot("02_walked").k("Escape", .8).k("Up").shot("03_on_quit").k("Enter", 1); c.write("c")
