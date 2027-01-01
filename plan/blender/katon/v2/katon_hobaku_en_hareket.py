# katon_hobaku_en: atış hareketi 60 kare/sn (kural 27). Duruş anahtarları yapan.py'deki mevcut tarif (kartla uyumlu), yalnız kare hızı 60.
# Çalıştır: blender -b --python katon_hobaku_en_hareket.py  ->  godot/data/anim/cagiran/k_katon_hobaku_en.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["katon_hobaku_en"] = 60
sys.argv = [sys.argv[0], "--", "katon_hobaku_en"]
yapan.main()
