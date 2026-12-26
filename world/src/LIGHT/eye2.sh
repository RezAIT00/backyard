cd C:/Backyard/unreal/tools; ./ue.sh ue_light.py eye > ../../checks/LIGHT/eye.out 2>&1; cat ../../checks/LIGHT/eye.out
cd ../..; python - <<'P'
import json; W="C:/Backyard/world/src/LIGHT/"; d=json.load(open(W+"film_dump.json")); J={s["name"]:s for s in d["shots"]}; o=[dict(J[n],settle=300 if i==0 else 150) for i,n in enumerate(("w2","f1240","f0330","f0471","f0820","f0605"))]; json.dump(dict(d,out=d["out"].replace("dump","eye2"),shots=o),open(W+"eye2.json","w"),indent=1)
P
world/src/LIGHT/dump1.sh eye2 Test_HERO_HOME 960 540 > checks/LIGHT/eye2.out 2>&1; tail -n 1 checks/LIGHT/eye2.out; python world/src/LIGHT/eyediff.py checks/LIGHT/eye2 f1240 f0330 f0471 f0605
