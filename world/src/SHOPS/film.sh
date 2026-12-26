#!/bin/bash
# film.sh AREA shell shots...   renders with the film's light and develops with the film's eye -> checks/SHOPS/f_AREA_name.jpg
cd "$(dirname "$0")/../../../unreal/tools"; A=$1; rm -f ../../checks/SHOPS/f_${A}_*.exr; ./bl.sh ../../world/blend/$A.blend ../../world/src/SHOPS/${F:-film}.py "$@" 2>&1 | grep -E "^BY|Error|error|line |waited" | cut -c1-300; python ../../world/src/SHOPS/develop.py $(ls ../../checks/SHOPS/f_${A}_*.exr); rm -f ../../checks/SHOPS/f_${A}_*.exr
