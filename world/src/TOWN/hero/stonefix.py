"""Light stone (ashlar: bank, town hall, library, post office) and grey granite (gran: steps): 25 Dec 20:20 far too dark in the game (albedo .29 x ambient occlusion .67, the bank stands in the shade where that counts fully). Real limestone .45 to .6.
python stonefix.py [HS_B2 ...]    makes the two softer orm pictures (assets/town/*_orm.jpg: occlusion only a third as strong) and writes the same values into the exports, so that a later import keeps them. Then in Unreal:  ./hero.sh STORE - ../../world/src/TOWN/hero/ue_stone.py HS_B2 HS_B3 HS_B4
The values stand only here; hmats.py reads them for the next bake."""
import json, sys, os
R = "C:/Backyard/"
SOFT = .35
STONE = dict(ashlar=dict(id="white_plaster_02", res="2k", size=1.25, tint=(3.1, 3.25, 3.62)), gran=dict(id="granular_concrete", res="4k", size=.85, tint=(3.0, 3.35, 4.1)))
def orm(k): return R + f"assets/town/{k}_orm.jpg"
if __name__ == "__main__":
    import numpy as np; from PIL import Image
    AR = sys.argv[1:] or ["HS_B2", "HS_B3", "HS_B4"]
    for A in AR:
        f = R + f"unreal/export/{A}.json"; d = json.load(open(f)); t = os.path.getmtime(f)
        for k, v in STONE.items():
            m = d["tile"].get("TOWN_" + k)
            if not m: continue
            if not os.path.exists(orm(k)):
                a = np.asarray(Image.open(m["orm"]).convert("RGB")).copy(); a[..., 0] = 255 - np.round((255. - a[..., 0]) * SOFT).astype(np.uint8); Image.fromarray(a).save(orm(k), quality=95, subsampling=0); print(orm(k), "occlusion mean", (a[..., 0].mean() / 255).round(2))
            m["orm"] = orm(k); m["tint"] = list(v["tint"])
        json.dump(d, open(f + ".new", "w")); os.replace(f + ".new", f); os.utime(f, (t, t)); print(A, "ok")
