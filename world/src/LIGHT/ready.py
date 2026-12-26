"""ready.py LOG...    was Unreal still compiling when a picture was taken? One line per picture: textures and meshes whose build starts in this picture or later"""
import re, sys, os
for f in sys.argv[1:]:
    ev = []
    for l in open(f, encoding="utf-8", errors="ignore"):
        if "Building texture" in l: ev.append(("t", re.search(r"(?:/Game/)([\w/]+)", l)))
        elif re.search(r"BYSHOT (?!profile|done|cannot|no )\S+ frame", l): ev.append(("s", re.search(r"BYSHOT (\S+)", l)[1]))
    n = sum(1 for e in ev if e[0] == "t"); left = n; out = []; names = {}
    for k, v in ev:
        if k == "t": left -= 1; a = v[1].split("/")[0] if v else "?"; names[a] = names.get(a, 0) + 1
        else: out.append(f"{v}:{left}")
    print(os.path.basename(f), "textures built", n, names, "\n   still to come after picture  ", " ".join(out)[:900])
