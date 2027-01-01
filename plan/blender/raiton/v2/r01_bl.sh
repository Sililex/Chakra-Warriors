#!/bin/bash
# Raiton v2 kart 001-010: Blender'ı 4 yuvadan biriyle çalıştır. Kullanım: bash r01_bl.sh <betik.py> [--onizle ...]
cd "/d/Naruto 3D Game"
SLOT=""
while [ -z "$SLOT" ]; do
  for N in 1 2 3 4; do
    if mkdir "_tmp/KILIT_blender_$N" 2>/dev/null; then SLOT=$N; break; fi
  done
  [ -z "$SLOT" ] && sleep 5
done
B="$1"; shift
"tools/ext/blender-4.2.9-windows-x64/blender.exe" -b -t 3 --python "$B" -- "$@" > "_tmp/r01_bl_$(basename "$B" .py).log" 2>&1
rmdir "_tmp/KILIT_blender_$SLOT"
grep -E "CIKTI|ONIZLEME|UCGEN|Error|Traceback|line [0-9]+|Exception" "_tmp/r01_bl_$(basename "$B" .py).log" | head -40
