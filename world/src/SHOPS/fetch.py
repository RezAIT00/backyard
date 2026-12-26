"""downloads everything in models.py"""
import subprocess, sys, os, concurrent.futures as cf; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from models import M
T = os.path.expanduser("~/demos/backyard-pov/unreal/tools")
def one(k):
    s, i, _, _, o = M[k]; c = [sys.executable, T + "/objv.py", "get", i] if s == "ov" else [sys.executable, T + "/ph.py", "model", i, "1k" if o.get("tex") == 1024 else "2k"]
    r = subprocess.run(c, capture_output=True, text=True, encoding="utf-8"); return k, r.returncode, (r.stdout + r.stderr)[-200:]
with cf.ThreadPoolExecutor(10) as ex:
    for k, c, t in ex.map(one, sys.argv[1:] or M):
        if c: print("FAILED", k, t)
print("done", len(M))
