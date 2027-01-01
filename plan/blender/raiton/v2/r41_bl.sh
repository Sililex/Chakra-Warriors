#!/bin/bash
# Kart 041-050 Blender koşusu: 4 yuvadan birini tutar (_tmp/KILIT_blender_N), betiği çalıştırır, yuvayı bırakır.
# kullanım: bash r41_bl.sh <betik.py> [--onizle]
K="/d/Naruto 3D Game/_tmp"
BL="/d/Naruto 3D Game/tools/ext/blender-4.2.9-windows-x64/blender.exe"
D="$(cd "$(dirname "$0")" && pwd)"
while true; do
  for N in 1 2 3 4; do
    if mkdir "$K/KILIT_blender_$N" 2>/dev/null; then
      "$BL" -b -t 3 --python "$D/$1" -- "${@:2}" 2>&1 | grep -E "CIKTI|ONIZLEME|Error|error|Traceback|line [0-9]+" | grep -v "Warning" | head -40
      rmdir "$K/KILIT_blender_$N"
      exit 0
    fi
  done
  sleep 5
done
