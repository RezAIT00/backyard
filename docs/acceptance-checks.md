Acceptance checks at `1a5aa20`

1. `unreal/tools/game_accept.sh:5` calls `owner_plays.py` before the first scenario. The checkout contains no such file. Running the HOME check with a temporary save directory exited 9 before launching the game. Include the helper, or document how to obtain it before running the suite.

2. `unreal/tools/game_play.sh:6` prints the game process status but returns the status of `echo`. With a stand-in executable, exits 0 and 42 both gave the caller status 0. Save the status before printing and return it to the caller. In `game_accept.sh`, check the wrapper status before the output passes through `tr`.

Both checks ran under Bash with disposable paths. Neither required the game assets. Windows gameplay and the installer were not run.
