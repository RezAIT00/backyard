# Doors: world/doors/AREA.json  (owner of the format: GAME)

The game reads every `world/doors/*.json` at start. Film metres and film axes (Blender numbers, no conversion). You only build the door CLOSED in Blender, as its own objects, and describe it here. No Unreal work needed.
```json
{"doors": [
 {"id": "DOOR_back",                        unique name, also used by sound zones
  "hinge": [0.4575, -0.1665, 0.03],         a point on the hinge line, at the bottom of the leaf
  "open": 98,                               degrees it swings, sign as Blender's rotation z (+ = counter clockwise seen from above)
  "parts": ["DOOR_leaf", "DOOR_leafglass"], objects that turn with the leaf: Blender object names, modelled in the closed position
  "handles": [{"parts": ["DOOR_lever"], "pivot": [-0.385, -0.19, 0.96], "axis": [0, 1, 0], "turn": 40}],   optional. turn = degrees about axis while pressing
  "kind": "wood"}                           sound and feel: wood | glass | shop | screen | gate | metal | cupboard | drawer
]}
```
Optional keys: `"both": true` swings away from the player either way. `"weight": 1.0` (0.5 cupboard, 2 heavy shop door). `"start": 0` degrees at the beginning. `"autoclose": 4` seconds, for shop doors with a closer. `"slide": [0.8, 0, 0]` moves instead of turns (drawers, sliding doors; leave out open). `"pair": "OTHER_ID"` both leaves of a double door go together. `"locked": true` handle rattles, stays shut. `"needs": "CAFE"` stays locked as long as the level of that name (the room behind it) is not part of the map. `"iflocked": ["TOWN_door_cafe_closed"]` objects that are seen only while the door is locked (a CLOSED sign), `"ifopen"` objects that are seen only while it is NOT locked (OPEN); name them in `parts` too if they hang on the leaf. `"walk": false` a big cupboard door that nobody walks through (the test and the walking robot then leave it alone). `"prompt": "Open"` other words. `"bell": "/Game/SOUND/Doors/S_bell_01"` rings once per opening. `"reach": 1.7` metres.

Rules
- **Every moving object needs the custom property `o["solo"] = 1`** in Blender (all objects that share its mesh too). Otherwise copies are merged into instances and the game cannot move one alone.
- Hinge line = the real pin of the hinge, or the leaf cuts into the frame. Leave 3 mm gaps at the sides, 8 mm at the floor.
- Clear width at least 0.80 m for anything you walk through, 0.86 is better. The player is 0.48 m wide and 1.76 m tall. No sill higher than 0.15 m without a step.
- Frame, hinges fixed to the frame, strike plate: NOT in parts.
- The leaf never pushes the player: it waits when it touches someone. So leave the swing free of furniture.
- Check: `-ByWalk` (see board/notes/GAME.md) opens every door it meets and logs `BYDOOR` lines, also for parts it cannot find.

## What the game does by itself (25 Dec)

- A leaf that swings towards the person: he walks back to the nearest free spot half a metre clear of the whole swing, and the leaf slows down when it comes near him. Needs room: if furniture stands right behind the opener, the leaf waits instead.
- A gap in the floor under a door (many frames stand in a slot, 5 to 45 cm of nothing) is closed for the feet, unseen, at the height of the floor beside it. The log says `BYDOOR name: closed a gap of N cm`. Better still: let the threshold itself have collision.
