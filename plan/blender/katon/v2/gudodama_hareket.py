# gudodama: yapanın atış hareketi, 60 kare/sn (kural 27). Katon rehberi kartına göre; yapan.py'ye dokunmaz.
# Çalıştırma: blender -b --python plan/blender/katon/v2/gudodama_hareket.py  ->  godot/data/anim/cagiran/k_gudodama.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
from yapan import k, D_, g_, G, R, L, iki, SON, sark, yumruk, diz, halka, boru
# kart 24: bilek çevrilir (avuç yukarı, el omuz çizgisinde), sonra avuç öne itilir; küreler sırayla omuz hattından çıkar.
# Etkin zamanlama eskisiyle aynı: 0.4 hazırlık / 0.9 toparlanma.
k("gudodama", .4, .9, (0, {}),
  (.55, D_(g_(4, -.06, bk=-16), G(.12, .10, .12, -.08), R(.32, .05, 1.36, (-.2, .5, .85), (-.95, .1, -.2), .15, ac=.5), sark("L"))),
  (1, D_(g_(10, -.10, .05, bk=6), R(.22, .50, 1.38, (0, .25, .97), (0, .97, -.25), .05, ac=1.)), "h"),
  (1.5, R(.24, .48, 1.40, (.2, .2, .96), (.1, .97, -.2), .05, ac=1.)), (2, SON))
yapan.FPS60["gudodama"] = 60
sys.argv = [sys.argv[0], "--", "gudodama"]
yapan.main()
