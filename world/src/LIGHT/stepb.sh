#!/bin/bash
# stepb.sh    waits until nobody counts starts of the finished game (GAME asked for the card alone), then takes the 35 pictures of stepb.json with one game of its own. LIGHT
cd C:/Backyard/unreal/tools; q=0
for i in $(seq 1 120); do if powershell -NoProfile -c "if(Get-CimInstance Win32_Process | ?{\$_.Name -like 'Backyard*' -or (\$_.Name -eq 'bash.exe' -and \$_.CommandLine -match 'game_(hang|starts|walk|play)')}){exit 1}else{exit 0}"; then q=$((q+1)); else q=0; fi; [ $q -ge 6 ] && break; sleep 10; done
[ $q -lt 6 ] && { echo "card never free"; exit 1; }
OWN=1 MAP=/Game/Maps/Test_HERO_STORE MAXS=420 TAIL=3 ./shots.sh ../../world/src/LIGHT/stepb.json 2560 1440; python ../../world/src/LIGHT/stepb.py
