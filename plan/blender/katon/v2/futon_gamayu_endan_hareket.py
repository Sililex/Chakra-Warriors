# futon_gamayu_endan: atış hareketi 60 kare/sn (kural 27). Duruş anahtarları yapan.py'deki mevcut tarif (kartla uyumlu), yalnız kare hızı 60;
# hazırlık / bırakış süreleri (pre / post) oyundaki etkin değerlerle aynı kalır.
# Çalıştır: blender -b --python futon_gamayu_endan_hareket.py  ->  godot/data/anim/cagiran/k_futon_gamayu_endan.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["futon_gamayu_endan"] = 60
sys.argv = [sys.argv[0], "--", "futon_gamayu_endan"]
yapan.main()
