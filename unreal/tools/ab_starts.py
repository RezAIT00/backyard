"""ab_starts.py N    GAME: starts of HOME of the finished game, new and old program file by turns (new, old, new, old ...) until each has N. Real play start with sound: menu, Enter, stands in the room, ends. A clean saved folder every time. State in checks/GAME/ab/log.jsonl: called again it goes on. LIMIT seconds a call. Stops for good after the second failure. The program files are only moved, never changed; when all is done the new one lies in its place.
Start: python q.py quiet --soft --max 360 -- C:/Python314/python.exe -P C:/.../ab_starts.py 30"""
import os, sys, json, time, subprocess, shutil, hashlib
R = "C:/Backyard"; O = f"{R}/checks/GAME/ab"; S = f"{R}/build/old_program"; T = f"{R}/build/Both/Windows/Backyard/Binaries/Win64/Backyard-Win64-Shipping.exe"; LOG = O + "/log.jsonl"; LIMIT = 345; T0 = time.time(); N = int(sys.argv[1])
MD = dict(new="d99d30d51745211b712b4a9f1fd263b0", old="0d5dc9786a7860ca1a7b2dbed595bd6a"); P = dict(new=f"{S}/new.exe", old=f"{S}/Backyard-Win64-Shipping 25 Dec 23-38.exe"); os.makedirs(O, exist_ok=True)
md = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
def lay(w):
    """program w into its place"""
    if os.path.exists(P[w]): c = "old" if w == "new" else "new"; assert not os.path.exists(P[c]); os.replace(T, P[c]); os.replace(P[w], T)
L = [json.loads(x) for x in open(LOG)] if os.path.exists(LOG) else []; bad = lambda: sum(not x["good"] for x in L)
try:
    while len(L) < 2 * N and bad() < 2 and time.time() - T0 < LIMIT - 45:
        w = "new" if len(L) % 2 == 0 else "old"; lay(w); assert md(T) == MD[w], "wrong program file"
        sv = os.environ["LOCALAPPDATA"] + "/Backyard/Saved_Robot"; shutil.rmtree(sv, ignore_errors=True); B = f"{R}/checks/GAME/boom"
        for f in ("start.png", "in.png"):
            if os.path.exists(f"{B}/{f}"): os.remove(f"{B}/{f}")
        mem = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,utilization.gpu", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip(); a = time.time(); peak = 0
        p = subprocess.Popen([f"{R}/build/Both/Windows/Backyard.exe", f"-ByPlay={R}/world/src/GAME/quick.json", "-saveddirsuffix=Robot", "-RenderOffscreen", "-windowed", "-ForceRes", "-unattended", "-ResX=2560", "-ResY=1440"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); e = None
        while time.time() - a < 330:
            try: e = p.wait(2); break
            except subprocess.TimeoutExpired: pass
        if e is None: e = "still there after 330 s"; subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        b = time.time(); there = os.path.exists(f"{B}/in.png"); men = os.path.getmtime(f"{B}/start.png") - a - 1 if os.path.exists(f"{B}/start.png") else None; good = e == 0 and there and b - a < 100
        x = dict(n=len(L) + 1, program=w, at=time.strftime("%H:%M:%S", time.localtime(a)), good=good, exit=e, menu=men and round(men, 1), room=there, sec=round(b - a, 1), card_before=mem); L.append(x); open(LOG, "a").write(json.dumps(x) + "\n"); print(json.dumps(x), flush=True)
        if not good and os.path.isdir(sv): shutil.copytree(sv, f"{O}/crash_{len(L)}_{w}", dirs_exist_ok=True)
finally:
    lay("new"); print("in place:", md(T), "| so far", {w: (sum(x["program"] == w for x in L), sum(x["program"] == w and not x["good"] for x in L)) for w in ("new", "old")}, "(starts, failures)")
sys.exit(0 if len(L) >= 2 * N or bad() >= 2 else 3)
