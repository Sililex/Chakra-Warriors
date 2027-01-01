# Katon: Hōsenka Tsumabeni v2 (Katon rehberi kart 21): alev kabuğu içinde YILDIZ AĞZI bir an görünen şurikenler.
# suriken: dört kollu, ortası delik, ince çelik yıldız (kendi çelik paleti; kenar açık, göbek koyu; dönme ekseni +Z = Godot +Y).
# kabuk: şurikeni saran yassı alev halkası + dönüş düzlemine yatmış, teğet savrulan 5 ince uzun dil (fırıldak); ortası açık.
# giysi: güdüme geçen şurikenin arkasında ince alev kuyruğu. soyulma: çarpmada kesme yönüne savrulan kavisli kabuk şeridi.
# Altı atış 2.500 üçgeni paylaşır. Çıkış: godot/data/fx_katon_hosenka_tsumabeni.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from k16_22_yardim import *

ID = "katon_hosenka_tsumabeni"
basla(21)

# ---------------------------------------------------------------- 1) şuriken: 4 kollu yıldız, delikli, kalınlık 0.016 (XY düzlemi)
sy = Yap()
RO, RI, RH, T = 0.2, 0.055, 0.022, 0.008
dis, ic = [], []
N = 8
for i in range(N):
    a = i / N * math.tau + math.pi / 4
    r = RO if i % 2 == 0 else RI
    # kollar hafif çengelli (kanat kenarı kavisli): uç noktası dönüş yönünde 10° kaydırılır
    if i % 2 == 0:
        a += math.radians(10)
    dis.append((math.cos(a) * r, math.sin(a) * r, 1.0 if i % 2 == 0 else 0.55))
    ah = i / N * math.tau + math.pi / 4
    ic.append((math.cos(ah) * RH, math.sin(ah) * RH))
for z, s in ((T, 1), (-T, -1)):
    do = [sy.nokta(Vector((x, y, z)), 0.0, 0.0, b, (0.5 + x, 0.5 + y)) for x, y, b in dis]
    di = [sy.nokta(Vector((x, y, z * 0.6)), 0.0, 0.0, 0.15, (0.5 + x, 0.5 + y)) for x, y in ic]
    for i in range(N):
        j = (i + 1) % N
        f = (do[i], do[j], di[j], di[i])
        sy.F.append(f if s > 0 else tuple(reversed(f)))
# yan kenarlar (dış çevre ve delik çeperi)
for i in range(N):
    j = (i + 1) % N
    x0, y0, b0 = dis[i]; x1, y1, b1 = dis[j]
    q = [sy.nokta(Vector((x0, y0, T)), 0.0, 0.0, b0, (0, 0)), sy.nokta(Vector((x1, y1, T)), 0.0, 0.0, b1, (1, 0)),
         sy.nokta(Vector((x1, y1, -T)), 0.0, 0.0, b1, (1, 1)), sy.nokta(Vector((x0, y0, -T)), 0.0, 0.0, b0, (0, 1))]
    sy.F.append(tuple(reversed(q)))
sy.kur("suriken")

# ---------------------------------------------------------------- 2) kabuk: yassı alev halkası + teğet savrulan 5 ince uzun dil (dönüş düzleminde)
random.seed(211)
kb = Yap()
halka = [Vector((math.cos(i / 20 * math.tau) * 0.33, math.sin(i / 20 * math.tau) * 0.33, 0.02 * math.sin(i * 1.9))) for i in range(22)]
hk = tup(halka, lambda u: (0.11, 0.15), m=7, bas=1.0, ton=0.75, evre=0.2, kapa_bas=False)
r_kanal(hk, lambda r, p: 0.15)
kb.ekle(hk)
for k in range(5):
    a = k / 5 * math.tau + random.uniform(-0.15, 0.15)
    pts = []
    for i in range(9):
        u = i / 8
        aa = a - 1.6 * u                       # dönüşün tersine geriye savrulur (fırıldak)
        rr = 0.32 + 0.55 * u
        pts.append(Vector((math.cos(aa) * rr, math.sin(aa) * rr, 0.04 * math.sin(u * 4 + k))))
    t_ = tup(pts, lambda u: (0.045 * (1 - u) ** 0.8 + 0.004, 0.13 * (1 - u) ** 0.8 + 0.006), m=5, bas=1.0, ton=0.55, evre=random.random())
    kb.ekle(t_)
for k in range(4):                             # halkadan yukarı-aşağı kısa diller (yandan bakınca kabuk dolu görünür)
    a = k / 4 * math.tau + 0.4
    for s in (-1, 1):
        p0 = Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, 0))
        pts = [p0, p0 + Vector((math.cos(a - 0.4) * 0.08, math.sin(a - 0.4) * 0.08, s * 0.12)), p0 + Vector((math.cos(a - 0.8) * 0.18, math.sin(a - 0.8) * 0.18, s * 0.2))]
        kb.ekle(tup(pts, lambda u: (0.06 * (1 - u) + 0.004, 0.08 * (1 - u) + 0.004), m=4, ton=0.5))
kb.kur("kabuk")

# ---------------------------------------------------------------- 3) giysi: güdümdeki şurikenin ardındaki ince alev kuyruğu (-Y geri) + ince halka
gy = Yap()
for k in range(3):
    a = k / 3 * math.tau
    pts = [Vector((math.cos(a) * 0.12 + 0.08 * math.sin(i * 0.9 + k) * i / 7, -0.9 * i / 7 - 0.05, math.sin(a) * 0.06)) for i in range(8)]
    gy.ekle(tup(pts, lambda u: (0.06 * (1 - u) ** 0.8 + 0.004, 0.1 * (1 - u) ** 0.8 + 0.004), m=5, ton=0.6, evre=k * 0.3))
gy.kur("giysi")

# ---------------------------------------------------------------- 4) soyulma: kavisli kabuk şeridi (yarım halka parçası, uçları kıvrık)
random.seed(214)
pts = [Vector((math.cos(a) * 0.35, math.sin(a) * 0.35, 0.05 * math.sin(a * 3))) for a in [i / 10 * math.pi * 0.9 for i in range(11)]]
so = tup(pts, lambda u: (0.08 * (1 - abs(u - 0.4)) + 0.01, 0.12 * (1 - abs(u - 0.4)) + 0.01), m=5, bas=1.0, ton=0.55, evre=0.3)
so.kur("soyulma")

# ---------------------------------------------------------------- 5) yere düşen alev topunun küçük patlak dili (6 kısa dil, yarıçap 0.5)
random.seed(215)
pt = Yap()
for k in range(6):
    a = k / 6 * math.tau + random.uniform(-0.2, 0.2)
    d = Vector((math.cos(a), math.sin(a), 0.7)).normalized()
    pt.ekle(tup(egri(Vector((0, 0, 0)), d, random.uniform(0.6, 1.0), 0.0, n=6, dalga=0.3, evre=random.random()),
                lambda u: (0.12 * (1 - u) ** 0.8 + 0.006, 0.09 * (1 - u) ** 0.8 + 0.006), m=5, bas=0.6, ton=0.6))
pt.kur("patlak")

CELIK = ["E9EEF2", "9AA3AB", "3C4248"]
disa_aktar(ID, {"yanik": iz_dokusu(128, 21.0)})
if "--onizle" in sys.argv:
    onizle2(ID, "F", yerlesim={"suriken": (0, 0, 0), "kabuk": (0, 0, 0), "giysi": (2, 0, 0), "soyulma": (3.2, 0, 0), "patlak": (-2.2, 0, 0)},
            renkler={"suriken": CELIK},
            acilar=[("ust", (0.3, 0, 8), (0.3, 0, 0), 7.0), ("capraz", (-2, -3, 2), (0.3, 0, 0), 5.0), ("yakin", (0.4, -0.6, 1.6), (0, 0, 0), 1.4)])
