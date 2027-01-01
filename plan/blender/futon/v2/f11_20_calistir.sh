#!/bin/bash
# Fūton v2 kart 011-020: Blender'ı 4 yuvadan biriyle çalıştırır. Kullanım: bash f11_20_calistir.sh <betik.py> [--onizle]
cd "/d/Naruto 3D Game"
BL="/d/Naruto 3D Game/tools/ext/blender-4.2.9-windows-x64/blender.exe"
while true; do
  for N in 1 2 3 4; do
    if mkdir "_tmp/KILIT_blender_$N" 2>/dev/null; then
      "$BL" -b -t 3 --python "$1" -- "${@:2}" 2>&1 | grep -E "CIKTI|ONIZLEME|Error|error|Traceback|line [0-9]" | head -30
      rmdir "_tmp/KILIT_blender_$N"
      exit 0
    fi
  done
  sleep 5
done
