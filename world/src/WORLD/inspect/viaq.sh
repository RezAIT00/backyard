#!/bin/bash
# viaq.sh COMMAND ...   anything of mine that needs more than one core or 1 GB (paint.py, filmcheck.sh) goes through the queue lane chk: it books memory and waits for quiet runs. On 25 Dec 13:55 paint.py and four film checks beside the queue took the last memory: my film and the picture server died
cd "$HOME/demos/backyard-pov/unreal/tools"; exec python q.py chk --max 1200 -- "C:/Program Files/Git/bin/bash.exe" -c "cd '$HOME/demos/backyard-pov/world/src/WORLD' && $*"
