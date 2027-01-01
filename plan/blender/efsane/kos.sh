#!/bin/bash
# Blender'ı bellek uygunsa başlatır (en az 4 GB boş; yoksa bekler, en çok $BEKLE sn): kos.sh betik.py [değişkenler]
cd "/d/Naruto 3D Game"; s=$1; shift; n=0
bos() { powershell -NoProfile -c "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)" | tr -d '\r'; }
while [ "$(bos)" -lt 4096 ]; do n=$((n+15)); [ $n -gt ${BEKLE:-540} ] && { echo "BELLEK_YOK $(bos) MB"; exit 3; }; sleep 15; done
echo "bos $(bos) MB, $n sn beklendi"
timeout 500 tools/ext/blender-4.2.9-windows-x64/blender.exe -b -t 2 --python plan/blender/efsane/$s -- "$@" 2>&1 | grep -E "KLIP|AG |CIKTI|YÖN|Error|error|Traceback|line |OK|DENEME"
