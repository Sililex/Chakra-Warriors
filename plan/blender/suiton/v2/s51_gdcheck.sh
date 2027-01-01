#!/bin/bash
# gdcheck kilidiyle: yalnız verilen dosya adlarını içeren satırlar (başkasının hatası değil)
cd "/d/Naruto 3D Game"
until mkdir _tmp/KILIT_gdcheck 2>/dev/null; do sleep 5; done
python tools/gdcheck.py > _tmp/s51_gdcheck.txt 2>&1
rmdir _tmp/KILIT_gdcheck
tail -3 _tmp/s51_gdcheck.txt
for a in "$@"; do grep -n -A3 "$a" _tmp/s51_gdcheck.txt | head -30; done
