"""Machine queue, used inside the wrapper scripts (bl.sh bake.sh ue.sh shots.sh build.sh). You normally never call it yourself.
python q.py blender|ue|build|quiet [--max SEC] -- command...   quiet: alone on the machine, at most 6 minutes, for measurements (QUIET=1 ./walk.sh time).       blender: 4 at once. ue: 5 at once. build: at any time, others only cannot start while it works. Each also waits for free RAM."""
import sys, os, time, random, subprocess, msvcrt, ctypes, json
from ctypes import wintypes as w
D = os.environ.get("BY_SLOTS") or os.path.join(os.path.dirname(os.path.abspath(__file__)), ".slots"); os.makedirs(D, exist_ok=True); N = dict(blender=4, ue=5, nul=2, chk=2, pic=1, cc=1); RAM = dict(blender=9, ue=12, nul=8, chk=6, pic=8, cc=8, build=6)      # chk = the inspector (inspect.sh, WORLD). nul = Unreal without graphics (walk.sh check and doors): own lane, needs no graphics card
def ram():
    class M(ctypes.Structure): _fields_ = [("l", w.DWORD), ("load", w.DWORD)] + [(n, ctypes.c_ulonglong) for n in ("tp", "ap", "tpf", "apf", "tv", "av", "ae")]
    m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return min(m.ap, m.apf) / 2**30
def com():
    """GB that can still be promised to programs (memory + paging file). Test: BY_COM"""
    class M(ctypes.Structure): _fields_ = [("l", w.DWORD), ("load", w.DWORD)] + [(n, ctypes.c_ulonglong) for n in ("tp", "ap", "tpf", "apf", "tv", "av", "ae")]
    m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return float(os.environ.get("BY_COM") or m.apf / 2**30 + grow())
def grow():
    """the paging file starts at 32 GB and Windows lets it grow to 48: half of what is left of that counts as free"""
    try: return max(0, 48 - os.path.getsize("C:/pagefile.sys") / 2**30) / 2
    except OSError: return 0
def lock(n):
    try: f = open(os.path.join(D, n + ".lock"), "a+"); f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); return f
    except OSError: return None
KEEP = 8      # GB that always stay free: at 0.1 GB two games died (25 Dec, 11:24)
LEAST = {"ue": {"Test_HERO_HOME": 30}}      # book at least this much, whatever the last run needed
FOCUS = os.environ.get("BY_FOCUS") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "board", "focus.txt")
PATCH = set("SHELL DOOR LIVING KITCHEN PROPS EXTERIOR HALL FRONT LAWN TREES PLANTS YARD LIFE SIGNS GROCER HS_TOWN HS_CARS HS_WORLD HS_SHOPS".split())      # areas of Test_HERO_HOME and Test_HERO_STORE
def prio():
    """0 = imports into the two patches and the exports for them, 1 = the command names one of the words in board/focus.txt (MANAGER writes it), 2 = the rest. Inside a group first come, first served"""
    try: w_ = [x.strip().lower() for x in open(FOCUS, encoding="utf-8").read().splitlines() if x.strip() and not x.startswith("#")]
    except OSError: return 2
    c = " ".join(sys.argv).replace("\\", "/").lower(); f_ = any(x in c for x in w_)
    if "-byserve=" in c or ("pythonscript" in c and f_) or ("export_area.py" in c and (f_ or PATCH & set(sys.argv))): return 0
    return 1 if f_ else 2
def own(f):
    """our own new file: whoever looks through the folder may hold it for a moment"""
    for i in range(200):
        try: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); return
        except OSError: time.sleep(.01)
    raise OSError("cannot lock " + f.name)
def sweep():
    """tickets and notes of jobs that no longer live, in ALL lanes: Windows lets go of the lock when the owner ends, however it ends"""
    n_ = []
    for n in os.listdir(D):
        p = os.path.join(D, n)
        if n.endswith((".tick", ".run")):
            try:
                if time.time() - os.path.getmtime(p) < 5: continue
                f = open(p, "r+"); f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); f.close(); os.remove(p); n_.append(n)
            except OSError: pass
        elif n.endswith((".run.gb", ".run.t", ".run.has", ".run.can", ".run.ice", ".run.cpu")) and not os.path.exists(p.rsplit(".", 1)[0]):
            try: time.time() - os.path.getmtime(p) > 60 and os.remove(p)
            except OSError: pass
    return n_
def rerank(k, pr, tp, tf):
    """board/focus.txt has changed while this job waits: the same ticket, with its old time, in its new group"""
    n = prio()
    if n == pr: return pr, tp, tf
    b = os.path.basename(tp).split("_"); b[-4] = str(n); p = os.path.join(D, "_".join(b))
    try: f = open(p, "a+"); own(f)
    except OSError: return pr, tp, tf
    tf.close()
    try: os.remove(tp)
    except OSError: pass
    print(f"[q] {time.strftime('%H:%M:%S')} group {pr} -> {n}, board/focus.txt has changed", flush=True); return n, p, f
def ticket(k, need):
    """first come, first served: a file with time and needed GB in its name, locked as long as its owner waits. The shared picture game goes first: it serves everybody"""
    sweep(); t = 0 if any("-ByServe=" in x for x in sys.argv) else time.time_ns(); p = os.path.join(D, f"{k}_{prio()}_{t:020d}_{os.getpid()}_{need:.0f}.tick"); f = open(p, "a+"); own(f); return p, f
def before(k, mine):
    """GB needed by each one that came earlier and still waits"""
    r = []
    for n in sorted(x for x in os.listdir(D) if x.startswith(k + "_") and x.endswith(".tick")):
        if n == os.path.basename(mine): break
        try: f = open(os.path.join(D, n), "r+"); f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); f.close(); os.remove(os.path.join(D, n))      # its owner is gone
        except FileNotFoundError: continue
        except OSError: b = n[:-5].split("_"); r.append(float(b[4]) if len(b) > 4 else 0)
    return r
def key(k, cmd):
    """what a job is, for the memory it needed last time: its script and scene names"""
    return k + (" cook " if "BuildCookRun" in cmd else " ") + " ".join(os.path.basename(x.replace("\\", "/")) for x in cmd if x.lower().endswith((".py", ".blend")) or x.startswith(("-ByServe=", "-ByPlay=", "/Game/Maps/", "-map=")))[:160] + (" " + " ".join(os.path.basename(x) for c in cmd if ".py" in c and " " in c for x in c.replace("\\", "/").split() if x.endswith(".py")))[:160]
def taken(n):
    f = lock(n)
    if f: f.close()
    return not f
def running_lane(k):
    """for each slot of a lane: is it free?"""
    return [not taken(f"{k}{j}") for j in range(N[k])]
PEAKS = os.path.join(D, "peaks.json")
def peaks():
    try: return json.load(open(PEAKS, encoding="utf-8"))
    except (OSError, ValueError): return {}
def learn(n, gb, to=None, keep=.7):
    f = wait(lambda: lock("peaks"), .05); to = to or PEAKS; d = peaks() if to == PEAKS else times(); d[n] = round(max(gb, keep * d.get(n, 0)), 1); t = to + str(os.getpid())
    try: open(t, "w", encoding="utf-8").write(json.dumps(d, indent=0)); os.replace(t, to)
    except OSError: pass
    f.close()
def promised():
    """GB that the running jobs will still take: what each one needed last time minus what it has now"""
    g = 0
    for n in os.listdir(D):
        if not n.startswith("mem_") or not n.endswith(".run"): continue
        p = os.path.join(D, n)
        try: f = open(p, "r+"); f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); f.close(); os.remove(p); os.remove(p + ".gb"); os.remove(p + ".t"); continue      # its owner is gone
        except FileNotFoundError: continue
        except OSError: pass
        try: g += max(0, float(open(p + ".gb").read())) * (.25 if time.time() - os.path.getctime(p) > 300 else 1)      # what it has not taken in five minutes it hardly will
        except (OSError, ValueError): pass
    return g
def wait(fn, nap=None):
    while True:
        r = fn()
        if r: return r
        time.sleep(nap or .4 + random.random() * .6)
def running():
    """how many jobs run now (the shared picture game counts as well)"""
    r = 0
    for n in os.listdir(D):
        if n.startswith("mem_") and n.endswith(".run"):
            try: f = open(os.path.join(D, n), "r+"); f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); f.close()      # its owner is gone
            except FileNotFoundError: pass
            except OSError: r += 1
    return r
TIMES = os.path.join(D, "times.json")
def times():
    try: return json.load(open(TIMES, encoding="utf-8"))
    except (OSError, ValueError): return {}
def longest(soft=False):
    """seconds until the last of the running jobs is probably done, from how long the same job took last time"""
    r = 0
    for n in os.listdir(D):
        if not n.startswith("mem_") or not n.endswith(".run"): continue
        p = os.path.join(D, n)
        try: f = open(p, "r+"); f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); f.close(); continue      # its owner is gone
        except FileNotFoundError: continue
        except OSError: pass
        if os.path.exists(p + ".can") or (soft and os.path.exists(p + ".cpu")): continue      # it can be stopped for the quiet moment, nobody has to wait for its end
        try: e = float(open(p + ".t").read())
        except (OSError, ValueError): e = 420
        try: a = time.time() - os.path.getmtime(p)
        except OSError: continue
        r = max(r, 0 if e < 0 else e - a if a < e else max(60, a - e))      # below 0: the picture game, it goes when it is asked to. Overdue: the longer it is late, the longer it will still take
    return r
def rest(soft=False):
    """the same for a quiet ticket: it does not try at all while a spoiler still runs or it is the turn of the others"""
    return 9999 if (spoiled() and not soft) or paused() else longest(soft)
NOT = os.path.join(D, "quiet.no")
PAUSE = 720      # seconds the others get between two quiet moments, if anybody waits
def paused():
    """the last quiet moment (or the last try) was a short time ago and others wait: it is their turn"""
    try:
        if time.time() - os.path.getmtime(os.path.join(D, "quiet.last")) >= PAUSE: return False
    except OSError: return False
    for n in os.listdir(D):      # only tickets whose owner lives: after a restart of everything dead ones would hold a measurement up on an empty machine
        if n.endswith(".tick"):
            try: f = open(os.path.join(D, n), "r+"); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); f.close()
            except FileNotFoundError: pass
            except OSError: return True
    return False
def live():
    """the notes of the jobs that run now"""
    r = []
    for n in os.listdir(D):
        if n.startswith("mem_") and n.endswith(".run"):
            try: f = open(os.path.join(D, n), "r+"); f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); f.close()
            except FileNotFoundError: pass
            except OSError: r.append(n)
    return r
def spoiled():
    """a job that already made one quiet moment fail still runs: no quiet ticket tries again before it has ended (two tickets took turns and held everybody up for a quarter of an hour, 25 Dec 13:30)"""
    try: return bool(set(json.load(open(NOT, encoding="utf-8"))) & set(live()))
    except (OSError, ValueError): return False
def eta(want):
    """seconds until the running jobs have probably given back so much memory that a job of this size fits"""
    L = []; have = com() - promised()
    for n in live():
        p = os.path.join(D, n)
        try: e = float(open(p + ".t").read()); m = float(open(p + ".has").read()); a = time.time() - os.path.getmtime(p)
        except (OSError, ValueError): continue
        L.append((0 if e < 0 else max(0, e - a), m))
    for s_, m in sorted(L):
        have += m
        if have > want + KEEP: return s_
    return 0
SERVE = os.environ.get("BY_SERVE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), ".serve"); PUSH = {}
def swap(a, b):
    for x in os.listdir(SERVE):
        if x.endswith(a):
            try: os.replace(os.path.join(SERVE, x), os.path.join(SERVE, x[:-len(a)] + b))
            except OSError: pass
def push():
    """a big job holds everybody back and only the picture game is in its way, which never ends while pictures are asked for: finish the picture in work, close, new requests wait until the big job has started (at most 4 minutes)"""
    if PUSH.get("off"): return
    if "t" not in PUSH:
        p = lock("pic0")
        if p: p.close(); return
        import atexit; PUSH["lock"] = lock("push")
        if not PUSH["lock"]: del PUSH["lock"]; return      # another one does it already
        PUSH["t"] = time.time(); atexit.register(unpush); print(f"[q] {time.strftime('%H:%M:%S')} asks the picture game for its memory", flush=True)
    if time.time() - PUSH["t"] > 240: unpush(); return
    swap(".req", ".hold"); q = os.path.join(SERVE, "s1.quit")
    if not PUSH.get("asked") and not any(x.endswith(".s1") for x in os.listdir(SERVE)): open(q, "w").close(); PUSH["asked"] = 1
def unpush():
    if "t" in PUSH and not PUSH.get("off"): PUSH["off"] = 1; PUSH["lock"].close(); swap(".hold", ".req")
def turn(mine):
    """quiet tickets go in the order in which they came: is ours the oldest that still waits? The name of a ticket begins with its time, a living one is locked"""
    for n in sorted(x for x in os.listdir(D) if x.startswith("turn_")):
        if n == mine: return True
        if mine.endswith("_s") and not n.endswith("_s"): continue      # a soft one need not wait until an earlier one gets its full silence
        try: f = open(os.path.join(D, n), "r+"); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); f.close(); os.remove(os.path.join(D, n))
        except FileNotFoundError: pass
        except OSError: return False
    return True
class Ice:
    """a check or a Blender job stands still while a quiet ticket holds the lock "ice" (its processes are suspended, nothing is lost, it goes on where it was), so a script of half an hour no longer keeps everybody from measuring (25 Dec 16:00). Each job does it to itself: should the quiet ticket die, Windows frees its lock and the job wakes up. Not with a q.py inside: that one may hold a lock others wait for"""
    def __init__(s, K, h, note): s.K = K; s.h = h; s.note = note; s.N = ctypes.WinDLL("ntdll"); s.at = 0; K.OpenProcess.restype = w.HANDLE; K.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]; K.CloseHandle.argtypes = [w.HANDLE]; s.N.NtSuspendProcess.argtypes = s.N.NtResumeProcess.argtypes = [w.HANDLE]; s.N.NtQueryInformationProcess.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.ULONG, ctypes.c_void_p]
    def pids(s):
        b = (ctypes.c_size_t * 1025)()
        return list(b[1:1 + ((b[0] >> 32) & 0xffffffff)]) if s.K.QueryInformationJobObject(s.h, 3, b, ctypes.sizeof(b), None) else []
    def line(s, pid):
        """the command line of a process, None = not readable"""
        o = s.K.OpenProcess(0x1000, False, pid)
        if not o: return None
        b = ctypes.create_string_buffer(70000); x = s.N.NtQueryInformationProcess(o, 60, b, 70000, None); s.K.CloseHandle(o)
        return None if x else b.raw[16:16 + int.from_bytes(b.raw[:2], "little")].decode("utf-16-le", "replace")
    def can(s):
        L = [s.line(q) for q in s.pids()]; ok = bool(L) and all(x is not None and "q.py" not in x for x in L)
        try: open(s.note + ".can", "w").close() if ok else os.path.exists(s.note + ".can") and os.remove(s.note + ".can")
        except OSError: pass
        return ok
    def each(s, fn, P):
        for q in P:
            o = s.K.OpenProcess(0x800, False, q)
            if o: fn(o); s.K.CloseHandle(o)
    def step(s):
        """returns the seconds the job stood still"""
        if time.time() - s.at > 5: s.at = time.time(); s.ok = s.can()
        if not s.ok or not taken("ice") or not s.can(): return 0
        t = time.time(); P = s.pids(); s.each(s.N.NtSuspendProcess, P)
        try:
            new = [q for q in s.pids() if q not in P]                  # born while we were at it: too lively, try again in two seconds
            if new or not s.can(): return 0
            open(s.note + ".ice", "w").close(); print(f"[q] {time.strftime('%H:%M:%S')} stands still for a measurement", flush=True)
            while taken("ice"): time.sleep(.5)
            print(f"[q] {time.strftime('%H:%M:%S')} goes on after {time.time() - t:.0f}s", flush=True)
        finally:
            s.each(s.N.NtResumeProcess, P)
            try: os.path.exists(s.note + ".ice") and os.remove(s.note + ".ice")
            except OSError: pass
        return time.time() - t
def awake(soft=False):
    """the notes of the jobs that run and do not stand still. soft: imports (Unreal without a picture) do not matter"""
    return [n for n in live() if not os.path.exists(os.path.join(D, n + ".ice")) and not (soft and os.path.exists(os.path.join(D, n + ".cpu")))]
def fresh(n, sec):
    try: return time.time() - os.path.getmtime(os.path.join(D, n)) < sec
    except OSError: return False
def chained():
    """a measurement has just ended and the next one may follow at once: nobody else starts in these seconds"""
    return fresh("quiet.chain", 15)
def tickets(me=""):
    """start times of the quiet tickets that wait, without our own"""
    r = []
    for n in sorted(x for x in os.listdir(D) if x.startswith("turn_") and x != me):
        try: f = open(os.path.join(D, n), "r+"); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); f.close()
        except FileNotFoundError: pass
        except OSError: r.append(int(n.split("_")[1]))
    return r
def after():
    """the end of a quiet moment: up to six minutes after its beginning the next waiting ticket follows directly (it is hard enough to get the machine quiet), after that it is the turn of the others"""
    open(os.path.join(D, "quiet.chain" if tickets() and fresh("quiet.begin", 360) else "quiet.last"), "w").close()
def quiet(gb=30, soft=False):
    """the whole machine for one short job (measurements). Waits WITHOUT holding anybody up until the running jobs are nearly done, only then nobody new may start (all need the lock "start"), requests for pictures are laid aside and the picture game is asked to close. If it is not quiet after 2.5 minutes (4 when it has waited for a quarter of an hour) the others go on and we try again. soft (q.py quiet --soft): only the graphics card must be free, imports go on. Good for an upper limit: what is fast then is fast"""
    import atexit; S = SERVE; t0 = time.time(); me = f"turn_{t0:.0f}_{os.getpid()}" + "_s" * soft; tk = open(os.path.join(D, me), "w"); msvcrt.locking(tk.fileno(), msvcrt.LK_NBLCK, 1)
    while True:
        old = time.time() - t0; most = 150 if old < 900 else 240      # the longer it has waited, the longer it may hold the others up
        if not turn(me) or rest(soft) > (75 if old < 600 else 150 if old < 900 else 220): time.sleep(2); continue
        q = wait(lambda: lock("quiet"))
        if spoiled() and not soft or paused(): q.close(); time.sleep(2); continue      # the ticket before us has just failed or just measured
        s_ = wait(lambda: lock("start"), .02); t = time.time(); asked = 0; ice = None; swap(".req", ".hold"); back = lambda: swap(".hold", ".req"); atexit.register(back)
        while (awake(soft) or com() < min(gb, 30) + KEEP - 4 and awake()) and time.time() - t < most:
            if time.time() - t > 6 and longest(soft) > most + 45: break      # something long has slipped in: no use in holding everybody up for it
            p = lock("pic0")
            if p: p.close()
            elif not asked and not any(x.endswith(".s1") for x in os.listdir(S)): open(os.path.join(S, "s1.quit"), "w").close(); asked = 1
            if not ice and com() > gb + KEEP: ice = lock("ice")      # checks and Blender jobs stand still, if there is room for us beside them
            time.sleep(1)
        if not awake(soft):
            if not chained(): open(os.path.join(D, "quiet.begin"), "w").close()
            print(f"[q] {time.strftime('%H:%M:%S')} {f'the card is free, {len(awake())} imports go on' if awake() else 'quiet'}, the others were held up for {time.time() - t:.0f}s", flush=True); time.sleep(3); atexit.register(after); tk.close(); return [q, s_, ice]
        open(NOT, "w", encoding="utf-8").write(json.dumps([n for n in awake(soft) if not os.path.exists(os.path.join(D, n + ".can"))])); ice and ice.close(); open(os.path.join(D, "quiet.last"), "w").close(); back(); s_.close(); q.close(); print(f"[q] {time.strftime('%H:%M:%S')} not quiet within {most / 60:.1f} minutes, the others go on", flush=True); time.sleep(60)
ZEN = os.environ.get("BY_ZEN") or os.path.expandvars(r"%LOCALAPPDATA%\UnrealEngine\Common\Zen\Install\zenserver.runcontext")
def zen(owner=None):
    """Unreal's cache server must live OUTSIDE our jobs. The first Unreal used to start it as its child, and when that Unreal ended our job killed the server in the middle of its work, for all others too (all day until 25 Dec 14:10; it also keeps the owner's other projects). So we start it before Unreal looks for it, with the very line Unreal wrote down (it knows the server by that line). It ends by itself, properly, when the last Unreal has gone. Returns 1 = it ran, 2 = started, 0 = not possible (then Unreal does it as before)"""
    import socket, re
    if "BY_SLOTS" in os.environ and "BY_ZEN" not in os.environ: return 0
    try: c = json.load(open(ZEN, encoding="utf-8-sig")); port = int(re.search(r"--port (\d+)", c["CommandlineArguments"])[1])
    except (OSError, ValueError, KeyError, TypeError): return 0
    def up():
        try: socket.create_connection(("127.0.0.1", port), .4).close(); return True
        except OSError: return False
    if up(): return 1
    f = lock("zen")      # one at a time, the others wait for it
    for i in range(40):
        if up(): f and f.close(); return 1
        if f: break
        time.sleep(.3); f = lock("zen")
    if not f: return 0
    try:
        for fl in (0x01000208, 0x208):      # detached, own group, and out of any job around us where that is allowed
            try: subprocess.Popen(f'"{c["Executable"]}" {c["CommandlineArguments"]} --owner-pid {owner or os.getpid()}', cwd=c["WorkingDirectory"], creationflags=fl, close_fds=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); break
            except OSError: pass
        for i in range(60):
            if up(): return 2
            time.sleep(.25)
        return 0
    finally: f.close()
class Others:
    """how much programs outside our job calculate during a measurement, in processor cores (somebody's script that does not go through the queue spoils it unseen: paint.py, 25 Dec 13:51)"""
    def __init__(o, K, h): o.K, o.h, o.l, o.t = K, h, [], time.time(); o.v = o.now()
    def now(o):
        a = [w.FILETIME() for _ in range(3)]; ctypes.windll.kernel32.GetSystemTimes(*(ctypes.byref(x) for x in a)); i, k_, u = ((x.dwHighDateTime << 32 | x.dwLowDateTime) / 1e7 for x in a); b = (ctypes.c_longlong * 8)(); o.K.QueryInformationJobObject(o.h, 1, ctypes.byref(b), 48, None); return k_ + u - i, (b[0] + b[1]) / 1e7, time.time()
    def step(o):
        n = o.now()
        if n[2] - o.v[2] > 1.5: o.l.append((n[2], (n[0] - o.v[0] - n[1] + o.v[1]) / (n[2] - o.v[2]))); o.v = n
    def say(o):
        if not o.l: return
        c = [x for _, x in o.l]; b = [time.strftime("%H:%M:%S", time.localtime(t)) for t, x in o.l if x > 2]; print(f"[q] other programs meanwhile: {sum(c) / len(c):.1f} processor cores on average, at most {max(c):.1f}" + (f". MORE THAN 2 CORES {len(b)} times between {b[0]} and {b[-1]}: measure again" if b else ", clean"), flush=True)
def main():
    a = sys.argv[1:]; i = a.index("--"); k, cmd = a[0], a[i + 1:]; k = "pic" if k == "ue" and any("-ByServe=" in x for x in cmd) else k; lim = float(a[a.index("--max") + 1]) if "--max" in a[:i] else 1200; t = time.time(); held = []
    if k == "quiet": me = key("ue", cmd); lim = min(lim, 360); need = max(peaks().get(me, 12), 2); peaks0 = 0; held = quiet(max(peaks().get(me, 30), 4), "--soft" in a[:i]); st = None; os.environ["BY_INSIDE"] = "1"      # walk.sh started from inside does not queue again
    elif k == "build":      # does not wait for running Unreals (swap_and_compile.py swaps the files they have open), it only stops new ones from starting while it works. The youngest must have loaded its files
        def young(): return [n for n in os.listdir(D) if n.startswith("mem_") and n.endswith(".run") and time.time() - os.path.getmtime(os.path.join(D, n)) < 25]
        held = [wait(lambda: lock("building")), wait(lambda: lock("start"), .02)]; time.sleep(1); wait(lambda: not young()); t1 = time.time(); wait(lambda: com() - promised() > 10 or time.time() - t1 > 120)      # the compiler needs up to 6 GB
    else:
        me = key(k, cmd); book = lambda: min(12 if k == "pic" else 45, max(float(os.environ.get("BY_NEED") or 0), peaks().get(me, 28 if " cook " in me else RAM[k]), 2, *(g for w_, g in LEAST.get(k, {}).items() if w_ in me and " cook " not in me))); need = book(); hungry = []; pr = prio(); peaks0 = peaks().get(me, 0); tp, tf = ticket(k, need); looked = time.time()
        def free_lane():
            for j in range(N[k]):
                f = lock(f"{k}{j}")
                if f: f.close(); return True
            return False
        def better():
            for q_ in range(pr):
                h_ = lock(f"hungry{q_}")
                if not h_: return True
                h_.close()
            return False
        def room():
            """slot and start permission together: who only waits for memory holds no slot. Memory the running jobs will still take is not free: Blender grows to 20 GB a minute after its start"""
            nonlocal pr, tp, tf, looked
            if k != "pic" and time.time() - looked > 10:
                looked = time.time()
                if prio() != pr:
                    for h_ in hungry: h_.close()
                    hungry.clear(); pr, tp, tf = rerank(k, pr, tp, tf)
            if "t" in PUSH and not PUSH.get("off") and time.time() - PUSH["t"] > 240: unpush()      # whatever else happens: the pictures come back after 4 minutes
            if chained(): return None
            if k == "ue" and pr > 0 and times().get(me, 420) > 300 and 60 < time.time() - t < 1800 and any(time.time() - x > 1200 for x in tickets()) and not paused(): return None      # long jobs that are not for the two patches let a measurement pass that has waited for 20 minutes
            nonlocal need; need = min(need, book()); t_ = time.time() - t; free_ = com(); pm = promised(); left = free_ - pm * (.5 if k == "pic" else 1); ok = left > need + KEEP or (k == "pic" and t_ > 60 and free_ > need + KEEP)
            if not ok and t_ > 120 and free_ > min(need, 12) + KEEP and not running(): ok = True      # nobody runs and still not enough: it will never get more
            if not ok and k != "pic" and t_ > 300 and not hungry and free_lane():      # a big job that waited 5 minutes: smaller ones no longer pass it until it has started
                h_ = lock(f"hungry{pr}")
                if h_:
                    hungry.append(h_)
                    try: open(os.path.join(D, f"hungry{pr}.gb"), "w").write(f"{need:.1f}")
                    except OSError: pass
            if hungry and not free_lane():      # its own lane is full: memory is not what it waits for, so it must not hold anybody back
                for h_ in hungry: h_.close()
                hungry.clear()
            if not ok: hungry and left + 14 > need + KEEP and not better() and push(); return None      # only the first of the big ones may send the picture game away
            past = False
            def alone(): return t_ > 300 and need <= 12 and all(running_lane(k))      # nobody of our lane works although there is room: a lane never stands empty for longer than 5 minutes because of a big job (Blender did for 40 minutes, 25 Dec)
            if k not in ("pic", "cc", "chk") and need <= 3: past = any(taken(f"hungry{q_}") for q_ in range(pr + 1))      # tiny ones always pass a waiting big one, also the others that wait for it
            elif k not in ("pic", "cc", "chk"):
                for q_ in range(pr if hungry else pr + 1):      # a waiting job of the hero patches is never held back by one that is not
                    h_ = lock(f"hungry{q_}")
                    if h_: h_.close(); continue
                    if alone(): past = True; continue
                    try: big = float(open(os.path.join(D, f"hungry{q_}.gb")).read())
                    except (OSError, ValueError): return None
                    if me not in times() or need > 12 or times()[me] * 1.3 + 20 > eta(big): return None      # a short job may pass: it is done before the big one could start anyway
                    past = True
            if not hungry and not past and any(left > g + KEEP for g in before(k, tp) if g > 3 or need > 3): return None      # an earlier one fits as well: it goes first. Never for the hungry one: the earlier one waits for it, both would wait for ever
            if k != "pic":
                try:
                    if time.time() - os.path.getmtime(os.path.join(D, "pic_wants")) < 15: return None      # the picture game waits for memory to open its map: it serves everybody
                except OSError: pass
            sl = next((f for f in (lock(f"{k}{j}") for j in range(N[k])) if f), None)
            if not sl: return None
            s_ = lock("start")
            if s_ and ram() > (0 if "BY_SLOTS" in os.environ else RAM[k]): return sl, s_
            sl.close(); s_ and s_.close(); return None
        sl, st = wait(room); held = [sl]; tf.close(); unpush()
        for h_ in hungry: h_.close()
        try: os.remove(tp)
        except OSError: pass
    if time.time() - t > 3: print(f"[q] waited {time.time() - t:.0f}s", flush=True)
    rm = os.environ.get("BY_RM")                                       # a file the job makes new: removed only now that it really starts, not minutes before while it queues
    for _ in range(12):
        try: rm and os.path.exists(rm) and os.remove(rm); break
        except OSError: time.sleep(5)
    K = ctypes.WinDLL("kernel32"); K.CreateJobObjectW.restype = w.HANDLE; K.SetInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD]; K.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
    class B(ctypes.Structure): _fields_ = [("a", w.LARGE_INTEGER), ("b", w.LARGE_INTEGER), ("flags", w.DWORD), ("c", ctypes.c_size_t), ("d", ctypes.c_size_t), ("e", w.DWORD), ("f", ctypes.c_size_t), ("g", w.DWORD), ("h", w.DWORD)]
    class E(ctypes.Structure): _fields_ = [("basic", B), ("io", ctypes.c_ulonglong * 6), ("m", ctypes.c_size_t * 4)]
    h = K.CreateJobObjectW(None, None); e = E(); e.basic.flags = 0x2000; K.SetInformationJobObject(h, 9, ctypes.byref(e), ctypes.sizeof(e))
    unreal = k in ("ue", "nul", "pic", "quiet"); unreal and zen(); tz = time.time()
    p = subprocess.Popen(cmd, creationflags=0x8000 if any("-ByServe=" in x for x in sys.argv) else 0x4000); K.AssignProcessToJobObject(h, w.HANDLE(int(p._handle)))
    if k == "build":
        try: rc = p.wait(lim)
        except subprocess.TimeoutExpired: p.kill(); rc = 124; print("[q] killed after --max", lim, flush=True)
        sys.exit(rc)
    K.QueryInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD, ctypes.c_void_p]; note = os.path.join(D, f"mem_{os.getpid()}.run"); nf = open(note, "a+"); own(nf); t2 = time.time(); peak = 0; (k == "ue" and any(x.startswith("-run=") for x in cmd) and "cook" not in me and open(note + ".cpu", "w").close()); open(note + ".t", "w").write("-1" if k == "pic" else f"{times().get(me, 420):.0f}")
    oth = Others(K, h) if k == "quiet" else None; ice = Ice(K, h, note) if k in ("chk", "blender") else None
    while True:
        try: K.QueryInformationJobObject(h, 9, ctypes.byref(e), ctypes.sizeof(e), None); peak = max(peak, e.m[3] / 2**30)
        except Exception: pass
        oth and oth.step()
        still = ice.step() if ice else 0
        if still:
            t2 += still
            try: os.utime(note, (t2, t2))      # the time it stood still does not count
            except OSError: pass
        if unreal and time.time() - tz > 8: zen(); tz = time.time()
        try: open(note + ".has", "w").write(f"{peak:.1f}")
        except OSError: pass
        try: open(note + ".gb", "w").write(f"{(max(need, min(24, peaks0)) if k == 'pic' else need) - peak:.1f}")
        except OSError: pass
        try: rc = p.wait(max(.05, min(2, t2 + lim - time.time()))); break
        except subprocess.TimeoutExpired: pass
        if st and time.time() - t2 > 4: st.close(); st = None
        if time.time() - t2 > lim: p.kill(); rc = 124; print("[q] killed after --max", lim, flush=True); break
    oth and oth.say()
    if st: st.close()
    try: K.QueryInformationJobObject(h, 9, ctypes.byref(e), ctypes.sizeof(e), None); peak = max(peak, e.m[3] / 2**30); learn(me, peak); k == "pic" or learn(me, time.time() - t2, TIMES, .85)
    except Exception: pass
    nf.close()
    for x in (note, note + ".gb", note + ".t", note + ".has", note + ".can", note + ".cpu"):
        try: os.remove(x)
        except OSError: pass
    sys.exit(rc)
if __name__ == "__main__": main()
