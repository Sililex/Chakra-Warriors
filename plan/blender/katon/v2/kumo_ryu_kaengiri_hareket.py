# kumo_ryu_kaengiri: yapanın atış hareketi 60 kare/sn (kural 27). Duruş anahtarları yapan.py'deki onaylı kayıttan AYNEN (poza dokunulmadı),
# yalnız kare hızı 60: vuruş karesi = hazırlık × 60, süreler oyundaki etkin hazırlık / toparlanma ile aynı.
# Çalıştırma: blender -b --python kumo_ryu_kaengiri_hareket.py  →  godot/data/anim/cagiran/k_kumo_ryu_kaengiri.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["kumo_ryu_kaengiri"] = 60
sys.argv = [sys.argv[0], "--", "kumo_ryu_kaengiri"]
yapan.main()
