"""One editor session for a whole CREEK round, to spare the queue: ./ue.sh ue_creek_all.py [ground,prop,water,life,area,main]    area = import and place (inc=1), main = test map Test_CREEK"""
import sys, os, traceback, unreal as U
T = "C:/Backyard/unreal/tools"; sys.path.insert(0, T); todo = [x for a in sys.argv[1:] for x in a.split(",")] or ["ground", "prop", "water", "life", "area"]
def run(f, *a):
    sys.argv = [f, *a]
    try: exec(compile(open(f"{T}/{f}", encoding="utf8").read(), f"{T}/{f}", "exec"), dict(__name__="__main__", __file__=f"{T}/{f}"))
    except Exception: U.log_error("BY FAILED " + f + "\n" + traceback.format_exc())
m = [x for x in todo if x in ("ground", "prop", "water")]
if m: run("ue_creek_materials.py", *m)
if "life" in todo: run("ue_creek_life.py", "x")
if "area" in todo: run("ue_area.py", "CREEK", "inc=1")
U.log("BY creek round done " + " ".join(todo))
