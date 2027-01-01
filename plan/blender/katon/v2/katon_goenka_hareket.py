# Katon: Gōenka v2 atış hareketi (kart 38): eski klibin duruşu korunur (0.7 sn hazırlık / 0.9 sn sonrası), 60 kare/sn;
# eller öne açık kalırken göğüs HER çıkışta (0.08 sn arayla 8 top) hafifçe geri alınır, arada toparlanır.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
from yapan import k, D_, g_, iki, G, SON

POST = 0.9
nab = []
for i in range(8):
    t = i * 0.08 / POST
    nab.append((1 + t + 0.02, g_(-3, -.09, .0, bd=-30), "h"))          # çıkış: göğüs geri
    nab.append((1 + t + 0.075, g_(4, -.08, .03, bd=-26), "d"))         # toparlan
k("katon_goenka", .7, POST, (0, {}),
  (.35, D_(g_(12, -.14, bd=4), iki(.16, .26, 1.06, (-.4, .7, .5), (-.3, .4, .85), .3, ac=.4))),
  (.82, D_(g_(-14, -.10, -.06, bd=-22), G(.20, .10, .20, -.10, 16, -16), iki(.34, .10, 1.46, (.4, .2, .9), (-.4, .3, .8), .15, ac=.7)), "d"),
  (1, D_(g_(4, -.08, .03, bd=-26), iki(.30, .26, 1.58, (.3, .4, .85), (-.4, .6, .5), .1, ac=.8)), "h"),
  *nab,
  (1.75, g_(6, -.08, .04, bd=-20)), (2, SON))
yapan.FPS60["katon_goenka"] = 60
sys.argv = [sys.argv[0], "--", "katon_goenka"]
yapan.main()
