"""on_foot.py   to Main Street and back on foot: on_a.json (HOME: placed 4 m before the east end, walks against it, the prompt comes, E), on_b.json (STORE: arrives at its east end, walks towards the store, turns, walks back against the edge, E), on_c.json (HOME again). walk.sh keys on_a.json with MAP=Test_HERO_HOME"""
import json
H = "C:/Backyard"
def w(n, c, after=None): json.dump(dict(out=f"{H}/checks/GAME/two/{n}", cues=c, **(dict(after=f"{H}/world/src/GAME/on_{after}.json") if after else {})), open(f"{H}/world/src/GAME/on_{n}.json", "w"), indent=0)
w("a", [dict(t=1, key="Enter"), dict(t=3.5, place=[14.6, -17.65, -.27, 0]), dict(t=3.6, look=[0, -3]), dict(t=6, shot="1_before.png", say="before"), dict(t=6.1, key="W", hold=6), dict(t=10.5, shot="2_prompt.png", say="prompt"), dict(t=11, key="E", say="E")], "b")
w("b", [dict(t=1, shot="1_arrived.png", say="arrived"), dict(t=1.2, key="W", hold=3), dict(t=4.4, shot="2_walked.png", say="walked"), dict(t=4.6, look=[6, -3]), dict(t=5, key="W", hold=7.5), dict(t=11.8, shot="3_prompt.png", say="prompt"), dict(t=12.2, key="E", say="E")], "c")
w("c", [dict(t=1, shot="1_back.png", say="back"), dict(t=1.2, key="W", hold=3), dict(t=4.4, shot="2_walked.png", say="walked"), dict(t=5, key="Escape"), dict(t=5.6, shot="3_pause.png", say="pause"), dict(t=6, key="Up"), dict(t=6.6, key="Enter")])
