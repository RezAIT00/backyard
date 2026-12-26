"""pick.py PATCH NEW float=40 zfight=45 poke=60 [holes=30] [skip=REGEX] [at=x0,y0,x1,y1]    one finding of each group (same kind of piece against same kind of piece), the worst first, into lists of their own NEW_KIND.json, so that a running inspector can write PATCH_KIND.json anew. Then cams.py NEW float NAME f0-39 and sheet.py FOLDER NEW"""
import sys, json, re, os
O = "C:/Backyard/checks/WORLD/inspect"; P, NEW = sys.argv[1:3]; kv = dict(x.split("=", 1) for x in sys.argv[3:]); N = lambda s: re.sub(r"(\.\d+|_p\d+|_\d+)+$", "", s); sk = re.compile(kv.get("skip", "^$")); at = [float(x) for x in kv["at"].split(",")] if "at" in kv else None
for k in ("float", "zfight", "poke", "holes"):
    if k not in kv: continue
    R = json.load(open(f"{O}/{P}_{k}.json")); g = {}; n = 0
    for i, r in enumerate(R):
        if sk.search(r["a"] + " / " + r["b"] + " [" + str(r.get("mat", "")) + "]") or (at and not (at[0] < r["at"][0] < at[2] and at[1] < r["at"][1] < at[3])): n += 1; continue
        q = tuple(sorted((N(r["a"]) + str(r.get("mat", "")), N(r["b"]) + str(r.get("matb", ""))))); r["old"] = i; r["same"] = 1
        if q not in g: g[q] = r
        else:
            m = g[q]["same"] + 1
            if r["score"] > g[q]["score"]: g[q] = r
            g[q]["same"] = m
    L = sorted(g.values(), key=lambda r: -r["score"]); json.dump(L[:int(kv[k])], open(f"{O}/{NEW}_{k}.json", "w")); print(f"{NEW} {k}: {len(R)} findings, {n} skipped, {len(L)} groups, {min(len(L), int(kv[k]))} taken, last score {L[min(len(L), int(kv[k])) - 1]['score']:.0f}" if L else f"{NEW} {k}: none")
