"""the ground skin: 0.2 m grid over plan.creek_band, cut into 19 m pieces (under 20000 triangles, so that the collision keeps full detail), one master material, four names so that footsteps know what they are on"""
import numpy as np, ck, uemat, cground as g, plan, os, hashlib
STEP = .2
def grid():
    key = hashlib.md5((open(g.__file__).read() + open(plan.__file__, encoding="utf-8").read() + str(STEP)).encode()).hexdigest()[:10]; f = f"{ck.R}/checks/CREEK/ground_{key}.npz"
    if os.path.exists(f): return dict(np.load(f))
    x0, y0, x1, y1 = -300, -404, -30, 192; X, Y = np.meshgrid(np.arange(x0, x1, 1.), np.arange(y0, y1, 1.), indexing="ij"); B = plan.creek_band(X.ravel(), Y.ravel()).reshape(X.shape); k = round(1 / STEP); c = np.pad(B > -2, 1); m = c[1:-1, 1:-1] | c[2:, 1:-1] | c[1:-1, 2:]; nx, ny = X.shape[0] * k + 1, X.shape[1] * k + 1; M = np.zeros((nx, ny), bool); M[:-1, :-1] = np.repeat(np.repeat(m, k, 0), k, 1); I, J = np.nonzero(M); x, y = x0 + I * STEP, y0 + J * STEP; b = plan.creek_band(x, y); s = b > -.45; I, J, x, y, b = I[s], J[s], x[s], y[s], b[s]
    q = g.parts(x, y); h = g.gz(x, y, q); w = g.weights(x, y, h, q); z = h + g.rim(b, x, y); o = dict(I=I, J=J, x=x, y=y, z=z, w=np.stack(w, 1).astype(np.float32), n=np.array([nx, ny])); [os.remove(f"{ck.R}/checks/CREEK/{p}") for p in os.listdir(ck.R + "/checks/CREEK") if p.startswith("ground_")]; np.savez(f, **o); return o
def build():
    q = grid(); nx, ny = q["n"]; I, J = q["I"], q["J"]; H = np.full((nx, ny), np.nan, np.float32); H[I, J] = q["z"]; id_ = np.full((nx, ny), -1, np.int32); id_[I, J] = np.arange(len(I)); a, b, c, d = id_[:-1, :-1], id_[1:, :-1], id_[1:, 1:], id_[:-1, 1:]; ok = (a >= 0) & (b >= 0) & (c >= 0) & (d >= 0); F = np.stack([a[ok], b[ok], c[ok], d[ok]], 1); ci, cj = np.nonzero(ok)
    Hf = np.where(np.isnan(H), 0, H); nn = np.isnan(H); gx, gy = np.zeros_like(Hf), np.zeros_like(Hf); gx[1:-1] = (Hf[2:] - Hf[:-2]) / (2 * STEP); gy[:, 1:-1] = (Hf[:, 2:] - Hf[:, :-2]) / (2 * STEP); gx[1:-1][nn[2:] | nn[:-2]] = 0; gy[:, 1:-1][nn[:, 2:] | nn[:, :-2]] = 0; N = np.stack([-gx[I, J], -gy[I, J], np.ones(len(I))], 1); N /= np.linalg.norm(N, axis=1, keepdims=True)
    V = np.stack([q["x"], q["y"], q["z"]], 1); w = q["w"]; mats = []
    for n in ("CREEK_leaves_floor", "CREEK_dirt_path", "CREEK_mud_bank", "CREEK_gravel_bed"): mats.append(ck.own(uemat.tile(n, "forest_leaves_03", size=1.7), "M_CreekGround"))
    fw = w[F].mean(1); surf = np.argmax(np.stack([1 - fw[:, :3].max(1), fw[:, 0], fw[:, 1], fw[:, 2]], 1), 1); chunk = (ci // 96) * 1000 + cj // 96; tris = 0
    for k in np.unique(chunk):
        f = F[chunk == k]; u, inv = np.unique(f, return_inverse=True); sl = surf[chunk == k]; use, mi = np.unique(sl, return_inverse=True); me = ck.mesh(f"CREEK_ground_{k}", V[u], inv.reshape(-1, 4), uv=np.stack([w[u, 3], w[u, 4]], 1), col=w[u, :3], mats=[mats[i] for i in use], mi=mi, nrm=N[u]); ck.obj(me.name, me, solo=1); tris += len(f) * 2
    print("BY ground tris", tris, "pieces", len(np.unique(chunk)), flush=True)
