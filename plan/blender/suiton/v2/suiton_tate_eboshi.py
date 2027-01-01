# Suiton: Tate Eboshi v2 (Suiton rehberi kart 053): kullanıcıyla birleşen yüksek başlıklı savunma dalgası. Palet W.
# Oynanış alanı (değişmez): kök, kullanıcının 2 m önünde; mermi yutma elipsoidi yanlara 8.5, ileri/geri 7.5, yukarı 9 m; itme 9 m.
# dis: at nalı biçimli kalın su başlığı (önde 9 m, yanlarda alçalır, arkası kullanıcıya açık), tepesi öne eğik ve kıvrık dudaklı;
#      önde göz hizasında (1.3-2.1 m) gerçek görüş boşluğu
# bant: görüş boşluğunu kesen 4 ince düşen su sütunu + boşluğun alt / üst dudakları
# akinti: su yüzeyinden kullanıcının yanına çekilen akıntı (oyunda aynalanıp iki yana)
# girdap: yutulan merminin yerinde küçük girdap; itme: yaklaşan bedende geniş itme kıvrımı; halka: çöküşte dışa yuvarlanan alçak sırt
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış: godot/data/fx_suiton_tate_eboshi.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s51_yardim import *

basla(53)

RX, RY = 7.6, 6.4                     # taban elipsi (yan, ileri)
TH0 = math.radians(118)               # arka açıklık sınırı (±)
NT, NS = 40, 16
SMAX = 1.22                           # s > 1: tepe dudağı


def yukseklik(th):
    f = math.cos(th / TH0 * math.pi * 0.5)
    return 6.4 + 2.6 * max(0.0, f) ** 1.2


def on_mu(th):
    return max(0.0, math.cos(th / TH0 * math.pi * 0.5)) ** 2


def nokta(th, s, ic):
    H = yukseklik(th)
    f = on_mu(th)
    ss = min(s, 1.0)
    rad = 1.0 - 0.62 * ss ** 1.5                                # yukarıda başlık gibi toplanır
    ileri = 1.6 * ss ** 2.4 * (0.4 + 0.6 * f)                     # tepe öne eğik
    h = H * ss
    if s > 1.0:                                                  # önde dudak: öne ve aşağı kıvrılır
        q = (s - 1.0) / (SMAX - 1.0)
        rad += 0.05 * q
        ileri += 1.3 * f * math.sin(q * math.pi * 0.6)
        h = H * (1.0 + 0.03 * f - (0.05 + 0.18 * f) * q ** 1.5)
    kal = (0.6 - 0.35 * ss) * (1.0 if s <= 1.0 else (1.0 - (s - 1.0) / (SMAX - 1.0) * 0.8))
    dal = 0.14 * math.sin(th * 7 + s * 5) * ss + 0.1 * noise.noise(Vector((th * 2, s * 3, 0.4)))
    r_ = rad + dal / 7.0 - (kal / 6.5 if ic else 0.0)
    return Vector((math.sin(th) * RX * r_, math.cos(th) * RY * r_ + ileri, h))


def bosluk(th, s):
    H = yukseklik(th)
    return abs(th) < math.radians(32) and 1.3 / H <= s <= 2.15 / H


y = Yap()
idx = {}
for ic in (0, 1):
    for i in range(NT + 1):
        th = -TH0 + 2 * TH0 * i / NT
        for j in range(NS + 1):
            s = j / NS * SMAX
            p = nokta(th, s, ic)
            u = s / SMAX
            kenar = min(i, NT - i) / NT
            ff = on_mu(th)
            yak = any(bosluk(th + dt, s + ds) for dt in (-0.06, 0.0, 0.06) for ds in (-0.05, 0.0, 0.05))
            g = 0.9 if (s > 1.1 and ff > 0.15) else (0.75 if kenar < 0.04 else (0.7 if yak else (0.62 if (s < 0.04) else 0.05)))
            idx[(ic, i, j)] = y.nokta(p, u, g, 0.5, (u, i / NT))
ys = [[bosluk(-TH0 + 2 * TH0 * (i + 0.5) / NT, (j + 0.5) / NS * SMAX) for j in range(NS)] for i in range(NT)]
for i in range(NT):
    for j in range(NS):
        if ys[i][j]:
            continue
        a, b, c, d = idx[(0, i, j)], idx[(0, i + 1, j)], idx[(0, i + 1, j + 1)], idx[(0, i, j + 1)]
        y.F.append((a, b, c, d))
        a, b, c, d = idx[(1, i, j)], idx[(1, i + 1, j)], idx[(1, i + 1, j + 1)], idx[(1, i, j + 1)]
        y.F.append((d, c, b, a))
        # boşluk kenarı / dış kenar duvarları
        for (di, dj, e0, e1) in ((-1, 0, (i, j), (i, j + 1)), (1, 0, (i + 1, j + 1), (i + 1, j)), (0, -1, (i + 1, j), (i, j)), (0, 1, (i, j + 1), (i + 1, j + 1))):
            ni, nj = i + di, j + dj
            dis_kenar = ni < 0 or ni >= NT or nj < 0 or nj >= NS
            if dis_kenar or ys[ni][nj]:
                if nj < 0:
                    continue   # taban: yere gömülü, kapak yok
                o0, o1 = idx[(0,) + e0], idx[(0,) + e1]
                i0, i1 = idx[(1,) + e0], idx[(1,) + e1]
                y.F.append((o0, o1, i1, i0))
y.G = list(y.G)
# G'yi kanal sırasına çevir: tup/kutle gibi değil, burada G köpük olarak yazıldı; B faz; A: tepe önce söner (çöküş)
y.B = [0.3 + 0.4 * uv[1] for uv in y.UV]
y.A = [1.0 - 0.75 * r for r in y.R]
y.R = [r * 0.9 for r in y.R]
kur(y, "dis")

# ---------------------------------------------------------------- bant: görüş boşluğunu kesen 3 düzensiz düşen su perdesi (yassı, S kıvrımlı)
B = []
for k, a_ in enumerate((-19, 3, 21)):
    th = math.radians(a_ + random.uniform(-3, 3))
    ust = nokta(th, 2.3 / yukseklik(th), 0)
    alt = nokta(th, 1.15 / yukseklik(th), 0)
    dis_ = Vector((math.sin(th), math.cos(th), 0))
    yan = Vector((math.cos(th), -math.sin(th), 0))
    pts = crr([ust, ust.lerp(alt, 0.35) + dis_ * 0.1 + yan * 0.05, ust.lerp(alt, 0.7) + dis_ * 0.06 - yan * 0.06, alt], 9)
    w = random.uniform(0.16, 0.28)
    t = tup(pts, lambda u, w=w: (w * (1.0 - 0.35 * math.sin(u * math.pi)), 0.06), m=6, bas=1.0, evre=k * 0.3)
    kanal(t, G=lambda p, r, uv: 0.75 if (r > 0.85 or abs(math.cos(uv[1] * math.tau)) > 0.93) else 0.05, B=k * 0.3, A=lambda p, r, uv: 1.0 - 0.5 * r)
    B.append(t)
kur(birlestir(*B), "bant")

# ---------------------------------------------------------------- akinti: 7 m yandaki su yüzeyinden kullanıcının yanına (kök (0,-2) yakını) kıvrılan kalın akıntı
pts = crr([Vector((7.0, -1.0, 0.0)), Vector((4.6, -2.6, 0.5)), Vector((2.2, -2.8, 1.4)), Vector((0.9, -2.2, 2.4)), Vector((0.6, -1.4, 3.4))], 22)
t = tup(pts, lambda u: (0.55 * (1 - 0.6 * u) + 0.05, 0.4 * (1 - 0.6 * u) + 0.04), m=8, bas=0.75, evre=0.2, dondur=2.0)
kanal(t, G=lambda p, r, uv: 0.8 if (abs(math.sin(uv[1] * math.tau)) > 0.92 or r > 0.9) else 0.05, B=0.2, A=lambda p, r, uv: 1.0 - 0.8 * r)
kur(t, "akinti")

# ---------------------------------------------------------------- girdap: düz üç kollu sarmal disk (Ø ~1.6), ortası çukur
G_ = []
for k in range(3):
    pts = []
    for i in range(14):
        u = i / 13
        a = k / 3 * math.tau + u * 3.6
        r = 0.08 + 0.72 * u
        pts.append(Vector((math.cos(a) * r, 0.18 * (1 - u) ** 2 - 0.05, math.sin(a) * r)))
    t = tup(pts, lambda u: (0.13 * (1 - u) ** 0.6 + 0.01, 0.05 * (1 - u) + 0.008), m=6, bas=1.0, evre=k / 3)
    kanal(t, G=lambda p, r, uv: 0.85 if r > 0.7 else 0.1, B=k / 3, A=lambda p, r, uv: 1.0 - 0.9 * r)
    G_.append(t)
kur(birlestir(*G_), "girdap")

# ---------------------------------------------------------------- itme: 2.6 m genişlikte öne kıvrılan dalga dudağı (yaklaşanı iten kıvrım)
I = []
NX, NY = 14, 10
iy = Yap()
for ic in (0, 1):
    for i in range(NX + 1):
        x = -1.3 + 2.6 * i / NX
        kx = 1.0 - (x / 1.3) ** 2
        for j in range(NY + 1):
            s = j / NY
            a = s * 2.2                                  # aşağıdan yukarı, sonra öne kıvrılır
            r = 0.9 * kx + 0.3
            yy = math.sin(a) * r * 0.7 + 0.25 * kx
            zz = (1 - math.cos(a)) * r * 0.9 if s < 0.6 else ((1 - math.cos(a)) * r * 0.9)
            kal = 0.14 * (1 - s) * kx + 0.02
            p = Vector((x, yy - (kal if ic else 0.0), zz + 0.0))
            g = 0.9 if s > 0.82 else (0.62 if abs(x) > 1.15 else 0.05)
            iy.nokta(p, s, g, 0.5, (s, i / NX))
nn = (NX + 1) * (NY + 1)
for i in range(NX):
    for j in range(NY):
        a = i * (NY + 1) + j
        iy.F.append((a, a + NY + 1, a + NY + 2, a + 1))
        iy.F.append((nn + a + 1, nn + a + NY + 2, nn + a + NY + 1, nn + a))
for i in range(NX):   # tepe kenarı kapağı
    a = i * (NY + 1) + NY
    iy.F.append((a, a + NY + 1, nn + a + NY + 1, nn + a))
iy.B = [0.6] * len(iy.V)
iy.A = [1.0 - 0.8 * r for r in iy.R]
kur(iy, "itme")

# ---------------------------------------------------------------- halka: çöküşte dışa yuvarlanan alçak sırt (yarıçap 1, oyunda ölçeklenir)
pts = [Vector((math.cos(i / 48 * math.tau), math.sin(i / 48 * math.tau), 0.0)) for i in range(49)]
h = Yap()
NR = 48
for i in range(NR + 1):
    a = i / NR * math.tau
    rad = Vector((math.cos(a), math.sin(a), 0))
    dl = 1.0 + 0.04 * math.sin(a * 5) + 0.03 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.5)))
    prof = [(-0.12, 0.0), (-0.06, 0.07), (0.02, 0.12), (0.08, 0.1), (0.1, 0.05), (0.09, 0.0)]
    for j, (dr, dz) in enumerate(prof):
        p = rad * (dl + dr) + Vector((0, 0, dz * (1.0 + 0.3 * math.sin(a * 3))))
        h.nokta(p, j / 5, 0.9 if j in (3, 4) else 0.05, 0.5, (j / 5, i / NR))
for i in range(NR):
    for j in range(5):
        a = i * 6 + j
        h.F.append((a, a + 1, a + 7, a + 6))
h.B = [0.5] * len(h.V)
h.A = [1.0 - 0.6 * r for r in h.R]
kur(h, "halka")

print("UCGEN (bölmeden önce)", ucgen_say())

# ---------------------------------------------------------------- ıslak toprak izi (kesik kenarlı koyu leke, iki ton)
S = 128
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z)
        a = math.atan2(z, x)
        sinir = 0.74 + 0.14 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 2.3))) + 0.05 * math.sin(a * 6)
        n2 = noise.noise(Vector((x * 4, z * 4, 5.1)))
        i = (yy_ * S + xx) * 4
        if r < sinir + 0.04 * n2:
            ic = r / sinir < 0.7 + 0.15 * n2
            px[i:i + 4] = [0.04, 0.06, 0.07, 0.62] if ic else [0.06, 0.08, 0.09, 0.45]
disa_aktar("suiton_tate_eboshi", {"islak": (S, px)})
if "--onizle" in sys.argv:
    onizle_su("suiton_tate_eboshi", "W", yerlesim={"girdap": (12, 0, 2), "itme": (12, -4, 0), "halka": (12, 5, 0)},
              acilar=[("on", (0, 22, 4.5), (0, 0, 4), 22.0), ("arka", (2, -22, 6), (0, 0, 3.5), 22.0),
                      ("capraz", (-16, 14, 9), (2, 0, 3), 26.0), ("parca", (12, -14, 5), (12, 0, 1), 10.0)])
