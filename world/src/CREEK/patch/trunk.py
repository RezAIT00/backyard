"""the detailed lower trunk of a generated tree as a grid, read back from assets/flora/out/NAME.bin. Metres, Z up, generator's UV"""
import numpy as np, json
O = "C:/Backyard/assets/flora/out/"
def join_height(r):
    """where the scanned foot (feet.py, pfeet.py) hands over to the generated trunk of radius r (at 1.4 m, above every join)"""
    return float(np.clip(5. * r, .55, 1.25))
def grid(nm):
    """-> V (rows, n, 3), U (rows, n, 2), tint (rows, n, 3), slot. The last column repeats the first"""
    r = json.load(open(O + nm + ".json"))["meshes"][0]; nv, nt = r["nv"], r["nt"]
    with open(O + nm + ".bin", "rb") as f: f.seek(int(r["off"])); V = np.fromfile(f, "f4", nv * 3).reshape(-1, 3).astype(float) / [100, -100, 100]; T = np.fromfile(f, "i4", nt * 3).reshape(-1, 3); f.seek(nt * 9 * 4, 1); Uc = np.fromfile(f, "f4", nt * 6).reshape(-1, 2); Cc = np.fromfile(f, "f4", nt * 12).reshape(-1, 4)
    n = int(T[0].max()) - 1; k = 1
    while (k + 1) * n <= nv and V[k * n:(k + 1) * n - 1, 2].mean() > V[(k - 1) * n:k * n - 1, 2].mean() and np.linalg.norm(V[k * n] - V[(k + 1) * n - 1]) < 1e-4: k += 1
    U = np.zeros((nv, 2)); C = np.zeros((nv, 4)); U[T.ravel()] = Uc; C[T.ravel()] = Cc; m = k * n; return V[:m].reshape(k, n, 3), (U[:m] * [1, -1] + [0, 1]).reshape(k, n, 2), C[:m, :3].reshape(k, n, 3), r["slots"][0]
if __name__ == "__main__":
    import sys
    for nm in sys.argv[1:]:
        V, U, C, s = grid(nm); c = V[:, :-1].mean(1); r = np.hypot(*(V[:, :-1, :2] - c[:, None, :2]).transpose(2, 0, 1)); print(nm, s, V.shape, "z", c[[0, -1], 2].round(2), "r at 0,.5,1,2,4:", [round(float(np.interp(z, c[:, 2], r.mean(1))), 3) for z in (0, .5, 1, 2, 4)], "u round", (U[0, -1, 0] - U[0, 0, 0]).round(3), "dv/dz", ((U[-1, 0, 1] - U[0, 0, 1]) / (c[-1, 2] - c[0, 2])).round(3), "turn", float(np.sign((V[5, 0, 0] - c[5, 0]) * (V[5, 1, 1] - c[5, 1]) - (V[5, 0, 1] - c[5, 1]) * (V[5, 1, 0] - c[5, 0]))))
