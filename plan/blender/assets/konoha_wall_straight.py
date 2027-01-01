"""Konoha köy suru — düz parça (20 m). Kesit _konoha_wall_kit belgesinde: kapının sur koluyla aynı 2,4 m gövde, krem sıva,
koyu ahşap dikmeler, kırmızı-turuncu silme, 11,52 m'de taş döşeli yürüme yolu, dışta mazgallı göğüs duvarı (kırmızı-turuncu
başlık), içte ahşap korkuluk ve konsollu taşma.
Kaynak: refs/konoha_kat/konoha_wall_Zero_Hour.png, _tmp/plan_ref/konoha.jpg, konoha_gate.py.
Orijin = parça ortası, sur ekseni, zemin. Sur X boyunca (-10..10); DIŞ = -Y, köy içi = +Y. Uç uca dizilir.
"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _konoha_wall_kit as W

NAME = "konoha_wall_straight"
root, G = W.setup(NAME)
p = W.pal()
rnd = random.Random(11)
for i in range(5):
    x0 = -10 + 4 * i
    W.wall_bay(G, root, p, x0, x0 + 4, 0.0, 0.0, W.DECK, rnd=rnd, name="b%d" % i, loop_at=(x0 + 1.0, x0 + 3.0))
G.flush()
W.finish(root, NAME)
