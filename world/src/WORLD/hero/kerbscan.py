"""kerbscan.py: six Megascans kerbs (assets/ms/modular_curb_*, one glb each) -> kerbscan.npz: what dirt, tyres and rain left on a real kerb, unrolled along the profile (venv python, 20 s).
rows = way along the profile from the gutter over face and nose to the top (as the kerb strip in paint.py), columns = along the street, 186 px/m. Values: brightness against the clean concrete of the same scan (1 = clean, .4 = black)."""
import glob, json, os, struct, sys, numpy as np, cv2
R = "C:/Backyard/"; K = 8192 / 44.
def glb(f):
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; T = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}; N = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
    def acc(i):
        a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); t = T[a["componentType"]]; k = N[a["type"]]; s = v.get("byteStride")
        if s and s != k * np.dtype(t).itemsize: return np.stack([np.frombuffer(B, t, k, o + j * s) for j in range(a["count"])])
        return np.frombuffer(B, t, a["count"] * k, o).reshape(-1, k)
    p = J["meshes"][0]["primitives"][0]; m = J["materials"][p["material"]]["pbrMetallicRoughness"]["baseColorTexture"]["index"]; x = J["textures"][m]; im = J["images"][x["source"] if "source" in x else list(x["extensions"].values())[0]["source"]]; v = J["bufferViews"][im["bufferView"]]; o = v.get("byteOffset", 0)
    return acc(p["attributes"]["POSITION"]) * .01, acc(p["attributes"]["TEXCOORD_0"]), acc(p["indices"]).reshape(-1, 3).astype(int), cv2.imdecode(np.frombuffer(B[o:o + v["byteLength"]], np.uint8), 1)
Q = np.arange(int(.66 * K)) / K + .5 / K                                      # the way along my own kerb: 0-.40 pan, .40-.51 face, .51-.545 nose, .545-.66 top
if __name__ == "__main__":
    from scipy.spatial import cKDTree
    out, show = {}, []; rng = np.random.default_rng(1)
    for f in sorted(glob.glob(R + "assets/ms/modular_curb_*/*.glb")):
        P, U, I, T = glb(f); a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; n = np.cross(b - a, c - a); A = np.linalg.norm(n, axis=1); n /= A[:, None] + 1e-12; ok = (a[:, 1] > -.02) & (n[:, 1] > -.2) & (A > 0); I = I[ok]; A = A[ok]; t = rng.choice(len(I), 2500000, p=A / A.sum()); w = rng.random((len(t), 2)); w = np.where(w.sum(1)[:, None] > 1, 1 - w, w); w = np.c_[1 - w.sum(1), w]
        S = (P[I[t]] * w[:, :, None]).sum(1); V = (U[I[t]] * w[:, :, None]).sum(1); T = cv2.resize(T, (2048, 2048), interpolation=cv2.INTER_AREA).astype(np.float32); L = P[:, 0].max(); W = int(L * K)
        top = np.median(S[(S[:, 2] > .03) & (S[:, 2] < .10), 1]); zf = np.median([S[(np.abs(S[:, 0] - x) < .03) & (np.abs(S[:, 1] - .10) < .02), 2].max() for x in np.arange(.2, L - .2, .2)]); low = np.median(S[(S[:, 2] > zf + .05) & (S[:, 2] < zf + .09), 1])
        z = np.where(Q < .40, zf + .012 + (.40 - Q), np.where(Q < .51, zf, np.where(Q < .545, zf - (Q - .51) * .8, zf - .028 - (Q - .545)))); y = np.where(Q < .40, low, np.where(Q < .51, low + (top - .012 - low) * (Q - .40) / .11, top)); X, Z = np.meshgrid((np.arange(W) + .5) / K, z); Y = np.repeat(y[:, None], W, 1)
        d, j = cKDTree(S).query(np.c_[X.ravel(), Y.ravel(), Z.ravel()], workers=4); uv = V[j] % 1; r = T[np.clip((uv[:, 1] * 2048).astype(int), 0, 2047), np.clip((uv[:, 0] * 2048).astype(int), 0, 2047)].reshape(len(Q), W, 3); lin = ((r / 255) ** 2.2)[:, :, 2]; clean = np.percentile(lin[Q < .30], 75); v = np.clip(lin / clean, 0, 1.4); v = cv2.GaussianBlur(v.astype(np.float32), (0, 0), .6); k = os.path.basename(f)[13:-9]; out[k] = v.astype(np.float16)
        print(k, f"{L:.0f} m top {top:.3f} foot at {zf:.3f} pan {low:.3f} far {np.percentile(d, 99) * 1000:.0f} mm | dirt by way:", " ".join(f"{q0:.2f}:{v[(Q > q0) & (Q < q0 + .05)].mean():.2f}" for q0 in np.arange(0, .65, .05)), flush=True); show += [cv2.resize(r[:, :900].astype(np.uint8), (1800, 246)), cv2.cvtColor((np.clip(cv2.resize(v[:, :900], (1800, 246)), 0, 1.3) / 1.3 * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)]
    np.savez_compressed(os.path.dirname(os.path.abspath(__file__)) + "/kerbscan.npz", **out); cv2.imwrite(R + "checks/WORLD/hero/kerbscan.jpg", np.vstack(show), [1, 90])
