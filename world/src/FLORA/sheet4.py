"""sheet4.py     photo, ours, photo: checks/FLORA/cmp_hedge.jpg cmp_azalea.jpg cmp_weeds.jpg cmp_tubs.jpg. Ours = game pictures as they are, only cut. Photos: checks/FLORA/photos (licences in links.md)"""
import glob, os
from PIL import Image
R = "C:/Backyard/checks/FLORA/"; H = 540
def ph(n, box=None): i = Image.open(glob.glob(R + f"photos/{n}.*")[0]).convert("RGB"); return cut(i, box)
def cut(i, b): W, h = i.size; return i.crop([int(q * s) for q, s in zip(b, (W, h, W, h))]) if b else i
def ue(n, box=None):
    f = R + f"ue/{n}.png"; return cut(Image.open(f).convert("RGB"), box) if os.path.exists(f) else None
def fit(i, w): r = w / H; W, h = i.size; i = i.crop((int((W - h * r) / 2), 0, int((W + h * r) / 2), h)) if W / h > r else i.crop((0, int((h - W / r) / 2), W, int((h + W / r) / 2))); return i.resize((w, H), Image.LANCZOS)
def sheet(name, rows, w=(700, 960, 700)):
    rows = [r for r in rows if r[1] is not None]
    if not rows: print(name, "no game picture yet"); return
    S = Image.new("RGB", (sum(w) + 12, len(rows) * (H + 6) - 6), (0, 0, 0))
    for j, r in enumerate(rows):
        x = 0
        for i, q in zip(r, w): S.paste(fit(i, q), (x, j * (H + 6))); x += q + 6
    S.save(R + f"cmp_{name}.jpg", quality=92); print(name, S.size)
sheet("hedge", [(ph("c_hedge_2"), ue("a8/hsun_street") or ue("a7/hsun_street") or ue("a5/hedge_end"), ph("c_hedge_1", (.42, .38, 1, .85))), (ph("i_privet_11"), ue("a8/hsun_near") or ue("a7/hsun_near") or ue("a5/hedge_face"), ph("i_privet_15"))])
sheet("azalea", [(ph("s_azalea_4"), ue("h99/aza_drive", (.30, .55, .68, .93)) or ue("a5/aza_one"), ph("s_azalea_1")), (ph("s_azaleaclose_0"), ue("h99/aza_white", (.33, .50, .75, .92)) or ue("a5/aza_close"), ph("s_azaleaclose_1"))])
W = lambda n: next((q for q in (ue(f"weed3_STORE/{n}"), ue(f"weed2_STORE/{n}"), ue(f"a6/{n}"), ue(f"weed_STORE/{n}")) if q), None)
sheet("weeds", [(ph("i_spurge_9"), W("spurge_c") or W("spurge_1"), ph("i_spurge_21")), (ph("i_poa_9"), W("poa_1"), ph("i_poa_22")), (ph("i_knotweed_11"), W("joint_1"), ph("i_dandelion_14")), (ph("i_plantain_13"), ue("weed4_STORE/plantain_c") or ue("weed3_STORE/plantain_a", (.22, .42, .78, .98)) or W("plantain_0"), ph("i_plantain_15"))])
sheet("tubs", [(ph("s_ger_1"), ue("a5/tub_a"), ph("c_tub_2")), (ph("c_hydtub_1"), ue("weed3_STORE/tub_b") or ue("a5/tub_b"), ph("c_hydtub_2"))])
