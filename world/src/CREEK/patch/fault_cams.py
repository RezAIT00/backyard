"""the places of WORLD's fault pictures for CREEK, same cameras -> checks/CREEK/fault_cams.json (names n01 ..), pictures in checks/CREEK/ue_f.   python fault_cams.py [9 12 ..]      then  MAP=/Game/Maps/Test_CREEKP ./shots.sh ../../checks/CREEK/fault_cams.json"""
import json, glob, os, sys
R = "C:/Backyard/"; I = R + "checks/WORLD/inspect/"; B = json.load(open(I + "book_CREEK.json", encoding="utf8")); C = {}
for f in glob.glob(I + "shots_*.json"): d = os.path.basename(f)[6:-5]; J = json.load(open(f)); J = J if isinstance(J, dict) else dict(shots=[]); [C.__setitem__(d + "/" + s["name"], dict(s)) for s in J["shots"]]
want = [int(a) for a in sys.argv[1:]] or [1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 14]; L = []
for b in B:
    if b["n"] not in want: continue
    k = b["src"].rsplit(".", 1)[0]
    if k in C: L.append(dict(C[k], name=f"n{b['n']:02d}"))
    else: print("no camera for", b["n"], b["src"], [q for q in C if q.split("/")[0] == k.split("/")[0]][:2])
if L: os.makedirs(R + "checks/CREEK/ue_f", exist_ok=True); json.dump(dict(out=R + "checks/CREEK/ue_f", shots=[dict(L[0], name="warm", settle=420)] + L), open(R + "checks/CREEK/fault_cams.json", "w"), indent=0); print(len(L), "cameras", [c["name"] for c in L], {k: v for k, v in L[0].items()})
