"""Konoha köy suru — iç merdivenli parça (20 m düz sur + köy içi tarafında yürüme yoluna çıkan taş merdiven).
Japon kale surlarının iç merdiveni (gangi) gibi dolu taş kütle: iki kollu dönüşlü merdiven, 72 rıht x 0,16 m, basış 0,34 m,
her 12 rıhtta 1,6 m sahanlık (6 kol). Dış kol (A, y 3,95..5,75) yerden +X yönünde 3 kol çıkar, uçta dönüş sahanlığı
(5,76 m), iç kol (B, y 2,15..3,95, sura bitişik) -X yönünde 3 kol daha çıkıp x -9,6..-8 arasındaki üst sahanlıkta yürüme
yoluna (11,52 m) bağlanır; yolun iç korkuluğu orada açık. Açık kenarlarda taş korkuluk duvarı (1,0 m) + çarpışma,
basamakların altında eğik yürüme rampaları (-colonly). Merdiven dibinde taş fener.
Orijin = parça ortası, sur ekseni, zemin. DIŞ = -Y; merdiven +Y (köy içi) tarafında.
"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import _konoha_wall_kit as W

NAME = "konoha_wall_stair"
root, G = W.setup(NAME)
p = W.pal()
rnd = random.Random(41)
for i in range(5):
    x0 = -10 + 4 * i
    W.wall_bay(G, root, p, x0, x0 + 4, 0.0, 0.0, W.DECK, rnd=rnd, name="b%d" % i, loop_at=(x0 + 1.0, x0 + 3.0), inner_rail=False)
D = W.DECK
yr = W.WALK_Y1 - 0.08
TOP_X0, TOP_X1 = -9.6, -8.0
W.wood_rail(G, root, "ir0", (-10, yr, D), (TOP_X0, yr, D), 1.0, p["beam"], p["wood"], step=2.0)
W.wood_rail(G, root, "ir1", (TOP_X1, yr, D), (10, yr, D), 1.0, p["beam"], p["wood"], step=2.0)

R = 0.16; N = 12; T = W.TREAD; LD = W.LAND
A0, A1 = 3.95, 5.75      # dış kol
B0, B1 = 2.15, 3.95      # iç kol
BW0 = 1.22               # iç kolun dolgusu sur gövdesine kadar (boşluk kalmasın)
m = p["stone_w"]; mn = p["stone_d"]
x = -8.0; z = 0.0
segs = []                # (kol, x başı, x sonu, z başı, z sonu, tür)
for k in range(3):
    top = W.flight(G, root, "fa%d" % k, (x, (A0 + A1) / 2, z), (1, 0, 0), N, R, A1 - A0, m, mn, fill_to=-0.5)
    segs.append(('A', x, top.x, z, top.z, 'fl'))
    x, z = top.x, top.z
    if k < 2:
        G.box(m, (x + LD / 2, (A0 + A1) / 2, (z - 0.5) / 2), (LD, A1 - A0, z + 0.5), col=True)
        G.box(p["pave"], (x + LD / 2, (A0 + A1) / 2, z - 0.03), (LD - 0.04, A1 - A0 - 0.04, 0.08), col=True)
        segs.append(('A', x, x + LD, z, z, 'ld'))
        x += LD
# dönüş sahanlığı
TX0, TX1 = x, x + 1.8
G.box(m, ((TX0 + TX1) / 2, (BW0 + A1) / 2, (z - 0.5) / 2), (TX1 - TX0, A1 - BW0, z + 0.5), col=True)
G.box(p["pave"], ((TX0 + TX1) / 2, (B0 + A1) / 2, z - 0.03), (TX1 - TX0 - 0.04, A1 - B0 - 0.04, 0.08), col=True)
# iç kol: -X yönünde
xb = TX0
for k in range(3):
    top = W.flight(G, root, "fb%d" % k, (xb, (B0 + B1) / 2, z), (-1, 0, 0), N, R, B1 - B0, m, mn, fill_to=-0.5)
    for i in range(N):      # sur gövdesine kadar dolgu (yürüme yolu taşmasının altında kalır)
        zt = min(z + (i + 1) * R, D - 1.9)
        xc = xb - T * (i + 0.5)
        G.box(m, (xc, (BW0 + B0) / 2, (zt - 0.5) / 2), (T + 0.012, B0 - BW0 + 0.02, zt + 0.5), col=True)
    segs.append(('B', xb, top.x, z, top.z, 'fl'))
    xb, z = top.x, top.z
    if k < 2:
        G.box(m, (xb - LD / 2, (BW0 + B1) / 2, (z - 0.5) / 2), (LD, B1 - BW0, z + 0.5), col=True)
        G.box(p["pave"], (xb - LD / 2, (B0 + B1) / 2, z - 0.03), (LD - 0.04, B1 - B0 - 0.04, 0.08), col=True)
        segs.append(('B', xb, xb - LD, z, z, 'ld'))
        xb -= LD
print("STAIR_TOP", round(xb, 3), round(z, 3))
# üst sahanlık (yürüme yoluna bağlanır)
G.box(m, ((TOP_X0 + xb) / 2, (BW0 + B1) / 2, (D - 0.5) / 2 - 0.15), (xb - TOP_X0, B1 - BW0, D + 0.2), col=True)
G.box(p["pave"], ((TOP_X0 + xb) / 2, (W.WALK_Y1 - 0.02 + B1) / 2, D - 0.04), (xb - TOP_X0, B1 - W.WALK_Y1 + 0.02, 0.08), col=True)


# taş korkuluk duvarları
def low_wall(name, a, b, h=1.0, t=0.26):
    a = Vector(a); b = Vector(b)
    G.seg_box(m, a + Vector((0, 0, h / 2 - 0.15)), b + Vector((0, 0, h / 2 - 0.15)), t, h + 0.3)
    G.seg_box(p["stone_d"], a + Vector((0, 0, h + 0.04)), b + Vector((0, 0, h + 0.04)), t + 0.1, 0.1)
    W.rail_col(root, name, a, b, h=h)


ya = A1 - 0.13; yb = B1 - 0.13
for i, (ln, xa, xe, za, ze, kind) in enumerate(segs):
    if ln == 'A':
        low_wall("wa%d" % i, (xa, ya, za + (R if kind == 'fl' else 0)), (xe, ya, ze))
    else:
        if ze > 2.0:
            low_wall("wb%d" % i, (xa, yb + 0.13 - 0.0, za + (R if kind == 'fl' else 0)), (xe, yb + 0.13, ze))
low_wall("wt0", (TX1 - 0.13, BW0, 5.76), (TX1 - 0.13, A1, 5.76))
low_wall("wt1", (TX0, A1 - 0.13, 5.76), (TX1, A1 - 0.13, 5.76))
low_wall("wtop0", (TOP_X0 + 0.13, W.WALK_Y1, D), (TOP_X0 + 0.13, B1, D))
low_wall("wtop1", (TOP_X0, B1 - 0.13, D), (xb, B1 - 0.13, D))
# kesme taş örgü (görünen yan yüzler)
def prof(lane):
    pts = []
    for (ln, xa, xe, za, ze, kind) in segs:
        if ln == lane:
            pts += [(xa, za), (xe, ze)]
    pts.sort()
    def f(u):
        if u <= pts[0][0]:
            return pts[0][1]
        for (a, za), (b, zb) in zip(pts[:-1], pts[1:]):
            if a <= u <= b:
                return za + (zb - za) * (u - a) / max(1e-6, b - a)
        return pts[-1][1]
    return f
zA = prof('A'); zB = prof('B')
mats = [p["stone_w"], p["stone_w2"], p["stone_w"]]
W.ashlar(G, mats, 'X', A1, 1, -8.0, TX0, lambda u: -0.3, lambda u: zA(u) - 0.05, rnd)
W.ashlar(G, mats, 'X', A1, 1, TX0, TX1, lambda u: -0.3, lambda u: 5.7, rnd)
W.ashlar(G, mats, 'Y', TX1, 1, BW0, A1, lambda u: -0.3, lambda u: 5.7, rnd)
W.ashlar(G, mats, 'X', B1, 1, TOP_X1, TX0, lambda u: zA(u) + 0.05, lambda u: zB(u) - 0.05, rnd)
W.ashlar(G, mats, 'X', B1, 1, TOP_X0, TOP_X1, lambda u: -0.3, lambda u: D - 0.1, rnd)
W.ashlar(G, mats, 'Y', -8.0, -1, A0, A1, lambda u: -0.3, lambda u: 0.0, rnd)
W.ashlar(G, mats, 'Y', TOP_X0, -1, BW0, B1, lambda u: -0.3, lambda u: D - 0.1, rnd)
# taş fener (merdiven dibi)
fx, fy = -9.0, 6.6
G.box(p["stone_d"], (fx, fy, 0.15), (0.9, 0.9, 0.3), col=True)
G.cyl(p["stone"], (fx, fy, 0.85), 0.16, 1.1, segs=8, col=True)
G.box(p["stone"], (fx, fy, 1.5), (0.7, 0.7, 0.2))
G.box(p["warm"], (fx, fy, 1.82), (0.42, 0.42, 0.42))
for sx_ in (-1, 1):
    for sy_ in (-1, 1):
        G.box(p["stone"], (fx + sx_ * 0.24, fy + sy_ * 0.24, 1.82), (0.1, 0.1, 0.44))
G.hull(p["stone_d"], [(fx + a * 0.62, fy + b * 0.62, 2.05) for a in (-1, 1) for b in (-1, 1)] + [(fx, fy, 2.45)])
G.sphere(p["stone"], (fx, fy, 2.52), 0.1, segs=8, rings=5)
G.flush()
W.finish(root, NAME, views=((140, 22), (35, 22), (175, 55)))
