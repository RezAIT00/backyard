#!/bin/bash
# game_film.sh FOLDER OUT.mp4 FROM TO [run|walk] [more arguments]    GAME: a film (1080p) of a finished game on its own walk between two metres. Start: python q.py quiet --soft --max 300 -- "C:/Program Files/Git/bin/bash.exe" game_film.sh Home C:/.../x.mp4 125 160
export MSYS2_ARG_CONV_EXCL='*'; X=C:/Backyard/build/$1/Windows/Backyard/Binaries/Win64/Backyard-Win64-Shipping.exe; O=$2; A=$3; B=$4; S=${5:-walk}; shift 5 2>/dev/null || shift $#; rm -f "$O"; mkdir -p "$(dirname "$O")"
bash C:/Backyard/unreal/tools/game_map.sh Film $START
timeout ${LONG:-350} "$X" -ByWalk -ByPath=map -BySpeed=$S -ByFrom=$A -ByTo=$B "-ByVideo=$O" "-ByFfmpeg=$(which ffmpeg | sed -E 's#^/([a-z])/#\1:/#')" "-ByOut=${O%.mp4}" -saveddirsuffix=Film -RenderOffscreen -windowed -ForceRes -nosound -unattended -ResX=1920 -ResY=1080 "$@" > /dev/null 2>&1; echo "exit $? $(ls -la "$O" | cut -c20-)"
