"""compact.py AREA: my scripts write changed meshes at the end of export/AREA.bin and leave the old ones as dead space. This writes the file new with only the living ones, checks every mesh byte for byte, then swaps. Not while an import of the area runs (it checks for a running ue_yard/ue_area first)."""
import json,os,sys,subprocess; A=sys.argv[1]; E="C:/Backyard/unreal/export/"; J=json.load(open(E+A+".json")); st=os.stat(E+A+".json").st_mtime_ns; S=lambda m:m["nv"]*12+m["nt"]*(12+36+24*m.get("nuv",1)+48+4)
def busy(): 
    o=subprocess.run(["powershell","-NoProfile","-Command","Get-CimInstance Win32_Process -Filter \"Name like 'UnrealEditor-Cmd%'\" | % CommandLine"],capture_output=True,text=True).stdout; return [l for l in o.splitlines() if A in l]
M=[m for m in J["meshes"] if "off" in m]; b0=os.path.getsize(E+A+".bin"); assert all(m["off"]+S(m)<=b0 for m in M); o=0; new={}
off=sorted((m["off"],S(m)) for m in M); assert all(a+s<=b for (a,s),(b,_) in zip(off,off[1:]) if a!=b),"blocks overlap: a mesh is longer than thought"
with open(E+A+".bin","rb") as f, open(E+A+".bin.new","wb") as g:
    for m in M:
        if m["off"] in new: continue
        f.seek(m["off"]); g.write(f.read(S(m))); new[m["off"]]=o; o+=S(m)
with open(E+A+".bin","rb") as f, open(E+A+".bin.new","rb") as g:
    for m in M: f.seek(m["off"]); g.seek(new[m["off"]]); assert f.read(S(m))==g.read(S(m)),m["name"]
for m in M: m["off"]=new[m["off"]]
json.dump(J,open(E+A+".json.new","w"))
if busy() or os.stat(E+A+".json").st_mtime_ns!=st: os.remove(E+A+".bin.new"); os.remove(E+A+".json.new"); sys.exit("an import runs or the list changed: nothing swapped")
os.replace(E+A+".bin.new",E+A+".bin"); os.replace(E+A+".json.new",E+A+".json"); print(A,round(b0/2**30,2),"->",round(o/2**30,2),"GB",len(M),"meshes")
