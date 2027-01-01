# Tenrō Kaken v2 (Katon rehberi kart 66, palet P = mavi chakra + ateş; kaynak refs/kusa/Heavenly_Prison_Fire_Sword.png, Blood Prison):
# uzatılan avucun önünde mavi chakra halkaları döner, sıkışıp iri bir alev kütlesine, oradan ileri uzanan ağır alev bıçağına döner;
# kök mavi kalır. Saplanınca hedefin sırtından alev fışkırır, bedenini sarar.
#   halka   kesik kenarlı mavi chakra halkası (üç yay parçası, sarmal kıvrık)         palet M
#   kok     bıçağın avuçtaki mavi kökü: avucu saran, ileri sivrilen kısa yaka         palet M
#   kutle   avuç önünde sıkışan iri alev kütlesi                                     palet F
#   kilic   ileri uzanan yassı alev bıçağı (2.3 m): kenarları geriye akan dişli, içinde koyu hilal kıvrımları
#   sirt    sırttan fışkıran alev: ileri (+Y) açılan, uçları yukarı kıvrılan beş kalın dil
#   sarma   bedeni saran alev: ayaktan göğse sarmal tırmanan diller (yarıçap 1, boy 1; Godot'ta hedef boyuna ölçeklenir)
# Eksen: +Y = avucun / bıçağın ileri yönü (Godot -Z), +Z yukarı. Çıkış godot/data/fx_tenro_kaken.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(66)

# ---------------------------------------------------------------- 1) chakra halkası: XZ düzleminde (eksen +Y), üç kesik yay, kalınlığı yayın sonunda incelir
h = Yap()
for k in range(3):
    a0 = k / 3 * math.tau
    pts = []
    for i in range(12):
        u = i / 11
        a = a0 + u * math.tau * 0.27
        r = 1.0 + 0.06 * math.sin(u * 4 + k)
        pts.append(Vector((math.cos(a) * r, 0.08 * math.sin(u * math.pi) - 0.05 * u, math.sin(a) * r)))
    h.ekle(tup(pts, lambda u: (0.09 * (1 - u) ** 0.5 + 0.01, 0.04 * (1 - u) ** 0.5 + 0.005), m=5, bas=1.0, ton=0.75, evre=k * 0.3))
h.kur("halka")

# ---------------------------------------------------------------- 2) mavi kök: avucu saran kısa yaka, ileri sivrilir (bıçağın içine girer)
kk = Yap()
for k in range(5):
    a = k / 5 * math.tau
    pts = [Vector((math.cos(a + u * 1.4) * (0.3 - 0.2 * u), -0.12 + 0.62 * u, math.sin(a + u * 1.4) * (0.24 - 0.16 * u))) for u in [i / 6 for i in range(7)]]
    kk.ekle(tup(pts, lambda u: (0.11 * (1 - u) ** 0.7 + 0.01, 0.045 * (1 - u) ** 0.7 + 0.01), m=5, bas=1.0, ton=0.6, evre=k * 0.2))
kk.kur("kok")

# ---------------------------------------------------------------- 3) avuç önü alev kütlesi (önü basık, arkası loblu)
km = kutle("kutle", 0.3, -0.35, 0.3, 0.78, loblar=5, kivrim=6, lob_guc=0.25, kiv_guc=0.06, gurultu=0.06, m=12, n=8, basik=0.6, evre=0.4)
km.V = [Vector((v.x, -v.y + 0.25, v.z)) for v in km.V]    # basık yüz avuçta, loblar öne: kütle bıçağa akar
km.kur("kutle")

# ---------------------------------------------------------------- 4) bıçak: yassı (yatay geniş, dikey ince), kökte kalın kütle, uca sivrilen; kenar dişleri geriye akar
B = Yap()
L = 2.3
NB, NC = 18, 10
halka = []
for i in range(NB + 1):
    u = i / NB
    y = 0.25 + L * u
    gen = 0.34 * min(1.0, (u / 0.12) ** 0.6) * (1 - u) ** 0.8 + 0.03
    kal = 0.065 * (1 - u) ** 0.9 + 0.008
    hk = []
    for j in range(NC):
        a = j / NC * math.tau
        x = math.cos(a) * gen
        z = math.sin(a) * kal + 0.04 * math.sin(u * 3.0) * (1 - u)
        # koyu hilal kıvrımları: bıçak yüzünde yay biçimli koyu bantlar (kaynak karedeki iç kıvrımlar)
        hil = 0.0
        for (yc, xc, r0) in ((0.65, 0.05, 0.22), (1.25, -0.04, 0.16), (1.75, 0.03, 0.1)):
            d = math.hypot((y - yc) * 1.0, (x - xc) * 1.6)
            if abs(d - r0) < 0.035 and (y - yc) < 0.02:
                hil = 1.0
        orta = 1 - abs(math.cos(a)) ** 0.5            # yassı yüzün ortası (kenar 0)
        ton = 0.36 + 0.28 * orta * (1 - u) + 0.3 * u - 0.42 * hil
        hk.append(B.nokta(Vector((x, y, z)), u * 0.7, 0.4, ton, (u, j / NC)))
    halka.append(hk)
for i in range(NB):
    for j in range(NC):
        B.F.append((halka[i][j], halka[i][(j + 1) % NC], halka[i + 1][(j + 1) % NC], halka[i + 1][j]))
uc = B.nokta(Vector((0, 0.25 + L + 0.15, 0)), 0.75, 0.4, 0.95, (1.0, 0.5))
for j in range(NC):
    B.F.append((halka[-1][j], halka[-1][(j + 1) % NC], uc))
kb = B.nokta(Vector((0, 0.18, 0)), 0.0, 0.4, 0.8, (0.0, 0.5))
for j in range(NC):
    B.F.append((halka[0][(j + 1) % NC], halka[0][j], kb))
# kenar dişleri: iki yanda, kökten uca, geriye (−Y) yatık alev dişleri
for s in (-1, 1):
    for k in range(6):
        u = 0.08 + k * 0.14
        y = 0.25 + L * u
        gen = 0.34 * min(1.0, (u / 0.12) ** 0.6) * (1 - u) ** 0.8 + 0.03
        p0 = Vector((s * gen * 0.85, y, 0))
        boy = 0.38 * (1 - u) + 0.08
        pts = [p0 + Vector((s * boy * 0.55 * w, -boy * w + 0.05 * math.sin(w * 3), 0.03 * w)) for w in [i / 4 for i in range(5)]]
        B.ekle(tup(pts, lambda w, b=boy: (0.07 * (1 - w) + 0.005, 0.025 * (1 - w) + 0.004), m=4, bas=1.0, ton=0.45, evre=random.random()))
B.kur("kilic")

# ---------------------------------------------------------------- 5) sırttan fışkıran alev: ileri (+Y) açılan, uçları yukarı kıvrılan diller
sr = Yap()
for k in range(5):
    a = k / 5 * math.tau + 0.3
    yan = Vector((math.cos(a), 0, math.sin(a)))
    boy = random.uniform(1.4, 2.0)
    pts = []
    for i in range(8):
        u = i / 7
        pts.append(yan * (0.5 * u ** 0.8) + Vector((0, boy * u, 0.45 * u ** 2)))
    sr.ekle(tup(pts, lambda u: (0.24 * (1 - u) ** 0.7 + 0.01, 0.24 * (1 - u) ** 0.7 + 0.01), m=6, bas=0.55, ton=0.62 if k % 2 else 0.48, evre=random.random(), dondur=1.0))
sr.ekle(kutle("_", 0.2, -0.3, 0.26, 0.9, loblar=4, kivrim=5, m=10, n=6, evre=0.7))   # çıkış ağzı: sıcak öbek
sr.kur("sirt")

# ---------------------------------------------------------------- 6) bedeni saran alev: ayaktan yukarı sarmal tırmanan diller (yarıçap 1, boy 1)
sm = Yap()
for k in range(6):
    a0 = k / 6 * math.tau
    pts = []
    for i in range(9):
        u = i / 8
        a = a0 + u * 1.6
        r = 1.0 - 0.25 * u
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 1.05 * u)))
    sm.ekle(tup(pts, lambda u: (0.32 * (1 - u) ** 0.7 + 0.01, 0.32 * (1 - u) ** 0.7 + 0.01), m=5, bas=0.4, ton=0.55, evre=random.random(), dondur=0.6))
sm.kur("sarma")

disa_aktar("tenro_kaken")
if "--onizle" in sys.argv:
    import k65_onizle
    k65_onizle.onizle("tenro_kaken", "F",
                      yerlesim={"halka": (0, 0.2, 0), "sirt": (3.2, 0, 0), "sarma": (5.2, 0, -1.0)},
                      renkler={"halka": "M", "kok": "M"},
                      acilar=[("yan", (2.6, 1.2, 9), (2.6, 1.2, 0), 7.0), ("capraz", (-2.5, -2.5, 2.2), (0.6, 1.2, 0), 4.0)])
