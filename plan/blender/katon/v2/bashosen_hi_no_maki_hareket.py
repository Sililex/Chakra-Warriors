# bashosen_hi_no_maki: yapanın atış hareketi 60 kare/sn (kural 27). Duruş anahtarları yapan.py'deki onaylı kayıttan AYNEN (poza dokunulmadı),
# yalnız kare hızı 60: vuruş karesi = hazırlık × 60, süreler oyundaki etkin hazırlık / toparlanma ile aynı.
# Çalıştırma: blender -b --python bashosen_hi_no_maki_hareket.py  →  godot/data/anim/cagiran/k_bashosen_hi_no_maki.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["bashosen_hi_no_maki"] = 60
sys.argv = [sys.argv[0], "--", "bashosen_hi_no_maki"]
yapan.main()
