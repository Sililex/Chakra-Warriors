# Raiton: Amigumo v2 (Raiton rehberi kart 052, palet G): yere döşenen şimşek ağı (8 m).
# Merkezden dışarı 9 ince iletken tel (düzensiz açı, yere yatık kırıklar), onları bağlayan 4 düzensiz çevre halkası (komşu teller arası
# hafif içe sarkık köprüler), kesişimlerde küçük düğümler (ayrı parça: beklerken yalnız onlar titrer). R = merkezden uzaklık / 8
# (kurulumda içten dışa serilir), A = sönme sırası (önce ince halkalar, en son ana teller).
# Tetik: yerden hedefe kısa kalın kanal ("cak", 1 m, ileri ekseni boyunca uzatılır) + hedefte kısa yaylar.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r51_60_yardim import *

basla(52)
UP = Vector((0, 0, 1))
RMAX = 8.0

# ---------------------------------------------------------------- 1) radyal teller + çevre halkaları (tek parça "sert_ag")
N = 9
acilar = []
a = random.uniform(0, 0.5)
for k in range(N):
    acilar.append(a)
    a += math.tau / N * random.uniform(0.75, 1.25)
olc = math.tau / (a - acilar[0])
acilar = [acilar[0] + (x - acilar[0]) * olc for x in acilar]
HALKA = [1.7, 3.5, 5.5, 7.5]
uclar = [RMAX * random.uniform(0.9, 1.0) for _ in range(N)]
ag = Y()
# kesişim noktaları: tel k üzerinde halka h'nin noktası (biraz düzensiz)
kes = [[Vector((math.cos(acilar[k]) * hr * random.uniform(0.92, 1.08), math.sin(acilar[k]) * hr * random.uniform(0.92, 1.08), 0.0))
        for hr in HALKA] for k in range(N)]
for k in range(N):
    dk = Vector((math.cos(acilar[k]), math.sin(acilar[k]), 0))
    duraklar = [dk * 0.25] + kes[k] + [dk * uclar[k]]
    yol = []
    for p0, p1 in zip(duraklar[:-1], duraklar[1:]):
        parca = md_yol(p0, p1, 3, 0.16, dik=UP)
        yol += parca if not yol else parca[1:]
    for p in yol:
        p.z = 0.0
    ag.ekle(serit(yol, lambda u: 0.04 * (1.0 - 0.5 * u), 0.75, k / N, 0.03, uclar[k] / RMAX, a_fn=lambda u: 0.75 + 0.2 * (1 - u),
                  kat=2, oran0=0.45))
    # uca yakın kısa ince lifler (tel kopuğu değil, yerde dağılan iz)
    for _ in range(2):
        j = random.randint(len(yol) // 2, len(yol) - 2)
        t = (yol[j + 1] - yol[j]).normalized()
        d = (t + UP.cross(t) * random.choice((-1, 1)) * 0.9).normalized()
        q = md_yol(yol[j], yol[j] + d * random.uniform(0.5, 0.9), 2, 0.3, dik=UP)
        r = yol[j].length / RMAX
        ag.ekle(serit(q, lambda u: 0.012 * (1 - 0.8 * u), 0.0, random.random(), r, min(1.0, r + 0.1), a_fn=lambda u: 0.2, kat=2, oran0=0.4))
for h, hr in enumerate(HALKA):
    for k in range(N):
        p0, p1 = kes[k][h], kes[(k + 1) % N][h]
        m = (p0 + p1) * 0.5
        m = m * 0.9   # içe sarkık
        yol = md_yol(p0, m, 2, 0.12, dik=UP)[:-1] + md_yol(m, p1, 2, 0.12, dik=UP)
        for p in yol:
            p.z = 0.0
        ag.ekle(serit(yol, lambda u: 0.026, 0.35, random.random(), hr / RMAX, hr / RMAX, a_fn=lambda u, rv=random.random(): 0.35 + 0.25 * rv,
                      kat=2, oran0=0.45))
ag.kur("sert_ag", True)

# ---------------------------------------------------------------- 2) düğümler: kesişimlerde dört kollu küçük yıldız (dik kollu, yandan okunur)
dg = Y()
for k in range(N):
    for h in range(len(HALKA)):
        c = kes[k][h]
        faz = random.random()
        for j in range(4):
            aa = j / 4 * math.tau + random.uniform(-0.3, 0.3)
            ucn = c + Vector((math.cos(aa) * 0.28, math.sin(aa) * 0.28, random.uniform(0.08, 0.22)))
            yol = md_yol(c, ucn, 2, 0.3)
            dg.ekle(serit(yol, lambda u: 0.022 * (1 - 0.7 * u), 0.55, faz, c.length / RMAX, c.length / RMAX, kat=2))
dg.kur("sert_dugum", True)

# ---------------------------------------------------------------- 3) tetik kanalı: 1 m (+Y), kalın ana + iki kısa çatal
yol = md_yol(Vector((0, 0, 0)), Vector((0, 1, 0)), 3, 0.25)
ck = serit(yol, lambda u: 0.045 * (1 - 0.3 * u), 1.0, 0.1, 0.0, 1.0)
ck.ekle(dallar(yol, 2, 0.25, 0.6, w=0.02, u_aralik=(0.3, 0.7), ince=1))
ck.kur("sert_cak", True)

# ---------------------------------------------------------------- 4) hedefte kısa yaylar (bacaktan göğse)
h = Y()
for k in range(3):
    a0 = k / 3 * math.tau
    pts = [Vector((math.cos(a0 + i * 0.5) * 0.25, math.sin(a0 + i * 0.5) * 0.25, i * 0.18 + random.uniform(-0.05, 0.05))) for i in range(7)]
    h.ekle(serit(pts, lambda u: 0.016 * math.sin(math.pi * u) + 0.004, 0.45, random.random(), 0.0, 1.0))
h.kur("sert_isabet", True)

disa_aktar("raiton_amigumo")
if "--onizle" in sys.argv:
    onizle2("raiton_amigumo", "G", yerlesim={"sert_cak": (10, 0, 0.0), "sert_isabet": (10, -3, 0.5)},
            acilar=[("ust", (1, 0, 30), (1, 0, 0), 19.0), ("capraz", (-12, -12, 7), (0, 0, 0), 14.0)])
