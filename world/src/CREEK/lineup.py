"""what a Poly Haven model really consists of: islands, sizes, triangles.  bl.sh - lineup.py ID.."""
import bpy, sys, numpy as np, glob
R="C:/Backyard/assets/ph/"
for id in sys.argv[sys.argv.index("--")+1:]:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    with bpy.data.libraries.load(glob.glob(f"{R}{id}/*.blend")[0]) as (a,b): b.objects=a.objects
    for o in b.objects:
        if o and o.type=="MESH": print("LU",id,o.name,"dim",[round(x,2) for x in o.dimensions],"tris",sum(len(p.vertices)-2 for p in o.data.polygons),[m.name for m in o.data.materials])
