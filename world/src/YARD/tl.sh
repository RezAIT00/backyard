#!/bin/bash
# tl.sh [spp]: Cycles look at the trunk, sheet in checks/YARD/_a.jpg
cd "$(dirname $0)/../../../unreal/tools"; ./bl.sh - ../../world/src/YARD/trunk_look.py C:/Backyard/checks/YARD/tl ${1:-32} 2>&1 | grep -iE "error|Trace"; cd ../..
python -c "
from PIL import Image
s=Image.new('RGB',(2160,1080))
for i,k in enumerate(('sun60','shade60','hole','foot','far','side')): s.paste(Image.open(f'checks/YARD/tl/{k}.png').convert('RGB').resize((720,540)),(720*(i%3),540*(i//3)))
s.save('checks/YARD/_a.jpg',quality=88)"
