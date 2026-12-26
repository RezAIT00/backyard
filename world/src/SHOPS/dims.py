"""prints the size of models: bl.sh - ../../world/src/SHOPS/dims.py KEY..."""
import sys; sys.path.insert(0, r"C:/Backyard/world/src/SHOPS"); import bring
a = [x for x in sys.argv[sys.argv.index("--") + 1:] if x != "--"]; o = []
for k in a:
    try: d = bring.dims(bring.get(k)); o.append(f"{k} {d[0]:.2f}x{d[1]:.2f}x{d[2]:.2f}")
    except Exception as e: o.append(f"{k} FAIL {repr(e)[:60]}")
print("BY " + " | ".join(o))
