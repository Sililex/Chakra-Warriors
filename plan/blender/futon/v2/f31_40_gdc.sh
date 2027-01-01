#!/bin/bash
# gdcheck kilitle
cd "/d/Naruto 3D Game"
until mkdir _tmp/KILIT_gdcheck 2>/dev/null; do sleep 5; done
python tools/gdcheck.py 2>&1 | tail -25
rmdir _tmp/KILIT_gdcheck
