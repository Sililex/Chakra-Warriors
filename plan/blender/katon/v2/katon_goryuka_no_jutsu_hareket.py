# katon_goryuka_no_jutsu atış hareketi (kart 16): çene yukarı, her ejder çıkışında küçük göğüs darbesi; 60 kare/sn (kural 27).
# Hazırlık 0.7 sn / toparlanma 1.0 sn eskisiyle aynı. Çıkışlar salınımdan +0.25 / +0.43 / +0.61 sn sonra (oyundaki üç baş) →
# klip zamanında 1.25 / 1.43 / 1.61; her birinde gövde öne vurur, arada yarı geri gelir.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
from yapan import k, D_, g_, G, iki, SON
k("katon_goryuka_no_jutsu", .7, 1.0, (0, {}),
  (.3, D_(g_(10, -.16, bd=8), G(.24, .06, .24, -.04, 24, -24), iki(.20, .16, 1.00, (-.5, .6, -.6), (-.2, -.5, -.85), .9, .8))),
  (.82, D_(g_(-20, -.20, -.07, bd=-24), iki(.36, -.14, 1.10, (.1, .5, .3), (-.9, 0, .2), 1., .9)), "d"),     # çene yukarı, göğüs açık
  (1, D_(g_(-8, -.22, .04, bd=-28), iki(.34, -.06, .98, (.1, .8, -.3), (-1, 0, 0), 1., .9)), "h"),
  (1.17, g_(-14, -.22, .03, bd=-30)), (1.25, g_(14, -.25, .09, bd=-22), "h"),                                   # 1. baş: göğüs darbesi
  (1.35, g_(4, -.24, .07, bd=-24)), (1.43, g_(18, -.26, .10, bd=-21), "h"),                                      # 2. baş
  (1.53, g_(8, -.24, .08, bd=-22)), (1.61, g_(24, -.27, .11, bd=-20), "h"),                                      # 3. baş (en güçlü)
  (1.8, g_(16, -.22, .07, bd=-12)), (2, SON))
yapan.FPS60["katon_goryuka_no_jutsu"] = 60
sys.argv = [sys.argv[0], "--", "katon_goryuka_no_jutsu"]
yapan.main()
