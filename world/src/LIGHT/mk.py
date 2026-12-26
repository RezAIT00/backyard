import json
R="C:/Backyard/"; j=json.load(open(R+"world/src/LIGHT/film_all.json")); s={x["name"]:x for x in j["shots"]}
def out(n,names,settle=240): json.dump(dict(out=R+"checks/LIGHT/"+n,settle=settle,measure=20,shots=[dict(s[names[0]],name="w0"),dict(s[names[-1]],name="w1")]+[s[k] for k in names]),open(R+f"world/src/LIGHT/{n}.json","w"),indent=0)
for v in ("film_in","film_in_b","film_in_c","film_in_d"): out(v,["f0330","f1500","f1757"])
