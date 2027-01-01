# katon_kaenbu: atış hareketi 60 kare/sn (kural 27). Duruş anahtarları yapan.py'deki mevcut tarif (kartla uyumlu), yalnız kare hızı 60.
# Çalıştır: blender -b --python katon_kaenbu_hareket.py  ->  godot/data/anim/cagiran/k_katon_kaenbu.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["katon_kaenbu"] = 60
sys.argv = [sys.argv[0], "--", "katon_kaenbu"]
yapan.main()
