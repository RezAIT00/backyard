"""The game that stays open and takes pictures for everybody. shots.sh calls it, you do not have to.
python serve.py ask shots.json W H MAP CMDS LOG     hands in a request and waits for it
python serve.py run NAME                            looks after one game: starts it through the queue, lets it go when there is a new build, when nobody needs it for 10 minutes, or when it hangs
python serve.py state | stop
Folder .serve: ID.req (waiting) -> ID.NAME (being done) -> ID.done"""
import sys, os, time, json, subprocess, msvcrt, glob, ctypes
T = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); R = os.path.dirname(os.path.dirname(T)); S = os.environ.get("BY_SERVE") or T + "/.serve"; os.makedirs(S, exist_ok=True)
E = "C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe"; NAMES = os.environ.get("BY_SERVERS", "s1").split(","); IDLE = 300; DLL = R + "/unreal/Backyard/Binaries/Win64/UnrealEditor-Backyard.dll"
def lock(p):
    try: f = open(p, "a+"); f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); return f
    except OSError: return None
def free(p):
    f = lock(p); ok = f is not None
    if ok: f.close()
    return ok
def ls(ext): return sorted(glob.glob(f"{S}/*.{ext}"))
def rm(p):
    try: os.remove(p)
    except OSError: pass
def say(*a): open(f"{S}/serve.log", "a", encoding="utf-8").write(time.strftime("%H:%M:%S ") + " ".join(map(str, a)) + "\n")
def alive(pid):
    K = ctypes.windll.kernel32; h = K.OpenProcess(0x1000, False, int(pid)); c = ctypes.c_ulong()
    if not h: return False
    K.GetExitCodeProcess(h, ctypes.byref(c)); K.CloseHandle(h); return c.value == 259
def sweep():
    """requests and answers of callers that are gone (their shell ended): nobody would look at these pictures"""
    for f in ls("req") + ls("done"):
        pid = os.path.basename(f).split(".")[0].split("_")[-1]
        if pid.isdigit() and not alive(pid): rm(f); say("dropped", os.path.basename(f), "its caller is gone")
def back():
    """requests that a measurement laid aside (q.py quiet) and did not put back"""
    if ls("hold") and free(T + "/.slots/quiet.lock") and free(T + "/.slots/push.lock"):
        for f in ls("hold"):
            try: os.replace(f, f[:-4] + "req")
            except OSError: pass
def awake():
    """a keeper for every name. It is started outside of the caller's process tree, so it does not die with the caller's shell"""
    for n in NAMES:
        if free(f"{S}/{n}.alive"): subprocess.run(["powershell", "-NoProfile", "-Command", f"Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{{CommandLine='\"{sys.executable}\" \"{T}/serve.py\" run {n}'}} | Out-Null"], capture_output=True)
def ask(shots, w, h, mp, cmds, log):
    sys.path.insert(0, T); prio = 1
    try: words = [x.strip().lower() for x in open(R + "/board/focus.txt", encoding="utf-8").read().splitlines() if x.strip() and not x.startswith("#")]; c = (shots + " " + mp).replace("\\", "/").lower(); prio = 0 if any(x in c for x in words) else 1
    except OSError: pass
    while not (free(T + "/.slots/quiet.lock") and free(T + "/.slots/push.lock")): time.sleep(1)      # somebody measures and needs the machine alone, a few minutes (q.py quiet)
    try: n = len(json.load(open(shots, encoding="utf-8-sig"))["shots"])
    except Exception: n = 10
    # a list of 2 pictures goes before one of 30 that came up to 6 minutes earlier
    i = f"{prio}_{time.time_ns() + n * 12 * 10**9:020d}_{os.getpid()}"; q = f"{S}/{i}"; json.dump(dict(map=mp, shots=shots, w=int(w), h=int(h), cmds=cmds, log=log), open(q + ".tmpq", "w")); os.replace(q + ".tmpq", q + ".req"); t0 = time.time(); began = None; look = 0; lim = float(os.environ.get("MAXS", 900))
    try:
        while not os.path.exists(q + ".done"):
            if time.time() - look > 5: look = time.time(); back(); awake(); sweep()
            if began is None and any(os.path.exists(f"{q}.{n}") for n in NAMES): began = time.time()
            if time.time() - t0 > lim + (3600 if began is None else began - t0): print("[serve] gave up after", int(time.time() - t0), "s"); return 124
            time.sleep(.25)
        time.sleep(.1); r = open(q + ".done", encoding="utf-8-sig").read().strip(); b = began or t0; print(f"[serve] waited {b - t0:.0f}s, worked {time.time() - b:.0f}s" + ("" if r == "0" else "  " + r[2:])); return 0 if r == "0" else 1
    finally: rm(q + ".req"); rm(q + ".done")
def run(n):
    me = lock(f"{S}/{n}.alive")
    if not me: return
    last = time.time(); tries = {}; say(n, "keeper starts"); rm(f"{S}/{n}.quit")
    def busy(): return ls("req") or ls(n)
    while busy() or time.time() - last < IDLE:
        sweep()
        if not busy(): time.sleep(.5); continue
        cmd = [sys.executable, T + "/q.py", "ue", "--max", "20000", "--", E, R + "/unreal/Backyard/Backyard.uproject", "/Engine/Maps/Entry", "-game", "-RenderOffscreen", "-windowed", "-ResX=1920", "-ResY=1080", "-ForceRes", "-unattended", "-nosplash", "-AssetGatherAll=false", "-nosound", "-NoVSync", "-ByServe=" + S, "-ByServeName=" + n, f"-abslog={T}/serve_{n}.log"]
        t0 = time.time(); p = subprocess.Popen(cmd, stdout=open(f"{S}/{n}.out", "w"), stderr=subprocess.STDOUT, creationflags=0x08000000); say(n, "game asked for"); asked = 0; took = {}; swept = 0
        while p.poll() is None:
            time.sleep(.5); mine = ls(n); L = f"{T}/serve_{n}.log"; up = os.path.exists(L) and os.path.getmtime(L) > t0
            if busy(): last = time.time()
            if time.time() - swept > 3: swept = time.time(); sweep()
            build = os.path.getmtime(DLL) > t0 and free(T + "/.slots/building.lock")
            if (build and up and not asked) or (up and time.time() - last > IDLE and not asked): say(n, "asks the game to stop,", "there is a new build" if build else "nobody needs it"); open(f"{S}/{n}.quit", "w").close(); asked = time.time()
            for f in mine:
                if time.time() - took.setdefault(f, time.time()) > 1560: say(n, "hangs at", f); p.kill()
        rm(f"{S}/{n}.quit"); say(n, "game ended", p.returncode)
        for f in ls(n):      # it ended in the middle of something: once more, then give up on that request
            tries[f] = tries.get(f, 0) + 1; b = f[:-len(n) - 1]
            if tries[f] > 1: open(b + ".tmpd", "w").write("1 Unreal ended twice while working on this, see unreal/tools/serve_" + n + ".log"); os.replace(b + ".tmpd", b + ".done"); rm(f)
            else: os.replace(f, b + ".req")
        time.sleep(1)
    say(n, "keeper ends")
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "ask": sys.exit(ask(*a[1:7]))
    elif a[0] == "run": run(a[1])
    elif a[0] == "stop": [open(f"{S}/{n}.quit", "w").close() for n in NAMES]
    else: print("waiting", [os.path.basename(x) for x in ls("req")], "working", {n: [os.path.basename(x) for x in ls(n)] for n in NAMES}, "keeper", {n: not free(f"{S}/{n}.alive") for n in NAMES}); os.path.exists(S + "/serve.log") and print("".join(open(S + "/serve.log", encoding="utf-8").readlines()[-12:]))
