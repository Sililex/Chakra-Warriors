# sanmai_no_shinka: atış hareketi 60 kare/sn (kural 27). Duruş anahtarları yapan.py'deki mevcut tarif (kartla uyumlu), yalnız kare hızı 60;
# hazırlık / bırakış süreleri (pre / post) oyundaki etkin değerlerle aynı kalır.
# Çalıştır: blender -b --python sanmai_no_shinka_hareket.py  ->  godot/data/anim/cagiran/k_sanmai_no_shinka.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["sanmai_no_shinka"] = 60
sys.argv = [sys.argv[0], "--", "sanmai_no_shinka"]
yapan.main()
