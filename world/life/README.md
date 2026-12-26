# Animals that notice the player

`world/life/AREA.json`, metres, film axes, yaw in degrees counted from +X towards +Y (90 = looks along +Y). Both lists are optional.

    {"flee":[{"parts":["CREEK_heron"],"at":[x,y,z],"yaw":120,"near":11,"path":[[x,y,z],..],"speed":6,"hide":true,"back":240,"sound":"/Game/SOUND/..."}],
     "birds":[{"id":"YARD_finch_a","mesh":"/Game/LIFE/Meshes/LIFE_finch",
               "fly":{"body":"/Game/LIFE/Meshes/LIFE_finch_fly","arm_L":"..","arm_R":"..","hand_L":"..","hand_R":"..","shoulder":[.02,.01,.01],"wrist":[.05,0,0]},
               "flap":[18,50],"perches":[[x,y,z,yaw,hop radius],..],"speed":8,"flee":3.2,"fleeRun":6,"stay":[8,40],"sound":""}]}

- flee: when the player is nearer than `near`, the parts move along `path` from `at`, turn into its direction (`yaw` = heading of the model at home), and are hidden at the end. Back home after `back` seconds, once the player is far enough away. Material number `fly` goes 0 to 1. Parts must be `solo`.
- birds: the game places the meshes itself, do not put them in the level. Models look along film +Y, origin = middle of the body, feet 3.6 cm below. `shoulder` = joint of the RIGHT wing from the body origin, `wrist` = from the shoulder; the left side is mirrored. Perch yaw as above, hop radius 0 = stays on the spot (wire, branch).
