# uzusenpuhi_no_jutsu: yapanın atış hareketi, 60 kare/sn (kural 27). Katon rehberi kartına göre; yapan.py'ye dokunmaz.
# Çalıştırma: blender -b --python plan/blender/katon/v2/uzusenpuhi_no_jutsu_hareket.py  ->  godot/data/anim/cagiran/k_uzusenpuhi_no_jutsu.json
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
from yapan import k, D_, g_, G, R, L, iki, SON, sark, yumruk, diz, halka, boru
# kart 26: ilk el perdeyi kurar (avuç öne kalkar), öbürü yumruk olup kaburgaya çekilir; gövde geri burulur (yumruk 0.7 snde
# "cross" ile kalçadan döner). Etkin zamanlama aynı: 0.4 hazırlık / 0.5 toparlanma.
k("uzusenpuhi_no_jutsu", .4, .5, (0, {}),
  (.6, D_(g_(4, -.10, bk=-20), G(.16, .12, .16, -.10), R(.26, .30, 1.00, (0, .3, .95), (0, .95, -.3), .1, ac=.7), yumruk("L", .20, -.04, 1.04))),
  (1, D_(g_(8, -.13, .04, bk=-28), R(.24, .46, 1.30, (0, .2, .98), (0, .98, -.2), .05, ac=.9), yumruk("L", .20, -.06, 1.02)), "h"),
  (1.6, D_(g_(8, -.13, .04, bk=-30), R(.26, .44, 1.28, (0, .2, .98), (0, .98, -.2), .05, ac=.9))), (2, SON))
yapan.FPS60["uzusenpuhi_no_jutsu"] = 60
sys.argv = [sys.argv[0], "--", "uzusenpuhi_no_jutsu"]
yapan.main()
