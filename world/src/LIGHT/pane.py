"""pane.py    the open door's glass in f1757: linear light in the film and in ours, per area"""
import sys; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0]); import json, exrall
J={s["name"]:s for s in json.load(open(R+"world/src/LIGHT/film_dump.json"))["shots"]}; D=R+"checks/LIGHT/dump/"; n="f1757"; ev=J[n]["ev"]
F=exrall.read(R+f"assets/light/filmref/{n}.exr")["ViewLayer.Combined"]; U=exrall.read(D+n+"_SceneColor.exr")["RGB"]/2**ev
A=dict(patio_direct=(150,650,300,790),lawn_sun_direct=(120,420,350,440),lawn_shade_direct=(60,470,200,560),pane_leaves=(475,170,600,270),pane_bush=(475,320,590,390),pane_lawn=(470,430,590,530),pane_patio=(460,680,560,790),wall=(300,5,420,50),door_paint=(440,120,560,140))
for k,(a,b,c,d) in A.items():
    s=(slice(int((b+60)/2),int((d+60)/2)),slice(int((a+760)/2),int((c+760)/2))); f=F[s].reshape(-1,3).mean(0); u=U[s].reshape(-1,3).mean(0); print(f"{k:18s} film {np.round(f,2)}  ours {np.round(u,2)}  ours/film {np.round(u/f,2)}")
