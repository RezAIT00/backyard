"""changes.py [N]    writes chg_00.json ... chg_N.json: one game that changes House <-> Store N times by the menu and takes a picture right after every arrival, then quits. Every arrival is a first picture for the card. Start with chg_00.json on the finished game; changes.py read prints the seconds of each change (from the picture before Enter to the picture 1 s after the curtain opened)"""
import json, os, sys, glob
H = "C:/Backyard"; O = f"{H}/checks/GAME/changes"
if sys.argv[1:] == ["read"]:
    f = lambda n: os.path.getmtime(f"{O}/{n}.png") if os.path.exists(f"{O}/{n}.png") else None; i = 1; L = []
    while f(f"{i:02d}_here"): L.append(f(f"{i:02d}_here") - f(f"{i-1:02d}_go") - 1.6); i += 1
    print(len(L), "changes arrived:", " ".join(f"{x:.1f}" for x in L), "s"); print("ended by Quit" if f("99_quit") else "NOT ended by itself"); sys.exit()
N = int(sys.argv[1]) if len(sys.argv) > 1 else 10; os.makedirs(O, exist_ok=True)
for p in glob.glob(f"{H}/world/src/GAME/chg_*.json"): os.remove(p)
for i in range(N + 1):
    c, t = [], 1.0
    def k(key, w=.4, **a):
        global t; c.append(dict(t=round(t, 2), key=key, say=key, **a)); t += w
    def shot(n, w=.6):
        global t; c.append(dict(t=round(t, 2), shot=n + ".png", say=n)); t += w
    if i == 0: k("Enter", 3)
    shot(f"{i:02d}_here"); k("W", 1.6, hold=1.2); k("Escape", .8)
    if i < N: k("Down"); k("Enter", .8); k("Up"); k("Up"); shot(f"{i:02d}_go"); k("Enter", 8)
    else: k("Up"); shot("99_quit"); k("Enter", 1)
    json.dump(dict(out=O, cues=c, **(dict(after=f"{H}/world/src/GAME/chg_{i+1:02d}.json") if i < N else {})), open(f"{H}/world/src/GAME/chg_{i:02d}.json", "w"), indent=0)
print(N, "changes written")
