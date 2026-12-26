"""C:/Python314/python.exe work.py [ids]   builds and weathers all houses in 6 processes -> cache/ID.pkl (skipped when neither code nor lot changed)"""
import sys, os, time, pickle, hashlib, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); C = H + "/cache"
def key(l):
    m = hashlib.md5(json.dumps(l, sort_keys=True, default=str).encode()); [m.update(open(f"{H}/{f}.py", "rb").read()) for f in ("mb", "parts", "roofs", "house", "kinds", "weather")]; m.update(open(H + "/../../plan.py", "rb").read()); return m.hexdigest()
def one(id):
    import kinds, lots, weather, traceback
    l = lots.L[id]; f = f"{C}/{id}.pkl"; k = key(l)
    try:
        if os.path.exists(f) and open(f + ".key").read() == k: return id, "same"
        h = kinds.make(l); weather.apply(h); [m.pack() for m in (h.B, h.W, h.R, h.G)]; pickle.dump(h, open(f, "wb"), 5); open(f + ".key", "w").write(k); return id, "built"
    except Exception: return id, "FAIL " + traceback.format_exc(limit=-3)
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor; import lots; os.makedirs(C, exist_ok=True); t = time.time(); ids = [i for i in (sys.argv[1:] or lots.L) if lots.L[i]["kind"] != "playground"]
    with ProcessPoolExecutor(6) as ex: r = list(ex.map(one, ids))
    [print("BY", i, s) for i, s in r if s.startswith("FAIL")]; print("BY houses built", sum(s == "built" for _, s in r), "same", sum(s == "same" for _, s in r), f"{time.time() - t:.0f}s"); sys.exit(any(s.startswith("FAIL") for _, s in r))
