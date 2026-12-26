# t19.sh stills|walk|run   the garden as the owner sees it: 42 close views, and a film of the walk (walk_round.json) at walking and at running pace. Into checks/YARD/t19
cd "$(dirname $0)/../../../unreal/tools"; R=C:/Backyard/checks/YARD; export MAP=/Game/Maps/Test_HERO_HOME
case $1 in
 stills) TAIL=60 ./shots.sh $R/s_t19.json > $R/run_t19.txt 2>&1; grep -c BYSHOT $R/run_t19.txt;;
 walk|run) SPEED=$1 WALKPATH=../../world/src/YARD/walk_round.json OUT=$R/t19/v_$1 ./walk.sh video $R/t19/$1.mp4 > $R/run_t19_$1.txt 2>&1; ls -la $R/t19/$1.mp4; tail -2 $R/run_t19_$1.txt;;
esac; date +%T
