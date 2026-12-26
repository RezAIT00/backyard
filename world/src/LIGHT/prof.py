"""prof.py LOG [shot] [min_ms] [depth]    GPU time per pass from the ProfileGPU tables that a shots json with "profile": true writes into its log.  Without shot: one line per camera. Graphics and async compute queue are listed apart ("c:" = compute queue)"""
import re, sys, collections
L = open(sys.argv[1], encoding="utf-8", errors="replace").read().splitlines(); shot = sys.argv[2] if len(sys.argv) > 2 else None; lo = float(sys.argv[3]) if len(sys.argv) > 3 else .15; dep = int(sys.argv[4]) if len(sys.argv) > 4 else 6
P = collections.OrderedDict(); G = {}; F = {}; cur = q = None
for l in L:
    m = re.search(r"BYSHOT profile of (\S+)", l)
    if m: cur = m[1]; P[cur] = []; continue
    m = re.search(r"BYSHOT (\S+) frame ([\d.]+) ms gpu ([\d.]+)", l)
    if m: G[m[1]] = m[0].split(m[1])[1].strip(); continue
    if cur is None: continue
    if "Graphics pipeline" in l: q = ""
    elif "Compute pipeline" in l: q = "c:"
    m = re.search(r"Frame Time\s*: ([\d.]+)ms", l)
    if m and q == "": F[cur] = float(m[1])
    c = re.split("[┃│]", l)
    if len(c) > 12 and "ms" in c[-3]:
        t = re.search(r"([\d.]+) ms", c[-3]); nm = c[-2].rstrip(); P[cur].append((q, (len(nm) - len(nm.lstrip()) - 1) // 3, nm.strip(), float(t[1])))
KEYS = (("nanite", r"^Nanite::VisBuffer|^NaniteVisBuffer|^Nanite::DrawGeometry"), ("base", r"^BasePass|^Nanite::BasePass"), ("shadow", r"^ShadowDepths|^RenderVirtualShadowMaps"), ("sunproj", r"^Lights$|^DirectLighting|^VirtualShadowMapProjection"), ("lumenscene", r"^LumenSceneUpdate|^LumenSceneLighting|^LumenScene"), ("gi", r"^DiffuseIndirectAndAO"), ("refl", r"^LumenReflections|^ReflectionIndirect"), ("rtscene", r"^RayTracing|^BuildRayTracing|^RayTracingScene"), ("transl", r"^Translucency|^FrontLayer"), ("post", r"^PostProcessing"))
def top(rows, rx):      # sum of the outermost rows that match
    s = 0.; skip = None
    for q, d, n, t in rows:
        if skip is not None and d > skip: continue
        skip = None
        if re.search(rx, n): s += t; skip = d
    return s
if __name__ == "__main__":
    if shot:
        for q, d, n, t in P[shot]:
            if t >= lo and d <= dep: print(f"{t:7.2f}  {q}{'  ' * d}{n[:110]}")
    else:
        print(f"{'camera':12s} {'gpu':>6s}", *[f"{k:>10s}" for k, _ in KEYS])
        for s, r in P.items(): print(f"{s:12s} {F.get(s, 0):6.2f}", *[f"{top(r, x):10.2f}" for _, x in KEYS], " ", G.get(s, ""))
