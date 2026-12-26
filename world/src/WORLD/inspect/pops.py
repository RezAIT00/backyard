"""pops.py FILM.mp4 [OUT.jpg]: where does part of the picture change within ONE frame and stay changed (a late mesh or texture that jumps in, a thing that goes away)? filmcheck finds flashes (there and gone), this finds steps.
Every frame small (640 x 360) in 16 x 9 tiles; the picture before is moved by the motion of the tile (phase correlation), what is left is the change. A step = this change is far above that of the frames around it. About 40 s for a film of 134 s. Test: h4_fwd.mp4 has one at 101.15 s (HOME 103)."""
import cv2, sys, os, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
F = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else F[:-4] + "_pops.jpg"; W, H = 640, 360; TX, TY = 8, 5; tw, th = W // TX, H // TY
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", F, "-vf", f"scale={W}:{H}:flags=area", "-pix_fmt", "gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
fr = []
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H: break
    fr.append(np.frombuffer(b, np.uint8).reshape(H, W))
N = len(fr); win = cv2.createHanningWindow((tw, th), cv2.CV_32F)
def one(i):
    a, b = fr[i - 1].astype(np.float32), fr[i].astype(np.float32); r = np.zeros((TY, TX), np.float32); flow = cv2.calcOpticalFlowFarneback(fr[i - 1][::2, ::2], fr[i][::2, ::2], None, .5, 3, 21, 2, 5, 1.1, 0)
    fl = cv2.resize(flow, (W, H)) * 2; fl = cv2.blur(fl, (61, 61)); gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); m = cv2.remap(a, gx - fl[..., 0], gy - fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    d = np.abs(cv2.blur(b, (5, 5)) - cv2.blur(m, (5, 5))); d[:12] = d[-12:] = 0; d[:, :24] = d[:, -24:] = 0
    return cv2.resize(d, (TX, TY), interpolation=cv2.INTER_AREA)
with ThreadPoolExecutor(8) as ex: D = np.zeros((N, TY, TX), np.float32); D[1:] = np.stack(list(ex.map(one, range(1, N))))
ok = np.ones(N, bool); E = F[:-4] + "/eye.csv"                 # the robot of GAME sometimes kicks the view by some degrees in one frame while it turns: no step of the world
if os.path.exists(E):
    q = np.array([[float(v) for v in l.split(",")] for l in open(E).read().split("\n")[1:] if l]); yw = np.degrees(np.unwrap(np.radians(q[:, 5]))); dy = np.abs(np.diff(yw, prepend=yw[0])); md = np.array([np.median(dy[max(0, i - 4):i + 5]) for i in range(len(dy))]); k = np.nonzero(dy > md + .3)[0]; print(len(k), "kicks of the camera left out")
    for i in k: ok[max(0, i - 1):i + 2] = False
    ok[:len(dy)] &= dy[:N] < 2.5
D[~ok] = 0; S = np.zeros((N, TY, TX), np.float32)
for i in range(4, N - 4): S[i] = D[i] - np.maximum(D[i - 3:i].max(0), D[i + 1:i + 4].max(0)) * 1.25
s = S.max((1, 2)); n = (S > 1).sum((1, 2)); o = np.argsort(-(s * np.sqrt(np.maximum(n, 1)))); got = []
for i in o:
    if s[i] < 1.2 or len(got) >= 12: break
    if all(abs(i - g) > 8 for g in got): got.append(int(i))
print(f"{F}: {N} frames, {len(got)} steps"); rows = []; c = cv2.VideoCapture(F)
for i in got:
    y, x = np.unravel_index(S[i].argmax(), (TY, TX)); print(f"  {i / 60:.2f}s frame {i} tile {x * tw * 3 + tw * 3 // 2},{y * th * 3 + th * 3 // 2} strength {s[i]:.1f} in {n[i]} tiles")
    r = []
    c.set(cv2.CAP_PROP_POS_FRAMES, i - 2); g = [c.read()[1] for _ in range(4)]
    for k in (1, 2): r.append(cv2.resize(g[k], (800, 450), interpolation=cv2.INTER_AREA)); cv2.rectangle(r[-1], (int(x * 100), int(y * 90)), (int(x * 100 + 100), int(y * 90 + 90)), (0, 255, 255), 2); cv2.putText(r[-1], f"{i / 60:.2f}s {i - 2 + k} s{s[i]:.1f} n{n[i]}", (8, 30), 0, .9, (0, 255, 255), 2)
    rows.append(np.hstack(r))
if rows:
    if len(rows) % 2: rows.append(rows[-1] * 0)
    cv2.imwrite(OUT, np.vstack([np.hstack(rows[j:j + 2]) for j in range(0, len(rows), 2)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
