#!/bin/bash
# yap.sh <no> <dosya> [eski] : kıyafeti üretir (bellek bekler), özet basar
R="/d/Naruto 3D Game"; cd "$R"; bash plan/blender/kiyafet/bos.sh || exit 1
timeout 235 python -u plan/blender/kiyafet/$2 $3 > _tmp/kiyafet_bl/k$1.txt 2>&1; grep -E "TAKIM|TEPE|Error|line|gizl|SIM " _tmp/kiyafet_bl/k$1.txt | iconv -f cp1254 -t utf-8 2>/dev/null; grep -q TEPE _tmp/kiyafet_bl/k$1.txt
