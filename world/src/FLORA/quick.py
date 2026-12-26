"""quick.py NAME ...   only these small plants into their own pack quick.json/.bin (same names as in small), for looks and for a short import: ue_flora.py mesh quick:"""
import sys, fl, small, json
o = {}; pk = ([a[5:] for a in sys.argv if a.startswith('pack=')] or ['quick'])[0]      # pack=NAME: never overwrite a pack an import is still reading
for a in [a for a in sys.argv[1:] if '=' not in a]:
    for k, L in small.TAB.items():
        for i, f in enumerate(L):
            n = f"{k}_{chr(97 + i)}" if not k[-1].isdigit() else k
            if n.startswith(a): o[n] = f()
fl.write(pk, o); print({k: (v.nt if not callable(v.nt) else v.nt()) for k, v in o.items()})
