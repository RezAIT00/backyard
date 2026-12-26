"""full size van of the early nineties, once a plumber's: from 2856dd (its ambulance parts dropped)"""
from carkit import *
WH0 = [(sx * .835, y) for sx in (-1, 1) for y in (-1.976, 1.535)]
def make(text=None, dz=None):
    PT = GC.parts(ROOT + "/assets/other/objaverse/2856dd3c61f940909dced9a5c0379484.glb", 5.35, 90, ("Lightbar", "Numberplate", "adge", "Pushbar", "Roofrack", "Sidestep", "Splitter", "Engine", "Wheel_", "Gearknob", "Transfer", "Trunkdoor_doorcard")); R = .355; WH = WH0
    cream = np.array([.60, .585, .53]); s = Car(61, WH, R, cream, dust=1., mud=.85, rust=.45, arch=.395, wave=.003, xside=.8); im = tex("car_van_0"); r = s.r
    s.dz = np.zeros(4) if dz is None else dz
    s.dents = [((-.97, .30, .74), (1, 0, 0), ((0, 1, 0), (0, 0, 1)), (.16, .045), .008, 1.), ((-.62, 2.60, .50), (0, -1, 0), ((1, 0, 0), (0, 0, 1)), (.09, .05), .010, 1.)]
    def ghost(p):                                                                    # a scrape along the sliding door
        y, z = p[..., 1], p[..., 2]; d = z - .74 - .03 * (y - .3); on = (p[..., 0] < -.8) * ss(.02, .05, y); a = fbm(np.stack([y * 2.2, d * 190, y * 0], -1).reshape(-1, 3), 3, 77).reshape(y.shape); e = .46 + .22 * fbm(np.stack([d * 160, 0 * d, 0 * d], -1).reshape(-1, 3), 2, 78).reshape(y.shape); b = fbm(np.stack([y * 60, d * 90, y * 0], -1).reshape(-1, 3), 3, 79).reshape(y.shape); k = on * ss(e + .03, e, y) * ss(.042, .030, np.abs(d)) * ss(.54, .60, a); deep = on * ss(e, e - .05, y) * ss(.006, .002, np.abs(d + .006) + .006 * (b - .5)); return np.maximum(k, deep), deep * ss(.46, .54, b) * .92
    s.chips.append(ghost); s.fine = [((-1.1, 0., .69), (-.8, .72, .79), .0034)]
    for name, mat, P, N, UV, I in PT:
        p, n, u = P[I], N[I], UV[I]
        if mat == "Body":
            if name.startswith("Detaling"):
                for c in comps(p):
                    a = np.ptp(p[c].reshape(-1, 3), axis=0); s.solid(p[c], n[c], u[c], "carpaint", s.PAINT * .92, .02, dirt=.6)
                continue
            s.paint(p, n, u, panel=0. if name.startswith("Body") else .0034)
        elif "GLASS_CLEAN" in mat:
            k = np.ones(len(p), bool); [k.__setitem__(c, False) for c in comps(p) if np.ptp(p[c].reshape(-1, 3), axis=0).max() < .3 and np.abs(p[c][..., 0]).mean() > 1.]; s.glass(p[k], n[k], u[k], "Front" in name)      # one loose pane beside the mirror: gone
        elif "HEADLIGHTS" in mat:
            for c in comps(p): s.lampat(p[c], n[c], "head" if "Headl" in name else "amber" if "Turnsignals" in name else "red" if "Stop" in name else "amber" if "Turnsignal" in name else "clear", ring="iron")
        elif mat == "Material_31": p, n, u = GC.tess(p, n, u, .09, 0.); s.m.quads(p, "carseat", (.42, .44, .50) if "Seats" in name else (.30, .30, .32), n, u)
        else:
            if name.startswith("Bottom"):                                            # its upper side is the ribbed roof
                k = (p[..., 2].mean(1) > 1.60) & (n[..., 2].mean(1) > .2); s.paint(p[k], n[k], u[k], flange=0); p, n, u = p[~k], n[~k], u[~k]
            if "Door_Fl" in name: keep = np.ones(len(p), bool); [keep.__setitem__(c, False) for c in comps(p) if (lambda q: q[:, 1].mean() < -1.72 and q[:, 2].mean() > 1.15 and np.ptp(q[:, 1]) < .3 and np.ptp(q[:, 0]) > .05 and q[:, 2].min() > 1.19)(p[c].reshape(-1, 3))]; p, n, u = p[keep], n[keep], u[keep]
            if name.startswith("Door"):                                              # the rubber strip belongs to the inner sheets: proud of the door; the sheets themselves a little further in
                m_ = p.mean(1); k = (np.abs(m_[:, 0]) > .950) & (m_[:, 2] > .440) & (m_[:, 2] < .506) & (np.ptp(p[..., 2], axis=1) < .07); q = p[k] + np.sign(m_[k][:, 0])[:, None, None] * np.array([.0045, 0, 0]); s.solid(q, n[k], u[k], "carrubber", (.55, .55, .55), .04); p, n, u = p[~k], n[~k], u[~k]; p = p.copy()
                for c in comps(p):
                    if np.ptp(p[c].reshape(-1, 3), axis=0)[1:].max() > .5: p[c] -= np.sign(p[c][..., :1].mean()) * np.array([.008, 0, 0])
            if "Bodytrim" in name or "Windows_trim" in name: s.solid(p + (np.sign(p[..., :1]) * np.array([.0045, 0, 0]) if "Bodytrim" in name else 0), n, u, "carrubber", (.55, .55, .55), .04); continue
            cu = u.mean(1); b = look(im["base"], cu)[:, :3].mean(1); o = look(im["orm"], cu); chrome = (o[:, 2] > .6) & (o[:, 1] < .5) & (b > .45) & (not any(k in name for k in ("Suspension", "exhaust")))
            if chrome.any() and name.startswith("Door"):                             # lock cylinders sit on the door
                p = p.copy(); ic = np.nonzero(chrome)[0]
                for c in comps(p[chrome]):
                    if np.ptp(p[ic[c]].reshape(-1, 3), axis=0).max() < .05: p[ic[c], :, 0] -= np.sign(p[ic[c]][..., 0].mean()) * .0044
            if chrome.any(): s.solid(p[chrome], n[chrome], u[chrome], "carchrome", (.86, .85, .83), .03)
            if (~chrome).any(): s.solid(p[~chrome], n[~chrome], u[~chrome], "under", (.95, .95, .95), .07, uv="own")
    s.ends(); s.axle(); [s.wheel(i, W=.215, rim=.192, style="cap", steer=(.10 if wy < 0 else 0), paint=(.055, .055, .055)) for i, (wx, wy) in enumerate(WH)]
    zw = s.ws[:, 2].min(); s.wiper(-.10, -.66, zw + .045, (-.16, zw + .01)); s.wiper(.62, .06, zw + .045, (.56, zw + .01)); s.plate(text, 2.6825, .335, 1, 0, "4KD 7302", "HARROW VALLEY", (.05, .10, .08), (.60, .60, .55))
    s.plate(text, -2.690, .30, 0, .06, "4KD 7302", "HARROW VALLEY", (.05, .10, .08), (.60, .60, .55)); s.leaves(16); s.tuck(); return s
