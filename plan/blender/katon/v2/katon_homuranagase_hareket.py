# katon_homuranagase: atış hareketi 60 kare/sn (kural 27, Katon rehberi kart 31): çene kalkar, el yukarıda toplanır,
# salınımda el yukarıdan hedefe iner ve bakış zemine döner. Zamanlama aynı (hazırlık 0.4, sonrası 0.8).
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
from yapan import k, D_, g_, G, R, L, iki, SON
k("katon_homuranagase", .4, .8, (0, {}), (.55, D_(g_(14, -.16, bd=2), G(.12, .18, .13, -.16), iki(.14, .26, .98, (-.3, .7, -.6), (-.3, .6, -.7), .2))),
  (1, D_(g_(-8, -.02, -.03, bd=-24), iki(.16, .16, 1.78, (0, .1, 1), (-.4, .9, 0), .1, ac=.6)), "d"),
  (1.3, D_(g_(10, -.10, .05, bd=14), R(.22, .50, 1.22, (0, .95, -.3), (-.2, -.3, -.93), .1, ac=.6), L(.24, .04, 1.0, (.2, .5, -.6), (-.5, -.2, -.7), .4)), "h"),
  (1.6, D_(g_(8, -.09, .04, bd=10)), "d"), (2, SON))
yapan.FPS60["katon_homuranagase"] = 60
sys.argv = [sys.argv[0], "--", "katon_homuranagase"]
yapan.main()
