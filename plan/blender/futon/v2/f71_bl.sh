#!/bin/bash
# Fūton v2 kart 071-078: Blender betiğini 4 yuvadan biriyle çalıştırır (bash f71_bl.sh <betik.py> [--onizle])
cd "/d/Naruto 3D Game"
while true; do
  for N in 1 2 3 4; do
    if mkdir "_tmp/KILIT_blender_$N" 2>/dev/null; then
      "/d/Naruto 3D Game/tools/ext/blender-4.2.9-windows-x64/blender.exe" -b -t 3 --python "$1" -- $2 2>&1 | grep -E "CIKTI|ONIZLEME|Error|error|Traceback|line [0-9]" | grep -v "^Warning" | head -30
      rmdir "_tmp/KILIT_blender_$N"
      exit 0
    fi
  done
  sleep 5
done
