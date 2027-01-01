# Katon: Gōka Senpū v2 (Katon rehberi kart 40, palet F): dar ayaklı, yukarı genişleyen uzun alev hortumu (boy ~14 m, tepe yarıçapı ~5 m).
# hortum: beş yassı sarmal şerit; altta sık sargı (dar adım), üstte geniş; ortada ince boşluk (içi dolu değil).
# ust: tepe kenarından merkezden KAÇARAK dışa ve aşağı kıvrılan kopuk diller (oyunda rüzgârla sökülür).
# taban: zemine oturan dönen halka (dönüş en son durur). parca: tepeden kopup savrulan kıvrık parça. iz dokusu: sarmal yanık.
# Kaen Senpū'dan ayrımı: dikey, uzun, huni profili (Kaen Senpū bel hizasında alçak yatay etek). Çıkış: godot/data/fx_katon_goka_senpu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(40)
H = 14.0


def yari(h):          # huni profili: dar ayak, yukarı doğru genişler
    return 0.55 + 4.4 * (h / H) ** 1.7


# ---------------------------------------------------------------- 1) hortum: beş sarmal şerit (altta sık, üstte geniş adım)
g = Yap()
for s in range(5):
    pts = []
    a0 = s / 5 * math.tau
    N = 44
    a = a0
    for i in range(N):
        u = i / (N - 1)
        h = H * u ** 1.15
        # açısal adım: altta sık (çok tur), üstte seyrek
        a += (0.42 - 0.27 * u)
        r = yari(h) * (1.0 + 0.06 * math.sin(u * 13 + s))
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, h)))
    gen = lambda u: (0.32 + 1.15 * u ** 1.2, 0.32 + 1.15 * u ** 1.2)   # şerit genişliği yukarı açılır
    g.ekle(tup(pts, lambda u: (0.3 + 1.0 * u ** 1.3, 0.3 + 1.0 * u ** 1.3), m=6, bas=0.22, ton=0.62 - 0.08 * (s % 2), evre=s * 0.2, dondur=1.2))
g.kur("hortum")

# ---------------------------------------------------------------- 2) tepe dilleri: kenardan dışa kaçıp aşağı kıvrılan, kopuk uçlar
u_ = Yap()
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.2, 0.2)
    h0 = H * random.uniform(0.82, 0.98)
    r0 = yari(h0)
    pts = []
    boy = random.uniform(2.0, 3.6)
    for i in range(9):
        u = i / 8
        r = r0 + boy * u
        z = h0 + 1.4 * math.sin(u * 2.2) - 1.6 * u ** 2
        aa = a + 0.5 * u
        pts.append(Vector((math.cos(aa) * r, math.sin(aa) * r, z)))
    u_.ekle(tup(pts, lambda u: (0.55 * (1 - u) ** 0.8 + 0.02, 0.55 * (1 - u) ** 0.8 + 0.02), m=6, bas=0.35, ton=0.45, dondur=0.8))
u_.kur("ust")

# ---------------------------------------------------------------- 3) taban halkası: zemine yatık, aynı yönde dönen kısa diller (yarıçap ~1.3)
t = Yap()
for k in range(10):
    a = k / 10 * math.tau
    pts = []
    for i in range(8):
        u = i / 7
        aa = a + 0.9 * u
        r = 0.6 + 0.9 * u
        pts.append(Vector((math.cos(aa) * r, math.sin(aa) * r, 0.05 + 0.55 * u ** 1.5)))
    t.ekle(tup(pts, lambda u: (0.28 * (1 - u) ** 0.8 + 0.01, 0.28 * (1 - u) ** 0.8 + 0.01), m=6, bas=0.4, ton=0.7))
cember = [Vector((math.cos(i / 30 * math.tau) * 0.75, math.sin(i / 30 * math.tau) * 0.75, 0.08)) for i in range(32)]
t.ekle(tup(cember, lambda u: (0.22, 0.22), m=6, bas=0.5, ton=0.8))
t.kur("taban")

# ---------------------------------------------------------------- 4) kopan parça (+Y yönünde savrulur)
yol = egri(Vector((0, 0, 0)), Vector((0.2, 1.0, 0.3)).normalized(), 1.4, 1.5, n=8, dalga=0.5, evre=0.4)
tup(yol, lambda u: (0.35 * (1 - u) ** 0.8 + 0.01, 0.35 * (1 - u) ** 0.8 + 0.01), m=6, bas=0.4, ton=0.5).kur("parca")

bpy.context.view_layer.update()

# ---------------------------------------------------------------- sarmal yanık izi
S = 256
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z)
        a = math.atan2(z, x)
        i = (yy_ * S + xx) * 4
        kol = math.sin(a * 3 + r * 9.0)
        if r < 0.25:
            px[i:i + 4] = [0.06, 0.04, 0.03, 0.92]
        elif r < 0.9 and kol > 0.35 - 0.5 * (1 - r):
            ton = 0.08 if r < 0.6 else 0.16
            px[i:i + 4] = [ton * 1.3, ton * 0.85, ton * 0.55, 0.85 if r < 0.75 else 0.6]
disa_aktar("katon_goka_senpu", {"iz": (S, px)})
if "--onizle" in sys.argv:
    from grup_onizle import grup_onizle
    grup_onizle("katon_goka_senpu", "F", {"hortum": ["hortum", "ust", "taban"]}, olcek={"hortum": 32.0}, yuk={"hortum": 7.0},
                acilar=("yan", "capraz", "ust"))
