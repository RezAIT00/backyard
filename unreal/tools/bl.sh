#!/bin/bash
# bl.sh file.blend|- script.py [args]    runs Blender 5.2.1 without a window ("-" = empty start), through the machine queue. MAXS=seconds to allow longer than 1200
export MSYS2_ARG_CONV_EXCL='*'; B=$(cygpath -m "/c/Users/you/AppData/Local/Programs/Blender/blender-5.2.1-windows-x64/blender.exe"); T=$(cygpath -am "$(dirname "$0")"); f=$1; s=$(cygpath -am "$2"); shift 2; [ "$f" = "-" ] && F=() || F=("$(cygpath -am "$f")")
python "$T/q.py" blender --max ${MAXS:-1200} -- "$B" -b -Y --factory-startup "${F[@]}" --python-exit-code 1 --python "$s" -- "$@" 2>&1 | grep --line-buffered -vE "HIPEW|^Info: Baking|^$|Blender quit|^Fra:|\| Sample "
