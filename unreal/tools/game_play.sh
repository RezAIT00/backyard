#!/bin/bash
# game_play.sh FOLDER cues.json [w h] [more arguments]    GAME: a finished game with pressed keys and pictures (cues like walk.sh keys). A Shipping build writes no log: only the pictures tell. Start: python q.py ue --max 400 -- "C:/Program Files/Git/bin/bash.exe" game_play.sh Home C:/.../cues.json 1280 720
export MSYS2_ARG_CONV_EXCL='*'; R=C:/Backyard; B=$1; J=$2; W=${3:-1280}; H=${4:-720}; shift 4 2>/dev/null || shift $#
[ -n "$KEEP" ] || rm -rf "$LOCALAPPDATA/Backyard/Saved_Robot"      # like somebody who starts for the first time. KEEP=1: with the settings of the run before (25 Dec: starts were counted at Light because a test of the settings page had been there)
bash C:/Backyard/unreal/tools/game_map.sh Robot $START
timeout 380 "$R/build/$B/Windows/Backyard.exe" -ByPlay=$J -saveddirsuffix=Robot -RenderOffscreen -windowed -ForceRes -nosound -unattended -ResX=$W -ResY=$H "$@" > /dev/null 2>&1; echo "exit $?"
