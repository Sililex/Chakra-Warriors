#!/bin/bash
# kullanım: kos.sh betik.py [değişkenler]
cd "/d/Naruto 3D Game"; s=$1; shift
tools/ext/blender-4.2.9-windows-x64/blender.exe -b --python plan/blender/susanoo/$s -- "$@" 2>&1 | grep -v "Saved:\|Time:\|^Fra\|^$\|Blender quit\|Blender 4\|INFO"
