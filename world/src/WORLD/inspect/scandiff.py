"""scandiff.py PATCH OLDDIR [float zfight poke]    findings of the newest scan that were not in the scan kept in OLDDIR (same mesh within 25 cm = known). Known ones were looked at before; only the new ones need an eye"""
import sys, re, os
R = "C:/Backyard/checks/WORLD/inspect/"; P, old = sys.argv[1:3]
def rd(f):
    o = []
    for l in open(f, encoding="utf-8", errors="replace"):
        m = re.match(r"\s*\d+ (\w+)\s+at\s+(\S+)\s+(\S+)\s+(\S+).*?score\s+(\S+)\s+(\S+)(.*)", l)
        if m: o.append((tuple(float(v) for v in m.group(2, 3, 4)), m.group(6), float(m.group(5)), l.rstrip()))
    return o
for t in sys.argv[3:] or ("float", "zfight", "poke"):
    a, b = f"{R}{old}/{P}_{t}.txt", f"{R}{P}_{t}.txt"
    if not (os.path.exists(a) and os.path.exists(b)): print(t, "missing"); continue
    if os.path.getmtime(b) <= os.path.getmtime(a) + 1: print(t, "no newer scan"); continue
    A, B = rd(a), rd(b); K = {}
    for p, n, s, l in A: K.setdefault(n, []).append(p)
    new = [q for q in B if not any(max(abs(x - y) for x, y in zip(q[0], p)) < .25 for p in K.get(q[1], []))]; gone = len(A) - (len(B) - len(new)); print(f"== {t}: {len(B)} findings, {len(new)} new, about {gone} gone")
    for q in new[:int(os.environ.get('N', 40))]: print(q[3][:230])
