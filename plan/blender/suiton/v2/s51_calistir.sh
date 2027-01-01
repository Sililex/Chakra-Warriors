#!/bin/bash
# Kart 051-060 Blender koşusu: 4 yuvadan birini tut, Blender'ı çalıştır, yuvayı bırak. Kullanım: bash s51_calistir.sh <betik.py> [--onizle]
cd "/d/Naruto 3D Game"
B="/d/Naruto 3D Game/tools/ext/blender-4.2.9-windows-x64/blender.exe"
while true; do
  for N in 1 2 3 4; do
    if mkdir "_tmp/KILIT_blender_$N" 2>/dev/null; then
      "$B" -b -t 3 --python "$1" -- "${@:2}" 2>&1 | grep -E "CIKTI|ONIZLEME|UCGEN|Error|error|Traceback|line [0-9]+" | grep -v "^Read\|Color management" | head -40
      rmdir "_tmp/KILIT_blender_$N"
      exit 0
    fi
  done
  sleep 5
done
