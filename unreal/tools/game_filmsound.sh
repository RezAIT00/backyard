#!/bin/bash
# game_filmsound.sh FOLDER OUT.mp4 PATH.json|map HOME|STORE [more]    GAME: film of a FINISHED game with its own sound, picture and sound from ONE run, 1080p60, walking (W= H= other sizes). -DeterministicAudio: the engine computes exactly one picture's length of sound per picture, so a slow recording can not shift anything. Leaves OUT_v.mp4 (picture), OUT.wav (sound as mixed), OUT/ (walk.txt, eye.csv). film_mux.py puts them together
# start: python q.py ue --max 1300 -- "C:/Program Files/Git/bin/bash.exe" game_filmsound.sh Both C:/.../home.mp4 C:/.../home_rev.json HOME
export MSYS2_ARG_CONV_EXCL='*'; R=C:/Backyard; T=$R/unreal/tools; X=$R/build/$1/Windows/Backyard/Binaries/Win64/Backyard-Win64-Shipping.exe; O=$2; P=$3; M=$4; shift 4; B=${O%.mp4}; mkdir -p "$B"; rm -f "$O" "${B}_v.mp4" "$B.wav"
[ "$P" = map ] || [ -s "$P" ] || { echo "no way file $P"; exit 1; }
python -P $T/owner_plays.py || exit 9
rm -rf "$LOCALAPPDATA/Backyard/Saved_Film"; bash $T/game_map.sh Film $M
# a sound that plays for the very first time is loaded from disk while the picture goes on: the first step on every ground and every door latch came 110 to 135 ms late (26 Dec, match.py), all later ones 5 to 25. So the film waits for the disk. Only here, the game stays as it is
printf '[ConsoleVariables]\nau.streamcaching.ForceBlockForLoad=1\nau.streamcache.BlockOnChunkLoadCompletion=1\n[SystemSettings]\nau.streamcaching.ForceBlockForLoad=1\nau.streamcache.BlockOnChunkLoadCompletion=1\n' >> "$LOCALAPPDATA/Backyard/Saved_Film/Config/Windows/Engine.ini"
timeout ${LONG:-1200} "$X" -ByWalk "-ByPath=$P" -BySpeed=walk "-ByVideo=${B}_v.mp4" "-ByWav=$B.wav" -DeterministicAudio "-ByFfmpeg=$(which ffmpeg | sed -E 's#^/([a-z])/#\1:/#')" "-ByOut=$B" -saveddirsuffix=Film -RenderOffscreen -windowed -ForceRes -unattended -ResX=${W:-1920} -ResY=${H:-1080} "$@" > /dev/null 2>&1 & S=$!
sleep 3; I=$(tasklist /FI "IMAGENAME eq Backyard-Win64-Shipping.exe" /FO CSV /NH | tr -d '"' | cut -d, -f2 | head -1); [ -n "$I" ] && { python -P $T/owner_plays.py watch $I & }
wait $S; echo "exit $?"; ls -la "${B}_v.mp4" "$B.wav" 2>/dev/null | cut -c24-; grep -E "SUMM|DOOR" "$B/walk.txt"; [ -d "$LOCALAPPDATA/Backyard/Saved_Film/Crashes" ] && echo "CRASH FOLDER THERE"
