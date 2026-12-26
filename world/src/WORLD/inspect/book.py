"""The fault book. checks/WORLD/inspect/book_PATCH.json is the truth, board/faults/PATCH.md is written from it.
book.py add PATCH < lines   each line: owner | what is wrong | x y z | picture file (or -) | kind        gives the next numbers
book.py set PATCH 12,13 done|open|back|gone [text]     state; done only with a new picture: pic=FILE
book.py pic PATCH 12 FILE                             another "before" picture
book.py md | book.py mail PATCH [since=N]              writes the tables | text per owner to mail/PATCH_OWNER.txt"""
import sys, os, json, time, shutil, collections
ROOT = "C:/Backyard"; O = ROOT + "/checks/WORLD/inspect"; B = ROOT + "/board/faults"; f = lambda p: f"{O}/book_{p}.json"; rd = lambda p: json.load(open(f(p), encoding="utf-8")) if os.path.exists(f(p)) else []
def wr(p, L): json.dump(L, open(f(p) + ".tmp", "w", encoding="utf-8"), indent=0); os.replace(f(p) + ".tmp", f(p))
def pic(src, p, n, tag=""):
    if not src or src == "-": return ""
    import cv2; src = src if ":" in src else f"{O}/{src}"; src = src if os.path.exists(src) else src[:-3] + "png"; im = cv2.imread(src); d = f"pic/{p}_{n:03d}{tag}.jpg"
    if im is None: print("no picture", src); return ""
    k = min(1, 1280 / im.shape[1]); cv2.imwrite(f"{B}/{d}", cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), [1, 86]); return d
def md():
    for p in ("STORE", "HOME", "CREEK"):
        L = rd(p); c = collections.Counter(x["state"] for x in L); T = [f"# Faults in {p}", "", f"Kept by WORLD (inspector). {len(L)} found, {c['done']} repaired and looked at again, {c['open'] + c['back']} open, {c['gone']} no fault after all. Written {time.strftime('%H:%M')}.", "", "Only the inspector strikes out, with a new picture from the same place. Owner: write WORLD \"done 12 14 (imported)\". Tool for yourself: `cd unreal/tools; ./inspect.sh " + p + " float zfight poke holes` (1 to 2 minutes, no Unreal, no Blender; reads the exports), list in checks/WORLD/inspect/" + p + "_float.txt and so on.", ""]
        if not L: T.append("Not looked at yet.")
        by = collections.defaultdict(list)
        for x in L: by[x["owner"]].append(x)
        for o in sorted(by, key=lambda o: -sum(x["state"] in ("open", "back") for x in by[o])):
            T += [f"## {o}: {sum(x['state'] in ('open', 'back') for x in by[o])} open", "", "| No | What | Place (film m) | Picture | State |", "|---|---|---|---|---|"]
            for x in sorted(by[o], key=lambda x: (x["state"] in ("done", "gone"), x["n"])):
                k = x["state"] in ("done", "gone"); w = x["what"] + (f" **{x['note']}**" if x.get("note") else ""); T.append(f"| {x['n']} | {'~~' + w + '~~' if k else w} | {x['at']} | {' '.join(f'[{i}]({q})' for i, q in (('before', x.get('pic')), ('after', x.get('pic2'))) if q)} | {x['state']} |")
            T.append("")
        open(f"{B}/{p}.md", "w", encoding="utf-8").write("\n".join(T))
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith(("pic=", "since="))]; kv = dict(x.split("=", 1) for x in sys.argv[1:] if x.startswith(("pic=", "since=")))
    if a[0] == "add":
        p = a[1]; L = rd(p); n = max([x["n"] for x in L], default=0)
        for l in sys.stdin.read().splitlines():
            if l.count("|") < 3: continue
            q = [x.strip() for x in l.split("|")]; n += 1; L.append(dict(n=n, owner=q[0], what=q[1], at=q[2], pic=pic(q[3], p, n), kind=q[4] if len(q) > 4 else "", state="open", t=time.strftime("%H:%M")))
        wr(p, L); print("now", n)
    elif a[0] == "set":
        p, N, st = a[1], [int(x) for x in a[2].split(",")], a[3]; L = rd(p)
        for x in L:
            if x["n"] in N:
                x["state"] = st; x["note"] = a[4] if len(a) > 4 else x.get("note", "") if st != "done" else ""
                if "pic" in kv: x["pic2"] = pic(kv["pic"], p, x["n"], "b")
        wr(p, L)
    elif a[0] == "pic":
        L = rd(a[1])
        for x in L:
            if x["n"] == int(a[2]): x["pic"] = pic(a[3], a[1], x["n"])
        wr(a[1], L)
    elif a[0] == "mail":
        p = a[1]; os.makedirs(O + "/mail", exist_ok=True); s = int(kv.get("since", 0)); by = collections.defaultdict(list)
        for x in rd(p):
            if x["n"] > s and x["state"] in ("open", "back"): by[x["owner"]].append(x)
        for o, L in by.items(): open(f"{O}/mail/{p}_{o}.txt", "w", encoding="utf-8").write(f"Faults for you in {p} (board/faults/{p}.md, pictures in board/faults/pic): " + " ".join(f"[{x['n']}] {x['what']} at {x['at']}." for x in L) + " Tell me \"done NUMBERS\" after the import, I take the same picture again. Check yourself before: unreal/tools/inspect.sh " + p + " float zfight poke holes (1 to 2 min, no Unreal).")
        print({o: len(L) for o, L in by.items()})
    md()
