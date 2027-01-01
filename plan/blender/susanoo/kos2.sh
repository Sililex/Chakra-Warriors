#!/bin/bash
cd "/d/Naruto 3D Game"; s=$1; shift
tools/ext/blender-4.2.9-windows-x64/blender.exe -t 8 -b --python-exit-code 1 --python plan/blender/susanoo/$s -- "$@" 2>&1 | grep -v "Saved:\|Time:\|^Fra\|^$\|Blender quit\|Blender 4\|INFO\|^Fri\|glTF"
