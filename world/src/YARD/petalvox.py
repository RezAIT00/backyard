"""petalvox.py: plants with loose petals get the Nanite shape "voxel". With "area" the thinning joins thousands of small petals into big flat sheets (purple sheets in the lavender, FLORA 25 Dec). Not for the hydrangea: its petals are big enough for "area", and as voxels its heads fray like fur from 4 m on (seen 25 Dec 18:25). Sets a wish in PLANTS.json, any number of times."""
import json,os; E=os.path.dirname(os.path.abspath(__file__))+"/../../../unreal/export/"; J=json.load(open(E+"PLANTS.json")); n=[]
for m in J["meshes"]:
    if m.get("shape")=="voxel": del m["shape"]
    if m["name"].startswith("PLANTS_miscH_"): m["shape"]=0
    if any(m["name"].startswith("PLANTS_"+k) for k in ("lav","climb","rose","budd","pel","gera")): m["shape"]="voxel"; n.append((m["name"],m["nt"]))
t=E+"PLANTS.json.tmp"; json.dump(J,open(t,"w")); os.replace(t,E+"PLANTS.json"); print(len(n),n)
