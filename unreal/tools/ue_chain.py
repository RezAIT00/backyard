"""ue_chain.py NAME script args + script args + ...    several editor scripts in ONE turn of the queue, one after the other. Stops at the first that fails. Log: ue_ue_chain_NAME.log
   ./ue.sh ue_chain.py STREET ue_area.py STREET inc=1 + ue_flora.py plant FL_STREET + ue_main.py Test_STREET STREET FL_STREET WORLD"""
import sys, os, traceback, unreal as U; T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T); jobs, cur = [], []
for x in sys.argv[2:] + ["+"]:
    if x == "+": cur and jobs.append(cur); cur = []
    else: cur.append(x)
lost = []; say = U.log_error
def log_error(x): lost.append(str(x)) if "NOT SAVED" in str(x) else None; say(x)
U.log_error = log_error      # "could not save" must not end with "ok"
for j in jobs:
    p = f"{T}/{j[0]}"; sys.argv = j; U.log("BY RUN " + " ".join(j))
    try: exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "__main__", "__file__": p})
    except SystemExit: pass
    except Exception: U.log_error(f"BY CHAIN FAILED at {j[0]}: " + traceback.format_exc()[-900:]); break
else: say(f"BY CHAIN FAILED: {len(lost)} files NOT SAVED, another job has them open (often your own second job): " + "; ".join(lost)[:600]) if lost else U.log("BY CHAIN ok")
