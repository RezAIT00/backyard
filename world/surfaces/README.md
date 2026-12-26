# What the foot stands on: world/surfaces/AREA.json  (owner of the format: GAME)

`{"map": {"asphalt": "asphalt", "TOWN_brickpath": "stone"}}`   piece of a material name (or object name) -> surface. Upper or lower case does not matter, the longest match wins, material before object.
Surfaces: `wood rug tile concrete asphalt grass gravel dirt stone leaves metal planks`.  Extra ones that fall back when no sound exists: `mud`->dirt, `carpet`->rug, `brick`->stone, `water`->mud, `sand`->dirt, `bark`->leaves, `lino`->tile.
Only write a file for names that GAME's list (surfaces/GAME.json) gets wrong. Best is a telling material name: `WORLD_asphalt_old` needs no entry. Anything unknown is `concrete` outdoors and `wood` indoors, and is logged as `BYSTEP unknown material`.
Sounds: `/Game/SOUND/Steps/S_step_SURFACE_walk_NN` and `_run_NN`, NN from 01, any number of them, mono, start of the heel strike within the first 5 ms.
