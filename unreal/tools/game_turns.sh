#!/bin/bash
# game_turns.sh A B N    GAME: starts of two finished games by turns (HOME, sound on), so that whatever else runs on the PC hits both alike
cd C:/Backyard/unreal/tools; for i in $(seq 1 $3); do for g in $1 $2; do [ $((SECONDS+42)) -gt 345 ] && exit; echo -n "$g "; SOUND= bash game_starts.sh $g 1 | head -1; done; done
