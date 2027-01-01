# katon_goukakyuu atış hareketi 60 kare/sn (kural 27): yapan.py'deki kendi anahtar karelerini (hazırlık / bırakış süresi aynı) 1/60 sn karelerle üretir.
# Çalıştırma: blender.exe -b -t 3 --python plan/blender/katon/v2/katon_goukakyuu_hareket.py  ->  godot/data/anim/cagiran/k_katon_goukakyuu.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["katon_goukakyuu"] = 60
sys.argv = [sys.argv[0], "--", "katon_goukakyuu"]
yapan.main()
