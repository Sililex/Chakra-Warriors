# uchiha_kaenjin: yapanın atış hareketi, 60 kare/sn (kural 27). Katon rehberi kartına göre; yapan.py'ye dokunmaz.
# Çalıştırma: blender -b --python plan/blender/katon/v2/uchiha_kaenjin_hareket.py  ->  godot/data/anim/cagiran/k_uchiha_kaenjin.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
from yapan import k, D_, g_, G, R, L, iki, SON, sark, yumruk, diz, halka, boru
# yapan.py'deki kayıt (avuç yere: çerçeve çizilir, duvar yukarı kaldırılır) aynen; yalnız 60 kare/sn
yapan.FPS60["uchiha_kaenjin"] = 60
sys.argv = [sys.argv[0], "--", "uchiha_kaenjin"]
yapan.main()
