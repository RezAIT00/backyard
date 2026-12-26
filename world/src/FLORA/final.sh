#!/bin/bash
# final.sh   ours from Unreal in the middle, a real photograph on each side -> checks/FLORA/final_*.jpg
cd ~/demos/backyard-pov/checks/FLORA; P=photos; S=../STREET/photos; W=../WORLD/photos; H=ue/h1; M="python ../../world/src/FLORA/mont.py"
$M final_1_trees.jpg 3 720 $P/r_up1.jpg $H/under_maple.png $P/r_up2.jpg  $P/r_10a.jpg $H/maple10.png $P/r_10b.jpg  $P/oaktrunk_06.jpg $H/bark1.png $P/tree_02.jpg  $S/h_ranch_lawn.jpg $H/maple60.png $P/r_up1.jpg
$M final_2_garden.jpg 3 720 $P/r_lawn1.jpg $H/lawn_flat.png $P/r_lawn3.jpg  $P/c_hedge_2.jpg $H/hedge1.png $P/c_hedge_1.jpg  $S/h_blue_cape.jpg $H/bed.png $S/h_yellow_cape.jpg  $S/h_white_cape.jpg $H/s5tree.png $S/h_yellow_cape.jpg
$M final_3_street.jpg 3 720 $S/h_mercer_grey.jpg ../hero/HOME/street_w.png $S/h_mercer_cape_road.jpg  $S/h_mercer_drive.jpg ../hero/HOME/front.png $S/h_blue_cape.jpg  $P/r_lawn4.jpg ../hero/HOME/feet.png $P/r_lawn2.jpg
$M final_4_store.jpg 3 720 $W/st_main2.jpg ../hero/STORE/street_e.png $W/walk_main.jpg  $P/c_pit_1.jpg ue/pit/st_pit.png $P/c_grate_2.jpg  $P/r_up1.jpg ue/pit/st_up.png $P/r_up2.jpg
cat ../hero/HOME/report.txt $H/report.txt ../hero/STORE/report.txt ue/pit/report.txt | sed 's/frame.*quiet quarter/quiet/; s/eye.*//'
