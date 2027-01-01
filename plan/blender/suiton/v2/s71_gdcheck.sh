#!/bin/bash
# gdcheck (kilitle): bash s71_gdcheck.sh [desen]
cd "/d/Naruto 3D Game"
until mkdir _tmp/KILIT_gdcheck 2>/dev/null; do sleep 5; done
python tools/gdcheck.py > _tmp/s71_gdcheck.txt 2>&1
rmdir _tmp/KILIT_gdcheck
grep -i "${1:-suiton_v2}" _tmp/s71_gdcheck.txt | head -40
tail -3 _tmp/s71_gdcheck.txt
