#!/bin/bash
# kos.sh <ad> [views] [clips] [fx] : uretim + goruntu + sayfa.  SKIP=1 uretimi atlar
B="/d/Naruto 3D Game/tools/ext/blender-4.2.9-windows-x64/blender.exe"; cd "$(dirname "$0")"; n=$1; shift
if [ -z "$SKIP" ]; then "$B" -b --python-exit-code 1 --python $n.py $A > ../$n.log 2>&1; r=$?; grep -E "KIT|Error|line |Traceback" ../$n.log | tail -${T:-30}; [ $r -ne 0 ] && exit 1; fi
for w in "$@"; do "$B" -b --python-exit-code 1 --python goster.py -- $n $w $ONLY 2>&1 | grep -E "Error|error|Traceback|line |GOSTER_OK"; python goster.py $n sayfa $w; done
