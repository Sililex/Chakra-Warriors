#!/bin/bash
# bak.sh <sahne.npz adı> <çıktı öneki> <en> <boy> <görünümler...>  (yollar mutlak: Blender göreli yolu başka yere yazıyor)
R="D:/Naruto 3D Game"; T="$R/_tmp/kiyafet_bl"
"$R/tools/ext/blender-4.2.9-windows-x64/blender.exe" -b -t 2 --python "$R/plan/blender/kiyafet/cek.py" -- "$T/$1.npz" "$T/$2" "$3" "$4" "${@:5}" 2>&1 | grep -E "Error|Traceback|line [0-9]|CEK_OK"
