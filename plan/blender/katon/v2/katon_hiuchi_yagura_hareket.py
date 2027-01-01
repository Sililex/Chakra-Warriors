# katon_hiuchi_yagura: atış hareketi 60 kare/sn (kural 27). Duruş anahtarları yapan.py'deki mevcut tarif (kartla uyumlu), yalnız kare hızı 60;
# hazırlık / bırakış süreleri (pre / post) oyundaki etkin değerlerle aynı kalır.
# Çalıştır: blender -b --python katon_hiuchi_yagura_hareket.py  ->  godot/data/anim/cagiran/k_katon_hiuchi_yagura.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["katon_hiuchi_yagura"] = 60
sys.argv = [sys.argv[0], "--", "katon_hiuchi_yagura"]
yapan.main()
