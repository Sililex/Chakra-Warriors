# Suiton: Daikōdan no Jutsu v2 (Suiton rehberi kart 032, palet D): küt, geniş çeneli dev tek köpekbalığı.
# Menteşe (çene eklemi) = merkez (0,0,0); burun +Y 2.3 m önde, kuyruk 5.6 m geride. Üst çene / alt çene / dişler / ağız içi ayrı
# (Godot'ta menteşeden döner: ısırık kapanışı), gövde ayrı, ağır kuyruk ayrı (yavaş geniş savrulur), iz ayrı kök,
# temas: kanat (yana açılan büyük su tabakası), tac (temas tacı), omuz (hazırlıkta birbirine yaklaşan kalın su omuzları).
# Çıkış: godot/data/fx_suiton_daikodan_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3140_yardim import *

basla(32)
UST_ACI, ALT_ACI = 13.0, -24.0


def bicak(kok0, kok1, uc, kalin, n=7, m=8, gfn=None, r0=0.5, kivir=Vector((0, 0, 0))):
    """Yüzgeç: kökte kok0→kok1 kirişi, uca doğru daralır; kapalı ince kanat kesiti. kivir: uçta yana bükülme."""
    y = Y2()
    hal = []
    for i in range(n + 1):
        u = i / n
        a0 = kok0.lerp(uc, u ** 0.9)
        a1 = kok1.lerp(uc, u ** 0.7)
        orta = (a0 + a1) * 0.5 + kivir * u * u
        yari = (a1 - a0) * 0.5
        ek = (a1 - a0).normalized() if (a1 - a0).length > 1e-4 else Vector((0, 1, 0))
        nrm = ek.cross(Vector((0, 0, 1))).normalized() if abs(ek.z) < 0.9 else Vector((1, 0, 0))
        hk = []
        for j in range(m):
            a = j / m * math.tau
            # kanat kesiti: ön kenar kalın, arka kenar ince
            th = kalin * (1 - u) * (0.55 + 0.45 * math.cos(a)) * math.sin(a)
            p = orta + yari * math.cos(a) + nrm * th
            g = gfn(u, a) if gfn else (0.75 if math.cos(a) < -0.75 and u > 0.25 else 0.0)
            hk.append(y.nokta(p, r0 + (1 - r0) * u, g, 0.5, 1.0 - 0.6 * u, (u, j / m)))
        hal.append(hk)
    for i in range(n):
        for j in range(m):
            y.F.append((hal[i][j], hal[i][(j + 1) % m], hal[i + 1][(j + 1) % m], hal[i + 1][j]))
    tip = y.nokta(uc + kivir + (uc - (kok0 + kok1) * 0.5).normalized() * 0.03, 1.0, 0.7, 0.5, 0.4, (1, 0.5))
    for j in range(m):
        y.F.append((hal[n][j], hal[n][(j + 1) % m], tip))
    kb = y.nokta((kok0 + kok1) * 0.5, r0, 0.0, 0.5, 1.0, (0, 0.5))
    for j in range(m):
        y.F.append((hal[0][(j + 1) % m], hal[0][j], kb))
    return y


def rot_x(y, aci):
    return y.don(don=(aci, 0, 0))


# ---------------------------------------------------------------- üst çene (D kesit: üstte kubbe, altta düz damak), menteşede döner
yol = [Vector((0, 2.3 - 3.7 * i / 13, 0.0)) for i in range(14)]
def k_ust(u, a):
    w = 1.28 * min(1.0, (u / 0.24)) ** 0.42 * (1.0 - 0.06 * u)
    h = 1.05 * min(1.0, (u / 0.32)) ** 0.62
    s = math.sin(a)
    if s >= 0:
        return (math.cos(a) * w, s * h + 0.04 * math.sin(a * 6) * u)
    return (math.cos(a) * w, s * 0.14 * min(1.0, u / 0.1))
ust = govde(yol, k_ust, m=16, gfn=lambda u, a: 0.7 if math.sin(a) < -0.2 and u < 0.85 else 0.0, afn=lambda u: 1.0 - 0.3 * u, rfn=lambda u: 0.12)
rot_x(ust, UST_ACI).kur("ust")
goz = Y2()
for s in (-1, 1):
    goz.ekle(govde([Vector((s * 1.08, 1.05 + 0.12 * k, 0.5)) for k in range(4)], lambda u, a: (math.cos(a) * 0.11 * math.sin(u * math.pi + 0.3), math.sin(a) * 0.08 * math.sin(u * math.pi + 0.3)), m=8, rfn=lambda u: 0.1))
rot_x(goz, UST_ACI).kur("goz")

# ---------------------------------------------------------------- alt çene (ters D), daha kısa ve geniş: küt çene
yol = [Vector((0, 1.95 - 3.2 * i / 11, 0.0)) for i in range(12)]
def k_alt(u, a):
    w = 1.32 * min(1.0, (u / 0.2)) ** 0.4
    h = 0.78 * min(1.0, (u / 0.3)) ** 0.6
    s = math.sin(a)
    if s <= 0:
        return (math.cos(a) * w, s * h)
    return (math.cos(a) * w, s * 0.12 * min(1.0, u / 0.1))
alt = govde(yol, k_alt, m=16, gfn=lambda u, a: 0.7 if math.sin(a) > 0.2 and u < 0.8 else 0.0, afn=lambda u: 1.0 - 0.3 * u, rfn=lambda u: 0.12)
rot_x(alt, ALT_ACI).kur("alt")

# ---------------------------------------------------------------- dişler: üst sırada aşağı, alt sırada yukarı (sivri, bölünmez)
for ad, aci, yon, yk, n in (("sert_dis_ust", UST_ACI, -1, 0.0, 15), ("sert_dis_alt", ALT_ACI, 1, 0.0, 13)):
    d = Y2()
    for k in range(n):
        t = (k + 0.5) / n
        a = math.pi * (0.06 + 0.88 * t)
        w = 1.2 if yon < 0 else 1.24
        uz = 1.9 if yon < 0 else 1.6
        p = Vector((-math.cos(a) * w * 0.95, uz * math.sin(a) ** 0.35 - 0.25 + (0.12 if yon < 0 else 0.05), 0.0))
        boy = 0.34 * (0.7 + 0.3 * math.sin(a))
        pts = [p + Vector((0, 0, yon * boy * i / 3)) for i in range(4)]
        d.ekle(govde(pts, lambda u, aa, boy=boy: (math.cos(aa) * 0.11 * (1 - u) + 0.004, math.sin(aa) * 0.07 * (1 - u) + 0.004), m=6, uc_bas=False,
                     gfn=lambda u, aa: 1.0, rfn=lambda u: 0.05, afn=lambda u: 1.0))
    rot_x(d, aci).kur(ad)

# ---------------------------------------------------------------- ağız içi (koyu boğaz)
ic = govde([Vector((0, 1.3 - 1.8 * i / 7, -0.15)) for i in range(8)],
           lambda u, a: (math.cos(a) * 1.05 * math.sin(0.25 + u * 2.6) ** 0.5, math.sin(a) * 0.75 * math.sin(0.25 + u * 2.6) ** 0.5), m=12, rfn=lambda u: 0.05)
ic.kur("ic")

# ---------------------------------------------------------------- gövde: menteşe arkasından kuyruk köküne (kesintisiz omurga)
yol = [Vector((0, -0.1 - 4.3 * i / 15, 0.18 + 0.12 * math.sin(i / 15 * math.pi) - 0.1 * (i / 15) ** 2)) for i in range(16)]
def k_govde(u, a):
    w = 1.26 * (1.0 - 0.72 * u ** 1.4)
    ht = 1.12 * (1.0 - 0.72 * u ** 1.3)
    hb = 0.92 * (1.0 - 0.7 * u ** 1.2)
    s = math.sin(a)
    z = s * (ht if s > 0 else hb)
    x = math.cos(a) * w * (1.0 - 0.12 * max(0.0, -s))   # karın biraz yassı
    return (x, z + 0.035 * math.sin(a * 5 + u * 18) * u)
gv = govde(yol, k_govde, m=16, gfn=lambda u, a: 0.65 if abs(math.cos(a)) > 0.93 and math.sin(u * 30) > 0.6 else 0.0,
           afn=lambda u: 0.9 - 0.5 * u, rfn=lambda u: 0.1 + 0.5 * u)
# sırt yüzgeci (geriye yatık), göğüs yüzgeçleri
gv.ekle(bicak(Vector((0, -0.9, 1.05)), Vector((0, -2.4, 0.95)), Vector((0, -3.0, 2.55)), 0.16, kivir=Vector((0, -0.25, 0))))
for s in (-1, 1):
    gv.ekle(bicak(Vector((s * 0.95, -0.4, -0.35)), Vector((s * 1.0, -1.6, -0.3)), Vector((s * 2.6, -2.3, -1.1)), 0.13, kivir=Vector((0, -0.3, 0.1))))
    gv.ekle(bicak(Vector((s * 0.3, -3.2, -0.45)), Vector((s * 0.3, -3.7, -0.35)), Vector((s * 0.6, -4.0, -0.85)), 0.06, n=4, m=8))
gv.ekle(bicak(Vector((0, -3.3, 0.55)), Vector((0, -3.8, 0.45)), Vector((0, -4.0, 0.95)), 0.06, n=4, m=8))
gv.kur("govde")

# ---------------------------------------------------------------- ağır kuyruk (kök 0,0,0 = gövde sonu; Godot'ta yavaş savrulur)
ky = Y2()
ky.ekle(govde([Vector((0, -0.2 * i, 0.0)) for i in range(5)], lambda u, a: (math.cos(a) * (0.36 - 0.12 * u), math.sin(a) * (0.33 - 0.1 * u)), m=10, uc_bas=True, rfn=lambda u: 0.3))
ky.ekle(bicak(Vector((0, -0.55, 0.05)), Vector((0, -0.95, 0.0)), Vector((0, -2.1, 2.1)), 0.14, kivir=Vector((0, -0.2, 0)), r0=0.3))
ky.ekle(bicak(Vector((0, -0.55, -0.05)), Vector((0, -0.95, 0.0)), Vector((0, -1.7, -1.35)), 0.12, kivir=Vector((0, -0.15, 0)), r0=0.3))
ky.kur("kuyruk")

# ---------------------------------------------------------------- iz: kuyruğun ardında kıvrılarak incelen su şeridi (ayrı kök, 5 m)
def f_iz(u, v):
    a = v * math.tau
    r = 0.55 * (1 - u) ** 0.8 + 0.03
    c = Vector((0.35 * math.sin(u * 7.0) * u, -5.0 * u, 0.2 * math.sin(u * 5.0 + 1.0) * u))
    p = c + Vector((math.cos(a) * r * 1.25, 0, math.sin(a) * r * 0.7))
    return (p, u, 0.8 if math.sin(a * 3 + u * 12) > 0.55 else 0.0, 1.0 - u)
izgara(f_iz, 16, 10, kapali_v=True, b=0.4).kur("iz")

# ---------------------------------------------------------------- temas: yana açılan büyük su tabakası (sağ taraf; Godot'ta aynalanır)
def f_kanat(u, v):
    # u: kökten dışa (yana +X), v: önden arkaya kıvrık levha
    x = 0.3 + 3.4 * u
    yy = (v * 2 - 1) * (1.4 + 1.2 * u)
    z = 0.2 + 2.6 * math.sin(u * math.pi * 0.85) * (1 - 0.35 * abs(v * 2 - 1) ** 2) + 0.25 * noise.noise(Vector((u * 3, v * 3, 0.4)))
    x += 0.5 * u * u * (1 - abs(v * 2 - 1))
    g = 0.85 if u > 0.72 else (0.5 if abs(v * 2 - 1) > 0.85 else 0.0)
    return (Vector((x, yy, z)), u, g, 1.0 - 0.8 * u)
kat(izgara(f_kanat, 12, 10, b=0.6), 0.12).kur("kanat")

def f_tac(u, v):
    a = v * math.tau
    dil = 0.5 + 0.5 * math.cos(a * 7)
    r = 1.0 + 1.4 * u + 0.25 * dil * u
    z = 2.4 * math.sin(u * math.pi * 0.62) * (0.5 + 0.5 * dil) + 0.1
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, 0.85 if u > 0.6 and dil > 0.4 else 0.0, 1.0 - 0.85 * u)
kat(izgara(f_tac, 7, 28, kapali_v=True, b=0.7), 0.1).kur("tac")

# ---------------------------------------------------------------- hazırlık: kalın su omzu (sağ; birbirine yaklaşıp alt çeneyi kurar)
omuz = govde([Vector((0.0 + 0.25 * math.sin(i / 8 * math.pi), -0.6 + 1.6 * i / 8, 0.25 * math.sin(i / 8 * math.pi))) for i in range(9)],
             lambda u, a: (math.cos(a) * 0.42 * math.sin(0.15 + u * 2.85) ** 0.6, math.sin(a) * 0.36 * math.sin(0.15 + u * 2.85) ** 0.6),
             m=12, gfn=lambda u, a: 0.7 if u > 0.75 else 0.0, rfn=lambda u: u)
omuz.kur("omuz")

disa_aktar("suiton_daikodan_no_jutsu", {"islak": islak_doku(160, 5.2, uzun=1.3)})
if "--onizle" in sys.argv:
    onizle_su("suiton_daikodan_no_jutsu", "D",
              yerlesim={"kuyruk": (0, -4.3, 0.02), "iz": (0, -6.0, 0.0), "kanat": (8, 0, -1), "tac": (14, 0, -1), "omuz": (8, -6, 0)},
              renkler={"ic": "TAS", "goz": "TAS", "sert_dis_ust": "BEYAZ", "sert_dis_alt": "BEYAZ"},
              acilar=[("yan", (-20, -2, 0.5), (0, -2, 0.5), 12.0), ("on", (-7, 9, 1.0), (0, 0, 0), 8.0), ("arka", (6, -12, 6), (2, -3, 0), 16.0)])
