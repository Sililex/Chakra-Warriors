#!/bin/bash
cd "$(dirname "$0")"
for s in kilic yay kalkan mizrak yok cift_kilic gunbai tirpan cekic kanabo asa fuma kubikiri pence kusanagi iskelet; do
 bash kos.sh dene_klip.py $s serit | grep -i "error"; bash kos.sh cikar_silah.py $s video | grep -v WARN
done
