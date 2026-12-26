"""hear.py WAV WALKFOLDER MAPJSON OUT.png    GAME: what comes out of the finished game: loudness of every stretch of the walk (by the names of the way), and a picture of the spectrum with doors and stretches"""
import sys, csv, json, math, numpy as np, soundfile as sf
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.signal import stft
w, d, mj, out = sys.argv[1:5]; x, sr = sf.read(w); x = x if x.ndim > 1 else x[:, None]; m = x.mean(1); J = json.load(open(mj)); P = np.array(J["loop"])[:, :2]; way = J["way"]
r = [(float(a["dt"]), float(a["x"]), float(a["y"]), float(a.get("step") or 0)) for a in csv.DictReader(open(d + "/eye.csv"))]; t = np.cumsum([a[0] for a in r]); xy = np.array([a[1:3] for a in r]); k = 0; idx = []
for p in xy:      # nearest point of the way, forwards only
    s = P[k:k + 12]; k = k + int(np.argmin(((s - p) ** 2).sum(1))) if len(s) else k; idx.append(k)
name = [way[min(i, len(way) - 1)] for i in idx]; db = lambda v: 20 * math.log10(max(v, 1e-9)); T = len(m) / sr
print(f"{w}: {T:.1f} s, {sr} Hz, {x.shape[1]} channels; walk {t[-1]:.1f} s; whole RMS {db(np.sqrt((x**2).mean())):.1f} dB, peak {db(np.abs(x).max()):.1f} dB, clipped samples {(np.abs(x) > .999).sum()}, exact zeros {100 * (np.abs(x).max(1) == 0).mean():.2f} %, left/right the same: {np.allclose(x[:, 0], x[:, -1])}")
seg = []; a = 0
for i in range(1, len(name) + 1):
    if i == len(name) or name[i] != name[a]: seg.append((name[a], t[a], t[i - 1])); a = i
seg = [s for s in seg if s[2] - s[1] > 1.5]; f, tt, Z = stft(m, sr, nperseg=4096, noverlap=2048); S = np.abs(Z) ** 2
for n, a, b in seg:
    y = x[int(a * sr):int(b * sr)]
    if len(y) < sr: continue
    q = S[:, (tt >= a) & (tt < b)].mean(1); band = lambda lo, hi: 10 * math.log10(q[(f >= lo) & (f < hi)].sum() + 1e-15); fr = np.sqrt((y[:len(y) // 2400 * 2400].mean(1).reshape(-1, 2400) ** 2).mean(1)); 
    print(f"  {a:6.1f} to {b:6.1f} s {n:28s} RMS {db(np.sqrt((y**2).mean())):6.1f} dB, quiet tenth {db(np.quantile(fr, .1)):6.1f}, peak {db(np.abs(y).max()):6.1f}, zeros {(np.abs(y).max(1) == 0).sum()}; bands 60-250 {band(60, 250):.0f}, 250-2k {band(250, 2000):.0f}, 2-10k {band(2000, 10000):.0f} dB")
F, A = plt.subplots(2, 1, figsize=(18, 8), sharex=True, gridspec_kw=dict(height_ratios=[3, 1])); A[0].pcolormesh(tt, f, 10 * np.log10(S + 1e-12), vmin=-110, vmax=-35, cmap="magma", shading="auto", rasterized=True); A[0].set_yscale("symlog", linthresh=200); A[0].set_ylim(40, 16000); A[0].set_ylabel("Hz"); A[1].plot(np.arange(0, len(m), 240) / sr, [np.abs(m[i:i + 240]).max() for i in range(0, len(m), 240)], lw=.5, color="#335"); A[1].set_xlabel("seconds"); A[1].set_ylabel("level")
for n, a, b in seg: A[0].axvline(a, color="w", lw=.8); A[0].text(a + .3, 11000, n, color="w", fontsize=8, rotation=0); A[1].axvline(a, color="#c33", lw=.8)
F.tight_layout(); F.savefig(out, dpi=95)
