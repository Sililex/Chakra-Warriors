# kimen_no_bakuen: yapanın atış hareketi, 60 kare/sn (kural 27). Katon rehberi kartına göre; yapan.py'ye dokunmaz.
# Çalıştırma: blender -b --python plan/blender/katon/v2/kimen_no_bakuen_hareket.py  ->  godot/data/anim/cagiran/k_kimen_no_bakuen.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
from yapan import k, D_, g_, G, R, L, iki, SON, sark, yumruk, diz, halka, boru
# yapan.py'deki kayıt (iki maske: üfleme yönü sabit, gövde öne eğik) aynen; yalnız 60 kare/sn
yapan.FPS60["kimen_no_bakuen"] = 60
sys.argv = [sys.argv[0], "--", "kimen_no_bakuen"]
yapan.main()
