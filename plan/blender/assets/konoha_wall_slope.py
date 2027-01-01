"""Konoha köy suru — yokuş parçası (20 m yatay, 1:6 yükselen zemin = 3,33 m). Gövde tabanı zemine uyar (1 m gömülü);
üst basamaklı: her 4 m bölme yürüme yolunu 0,667 m yükseltir (bölme başında 5 rıht x 0,133, basış 0,34, altında eğik
yürüme rampası), göğüs duvarı ve silme bölme bölme kademeli (anime / Japon kale surları gibi).
Zemin: z = x / 6 (x -10..10 -> -1,67..+1,67). Yol kotu: bölme sonundaki zemin + 11,52. Uçlar: düşük uçta (x=-10) yol
-1,67+11,52 kotundan basamakla başlar, yüksek uçta (x=+10) 1,67+11,52 = düz parçanın yolu (zemin +1,67'de) ile aynı.
Orijin = parça ortası, sur ekseni, z=0 (o noktadaki zemin). DIŞ = -Y.
"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _konoha_wall_kit as W

NAME = "konoha_wall_slope"
root, G = W.setup(NAME)
p = W.pal()
rnd = random.Random(31)
g = lambda x: x / 6.0
for i in range(5):
    x0 = -10 + 4 * i; x1 = x0 + 4
    W.wall_bay(G, root, p, x0, x1, g(x0), g(x1), W.DECK + g(x1), deck_prev=W.DECK + g(x0), rnd=rnd, name="b%d" % i,
               loop_at=(x0 + 2.2, x0 + 3.4))
G.flush()
W.finish(root, NAME, views=((35, 18), (-140, 22), (-10, 40)))
