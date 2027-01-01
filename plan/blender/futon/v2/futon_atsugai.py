# Fūton: Atsugai v2 (Fūton rehberi kart 015, palet H): dev, içi boş görünen hava basıncı küresi.
# kabuk: yarıçap 1 (Godot'ta 5 m = vuruş alanı): üç kesik enlem halkası (ekvator kalın) + öne kabaran yüzde ek yaylar; içi açık.
# nefes: ağızdan hedefe sıkışık akım (boy 1, Godot'ta uzaklığa uzar). sok: kalın, yere yatık şok halkası (yarıçap 1).
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış godot/data/fx_futon_atsugai.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f11_20_yardim import *
from v2_kit import basla, disa_aktar

basla(15)
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
sim = lambda u: abs(2 * u - 1)
O0 = V(0, 0, 0)

# ---------------------------------------------------------------- kabuk
kb = []
for h, (enl, gen, n_p) in enumerate([(0.0, 0.16, 4), (0.62, 0.09, 3), (-0.55, 0.09, 3)]):
    r = math.cos(enl)
    zc = math.sin(enl)
    for k in range(n_p):
        a0 = k / n_p * math.tau + h * 0.8 + random.uniform(-0.1, 0.1)
        a1 = a0 + math.tau / n_p * random.uniform(0.6, 0.78)
        pts = yay(V(0, 0, zc), r, a0, a1, X, Y, n=16)
        kb.append(serit(pts, lambda u, gen=gen: gen * (1 - 0.5 * sim(u)), lambda i, u, t, pts=pts: (pts[i]).normalized().cross(t).normalized(),
                        R=sim, G=lambda u, v: v, B=h / 3 + k * 0.1, kama=0.08, nk=3))
for k in range(5):                     # kabaran ön yüz (+Y): meridyen yaylar, ön tepe açık kalır
    a = k / 5 * math.tau + 0.3
    pts = []
    for i in range(12):
        u = i / 11
        th = 0.35 + 1.0 * u              # ön eksenden açı (0 = tam ön)
        rr = 1.0 + 0.12 * math.sin(th * 2)
        pts.append(V(math.sin(th) * math.cos(a) * rr, math.cos(th) * rr * 1.08, math.sin(th) * math.sin(a) * rr))
    kb.append(serit(pts, lambda u: 0.08 * (1 - 0.5 * sim(u)), lambda i, u, t, pts=pts: pts[i].normalized().cross(t).normalized(),
                    R=sim, G=lambda u, v: 0.7 * v, B=0.5 + k * 0.1, kama=0.06, nk=3))
kur(birles(*kb), "kabuk")

# ---------------------------------------------------------------- nefes: boy 1 m (+Y), dar, hafif burgulu beş şerit
nf = []
for k in range(5):
    a0 = k / 5 * math.tau
    pts = []
    for i in range(14):
        u = i / 13
        a = a0 + 1.6 * u
        r = 0.12 + 0.35 * u
        pts.append(V(math.cos(a) * r, u, math.sin(a) * r))
    nf.append(serit(pts, lambda u: 0.12 + 0.12 * u, lambda i, u, t, pts=pts: V(pts[i].x, 0, pts[i].z).normalized().cross(Y),
                    G=lambda u, v: v, B=k / 5, nk=3))
kur(birles(*nf), "nefes")

# ---------------------------------------------------------------- sok: yere yatık kalın halka (XY düzlemi), dışa doğru yükselen kenar
sk = []
for k in range(4):
    a0 = k / 4 * math.tau + random.uniform(-0.1, 0.1)
    a1 = a0 + math.tau / 4 * 0.82
    pts = yay(O0, 1.0, a0, a1, X, Y, n=18)
    sk.append(serit(pts, lambda u: 0.28 * (1 - 0.45 * sim(u)), lambda i, u, t, pts=pts: pts[i].normalized() + Z * 0.45,
                    R=sim, G=lambda u, v: v, B=k / 4, kama=0.14, nk=3))
kur(birles(*sk), "sok")

disa_aktar("futon_atsugai")
if "--onizle" in sys.argv:
    onizle_f("futon_atsugai", "fH", yerlesim={"nefes": (-3, -1, 0), "sok": (3, 0, -1)},
             acilar=[("on", (0, -9, 0.5), (0, 0, 0), 7.0), ("capraz", (6, -6, 4), (0.5, 0, 0), 9.0), ("ust", (0, 0, 9), (0, 0, 0), 9.0)])
