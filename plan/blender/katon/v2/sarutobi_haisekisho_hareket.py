# sarutobi_haisekisho atış hareketi 60 kare/sn (kural 27): yapan.py'deki kendi anahtar karelerini (hazırlık / bırakış süresi aynı) 1/60 sn karelerle üretir.
# Çalıştırma: blender.exe -b -t 3 --python plan/blender/katon/v2/sarutobi_haisekisho_hareket.py  ->  godot/data/anim/cagiran/k_sarutobi_haisekisho.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["sarutobi_haisekisho"] = 60
sys.argv = [sys.argv[0], "--", "sarutobi_haisekisho"]
yapan.main()
