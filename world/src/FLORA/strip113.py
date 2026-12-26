"""strip113.py [write]     STORE 113: bare strip beside the bank corner. Shows the outline, fills it with the lawn that stands beside it (FL_TOWN only)"""
import sys, glob, os, re, json, numpy as np, cv2; sys.path[:0] = ["C:/Backyard/world/src/FLORA", "C:/Backyard/world"]; import foot
BX = (115.6, 121.6, -276.2, -272.0); K = 160      # window in film metres, picture pixels per metre
q = np.load(f"{foot.OUT}/ground_STORE.npz"); x0, y0, st = float(q["x0"]) - .0125, float(q["y0"]) - .0125, float(q["st"]); Z, N = q["z"], q["n"]; nm = [str(n) for n in q["names"]]
i0, i1, j0, j1 = int((BX[0] - x0) / st), int((BX[1] - x0) / st), int((BX[2] - y0) / st), int((BX[3] - y0) / st); z, n = Z[j0:j1, i0:i1], N[j0:j1, i0:i1]
def layers():
    for f in sorted(glob.glob(foot.OUT + "/plant/FL_*/*.inst")):
        lv = os.path.basename(os.path.dirname(f)); m = os.path.basename(f)[:-5]
        if lv not in ("FL_TOWN", "FL_HERO_STORE", "FL_JOINT") or m[0] == "K": continue      # what the STORE map loads
        X = foot.inst(f); k = (X[:, 0, 3] > BX[0]) & (X[:, 0, 3] < BX[1]) & (X[:, 1, 3] > BX[2]) & (X[:, 1, 3] < BX[3]) if len(X) else []
        if np.any(k): yield lv, m, X[k]
AN = np.radians(6.3); T_ = np.array([np.cos(AN), np.sin(AN)]); N_ = np.array([-T_[1], T_[0]])      # along the pavement, away from it
def cover(L):
    c = np.zeros(n.shape, np.uint8)
    for m, M in L:
        a = foot.SIZE(m); w, d = (a, a) if a else (.40, .22); cv2.fillConvexPoly(c, np.round([((M[:2, :2] @ v + M[:2, 3]) - [x0 + i0 * st, y0 + j0 * st]) / st for v in np.array([[-w, -d], [w, -d], [w, d], [-w, d]]) / 2]).astype(np.int32), 1)
    return c
def fill():
    have = [(m, M) for lv, m, X in layers() if m[0] == "G" for M in X]; soil = np.isin(n, [k for k, s in enumerate(nm) if s.startswith("WORLD_ground")]); c = cover(have); yy, xx = np.mgrid[j0:j1, i0:i1]; X, Y = x0 + (xx + .5) * st, y0 + (yy + .5) * st; box = (X > 116.95) & (X < 119.45) & (Y < -272.95)
    bare = soil & (c == 0) & box; print("bare before %.2f m2, x %.2f..%.2f y %.2f..%.2f" % (bare.sum() * st * st, X[bare].min(), X[bare].max(), Y[bare].min(), Y[bare].max()))
    e = [(x, Y[:, k][soil[:, k]].min()) for k, x in enumerate(X[0]) if 117. < x < 119.4]; e = np.array(e); f = np.polyfit(e[:, 0], e[:, 1], 1); print("edge of the pavement: slope %.1f deg" % np.degrees(np.arctan(f[0]))); O = np.array([117., np.polyval(f, 117.)]); r = np.random.default_rng(113); new = []
    def g(p): j, i = int((p[1] - y0) / st), int((p[0] - x0) / st); return float(np.nanmedian(Z[j - 4:j + 5, i - 4:i + 5]))
    def put(m, p, t, s): M = np.eye(4); M[:2, :2] = [[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]; M[:3, :3] *= s; M[:3, 3] = (*p, g(p) - .004); new.append((m, M))
    for v in (.135, .385, .60):
        for u in np.arange(-.10, 2.6, .25):
            p = O + T_ * (u + .125) + N_ * v; q_ = cover([("G_mown_q0", np.block([[np.c_[T_, N_], np.zeros((2, 1)), p[:, None]], [np.zeros((2, 2)), np.eye(2)]]))]) > 0
            if not (soil | ~q_).all() and (q_ & ~soil).sum() > 6: continue      # never on the pavement or the bank
            if (q_ & bare & (cover(new) == 0)).sum() < (.28 if v < .5 else .08) * q_.sum(): continue
            put(f"G_mown_q{r.integers(0, 2)}", p, AN + r.integers(0, 4) * np.pi / 2, 1.03)
    for k, u in enumerate(np.arange(.16, 2.4, .40)): put(f"G_rim_{'abc'[k % 3]}", O + T_ * u + N_ * .13, AN + r.uniform(-.05, .05), 1.)      # the short lawn edge; its front (-y) looks at the pavement
    ref = [(m, M) for m in ("G_rim_a", "G_rim_b", "G_rim_c", "G_rimw_a", "G_rimw_b", "G_rimw_c") for M in foot.inst(f"{foot.OUT}/plant/FL_WFIELD/{m}.inst") if os.path.exists(f"{foot.OUT}/plant/FL_WFIELD/{m}.inst") and 116.9 < M[0, 3] < 119.4 and -274 < M[1, 3] < -273.2] if os.path.exists(f"{foot.OUT}/plant/FL_WFIELD/G_rim_a.inst") else []
    for m, M in ref: print("  rim of FL_WFIELD here", m, M[:3, 3].round(2), "turn %.0f" % np.degrees(np.arctan2(M[1, 0], M[0, 0])), "from the edge %.2f" % ((M[:2, 3] - O) @ N_), "scale %.2f" % np.linalg.norm(M[:3, 0]))
    for lv, m, X_ in layers():
        for M in X_:
            if m.startswith("G_rim"): print("  rim of", lv, m, M[:3, 3].round(2), "turn %.0f" % np.degrees(np.arctan2(M[1, 0], M[0, 0])), "from the edge %.2f" % ((M[:2, 3] - O) @ N_), "over ground %.3f" % (M[2, 3] - g(M[:2, 3])))
            elif m.startswith("G_mown_q") and M[1, 3] < -272.9: print("  square", m, M[:3, 3].round(2), "over ground %.3f" % (M[2, 3] - g(M[:2, 3])), "scale %.2f" % np.linalg.norm(M[:3, 0]))
    left = bare & (cover(new) == 0); print("new", len(new), "bare after %.3f m2" % (left.sum() * st * st), "squares over pavement or wall: %d cells" % ((cover(new) > 0) & ~soil).sum()); [print("  left", round(float(X[left].min()), 2), round(float(X[left].max()), 2), round(float(Y[left].min()), 2), round(float(Y[left].max()), 2)) for _ in [0] if left.any()]; return new, left
if __name__ == "__main__":
    for u in np.unique(n): k = n == u; print(nm[u] if u >= 0 else "-", int(k.sum()), "z %.3f..%.3f" % (np.nanmin(z[k]), np.nanmax(z[k])))
    P = lambda x, y: (int((x - BX[0]) * K), int((BX[3] - y) * K)); W, H = int((BX[1] - BX[0]) * K), int((BX[3] - BX[2]) * K); rng = np.random.default_rng(1); col = {u: rng.integers(90, 230, 3) for u in np.unique(n)}
    G = np.zeros(n.shape + (3,), np.uint8)
    for u in col: G[n == u] = (40, 60, 90) if u >= 0 and re.search("ground|LAWN|verge", nm[u]) else col[u]
    G = cv2.resize(G[::-1], (W, H), interpolation=cv2.INTER_NEAREST); c = {}
    for lv, m, X in layers():
        a = foot.SIZE(m) if m[0] == "G" else 0; c[lv, m] = len(X)
        for M in X:
            if m[0] == "G":
                w, d = (a, a) if a else (.40, .22); pts = np.array([P(*(M[:2, :2] @ v + M[:2, 3])) for v in np.array([[-w, -d], [w, -d], [w, d], [-w, d]]) / 2]); cv2.polylines(G, [pts], 1, (60, 230, 60) if a else (0, 200, 255), 1)
            else: cv2.circle(G, P(*M[:2, 3]), 5, (255, 80, 255), -1)
    for x in np.arange(np.ceil(BX[0]), BX[1]): cv2.putText(G, f"{x:.0f}", (P(x, 0)[0], 12), 0, .45, (255, 255, 255), 1); cv2.line(G, (P(x, 0)[0], 0), (P(x, 0)[0], 6), (255, 255, 255), 1)
    for y in np.arange(np.ceil(BX[2]), BX[3]): cv2.putText(G, f"{y:.0f}", (0, P(0, y)[1]), 0, .45, (255, 255, 255), 1)
    new, left = fill()
    for m, M in new: a = foot.SIZE(m); w, d = (a, a) if a else (.40, .22); cv2.polylines(G, [np.array([P(*(M[:2, :2] @ v + M[:2, 3])) for v in np.array([[-w, -d], [w, -d], [w, d], [-w, d]]) / 2])], 1, (255, 255, 255), 2)
    G[cv2.resize(left[::-1].astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0] = (60, 60, 255)
    cv2.imwrite("C:/Backyard/checks/FLORA/strip113.png", G)

    if "write" in sys.argv:
        D = f"{foot.OUT}/plant/FL_TOWN"; F = np.diag([1., -1, 1, 1]); J = json.load(open(D + "/plants.json")); w = dict(np.load(D + "/raw.npz")); by = {}; [by.setdefault(m, []).append(M) for m, M in new]
        for m, L in by.items():
            L = np.array(L); f = f"{D}/{m}.inst"; old = foot.inst(f); X = F @ L @ F; X[:, :3, 3] *= 100; open(f, "ab").write(X.astype("f4").tobytes()); e = [p for p in J["plants"] if p["mesh"] == m][0]; assert e["n"] == len(old); e["n"] = len(foot.inst(f)); w["m_" + m] = np.concatenate([w["m_" + m], L]) if "m_" + m in w else L; print("written", m, len(old), "->", e["n"])
        json.dump(J, open(D + "/plants.json", "w")); np.savez(D + "/raw.npz", **w)
