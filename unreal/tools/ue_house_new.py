"""Owner: HOUSE.  ./ue.sh ue_house_new.py x [AREA...]   imports, in one start, every house area whose finished bake is newer than its last good import (stamp in unreal/export/.in_AREA). Looks only when it really starts, so nothing waits in the queue twice"""
import sys, os, unreal as U
T = os.path.dirname(os.path.abspath(__file__)); X = os.path.join(os.path.dirname(T), "export"); want = [a for a in sys.argv[1:] if a != "x"] or "DOOR SHELL LIVING KITCHEN PROPS EXTERIOR HALL FRONT".split(); todo = []
for A in want:
    j, b, s, l = (os.path.join(X, A + ".json"), os.path.join(X, A + ".bin"), os.path.join(X, ".in_" + A), os.path.join(T, f"run_{A}.log"))
    f = os.path.join(X, ".full_" + A)                      # touch unreal/export/.full_AREA = the next import builds every mesh of this area again (new light cards)
    if not (os.path.exists(j) and os.path.exists(b)) or (not os.path.exists(f) and os.path.exists(s) and os.path.getmtime(s) > os.path.getmtime(j)): continue
    if os.path.exists(l) and "DONE" not in open(l, errors="replace").read(): U.log(f"BY {A} is baking, left out"); continue
    todo.append((A, s, f))
mp = os.path.join(T, "ue_house.py"); ms = os.path.join(X, ".in_house_materials")
if not os.path.exists(ms) or os.path.getmtime(ms) < os.path.getmtime(mp): sys.argv = ["ue_house.py", "x"]; exec(compile(open(mp, encoding="utf8").read(), mp, "exec"), {"__name__": "__main__", "__file__": mp}); U.EditorAssetLibrary.save_directory("/Game/HOUSE", False, False); open(ms, "w").write("ok")      # the masters first
U.log("BY to import: " + " ".join(a for a, *_ in todo)); src = open(os.path.join(T, "ue_area.py"), encoding="utf8").read()
for A, s, f in todo:
    sys.argv = ["ue_area.py", A] + ([] if os.path.exists(f) else ["inc=1"])
    try: exec(compile(src, os.path.join(T, "ue_area.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(T, "ue_area.py")}); open(s, "w").write("ok"); os.path.exists(f) and os.remove(f)
    except Exception as e: U.log_error(f"BY {A} FAILED {e}")
U.log("BY HOUSE import done")      # maps only point to the area levels, so no map has to be built again after an import
