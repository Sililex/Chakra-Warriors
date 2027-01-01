# katon_homura_ryusei: atış hareketi 60 kare/sn (kural 27). Duruş anahtarları yapan.py'deki mevcut tarif (kartla uyumlu), yalnız kare hızı 60.
# Çalıştır: blender -b --python katon_homura_ryusei_hareket.py  ->  godot/data/anim/cagiran/k_katon_homura_ryusei.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["katon_homura_ryusei"] = 60
sys.argv = [sys.argv[0], "--", "katon_homura_ryusei"]
yapan.main()
