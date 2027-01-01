#!/bin/bash
# son görüntüler: bash ruh_hepsi.sh a b c
cd "$(dirname "$0")"; Y="/d/Naruto 3D Game/_tmp/susanoo_yeni/yeni_yon"
for m in "$@"; do M=${m^^}
bash kos2.sh ruh_yap.py ruh_$m .043 silah,tam_gunduz,tam_gece,yuz_gunduz,el_gunduz 2 _son || exit 1
cp "$Y/${M}_tam_gunduz_son.png" "$Y/$M.png"; cp "$Y/${M}_tam_gece_son.png" "$Y/${M}_gece.png"; cp "$Y/${M}_yuz_gunduz_son.png" "$Y/${M}_yuz.png"; cp "$Y/${M}_el_gunduz_son.png" "$Y/${M}_el.png"; cp "$Y/${M}_silah_son.png" "$Y/${M}_silah.png"; rm -f "$Y/${M}"_*_son.png; done
