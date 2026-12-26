"""Megascans rocks (FBX + single pictures) -> packed pictures for our prop material: NAME_b.jpg, NAME_orm.png (AO, roughness, 0), NAME_n.png (DirectX: green turned). assets/ms/_made/CREEK/, never into a public place.   WORLD_py ms_pics.py"""
import os, glob, cv2, numpy as np; from concurrent.futures import ThreadPoolExecutor
R = "C:/Backyard/assets/ms/"; O = R + "_made/CREEK/"; os.makedirs(O, exist_ok=True)
N = ("mossy_rocks_tjmudcfda_mid", "nordic_forest_rock_small_xjijbgx_mid", "nordic_forest_cluster_rock_moss_tixkdaafa_mid", "nordic_forest_cluster_rock_small_xjijdiz_mid")
def one(d):
    g = lambda k: cv2.imread(glob.glob(f"{R}{d}/*_{k}.jpg")[0]); k = d.split("_")[-2]; b, a, r, n = g("BaseColor"), g("AO")[..., 0], g("Roughness")[..., 0], g("Normal"); n[..., 1] = 255 - n[..., 1]; cv2.imwrite(f"{O}{k}_b.jpg", b, [cv2.IMWRITE_JPEG_QUALITY, 95]); cv2.imwrite(f"{O}{k}_orm.png", np.stack([0 * a, r, a], 2)); cv2.imwrite(f"{O}{k}_n.png", n); return k, "colour", b[..., ::-1].reshape(-1, 3).mean(0).round().tolist(), "rough", round(float(r.mean())), "ao", round(float(a.mean()))
def ground(d, N=2048):
    """surface scan 4K -> 2K, same three packed pictures"""
    g = lambda k: cv2.resize(cv2.imread(glob.glob(f"{R}{d}/*_{k}.jpg")[0]), (N, N), interpolation=cv2.INTER_AREA); k = d.split("_")[-2]; b, a, r, n = g("BaseColor"), g("AO")[..., 0], g("Roughness")[..., 0], g("Normal"); n[..., 1] = 255 - n[..., 1]; cv2.imwrite(f"{O}{k}_b.jpg", b, [cv2.IMWRITE_JPEG_QUALITY, 95]); cv2.imwrite(f"{O}{k}_orm.png", np.stack([0 * a, r, a], 2)); cv2.imwrite(f"{O}{k}_n.png", n); return k, "colour", b[..., ::-1].reshape(-1, 3).mean(0).round().tolist(), "rough", round(float(r.mean())), "ao", round(float(a.mean()))
if __name__ == "__main__":
    print(*ground("forest_moss_ti2nbdtr_4k"))
    with ThreadPoolExecutor(4) as ex: [print(*q) for q in ex.map(one, N)]
