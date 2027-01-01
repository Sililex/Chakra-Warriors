# gudokasa: yapanın atış hareketi, 60 kare/sn (kural 27). Katon rehberi kartına göre; yapan.py'ye dokunmaz.
# Çalıştırma: blender -b --python plan/blender/katon/v2/gudokasa_hareket.py  ->  godot/data/anim/cagiran/k_gudokasa.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
from yapan import k, D_, g_, G, R, L, iki, SON, sark, yumruk, diz, halka, boru
# kart 28: ön kol baş hizasına kalkar, avuç öne (şemsiye sapı elde); ağırlık ön ayağa. Etkin zamanlama aynı: 0.2 / 0.5.
k("gudokasa", .2, .5, (0, {}),
  (1, D_(g_(6, -.12, .03, bd=-4), G(.18, .10, .18, -.10, 16, -16), R(.12, .42, 1.52, (0, .2, .98), (0, .98, -.2), .05, ac=.9), sark("L", .22, .08, 1.0)), "h"),
  (1.5, R(.12, .44, 1.54, (0, .2, .98), (0, .98, -.2), .05, ac=.9)), (2, SON))
yapan.FPS60["gudokasa"] = 60
sys.argv = [sys.argv[0], "--", "gudokasa"]
yapan.main()
