"""matcheck.py [minutes=90]: which materials did Unreal replace by its default one? Reads every fresh log (picture server, packed game, imports, package). The four geometry tests cannot see this: the shape is right, only the surface is wrong"""
import glob, os, re, sys, time
R = "C:/Backyard/"; m = float(next((a[8:] for a in sys.argv if a.startswith("minutes=")), 90)); D = {}
for f in glob.glob(R + "unreal/tools/*.log") + glob.glob(R + "unreal/Backyard/Saved/Logs/*.log") + glob.glob(R + "build/*/Windows/Backyard/Saved/Logs/*.log"):
    try:
        if time.time() - os.path.getmtime(f) > m * 60: continue
        L = open(f, encoding="utf-8", errors="ignore").read().splitlines()
    except OSError: continue                                                    # Unreal renames its logs while I read
    for i, l in enumerate(L):
        if "Shader debug info" in l: continue
        q = re.search(r"([A-Za-z0-9_]+)(?:\.uasset)?: Failed to compile Material|Failed to compile Material (/Game/\S+)|Can't compile (\S+) with cooked", l)
        if q: n = [g for g in q.groups() if g][0].split(".")[-1].split("/")[-1]; w = next((x.strip() for x in L[i + 1:i + 3] if x.strip() and not x.startswith("[")), ""); e = next((x.strip()[-150:] for x in L[max(0, i - 4):i + 30] if "error:" in x), ""); D.setdefault(n, []).append((os.path.getmtime(f), os.path.basename(f), w or e))
for n, v in sorted(D.items()): v.sort(); print("DEFAULT MATERIAL instead of", n, "| last in", v[-1][1], time.strftime("%H:%M", time.localtime(v[-1][0])), "|", v[-1][2][:170])
print("materials checked,", len(D), "replaced")
