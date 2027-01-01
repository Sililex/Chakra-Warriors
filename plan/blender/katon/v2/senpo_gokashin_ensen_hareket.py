# senpo_gokashin_ensen: yapanın atış hareketi, 60 kare/sn (kural 27). Katon rehberi kartına göre; yapan.py'ye dokunmaz.
# Çalıştırma: blender -b --python plan/blender/katon/v2/senpo_gokashin_ensen_hareket.py  ->  godot/data/anim/cagiran/k_senpo_gokashin_ensen.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
from yapan import k, D_, g_, G, R, L, iki, SON, sark, yumruk, diz, halka, boru
# yapan.py'deki kayıt (iki dirsek yana, bileklerle merkezden dışa açılış) aynen; yalnız 60 kare/sn
yapan.FPS60["senpo_gokashin_ensen"] = 60
sys.argv = [sys.argv[0], "--", "senpo_gokashin_ensen"]
yapan.main()
