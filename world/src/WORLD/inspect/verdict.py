"""verdict.py PATCH SET < lines   books a round of new pictures in one go. Line:  done 2,3,5   |   back 29 what is left   |   open 4,8 remark      picture = SET/n029.jpg"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import book
p, d = sys.argv[1:3]; L = book.rd(p); t = time.strftime("%H:%M")
for l in sys.stdin.read().splitlines():
    if not l.strip(): continue
    s, N, *r = l.split(None, 2); r = r[0].strip() if r else ""
    for x in L:
        if str(x["n"]) in N.split(","):
            x["state"] = s; x["note"] = f"{t}: {r}" if r else ("" if s in ("done", "gone") else x.get("note", ""))
            if s in ("done", "back"): x["pic2"] = book.pic(f"{d}/n{x['n']:03d}.jpg", p, x["n"], "b") or x.get("pic2", "")
book.wr(p, L); book.md(); print(p, sum(x["state"] in ("open", "back") for x in L), "left")
