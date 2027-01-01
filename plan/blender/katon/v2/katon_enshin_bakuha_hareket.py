# katon_enshin_bakuha: atış hareketi 60 kare/sn (kural 27). Duruş anahtarları yapan.py'deki mevcut tarif (kartla uyumlu), yalnız kare hızı 60;
# hazırlık / bırakış süreleri (pre / post) oyundaki etkin değerlerle aynı kalır.
# Çalıştır: blender -b --python katon_enshin_bakuha_hareket.py  ->  godot/data/anim/cagiran/k_katon_enshin_bakuha.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["katon_enshin_bakuha"] = 60
sys.argv = [sys.argv[0], "--", "katon_enshin_bakuha"]
yapan.main()
