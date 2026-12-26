"""tint_fit.py    how much of the indoor colour adaptation the film has at which exposure (adapt.track over all 1800 frames)"""
import sys; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0])
k=adapt.track(); ti=k["ti"]; l=np.log(ti/(eye.LUMA@ti)); a=(np.log(k["tint"])@l)/(l@l); ev=k["ev"]; print("tint_in",ti)
for f in (1,5,150,200,260,300,330,360,400,450,500,605,820,1000,1240,1440,1470,1490,1500,1515,1530,1560,1600,1700,1757,1800): print(f, "ev %.2f"%ev[f-1], "part %.2f"%a[f-1], "y %.1f"%k["cam"][f-1][1])
