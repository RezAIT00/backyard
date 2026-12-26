#!/bin/bash
# game_map.sh SUFFIX [HOME|STORE]    GAME: the next start of a finished game with -saveddirsuffix=SUFFIX begins in this map (the game deletes the file when it ends, so call it before every start)
[ -z "$2" ] && exit; D="$LOCALAPPDATA/Backyard/Saved_$1/Config/Windows"; mkdir -p "$D"; printf '[/Script/EngineSettings.GameMapsSettings]\nGameDefaultMap=/Game/Maps/Test_HERO_%s.Test_HERO_%s\n' $2 $2 > "$D/Engine.ini"
