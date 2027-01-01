# byoen_hoka: yapanın atış hareketi 60 kare/sn (kural 27). Duruş anahtarları yapan.py'deki onaylı kayıttan AYNEN (poza dokunulmadı),
# yalnız kare hızı 60: vuruş karesi = hazırlık × 60, süreler oyundaki etkin hazırlık / toparlanma ile aynı.
# Çalıştırma: blender -b --python byoen_hoka_hareket.py  →  godot/data/anim/cagiran/k_byoen_hoka.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["byoen_hoka"] = 60
sys.argv = [sys.argv[0], "--", "byoen_hoka"]
yapan.main()
