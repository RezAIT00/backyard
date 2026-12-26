"""The run-time eye (ByEye in C++) in Python, fed with the film's own brightness track, against the exposure the film really used.  python eye_live.py"""
import json, math, numpy as np
C = "C:/Backyard/source-repo/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core/"; L = json.load(open(C + "luminance.json")); K = np.array(json.load(open(C + "camera.json"))["data"], float); E = json.load(open("C:/Backyard/world/src/LIGHT/film/eye.json")); la = np.array(L["logavg"], float); F = json.load(open(C + "../post/lum_fix.json")); la = la * 2 ** -np.interp(np.arange(1, len(la) + 1), F["frame"], F["off"]); ref = np.array(E["ev"], float)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
UP = ((0, 0), (.27, .065), (.47, .19), (.8, .43), (1.13, .59), (1.63, .60), (2.13, .58), (2.63, .52), (3.13, .45), (3.63, .39), (4.13, .32), (5.13, .23), (6.13, .16), (7.13, .12), (9, .09), (12, 0))
FLOOR = math.log2(.09)
class Eye:
    """x = log2 of the centre-weighted log average, w = 0 under open sky .. 1 in a room"""
    def __init__(s, x, w): s.pin = max(x, FLOOR) if w > .5 else math.log2(.10); s.pout = x if w < .5 else math.log2(1.6); s.age = 9.; s.f = s.s = s.pin * w + s.pout * (1 - w); s.mem = 0.; s.w0 = w; s.t = 99.; s.ev = s.set(x)
    @staticmethod
    def set(x): return math.log2(.20 / 1.5) - .9 * (x - math.log2(1.5))
    def step(s, x, w, dt):
        s.age += dt                                                     # how well he knows this room: a new one is learned quickly, then slowly
        if w > .85: s.pin += (x - s.pin) * (1 - math.exp(-dt / min(12., 1.5 + s.age)))
        elif w < .15: s.pout += (x - s.pout) * (1 - math.exp(-dt / 12.)); s.age = 0 if s.age > 0 and w < .02 else s.age
        p = max(s.pin, FLOOR) * w + max(s.pout, FLOOR) * (1 - w); d = x - p; d = .46 * d if d < 0 else d - .5 * math.tanh(d / .9)      # a glance
        s.mem += (d - s.mem) * (1 - math.exp(-dt / 6)); u = p + d - .7 * math.tanh(.5 * (d - s.mem) / .7)
        for k, up, dn in (("f", .22, .45), ("s", 1.5, 1.7)):
            c = getattr(s, k); e = u - c; g = .3 + .7 * ss(.6, 2, abs(e)); setattr(s, k, c + e * (1 - math.exp(-dt * g / (up if e > 0 else dn))))
        want = s.set(u); lag = s.set(.45 * s.f + .55 * s.s) - want
        if lag < 0: lag = -1.15 * math.tanh(-lag / 1.15)
        if w > .5 and s.w0 <= .5 and lag < -.2: s.t = 0.
        s.w0 = w; s.t += dt; s.ev = want + min(lag + float(np.interp(s.t, *zip(*UP))) if lag < 0 else lag, max(lag, .16 if s.t < 12 else 0)); return s.ev
if __name__ == "__main__":
    y = K[:, 1]; w = np.array([1 - ss(-.5, 1.1, v) for v in y]); x = np.log2(np.maximum(la, 1e-4)); e = Eye(x[0], w[0]); o = []
    for i in range(len(x)): o.append(e.step(x[i], w[i], 1 / 30))
    o = np.array(o); d = o - ref; print("rms %.2f  max %.2f at frame %d  mean %.2f" % (np.sqrt((d ** 2).mean()), abs(d).max(), abs(d).argmax() + 1, d.mean()))
    for t in (0, 5, 10, 11, 12, 13, 14, 15, 16, 18, 22, 27, 34, 42, 47, 49, 50, 50.5, 51, 51.5, 52, 53, 54, 56, 59): i = int(t * 30); print("%5.1f y %5.2f w %.2f  lum %.3f  film %.2f  live %.2f" % (t, y[i], w[i], la[i], ref[i], o[i]))
