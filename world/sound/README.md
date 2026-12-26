# Sound hooks in the game  (GAME makes the hooks, SOUND fills them)

**Steps**: see ../surfaces/README.md. The game plays them at the foot, picks a random one that is not the last, varies pitch +-4 % and level +-2 dB, quieter when slow, louder when running.
**Doors**: `/Game/SOUND/Doors/S_door_KIND_EVENT_NN` with KIND = wood glass shop screen gate metal cupboard drawer, EVENT = `handle` (latch pressed), `open` (creak or whoosh while swinging, about 1 s), `stop` (meets the stop), `close` (falls into the latch), `locked`. Missing ones fall back to KIND wood, then silence.
**Things**: `/Game/SOUND/Things/S_lamp_on_01`, `S_lamp_off_01`, `S_pickup_01`, `S_putdown_01`, `S_sit_01`, `S_standup_01`. **Body**: `/Game/SOUND/Body/S_cloth_walk_NN`, `S_breath_run_NN` (after 20 s of running). **Menu**: `/Game/SOUND/UI/S_ui_move`, `S_ui_ok`, `S_ui_back`.
**Volume**: put every sound into one of these sound classes and the menu sliders work: `/Game/SOUND/Mix/SC_Ambience`, `/Game/SOUND/Mix/SC_Steps`, `/Game/SOUND/Mix/SC_Things` (parent `SC_Master`), plus an empty sound mix `/Game/SOUND/Mix/Mix_Settings`. Give outdoor beds that must get quieter inside the class `SC_Outdoor` (child of SC_Ambience).
**Rooms**: `world/sound/*.json`:
```json
{"zones": [{"id": "home", "box": [[-3.6, -9.3, -0.2], [4.4, -0.1, 2.7]], "reverb": "/Game/SOUND/Mix/RE_livingroom", "wet": 0.35,
            "outdoor": 0.25, "doors": ["DOOR_back", "HOUSE_front"]}]}
```
Inside the box (film metres, several boxes with the same id are fine) the game fades to that reverb effect in 0.6 s and turns `SC_Outdoor` down to `outdoor`. For each open door of the list it comes back up, to 0.75 with one door wide open. The smallest box wins. Outside all boxes: `/Game/SOUND/Mix/RE_outdoor` if it exists.
Everything is found by its path, so an empty folder is no error. The game logs `BYSOUND missing ...` once per name.
