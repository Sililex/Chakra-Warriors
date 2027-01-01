"""Konoha köy suru — eğri parça: 1,6 km çaplı halkanın (R = 800 m) 20 m'lik yayı (0,025 rad = 1,432°).
Kesit konoha_wall_straight ile aynı; düz kurulup halkaya bükülür (her köşe yay üstüne taşınır).
Orijin = yay ortası, sur ekseni, zemin. DIŞ = -Y; halka merkezi (0, +800, 0) yönünde (köy içi).
Uç uca dizmek için her parça halka merkezi çevresinde 1,432° döndürülür (251 parça = tam halka).
"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _konoha_wall_kit as W

NAME = "konoha_wall_curve"
RING_R = 800.0
root, G = W.setup(NAME)
p = W.pal()
rnd = random.Random(23)
for i in range(5):
    x0 = -10 + 4 * i
    W.wall_bay(G, root, p, x0, x0 + 4, 0.0, 0.0, W.DECK, rnd=rnd, name="b%d" % i, loop_at=(x0 + 1.0, x0 + 3.0))
G.flush()
W.bend(root, RING_R)
W.finish(root, NAME)
