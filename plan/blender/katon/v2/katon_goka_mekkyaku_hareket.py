# katon_goka_mekkyaku atış hareketi: yapan.py'deki özgün anahtarlar (eski etkin hazırlık / toparlanma süresiyle aynı), 60 kare/sn (kural 27).
# Çalıştır: blender -b --python katon_goka_mekkyaku_hareket.py  ->  godot/data/anim/cagiran/k_katon_goka_mekkyaku.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["katon_goka_mekkyaku"] = 60
sys.argv = [sys.argv[0], "--", "katon_goka_mekkyaku"]
yapan.main()
