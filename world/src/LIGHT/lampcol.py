"""bl.sh - lampcol.py   the colour Blender gives a lamp of T kelvin, for ue_area.lamps()"""
import bpy, json
d=bpy.data.lights.new("x","AREA"); d.use_temperature=True; r={}
for t in (1800,2000,2200,2400,2700,3000,3500,4000,4500,5000,5600,6000,6500,7500,9000): d.temperature=t; bpy.context.view_layer.update(); r[t]=[round(x,4) for x in d.temperature_color]; print("BY",t,r[t])
