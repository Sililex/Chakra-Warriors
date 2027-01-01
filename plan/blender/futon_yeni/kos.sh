#!/bin/bash
# kullanım: kos.sh betik.py [değişkenler]  — boş bellek 4 GB altındaysa en çok 9 dk bekler, sonra vazgeçer
cd "/d/Naruto 3D Game"; s=$1; shift
for i in $(seq 1 27); do
  f=$(powershell -NoProfile -c "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)"); [ "$f" -ge 4000 ] && break; [ $i = 27 ] && { echo "BELLEK YOK: $f MB"; exit 3; }; sleep 20
done
echo "bos bellek $f MB"
tools/ext/blender-4.2.9-windows-x64/blender.exe -t 3 -b --python-exit-code 1 --python plan/blender/futon_yeni/$s -- "$@" 2>&1 | grep -v "Saved:\|Time:\|^Fra\|^$\|Blender quit\|Blender 4\|INFO\|Warning: region type"
exit ${PIPESTATUS[0]}
