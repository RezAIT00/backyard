"""Machine queue, used inside the wrapper scripts (bl.sh bake.sh ue.sh shots.sh build.sh). You normally never call it yourself.
python q.py blender|ue|build [--max SEC] -- command...     blender: 4 at once. ue: 3 at once. build: alone, waits until no Unreal is running. Each also waits for free RAM."""
import sys, os, time, random, subprocess, msvcrt, ctypes
from ctypes import wintypes as w
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".slots"); os.makedirs(D, exist_ok=True); N = dict(blender=4, ue=3); RAM = dict(blender=9, ue=12, build=6)
def ram():
    class M(ctypes.Structure): _fields_ = [("l", w.DWORD), ("load", w.DWORD)] + [(n, ctypes.c_ulonglong) for n in ("tp", "ap", "tpf", "apf", "tv", "av", "ae")]
    m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return min(m.ap, m.apf) / 2**30
def lock(n):
    try: f = open(os.path.join(D, n + ".lock"), "a+"); f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); return f
    except OSError: return None
def wait(fn):
    while True:
        r = fn()
        if r: return r
        time.sleep(.4 + random.random() * .6)
def main():
    a = sys.argv[1:]; i = a.index("--"); k, cmd = a[0], a[i + 1:]; lim = float(a[a.index("--max") + 1]) if "--max" in a[:i] else 1200; t = time.time(); held = []
    if k == "build": gate = wait(lambda: lock("gate")); held = [gate] + [wait(lambda j=j: lock(f"ue{j}")) for j in range(N["ue"])]
    else:
        if k == "ue": g = wait(lambda: lock("gate"))
        held = [wait(lambda: next((f for f in (lock(f"{k}{j}") for j in range(N[k])) if f), None))]
        if k == "ue": g.close()
        st = wait(lambda: lock("start")); wait(lambda: ram() > RAM[k])     # one start at a time, so two jobs do not both count the same free memory
    if time.time() - t > 3: print(f"[q] waited {time.time() - t:.0f}s", flush=True)
    K = ctypes.WinDLL("kernel32"); K.CreateJobObjectW.restype = w.HANDLE; K.SetInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD]; K.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
    class B(ctypes.Structure): _fields_ = [("a", w.LARGE_INTEGER), ("b", w.LARGE_INTEGER), ("flags", w.DWORD), ("c", ctypes.c_size_t), ("d", ctypes.c_size_t), ("e", w.DWORD), ("f", ctypes.c_size_t), ("g", w.DWORD), ("h", w.DWORD)]
    class E(ctypes.Structure): _fields_ = [("basic", B), ("io", ctypes.c_ulonglong * 6), ("m", ctypes.c_size_t * 4)]
    h = K.CreateJobObjectW(None, None); e = E(); e.basic.flags = 0x2000; K.SetInformationJobObject(h, 9, ctypes.byref(e), ctypes.sizeof(e))
    p = subprocess.Popen(cmd, creationflags=0x4000); K.AssignProcessToJobObject(h, w.HANDLE(int(p._handle)))
    if k != "build": time.sleep(4); st.close()
    try: rc = p.wait(lim)
    except subprocess.TimeoutExpired: p.kill(); rc = 124; print("[q] killed after --max", lim, flush=True)
    sys.exit(rc)
main()
