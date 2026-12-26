"""stand_fill.py (Blender): stand_sim.py for all crates and baskets, one after the other in one turn of the queue"""
import sys; H="C:/Backyard/world/src/YARD/mill/stand_sim.py"; s=open(H,encoding="utf8").read(); a=sys.argv[:sys.argv.index("--")+1]; P=sys.argv[len(a):] or ["crate0","crate1","crate2","basketA","basketB"]
for p in P: sys.argv=a+[p]; exec(compile(s,H,"exec"),dict(__name__="fill",__file__=H))
