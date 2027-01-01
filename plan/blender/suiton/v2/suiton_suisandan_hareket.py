# suiton_suisandan: yapanın atış hareketi 60 kare/sn (kural 27). Duruş anahtarları yapan_su.py'deki kayıttan AYNEN (poza dokunulmadı:
# mühür göğüste, öne eğilip ağızdan yelpaze, baş soldan sağa). Yalnız kare hızı 60 ve hazırlık oyundaki etkin değer (0.3; toparlanma 0.7).
# Çalıştırma: blender -b --python suiton_suisandan_hareket.py  →  godot/data/anim/cagiran/k_suiton_suisandan.json
import sys, importlib.util
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
sp = importlib.util.spec_from_file_location("yapan_su", "D:/Naruto 3D Game/plan/blender/suiton/yapan_su.py")
YS = importlib.util.module_from_spec(sp)
sp.loader.exec_module(YS)
Y = YS.Y
ID = "suiton_suisandan"
_, post, an = Y.K[ID]
Y.K[ID] = (0.3, post, an)
Y.FPS60[ID] = 60
sys.argv = [sys.argv[0], "--", ID]
Y.main()
