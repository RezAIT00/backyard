cd "$(dirname $0)/../../../unreal/tools"; R=../../checks/YARD
MAP=/Game/Maps/Test_HERO_HOME TAIL=14 ./shots.sh ../../world/src/YARD/s_t18a.json > $R/run_t18a.txt 2>&1
A=(); for k in lav climb rose budd pel gera hydr; do A+=("@PLANTS:only=PLANTS_$k*"); done
MAXS=1700 TAIL=60 ./ue.sh ue_yard.py "${A[@]}" mats=0 wait=20 > $R/run_t18i.txt 2>&1
MAP=/Game/Maps/Test_HERO_HOME TAIL=14 ./shots.sh ../../world/src/YARD/s_t18b.json > $R/run_t18b.txt 2>&1
grep -hE "BYSHOT|rror|meshes" $R/run_t18a.txt $R/run_t18i.txt $R/run_t18b.txt | cut -c1-150
