# Small things to do: world/interact/AREA.json  (owner of the format: GAME)

Read by the game at start. Film metres, film axes. Moving parts need `o["solo"] = 1`, as in doors/README.md.
```json
{"things": [
 {"id": "LIVING_armchair", "type": "sit", "eye": [-1.757, -4.178, 1.11], "yaw": 98, "pitch": -5, "stand": [-1.70, -3.60]},
 {"id": "LIVING_lamp",  "type": "lamp", "at": [-3.1, -4.9, 1.2], "parts": ["LIVING_lampshade"], "lights": [{"pos": [-3.1, -4.9, 1.2], "lumens": 450, "kelvin": 2700, "radius": 0.03}], "on": false},
 {"id": "SHOPS_book7",  "type": "look", "parts": ["SHOPS_book7"], "text": "A field guide to ponds, 1968", "hold": 0.40},
 {"id": "TOWN_plaque",  "type": "read", "at": [140, -230, -3.2], "text": "The oak was planted in 1887."}
]}
```
- **sit**: `eye` = where the eyes are when seated (seat height + about 0.74 m), `yaw` = the direction you look, degrees counter clockwise from film +X (so 90 = out into the back yard), `stand` = the free floor spot where you get up. Optional `at` = the point you aim at to get the prompt (default 0.6 m under the eye). Good for benches, chairs, the bus stop, steps. Two or three seats on one long bench are fine.
- **lamp**: `at` = what you aim at (switch or lamp). `lights` are made by the game, so do not place your own light for it. Optional `"cone": 70` (degrees) makes a spot shining along `"dir": [0,0,-1]`. `"shadow": true` only for one or two important ones. If the shade or bulb material has a scalar parameter `glow`, it is set to 0 or 1.
- **look**: picks the object up, turns it with the mouse, puts it back. Under 0.5 m, closed all around (people see the back). `hold` = metres from the eye. `at` optional. `text` optional, one quiet line.
- **read**: no movement, only a line of text. Keep it short and dry. No brand names, no real people.
Optional for all: `"prompt"`, `"reach"` (metres, default 1.8), `"sound"` (a /Game/SOUND asset).
