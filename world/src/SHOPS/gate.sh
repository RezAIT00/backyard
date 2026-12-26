#!/bin/bash
# gate.sh   waits for the running build, goes on with export, import, pictures (proof9.json) and inspection only if the shelves are dealt exactly as in the version that was looked at (12776 objects, 8126 hard goods)
cd C:/Backyard
for i in $(seq 1 600); do grep -qE "BY t saved|Error" /tmp/store_build.txt && break; sleep 3; done; sleep 5
grep -E "unmix:|settle:|stood in|far down|nothing under|saved GROCER|Error" /tmp/store_build.txt | cut -c1-700
grep -q "saved GROCER objects 12776 " /tmp/store_build.txt && grep -q "unmix: 8126 hard" /tmp/store_build.txt || { echo "GATE CLOSED: other arrangement or failed build, not imported"; exit 1; }
echo "GATE OPEN $(date +%H:%M)"; P=proof9.json bash world/src/SHOPS/chain.sh go > /tmp/chain2.txt 2>&1; tail -9 /tmp/chain2.txt | cut -c1-300; date +%H:%M
