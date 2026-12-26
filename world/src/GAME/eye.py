"""Is the head smooth? Reads OUT/eye.csv of a walk (walk.sh check) and says how it moves, next to the film's camera.   python world/src/GAME/eye.py checks/GAME/kit/eye.csv [from_s to_s]"""
import sys, csv, json, numpy as np
A = np.array([[float(v) for v in r] for r in list(csv.reader(open(sys.argv[1])))[1:]]); a, b = (int(float(x) * 60) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (0, len(A)); A = A[a:b]; dt = A[:, 0]; P = A[:, 1:4]; ok = dt > 0
def say(n, P, R, f):
    v = np.diff(P, axis=0) * f; sp = np.hypot(v[:, 0], v[:, 1]); ac = np.diff(v, axis=0) * f; jerk = np.diff(ac, axis=0) * f; go = sp[:-2] > .4 * max(sp.max(), .1); z = P[:, 2] - np.convolve(np.pad(P[:, 2], int(f / 2), "edge"), np.ones(2 * int(f / 2) + 1) / (2 * int(f / 2) + 1), "valid")
    F = np.abs(np.fft.rfft(z * np.hanning(len(z)))); fr = np.fft.rfftfreq(len(z), 1 / f); k = (fr > 1) & (fr < 5)
    print(f"{n:8s} speed {np.median(sp[:-2][go]):.2f} m/s  up/down {100 * (np.percentile(z, 97) - np.percentile(z, 3)):.1f} cm at {fr[k][F[k].argmax()]:.2f} steps/s  vertical accel rms {ac[:len(go), 2][go].std():.2f} max {np.abs(ac[:, 2]).max():.1f} m/s2  jerk 99% {np.percentile(np.abs(jerk[:, 2]), 99):.0f}  pitch {np.ptp(R[:, 0]):.1f} roll rms {R[:, 2].std():.2f} deg"); return ac
ac = say("game", P, A[:, 4:7], 60.); w = np.argsort(-np.abs(ac[:, 2]))[:6]
for i in w: print(f"   frame {i + a} ({(i + a) / 60:.2f} s) at {P[i].round(2)} accel {ac[i, 2]:+.1f} air {int(A[i, 9])} ground {A[i, 7]:.2f}->{A[min(i + 2, len(A) - 1), 7]:.2f}")
J = json.load(open("C:/Backyard/source-repo/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core/camera.json")); D = np.array(J["data"], float); G = np.array(J["angles"], float)
for n, f0, f1 in (("film out", 205, 255), ("film back", 1300, 1470)): say(n, D[f0:f1, :3], np.stack([G[f0:f1, 1], G[f0:f1, 0], G[f0:f1, 2]], 1), 30.)
