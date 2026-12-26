#!/bin/bash
# next.sh   waits until the import of run_t1 is through (its second time stamp), then: scanned plants with their material, lawn level without the modelled dandelions, pictures t2
cd "$(dirname $0)/../../.."; until [ "$(grep -cE '^[0-9]{2}:[0-9]{2}:[0-9]{2}$' checks/YARD/run_t1.txt)" -ge 2 ]; do sleep 5; done
echo "LAWN+LAWN_SOIL:mesh=0,mats=0 @PLANTS:only=PLANTS_pot_93?,mats=0" > world/src/YARD/late.txt
world/src/YARD/go2.sh s_t2 ms TREES+LITTER "only=LITTER_ms_*"
