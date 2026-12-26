"""writes world/doors/HOUSE.json: every door of the house. Film metres. python doors.py"""
import json, os
R = os.path.expanduser("~/demos/backyard-pov").replace("\\", "/")
D = [dict(id="HOUSE_back", hinge=[.4575, -.1665, .03], open=98, start=0, kind="wood", parts=["DOOR_leaf_all", "DOOR_glass_in", "DOOR_glass_out", "DOOR_dirt_in", "DOOR_dirt_out", "DOOR_latch_all"],
          handles=[dict(parts=["DOOR_lever_in_all", "DOOR_lever_out_all"], pivot=[-.385, -.14, .96], axis=[0, 1, 0], turn=38)])]
p = R + "/world/src/HALL/doors.json"
if os.path.exists(p): D += json.load(open(p))
json.dump(dict(doors=D), open(R + "/world/doors/HOUSE.json", "w"), indent=1); print(len(D), "doors")
