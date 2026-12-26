"""more.py: wear added to the layout after it was fixed (cracks and joints must stay where they are, FLORA's weeds stand in them). paint.py and hgeo.py call more(D, P) right after reading layout_P.json, so picture and shape agree."""
import numpy as np
def more(D, P):
    r = np.random.default_rng(1225 + (P == "HOME")); L = D["L"]
    for m in ("1", "-1"):
        k = D["kerb"][m]; js = np.array(k["joints"])
        k["tone"] = [float(np.clip(.49 + (t - .49) * 1.9, .15, .85)) for t in k["tone"]]      # stones of one kerb were poured on different days: twice the difference it had
        for i in range(24 if P == "STORE" else 20):                           # knocked off by snow ploughs and tyres: hand-long pieces of the nose, many of them at a joint, where a kerb breaks first
            u = float(r.choice(js) + r.choice((-1, 1)) * r.uniform(.02, .09)) if r.random() < .45 else float(r.uniform(.3, L - .3)); k["chips"].append(dict(u=min(max(u, .2), L - .2), l=float(np.exp(r.uniform(np.log(.03), np.log(.12)))), d=float(r.uniform(.011, .027))))
        for i in range(12 if P == "STORE" else 5): k["scuffs"].append(dict(u=float(r.uniform(.5, L - .5)), l=float(r.uniform(.15, .8)), h=float(r.uniform(.1, .9)), a=float(r.uniform(.5, 1.)), rust=bool(r.random() < .2)))
    return D
