#!/bin/bash
# game_sound.sh FOLDER OUT.wav walk|keys [cues.json] [more arguments]    GAME: a finished game WITH sound (no -nosound), what comes out of its mix as a wav. walk: the whole way of the place (START=HOME|STORE, SPEED=walk|run). keys: pressed keys. This PC has no active output (26 Dec 01:05), the engine then mixes for a silent device: same mix, nothing to hear. Start: python q.py quiet --soft --max 360 -- "C:/Program Files/Git/bin/bash.exe" game_sound.sh Both C:/.../x.wav walk
export MSYS2_ARG_CONV_EXCL='*'; R=C:/Backyard; X=$R/build/$1/Windows/Backyard/Binaries/Win64/Backyard-Win64-Shipping.exe; O=$2; M=$3; shift 3; rm -f "$O"; mkdir -p "${O%.wav}"
rm -rf "$LOCALAPPDATA/Backyard/Saved_Robot"; bash $R/unreal/tools/game_map.sh Robot $START
if [ $M = keys ]; then A="-ByPlay=$1"; shift; else A="-ByWalk -ByPath=map -BySpeed=${SPEED:-walk}"; fi
timeout ${LONG:-300} "$X" $A "-ByWav=$O" "-ByOut=${O%.wav}" -saveddirsuffix=Robot -RenderOffscreen -windowed -ForceRes -unattended -ResX=1920 -ResY=1080 "$@" > /dev/null 2>&1; echo "exit $? $(ls -la "$O" 2>/dev/null | cut -c20-)"
