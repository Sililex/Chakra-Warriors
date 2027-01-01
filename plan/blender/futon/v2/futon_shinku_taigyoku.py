# Fūton: Shinkū Taigyoku v2 (Fūton rehberi kart 018, palet H): tek derin nefesten ağır vakum topu.
# kabuk: kalın çeper (öne eğik geniş halka) + önde bombeye kıvrılan meridyen yaylar; ortası açık (arka plan seçilir).
# ic: çeperin ardında öne doğru sıkışan üç ince kesik halka; cek: ağza çekilen hava (dıştan içe şeritler);
# sok: temasta güçlü dış halka; iz: arkada içe yönelen şeritler (ayrı kök). Mermi yarıçapı 1.4 → çap ~3 m.
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış godot/data/fx_futon_shinku_taigyoku.bin
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f11_20_yardim import *
from v2_kit import basla, disa_aktar

basla(18)
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
sim = lambda u: abs(2 * u - 1)
O0 = V(0, 0, 0)

# ---------------------------------------------------------------- kabuk
kb = []
for k in range(4):                         # kalın çeper: dört geniş parça, öne eğik
    a0 = k / 4 * math.tau + 0.2
    a1 = a0 + math.tau / 4 - 0.28
    pts = yay(O0, 1.45, a0, a1, X, Z, n=14)
    kb.append(serit(pts, lambda u: 0.5 * (1 - 0.45 * sim(u)), lambda i, u, t, pts=pts: pts[i].normalized() * 0.55 + Y * 1.0,
                    R=sim, G=lambda u, v: v, B=k / 4, kama=0.16, nk=3))
for k in range(6):                         # meridyenler: çeperden öne bombeye kıvrılır, merkezde durur (ortası açık)
    a = k / 6 * math.tau + 0.5
    rad = V(math.cos(a), 0, math.sin(a))
    pts = []
    for i in range(10):
        u = i / 9
        th = u * 1.05                       # 0 çeper → ~60° (merkezin 0.6 m dışında durur)
        pts.append(rad * 1.4 * math.cos(th) + Y * (0.35 + 1.0 * math.sin(th)))
    kb.append(serit(pts, lambda u: 0.26 * (1 - 0.6 * u), lambda i, u, t, a=a: V(-math.sin(a), 0, math.cos(a)),
                    G=lambda u, v: 0.6 + 0.4 * v, B=0.5 + k * 0.08, kama=0.1, nk=3))
kur(birles(*kb), "kabuk")

# ---------------------------------------------------------------- ic: üç ince kesik halka (Godot'ta öne kayıp küçülür)
for h, r in enumerate([1.1, 0.82, 0.55]):
    ic = []
    n_p = 3 + h
    for k in range(n_p):
        a0 = k / n_p * math.tau + h * 0.6
        a1 = a0 + math.tau / n_p * 0.7
        pts = yay(O0, r, a0, a1, X, Z, n=12)
        ic.append(serit(pts, lambda u: 0.1, lambda i, u, t, pts=pts: pts[i].normalized() + Y * 0.6,
                        R=sim, G=lambda u, v: 0.4 * v, B=0.3 + 0.2 * h, nk=3))
    kur(birles(*ic), "ic%d" % h)

# ---------------------------------------------------------------- cek: ağza çekilen hava (kök dışta, uç ağızda)
ck = []
for k in range(10):
    a = k / 10 * math.tau + random.uniform(-0.15, 0.15)
    r0 = random.uniform(1.6, 2.3)
    pts = []
    for i in range(12):
        u = i / 11
        aa = a + 0.9 * u                     # hafif burgu
        r = r0 * (1 - u) ** 1.2 + 0.05
        pts.append(V(math.cos(aa) * r, 1.4 * (1 - u) ** 1.5 + 0.1, math.sin(aa) * r))
    ck.append(serit(pts, lambda u: 0.11 * (1 - 0.5 * u), lambda i, u, t, pts=pts: (pts[min(i, 10)]).cross(Y).normalized() if pts[min(i, 10)].length > 0.01 else X,
                    G=lambda u, v: 0.5, B=k / 10, nk=3))
kur(birles(*ck), "cek")

# ---------------------------------------------------------------- sok: güçlü dış halka (yarıçap 1)
sk = []
for k in range(5):
    a0 = k / 5 * math.tau + random.uniform(-0.1, 0.1)
    a1 = a0 + math.tau / 5 * 0.8
    pts = yay(O0, 1.0, a0, a1, X, Z, n=12)
    sk.append(serit(pts, lambda u: 0.3 * (1 - 0.4 * sim(u)), lambda i, u, t, pts=pts: pts[i].normalized() + Y * 0.35,
                    R=sim, G=lambda u, v: v, B=k / 5, kama=0.14, nk=3))
kur(birles(*sk), "sok")

# ---------------------------------------------------------------- iz: arkada içe yönelen şeritler (boy 1 m, Godot'ta uzar)
iz = []
for k in range(6):
    a = k / 6 * math.tau + 0.3
    pts = [V(math.cos(a) * 1.25 * (1 - 0.6 * u), -u, math.sin(a) * 1.25 * (1 - 0.6 * u)) for u in [i / 9 for i in range(10)]]
    iz.append(serit(pts, lambda u: 0.12 * (1 - 0.5 * u), lambda i, u, t, a=a: V(-math.sin(a), 0, math.cos(a)),
                    G=lambda u, v: 0.3, B=k / 6, nk=3))
kur(birles(*iz), "iz")

disa_aktar("futon_shinku_taigyoku")
if "--onizle" in sys.argv:
    onizle_f("futon_shinku_taigyoku", "fH", yerlesim={"ic0": (0, -0.3, 0), "ic1": (0, -0.1, 0), "ic2": (0, 0.1, 0), "iz": (0, -0.3, 0), "cek": (-5, 0, 0), "sok": (5, 0, 0)},
             acilar=[("on", (0, -12, 0), (0, 0, 0), 13.0), ("yan", (-0.5, 0.4, 12), (-0.5, 0.4, 0), 13.0), ("capraz", (8, -9, 5), (0, 0, 0), 14.0)])
