# Kirin v2 (Raiton rehberi kart 022, palet G; kaynak refs/kirin/Kirin.png + Kirin2.png): fırtına tabanından dalan yıldırım ejderi.
# Ejder: mavi dolgulu kafa / gövde (opak, kendi ışığıyla) + üstünde beyaz çekirdekli şimşek konturları (çene, dişler, kaş, boynuz, yele, ön ayaklar).
# R sırası = görünme sırası: boynuz ve kaşlar önce (buluttaki akımlardan çıkar), sonra kafa, en son gövde; sönüm gövdeden başlar.
# Bulut: düz, loblu, koyu fırtına tabanı (sahne ışığı alır) + altındaki dallanan damarlar + altı yerel vurgu.
# Darbe: tek dik kanal (sütun) + iki yatay halka (Kirin2.png) + zemine yayılan çatallı kökler + yükselen toz + kaya kırıntısı + yanık dokusu.
# Eksen: +Y burun (Godot -Z), +Z yukarı. Çıkış godot/data/fx_kirin.bin. Önizleme: -- --onizle (yerden, yukarıdan; gündüz + gece; 60 kare/sn şerit)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r21_yardim import *

ID = "kirin"
KB = 1.5   # kafa ölçeği (gövdeye göre büyük: yerden çene okunsun)
basla(22)
rng = random.Random(22)


def dolgu(y, v=0.16):
    """opak dolgu: kesit bandı sabit (oyunda ana renk), titreşmez"""
    y.UV = [(uv[0], v) for uv in y.UV]
    y.G = [1.0] * len(y.V)
    return y


def boru(yol, r_fn, M=10, r_sira=(0.0, 1.0), yassi=1.0):
    """yol boyunca kapalı gövde (paralel taşınan çerçeve); r_fn(u) yarıçap; R = r_sira aralığında"""
    n = len(yol)
    t0 = (yol[1] - yol[0]).normalized()
    a, b = (lambda q: (q[0], q[1]))(__import__("r21_yardim")._dik(t0))
    hk = []
    for i in range(n):
        u = i / (n - 1)
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        a = (a - t * a.dot(t)).normalized(); b = t.cross(a).normalized()
        r = r_fn(u)
        hk.append([yol[i] + (a * math.cos(j / M * math.tau) * r + b * math.sin(j / M * math.tau) * r * yassi) for j in range(M)])
    rs = r_sira
    return loft(hk, True, r_fn=lambda u, v, p: rs[0] + (rs[1] - rs[0]) * u)


def kontur(yol, gen, r0, r1, g=1.0, sap=0.015, n_alt=2):
    """konturu kırık şimşek çizgisine çevir (her parça küçük kırıklarla)"""
    p2 = [yol[0]]
    for i in range(1, len(yol)):
        z = zikzak(yol[i - 1], yol[i], n=n_alt, sap=sap * 6, rng=rng, keskin=0.9)
        p2 += z[1:]
    return kanal(p2, gen, g=g, faz=rng.random(), r0=r0, r1=r1, uc=0.4, kok=0.8, a_fn=lambda u: 0.75 - 0.4 * u)


# ======================================================================== EJDER KAFASI (boy ~8.5 m)
def kesit(y):
    """y (arka -3 .. burun +4.4): (cx, cz, rx, rz_ust)"""
    u = (y + 3.0) / 7.4
    rx = 1.75 * (1.0 - 0.72 * u ** 1.3) + 0.12 * math.exp(-((y - 0.4) / 0.6) ** 2)   # elmacık kabarığı
    rz = 1.45 * (1.0 - 0.66 * u ** 1.1)
    # burun köprüsü incelir, burun ucu genişleyip kabarır (kutu değil ejder burnu)
    rx = rx * (1.0 - 0.26 * math.exp(-((u - 0.70) / 0.13) ** 2)) + 0.24 * math.exp(-((u - 0.92) / 0.06) ** 2)
    rz = rz * (1.0 - 0.30 * math.exp(-((u - 0.68) / 0.14) ** 2)) + 0.24 * math.exp(-((u - 0.91) / 0.06) ** 2)
    cz = 0.15 - 0.55 * u
    return 0.0, cz, rx, rz


hk = []
for i in range(29):
    y = -3.0 + 7.4 * i / 28
    cx, cz, rx, rz = kesit(y)
    def boz(a, y=y):
        k = 1.0
        if math.sin(a) > 0.2 and -0.3 < y < 1.3:
            k += 0.12 * math.sin(a) ** 4     # kaş kabarığı
        if math.sin(a) < -0.3:
            k *= 0.55                         # üst çene altı düz (ağız)
        return k
    hk.append(elips_halka((cx, y, cz), rx, rz, M=14, bozul=boz))
ust = dolgu(loft(hk, True, r_fn=lambda u, v, p: 0.35 + 0.15 * u))

# alt çene: menteşe (y -1.2, z -0.6), ~32° açık
hk = []
for i in range(11):
    y = -1.6 + 5.4 * i / 10
    u = i / 10
    hk.append(elips_halka((0, y, -0.35), 1.25 * (1 - 0.6 * u) + 0.05, 0.42 * (1 - 0.5 * u) + 0.04, M=10))
alt = dolgu(loft(hk, True, r_fn=lambda u, v, p: 0.38 + 0.1 * u))
for i, p in enumerate(alt.V):
    q = p - Vector((0, -1.2, -0.6))
    alt.V[i] = Vector((0, -1.2, -0.6)) + Matrix.Rotation(math.radians(-32), 3, 'X') @ q

# boynuzlar: alından geriye ve yukarı kıvrık uzun, sivri
bo = Y()
for s in (-1, 1):
    yol = [Vector((0.55 * s, -0.6, 1.05)), Vector((0.95 * s, -2.2, 1.9)), Vector((1.35 * s, -3.9, 2.7)), Vector((1.5 * s, -5.6, 3.9)), Vector((1.3 * s, -6.6, 5.0))]
    bo.ekle(boru(yol, lambda u: 0.34 * (1 - u) ** 0.9 + 0.02, M=8, r_sira=(0.0, 0.12)))
# yanak dikenleri: elmacıktan geriye açılan üçer sivri (yandan ve yerden ejder silueti)
for s in (-1, 1):
    for j in range(3):
        k0 = Vector((1.35 * s, -1.2 - 0.5 * j, 0.45 - 0.55 * j))
        yol = [k0, k0 + Vector((0.75 * s, -0.7, 0.15 - 0.1 * j)), k0 + Vector((1.25 * s, -1.9 + 0.25 * j, 0.55 - 0.35 * j)), k0 + Vector((1.45 * s, -3.0 + 0.5 * j, 1.05 - 0.6 * j))]
        bo.ekle(boru(yol, lambda u: 0.36 * (1 - u) ** 0.8 + 0.015, M=8, r_sira=(0.05, 0.2), yassi=0.55))
dolgu(bo)
bas = Y().ekle(ust).ekle(alt).ekle(bo)
bas.don((KB, KB, KB))
bas.kur("ejder_bas")
# ağız boşluğu: iki çene arasında koyu iç (yerden bakınca çene ve dişler okunur)
ag = []
for i in range(9):
    y = -1.0 + 4.4 * i / 8
    cx, cz, rx, rz = kesit(y)
    u = (y + 1.6) / 5.4
    lr = 1.25 * (1 - 0.6 * u) + 0.05
    lo = Vector((0, -1.2, -0.6)) + Matrix.Rotation(math.radians(-32), 3, 'X') @ (Vector((0, y, -0.35 + 0.3)) - Vector((0, -1.2, -0.6)))
    ag.append([Vector((-0.8 * rx, y, cz - 0.42 * rz)), Vector((0.8 * rx, y, cz - 0.42 * rz)), Vector((0.75 * lr, lo.y, lo.z)), Vector((-0.75 * lr, lo.y, lo.z))])
agiz = loft(ag, True, r_fn=lambda u, v, p: 0.32)
agiz.UV = [(0.5, 0.02)] * len(agiz.V)
agiz.don((KB, KB, KB))
agiz.kur("sert_agiz", True)

# ======================================================================== GÖVDE + ÖN AYAKLAR (dolgu): ensenin arkasından buluta S kıvrımı
GOVDE = [Vector(p) for p in ((0, -2.6, 0.3), (0.6, -5.0, 1.6), (2.6, -8.0, 4.4), (1.2, -11.5, 8.6), (-2.2, -14.0, 12.4), (-1.6, -17.5, 16.6), (1.4, -20.0, 20.0), (0.6, -22.5, 23.5))]
from importlib import import_module
GV = import_module("k16_22_yardim").puruzsuz(GOVDE, 26)
gv = dolgu(boru(GV, lambda u: 1.35 * (1 - 0.65 * u) + 0.12, M=10, r_sira=(0.45, 1.0)))
AYAK = []
for s in (-1, 1):
    yol = [Vector((0.9 * s, -3.6, -0.6)), Vector((2.6 * s, -2.2, -2.0)), Vector((3.4 * s, -0.6, -3.6)), Vector((3.2 * s, 0.8, -4.6))]
    yol = import_module("k16_22_yardim").puruzsuz(yol, 8)
    AYAK.append(yol)
    gv.ekle(dolgu(boru(yol, lambda u: 0.62 * (1 - 0.45 * u), M=8, r_sira=(0.4, 0.5))))
gv.kur("ejder_govde")

# ======================================================================== ŞİMŞEK KONTURLARI (beyaz çekirdek): yalnız kafa + ön ayak + gövde hatları
H = Y()
W = 0.16
# kafa: üst sırt, iki yan hat, ağız çizgisi
for a_, r0 in ((math.pi / 2, 0.22), (0.15, 0.3), (math.pi - 0.15, 0.3), (-0.45, 0.34), (math.pi + 0.45, 0.34)):
    yol = []
    for i in range(12):
        y = -3.0 + 7.3 * i / 11
        cx, cz, rx, rz = kesit(y)
        k = 1.06 * (1.12 if math.sin(a_) > 0.2 and -0.3 < y < 1.3 else 1.0) * (0.55 if math.sin(a_) < -0.3 else 1.0)
        yol.append(Vector((cx + math.cos(a_) * rx * 1.04, y, cz + math.sin(a_) * rz * k)))
    H.ekle(kontur(yol, W, r0, r0 + 0.12))
# alt çene kenarı + dişler (V kırıkları, iki sıra)
cene = []
for s in (-1, 1):
    yol = []
    for i in range(10):
        u = i / 9
        y = -1.2 + 4.3 * u
        p = Vector((s * (1.25 * (1 - 0.6 * u) + 0.1), y, -0.35 + 0.42 * (1 - 0.5 * u)))
        q = p - Vector((0, -1.2, -0.6))
        yol.append(Vector((0, -1.2, -0.6)) + Matrix.Rotation(math.radians(-32), 3, 'X') @ q)
    H.ekle(kontur(yol, W, 0.32, 0.44))
    cene.append(yol)
    for i in range(1, 9):       # alt dişler yukarı
        p = cene[-1][i]
        H.ekle(kanal([p, p + Vector((0, 0.12, 0.55 - 0.03 * i)), p + Vector((0, 0.3, 0.02))], 0.09, g=0.45, r0=0.36, r1=0.42, uc=0.2, a_fn=lambda u: 0.5))
    for i in range(1, 9):       # üst dişler aşağı
        y = -0.6 + 4.6 * i / 9
        cx, cz, rx, rz = kesit(y)
        p = Vector((s * rx * 0.85, y, cz - rz * 0.5))
        H.ekle(kanal([p, p + Vector((0, 0.1, -0.6 + 0.03 * i)), p + Vector((0, 0.28, -0.03))], 0.09, g=0.45, r0=0.34, r1=0.4, uc=0.2, a_fn=lambda u: 0.5))
# kaşlar: göz üstünde öne çıkıntılı kırık sırt (R erken: buluttan önce çıkar)
for s in (-1, 1):
    yol = [Vector((0.25 * s, 1.6, 0.75)), Vector((0.9 * s, 0.9, 1.25)), Vector((1.25 * s, 0.4, 1.0)), Vector((1.55 * s, -0.2, 1.55)), Vector((1.9 * s, -0.9, 1.2)), Vector((2.4 * s, -1.6, 1.9))]
    H.ekle(kontur(yol, W * 1.1, 0.05, 0.12))
# boynuz konturları
for s in (-1, 1):
    yol = [Vector((0.55 * s, -0.6, 1.4)), Vector((0.95 * s, -2.2, 2.25)), Vector((1.35 * s, -3.9, 3.05)), Vector((1.5 * s, -5.6, 4.2)), Vector((1.3 * s, -6.6, 5.1))]
    H.ekle(kontur(yol, W, 0.0, 0.08, sap=0.02))
# yele: ense ve alından yukarı / geriye dik kırık teller (Kirin.png)
for k in range(14):
    s = -1 if k % 2 else 1
    x = s * rng.uniform(0.1, 1.6)
    y0 = rng.uniform(-3.0, 0.5)
    p0 = Vector((x, y0, 1.0 + 0.1 * rng.random()))
    p1 = p0 + Vector((s * rng.uniform(0.2, 1.2), rng.uniform(-2.5, -0.8), rng.uniform(2.2, 4.4)))
    H.ekle(kanal(zikzak(p0, p1, n=6, sap=0.09, rng=rng, keskin=0.8), W * 0.8, g=0.8, r0=0.1, r1=0.22, uc=0.25, a_fn=lambda u: 0.6 - 0.3 * u))
# bıyıklar: burun yanından geriye uzun dalgalı
for s in (-1, 1):
    yol = [Vector((0.5 * s, 3.4, -0.1)), Vector((1.6 * s, 2.9, -0.4)), Vector((2.9 * s, 1.8, 0.2)), Vector((3.8 * s, 0.6, -0.5)), Vector((4.6 * s, -0.4, 0.3))]
    H.ekle(kontur(yol, W * 0.7, 0.3, 0.5, g=0.45))
H.don((KB, KB, KB))
HB = H
H = Y().ekle(HB)
# ön ayaklar: iki kenar + pençe (3 tırnak)
for yol in AYAK:
    for o in (-1, 1):
        yy = [p + Vector((0.55 * o, 0, 0.25)) for p in yol]
        H.ekle(kontur(yy, W, 0.4, 0.5))
    uc = yol[-1]
    d = (yol[-1] - yol[-2]).normalized()
    for k in range(3):
        yan = Vector((0.35 * (k - 1), 0, 0))
        H.ekle(kanal([uc + yan, uc + yan + d * 0.8 + Vector((0, 0.2, 0)), uc + yan + d * 1.3 + Vector((0, 0.6, -0.5))], 0.14, g=0.8, r0=0.48, r1=0.52, uc=0.15, a_fn=lambda u: 0.55))
# gövde hatları: üç sırt / yan çizgisi + yanlara saçılan kısa çatallar
for a_ in (math.pi / 2, 0.2, math.pi - 0.2):
    yol = []
    for i, p in enumerate(GV):
        u = i / (len(GV) - 1)
        t = (GV[min(i + 1, len(GV) - 1)] - GV[max(i - 1, 0)]).normalized()
        sa = t.cross(Vector((0, 0, 1))).normalized(); up = sa.cross(t).normalized()
        r = (1.35 * (1 - 0.65 * u) + 0.12) * 1.05
        yol.append(p + (sa * math.cos(a_) + up * math.sin(a_)) * r)
    H.ekle(kontur(yol, W * 1.1, 0.45, 1.0, sap=0.01, n_alt=2))
H.ekle(dallar(GV, 10, 3.0, W, rng=rng, aralik=(0.2, 0.9)))
H.kur("sert_ejder_hat", True)

# gözler: koyu badem yarık (kontur rengi)
gz = Y()
for s in (-1, 1):
    c0 = Vector((1.38 * s, 0.75, 0.62))
    pts = [c0 + Vector((0.0, 0.42, 0.06)), c0 + Vector((0.08 * s, 0.0, 0.2)), c0 + Vector((0.0, -0.4, 0.06)), c0 + Vector((0.06 * s, 0.0, -0.1))]
    i0 = len(gz.V)
    for p in pts:
        gz.n(p, 0.3, 1.0, 0.0, 1.0, (0.5, 0.0))
    gz.F += [(i0, i0 + 1, i0 + 2, i0 + 3)] if s > 0 else [(i0 + 3, i0 + 2, i0 + 1, i0)]
gz.don((KB, KB, KB))
gz.kur("sert_goz", True)

# ======================================================================== BULUT: düz, loblu fırtına tabanı (çap ~70 m) + spiral oluklar
hk = []
for i in range(9):
    u = i / 8
    r = 36.0 * u + 0.5
    def boz(a, u=u):
        return 1.0 + 0.1 * math.sin(a * 7 + u * 3) + 0.06 * math.sin(a * 13 + 1.3)
    hl = []
    for j in range(40):
        a = j / 40 * math.tau
        k = boz(a)
        z = -2.6 * (1 - u) ** 1.5 + 1.4 * math.sin(a * 5 + u * 9) * u * (1 - u) * 1.5 + 0.8 * math.sin(a * 3 - u * 12) * u
        hl.append(Vector((math.cos(a) * r * k, math.sin(a) * r * k, z)))
    hk.append(hl)
alt_b = loft(hk, False, r_fn=lambda u, v, p: 0.1 + u, g_fn=lambda u, v, p: 0.75 if (math.sin(v * math.tau * 5 + u * 9) > 0.55) else 0.0,
             a_fn=lambda u, v, p: 1.0 - 0.85 * u)
# üst kapak (kalın gövde gibi görünsün)
hk2 = [[Vector((p.x, p.y, 6.0 + 2.5 * max(0.0, 1 - p.xy.length / 40.0) ** 0.5)) for p in hk[-1]],
       [Vector((p.x * 0.5, p.y * 0.5, 8.0)) for p in hk[-1]], [Vector((0, 0, 9.0)) + Vector((p.x, p.y, 0)) * 0.01 for p in hk[-1]]]
ust_b = loft([hk[-1]] + hk2, False, r_fn=lambda u, v, p: 1.0, a_fn=lambda u, v, p: 0.15)
bulut = Y().ekle(alt_b).ekle(ust_b)
bulut.kur("bulut")

# bulut altı damarları: merkezden dışa dallanan kırık beyaz-mavi çizgiler (bulutun yüzeyini izler)
dm = Y()
for k in range(11):
    a = k / 11 * math.tau + rng.uniform(-0.2, 0.2)
    pts = []
    aa = a
    for i in range(13):
        u = 0.08 + 0.85 * i / 12
        r = 36.0 * u
        aa += rng.uniform(-0.22, 0.3) * (1.0 if i % 2 else -0.6)
        z = -2.6 * (1 - u) ** 1.5 + 1.4 * math.sin(aa * 5 + u * 9) * u * (1 - u) * 1.5 + 0.8 * math.sin(aa * 3 - u * 12) * u - 0.35
        pts.append(Vector((math.cos(aa) * r, math.sin(aa) * r, z)))
    dm.ekle(kanal(pts, 0.5, g=0.8, faz=k / 11, r0=0.0, r1=1.0, uc=0.3, a_fn=lambda u: 0.7 - 0.4 * u))
    sub = dallar(pts, 3, 7.0, 0.5, rng=rng, ic=Vector((0, 0, -0.4)))
    for i, p in enumerate(sub.V):
        sub.V[i] = Vector((p.x, p.y, min(p.z, pts[0].z)))
    dm.ekle(sub)
dm.kur("sert_damar", True)

# altı yerel vurgu: bulut içinde kısa, çatallı parlamalar (3 çeşit; Godot konumlandırır)
for v in range(3):
    vr = Y()
    c0 = Vector((0, 0, 0))
    for k in range(3 + v):
        a = rng.uniform(0, math.tau)
        p1 = c0 + Vector((math.cos(a) * rng.uniform(4, 7), math.sin(a) * rng.uniform(4, 7), rng.uniform(-1.5, 0.5)))
        pts = zikzak(c0, p1, n=6, sap=0.15, rng=rng)
        vr.ekle(kanal(pts, 0.4, g=1.0, faz=k * 0.2, uc=0.2, a_fn=lambda u: 0.8 - 0.4 * u))
        vr.ekle(dallar(pts, 2, 2.5, 0.4, rng=rng))
    vr.kur("sert_vurgu%d" % v, True)

# ======================================================================== DARBE
# tek dik kanal: buluttan yere (Z 0..34); R = yukarıdan aşağı (yuru iniş), kalın kenar, ince kırıklar
su = Y()
for k in range(3):
    ofs = Vector((0.5 * math.cos(k * 2.1), 0.5 * math.sin(k * 2.1), 0))
    pts = zikzak(Vector((0, 0, 34.0)) + ofs, Vector((0, 0, 0.0)) + ofs * 0.4, n=14, sap=0.012, rng=rng, keskin=0.9)
    su.ekle(kanal(pts, 3.4 if k == 0 else 1.6, g=1.0 if k == 0 else 0.7, faz=k * 0.3, uc=1.25, kok=0.75, r0=0.0, r1=1.0, a_fn=lambda u: 0.9))
su.kur("sert_sutun", True)
# iki yatay halka (yerden 6 m ve 11 m): düz şerit
hl = Y()
for z, r in ((6.0, 7.0), (11.0, 9.5)):
    pts = halka_yol(r, n=40, z=z, sap=0.02, rng=rng)
    hl.ekle(kanal(pts, 0.55, g=0.8, faz=z / 20, capraz=False, yon_bir=Vector((0, 0, 1)), uc=1.0, kok=1.0, a_fn=lambda u: 0.6 + 0.3 * math.sin(u * math.tau * 3)))
hl.kur("sert_halka", True)
# zemin kökleri: merkezden dışa çatallı, yere yapışık (Godot yüzeye oturtur)
kk = Y()
for k in range(9):
    a = k / 9 * math.tau + rng.uniform(-0.2, 0.2)
    p1 = Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(8.0, 11.0)
    pts = zikzak(Vector((math.cos(a), math.sin(a), 0)) * 1.2, p1, n=9, sap=0.12, rng=rng)
    for p in pts:
        p.z = 0.05
    kk.ekle(kanal(pts, 0.32, g=1.0, faz=k / 9, capraz=False, yon_bir=Vector((0, 0, 1)), uc=0.2, a_fn=lambda u: 0.85 - 0.6 * u))
    sub = dallar(pts, 2, 3.0, 0.32, rng=rng, yay=1.2)
    for i, p in enumerate(sub.V):
        sub.V[i] = Vector((p.x, p.y, 0.06))
    kk.ekle(sub)
kk.kur("sert_kok", True)

# yükselen toz: loblu kuru toz öbekleri (katı, sahne ışığı alır; A sırasıyla dağılır) 2 çeşit
for v in range(2):
    hk = []
    for i in range(9):
        u = i / 8
        r = 1.6 * math.sin(math.pi * min(1.0, u * 1.05)) ** 0.7 + 0.05
        hk.append(elips_halka((0, 0, u * 2.4), r, r, M=14, yon=Vector((0, 0, 1)), ust=Vector((0, 1, 0)),
                              bozul=lambda a, u=u, v=v: 1.0 + 0.22 * math.sin(a * (4 + v) + u * 5) + 0.1 * math.sin(a * 9 + v)))
    loft(hk, True, r_fn=lambda u, v_, p: 0.3 + 0.7 * u, g_fn=lambda u, v_, p: 0.8 if math.sin(v_ * math.tau * 3 + u * 4) > 0.4 else 0.0,
         a_fn=lambda u, v_, p: 0.95 - 0.7 * u + 0.1 * math.sin(v_ * 20)).kur("toz%d" % v)
# kaya kırıntısı: birkaç temiz pahlı düzlem (sert)
kt = Y()
for k in range(3):
    c0 = Vector((k * 0.0, 0, 0))
    V = [Vector((x, y, z)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    V = [Vector((p.x * 0.32, p.y * 0.24, p.z * 0.18)) for p in V]
kaya = [Vector((0.3, 0.2, 0.0)), Vector((-0.25, 0.25, 0.02)), Vector((-0.3, -0.2, 0.0)), Vector((0.25, -0.25, 0.03)), Vector((0.0, 0.05, 0.28)), Vector((0.06, -0.08, -0.12))]
kt = katı("kaya", kaya, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], g=[0.8, 0.8, 0.8, 0.8, 1.0, 0.0])
kt.kur("kaya_kirinti", True)

disa_aktar(ID, {"yanik": doku_yanik(256, 22, cizgi=14)}, seviye=1)

# ======================================================================== ÖNİZLEME
if "--onizle" in sys.argv:
    import bpy
    K = klasor()
    O_ = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
    GOK = ("4A5F8A", "263C67", "141E36")
    for n, o in O_.items():
        if n.startswith(("sert_",)) or n.startswith("ejder"):
            boya(o, mat_simsek("m_" + n, "G"))
        elif n == "bulut":
            boya(o, mat_kati("m_b", GOK))
        else:
            boya(o, mat_kati("m_" + n, ("C9A57E", "8C6E52", "4E3D30")))
    zemin(240, renk=("7A8456", "56603C", "30381F"))
    ar = karakter([("R_UpperArm", (0.2, 0.15, 0.97)), ("R_LowerArm", (0.1, 0.2, 0.97)), ("L_UpperArm", (-0.3, 0.1, -0.95))], yer=(0, -16, 0))
    hedef = karakter(None, yer=(0, 6, 0), don=180)
    ejd = [O_[n] for n in ("ejder_bas", "ejder_govde", "sert_ejder_hat", "sert_goz", "sert_agiz")]
    bul = [O_[n] for n in ("bulut", "sert_damar")]
    vur = [O_["sert_vurgu%d" % i] for i in range(3)]
    dar = [O_[n] for n in ("sert_sutun", "sert_halka", "sert_kok", "toz0", "toz1", "kaya_kirinti")]
    for o in bul:
        o.location = (0, 16, 30)
    for i, o in enumerate(vur):
        o.location = (8 * math.cos(i * 2.2), 16 + 8 * math.sin(i * 2.2), 27.5)
    O_["toz0"].location = (2.5, 6.5, 0); O_["toz1"].location = (-2.2, 5.0, 0)
    O_["kaya_kirinti"].location = (1.2, 4.4, 0.6)
    for o in dar:
        if o.name.startswith(("toz", "kaya")):
            continue
        o.location = (0, 6, 0)

    def ejder_koy(p, bak, olc=1.0):
        q = (Vector(bak) - Vector(p)).to_track_quat('Y', 'Z')
        for o in ejd:
            o.location = p
            o.rotation_mode = 'QUATERNION'
            o.rotation_quaternion = q
            o.scale = (olc, olc, olc)

    def durum(t, gece):
        """oyun zamanı t: 0.20+0.18k vurgu, 0.35 baş belirir (0.6 sn iner), 0.8 kıvrım, 1.4 dalış (0.8 sn, k*k), 2.2 temas"""
        for i, o in enumerate(vur):
            ti = 0.2 + 0.18 * (i * 2 % 6)
            o.hide_render = not (ti <= t < ti + 0.12)
        bas = Vector((0, 6 + 4, 11.0))
        if t < 0.35:
            for o in ejd:
                o.hide_render = True
        else:
            for o in ejd:
                o.hide_render = t >= 2.2
            if t < 1.4:
                k = min(1.0, (t - 0.35) / 0.6)
                k = 1 - (1 - k) ** 2
                p = bas + Vector((0, 0, 6.0 * (1 - k)))
                ejder_koy(p, (0, -16, 9.0))
                for o in ejd:
                    o["yuru"] = min(2.0, (t - 0.35) / 0.45)
                    o["sonum"] = 0.0
            else:
                k = min(1.0, (t - 1.4) / 0.8)
                p = bas.lerp(Vector((0, 6, 1.0)), k * k)
                ejder_koy(p, (0, 6, -2.0) if k > 0.02 else (0, -16, 9.0))
                for o in ejd:
                    o["sonum"] = 0.35 * k if o.name != "ejder_govde" else 0.6 * k
        hit = t >= 2.2
        for o in dar:
            o.hide_render = not hit or t > 3.2
        if hit:
            x = t - 2.2
            O_["sert_sutun"]["yuru"] = min(2.0, x / 0.06)
            O_["sert_sutun"]["sonum"] = max(0.0, (x - 0.25) / 0.5)
            O_["sert_halka"].scale = Vector((1, 1, 1)) * (0.4 + 0.8 * min(1.0, x / 0.3))
            O_["sert_halka"]["sonum"] = max(0.0, (x - 0.2) / 0.4)
            O_["sert_kok"]["yuru"] = min(2.0, x / 0.15)
            O_["sert_kok"]["sonum"] = max(0.0, (x - 0.35) / 0.5)
            for n in ("toz0", "toz1"):
                O_[n].scale = Vector((1, 1, 1)) * (0.3 + 1.2 * min(1.0, x / 0.5))
                O_[n]["sonum"] = max(0.0, (x - 0.4) / 0.6)
        if "ONI_e" in bpy.data.objects:
            bpy.data.objects["ONI_e"].location = (0, 6, 8) if hit else (0, 12, 14)
            bpy.data.objects["ONI_e"].data.energy = (8000 if hit else 2500) * (1.0 if gece else 0.4) if t >= 0.35 else 0

    ayar(1280, 720)
    for gece in (False, True):
        etk = "gece" if gece else "gunduz"
        sahne_isik(gece)
        mavi_isik((0, 12, 14), 0, "ONI_e")
        for ad, t_, loc, hd, lens in (("yerden", 1.0, (1.5, -19.0, 1.6), (0, 8, 12), 24), ("yerden_temas", 2.3, (1.5, -19.0, 1.6), (0, 6, 9), 24),
                                      ("yukaridan", 1.0, (0, 3.5, 25), (0, 6.2, 0), 13), ("yukaridan_temas", 2.3, (0, 3.5, 25), (0, 6.2, 0), 13)):
            durum(t_, gece)
            kamera(loc, hd, lens=lens)
            cek(os.path.join(K, "BLENDER_kirin_%s_%s.png" % (ad, etk)))
    tk = tmp("kirin")
    ayar(480, 270)
    for gece in (False, True):
        etk = "gece" if gece else "gunduz"
        sahne_isik(gece)
        mavi_isik((0, 12, 14), 0, "ONI_e")
        kamera((14.0, -22.0, 3.0), (0, 8, 12), lens=18)
        for i in range(16):        # normal hız: 60 kare/sn saatinde her 12. kare (0.2 sn), 0-3 sn
            durum(i * 12 / 60.0, gece)
            cek(os.path.join(tk, "n_%s_%02d.png" % (etk, i)))
        for i in range(16):        # %25 hız: dalışın son anı + temas, oyun zamanı 1/240 sn adım
            durum(2.17 + i / 240.0, gece)
            cek(os.path.join(tk, "y_%s_%02d.png" % (etk, i)))
    print("SERIT_HAZIR", tk)
