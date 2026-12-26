"""ue_world_all.py x [mats] [only=...] [plant=FL_WORLD+FL_WFIELD] [map=Test_WORLD:WORLD+FL_WORLD]   WORLD's whole import in ONE run of the queue: masters, area, plantings, test map"""
import sys, os, traceback; T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T); import unreal as U
a = sys.argv[1:]; kv = dict(x.split("=", 1) for x in a if "=" in x)
def run(script, args):
    p = f"{T}/{script}"; old = sys.argv; sys.argv = [script] + args; U.log(f"BY RUN {script} {' '.join(args)}")
    try: exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "__main__", "__file__": p}); return True
    except SystemExit: return True
    except Exception: U.log_error(f"BY FAILED {script}: " + traceback.format_exc()[-900:]); return False
    finally: sys.argv = old
ok = "noarea" in a or run("ue_world.py", [x for x in a if x.split("=")[0] not in ("plant", "map")])
for n in [q for q in kv.get("plant", "").split("+") if q]: ok &= run("ue_flora.py", ["plant", n])
if "map" in kv and ok: m, l = kv["map"].split(":"); run("ue_main.py", [m] + l.split("+"))
U.log("BY WORLD ALL " + ("ok" if ok else "FAILED"))
