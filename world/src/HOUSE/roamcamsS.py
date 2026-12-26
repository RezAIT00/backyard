"""roamcamsS.py    stills from the odd spots of the store map that the robot reached off the path -> roamS1.json, roamS2.json (MAP=/Game/Maps/Test_HERO_STORE shots.sh)"""
import json, math, sys; R = "C:/Backyard"; O = []
def c(n, x, y, yaw, pitch=-3, hf=78, g=-5.2): a, b = math.radians(yaw), math.radians(pitch); O.append(dict(name=n, pos=[x, y, g + 1.68], fwd=[math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)], up=[0, 0, 1], hfov=hf))      # no "ev": the eye of the game decides, as when walking
# inside the grocer: behind the counter, the ends of the aisles, the rooms at the back and at the left
c("s_counter_e", 124.6, -292.2, 190); c("s_counter_w", 122.6, -292.4, -80); c("s_left_front", 113.6, -293.2, -80); c("s_left_mid", 113.8, -297.0, 100); c("s_left_back", 114.9, -298.3, -90); c("s_window", 115.8, -292.7, 95, -4)
c("s_back_room_w", 113.9, -301.3, 5); c("s_back_room_e", 116.8, -301.0, 180); c("s_back_s", 116.7, -301.9, 85); c("s_back_wall", 119.0, -300.1, -85); c("s_far_e", 124.4, -300.2, 95); c("s_far_e2", 124.2, -299.4, 185); c("s_aisle_e", 123.9, -294.0, -85); c("s_ceiling", 118.6, -297, -85, 45); c("s_door_out", 118.4, -293.6, 95, -3)
# outside: alcoves, the ends, the car park, the line one can not pass
c("o_alcove_w", 108.0, -293.2, -90, 0); c("o_alcove_e", 131.9, -290.5, -90, 0); c("o_alcove_n", 111.3, -274.0, 90, 0); c("o_n_book", 99.8, -274.7, 90, 0); c("o_n_mid", 107.2, -274.4, 80, 3)
c("o_w_n", 98.6, -280, 180, -1); c("o_w_s", 98.6, -289, 180, -1); c("o_w_sw", 98.4, -292.6, -135, -1); c("o_w_shop", 101.5, -292.4, -60, 3); c("o_e_n", 140.6, -274.5, 0, -1); c("o_e_s", 140.0, -286.5, 0, -1); c("o_e_se", 139.8, -288.4, -60, 0); c("o_e_nw", 139.0, -272.0, 90, 2)
c("o_lot_mid", 134.0, -288.0, -90, 0); c("o_lot_s", 127.5, -289.9, -60, 3); c("o_n_line", 125, -273.6, 85, 2); c("o_n_line_e", 133, -272.7, 85, 2); c("o_street_w", 104, -284, 185, 0); c("o_street_e", 131, -281.5, 5, 0)
for k in (0, 1): json.dump(dict(out=R + "/checks/HOUSE/roamS/look", settle=150, measure=10, shots=O[k * 17:(k + 1) * 17]), open(R + f"/world/src/HOUSE/roamS{k + 1}.json", "w"), indent=1)
print(len(O), "stills")
