#!/bin/bash
# all Poly Haven (CC0) things CREEK uses
cd "$HOME/demos/backyard-pov/unreal/tools"
M="rock_moss_set_01 rock_moss_set_02 namaqualand_boulder_04 namaqualand_boulder_05 namaqualand_boulder_06 boulder_01 rock_07 rock_09 dead_tree_trunk dead_tree_trunk_02 dry_branches_medium_01 tree_stump_01 tree_stump_02 root_cluster_01 root_cluster_02 single_root pine_roots bark_debris_01 namaqualand_stones_01 wooden_picnic_table stone_fire_pit moss_01 fern_02 wooden_bucket_01 rock_face_02"
T="forest_leaves_03 rock_ground_02 brown_mud_03 ganges_river_pebbles forrest_ground_01 forest_ground_06 mossy_rock mossy_stone_wall bark_brown_02 bark_willow medieval_blocks_05 rough_wood weathered_planks wood_planks_grey moss_wood"
printf "%s\n" $M | xargs -P 5 -I{} python ph.py model {} 2k
printf "%s\n" $T | xargs -P 5 -I{} python ph.py texture {} 2k
echo ALLDONE
