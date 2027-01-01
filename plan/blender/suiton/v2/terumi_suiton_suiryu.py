# Suiton: Suiryūdan (Terumī) v2 (Suiton rehberi kart 070, palet D): ağız akışının ucunda oluşan ince su ejderi. Dudaktan çıkan akıntının
# ucu iki kaşa ayrılır (topla); boyun nefes hattından büyür (govde, yol gölgelendiricisiyle başın gerçek yolundan geçer, kökü ağızda);
# yele yana açılır; hedefte çene iki yana yayılır (carp). Baş ön = Blender +Y. Çıkış: godot/data/fx_terumi_suiton_suiryu.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s6170_yardim import *

basla(70)

# ---------------------------------------------------------------- 1) baş (üst çene + kafatası): ensede 0.42 → alın → uzun burun; kesit üstte kubbe, altta düz damak
yol = [Vector((0, -0.55 + 1.6 * i / 13, 0.08 * math.sin(i / 13 * math.pi) - 0.1 * (i / 13) ** 2)) for i in range(14)]


def k_bas(u, a):
    if u < 0.35:
        r = 0.42 - 0.04 * u / 0.35
    else:
        r = 0.38 - 0.24 * ((u - 0.35) / 0.65) ** 1.1
    r *= 1.0 + 0.06 * math.sin(a * 2)
    s, c = math.sin(a), math.cos(a)
    yuk = r * (0.85 if s > 0 else 0.35)   # üst kubbe, alt damak basık
    return (s * yuk, c * r * 1.05)


bas = supur(yol, k_bas, m=14, ilk_nrm=(0, 0, 1),
            renk=lambda u, a, p: (0.85 if (u > 0.93 or (0.55 < u < 0.62 and math.sin(a) > 0.5)) else 0.0, 1.0), b=0.2)
# iki kaş: alından geriye-yukarı kıvrılan kalın boynuz-kaşlar (dudak akıntısının ikiye ayrılan ucu)
for sx in (-1, 1):
    pts = [Vector((sx * (0.2 + 0.25 * w), 0.25 - 0.95 * w, 0.32 + 0.45 * w ** 1.3)) for w in [i / 8 for i in range(9)]]
    bas.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.09 * (1 - 0.8 * u) + 0.01), math.sin(a) * (0.07 * (1 - 0.8 * u) + 0.01)), m=7,
                   renk=lambda u, a, p: (0.85 if u > 0.75 else 0.0, 1.0 - 0.4 * u), b=0.4 + 0.1 * sx))
# yanlara açılan yele: her yanda üç yüzgeç (ense hizası, geriye-dışa)
for sx in (-1, 1):
    for k in range(3):
        yp = levha(0.32 - 0.06 * k, 0.012, 0.65 - 0.1 * k, 0.04, nu=5, nv=2, kivir=0.12, sivri=1.0,
                   renk=lambda u, v, p: (0.85 if u > 0.65 else 0.0, 1.0 - 0.5 * u), b=random.random())
        ang = sx * (2.3 + 0.25 * k)
        yp.don(lambda q, ang=ang, k=k, sx=sx: Matrix.Rotation(ang, 3, 'Z') @ (Matrix.Rotation(0.25 * (k - 1), 3, 'Y') @ q) + Vector((sx * 0.3, -0.35 - 0.12 * k, 0.12 - 0.1 * k)))
        bas.ekle(yp)
# bıyık: burun yanından sarkan iki ince akıntı
for sx in (-1, 1):
    pts = [Vector((sx * (0.12 + 0.35 * w), 0.85 - 0.6 * w, -0.05 - 0.25 * w + 0.15 * math.sin(w * 4))) for w in [i / 9 for i in range(10)]]
    bas.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.03 * (1 - 0.8 * u) + 0.006), math.sin(a) * (0.03 * (1 - 0.8 * u) + 0.006)), m=5,
                   renk=lambda u, a, p: (0.7 if u > 0.8 else 0.0, 1.0 - 0.6 * u), b=0.7))
for i in range(len(bas.V)):   # R: yele / bıyık / kaş uçlarında salınım
    p = bas.V[i]
    bas.R[i] = min(1.0, max(0.0, (abs(p.x) - 0.35) / 0.6)) + (0.4 if p.z > 0.55 else 0.0)
bas.kur("bas")

# ---------------------------------------------------------------- 2) alt çene: menteşe ensede (y -0.2, z -0.12), Godot'ta açılıp kapanır
cn_yol = [Vector((0, -0.25 + 1.2 * i / 9, -0.16 - 0.06 * math.sin(i / 9 * math.pi))) for i in range(10)]
cene = supur(cn_yol, lambda u, a: (math.sin(a) * (0.12 - 0.07 * u) * (0.5 if math.sin(a) > 0 else 1.0), math.cos(a) * (0.3 - 0.2 * u)), m=10,
             ilk_nrm=(0, 0, 1), renk=lambda u, a, p: (0.85 if u > 0.9 else 0.0, 1.0), b=0.6)
cene.don(lambda p: p + Vector((0, 0.2, 0.12)))   # menteşe orijine: Godot'ta dönme ekseni
cene.kur("cene")

# ---------------------------------------------------------------- 3) gövde / boyun: düz (Blender +Y 0..1 = Godot -Z; u=0 baş ucu), kökte 0.42, ağız ucunda 0.1;
# sırtta (+Z) kesik yüzgeç sırtı, karında köpük çizgileri yok (sakin), kesit hafif yassı
yolg = [Vector((0, i / 30, 0)) for i in range(31)]


def k_govde(u, a):
    r = 0.42 * (1 - u) ** 0.8 + 0.09
    s, c = math.sin(a), math.cos(a)
    sirt = 0.0
    if s > 0.8:   # sırt yüzgeci dişleri
        sirt = 0.22 * (1 - u) * max(0.0, math.sin(u * 60)) ** 2 * (s - 0.8) / 0.2
    return (s * (r * 0.92 + sirt), c * r)


supur(yolg, k_govde, m=12, ilk_nrm=(0, 0, 1),
      renk=lambda u, a, p: (0.85 if (math.sin(a) > 0.85 and math.sin(u * 60) > 0.6) else 0.0, 1.0 - 0.5 * u), b=0.35, kapa=(True, True)).kur("govde")

# ---------------------------------------------------------------- 4) toplanma: dudaktan çıkan akıntının ucu iki kaşa ayrılır (ön = +Y, 0.7 m)
tp = S()
pts = [Vector((0, 0.45 * i / 6, 0)) for i in range(7)]
tp.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.06 + 0.05 * u), math.sin(a) * (0.06 + 0.05 * u)), m=8, renk=lambda u, a, p: (0.0, 1.0 - 0.3 * u), b=0.2, kapa=(True, False)))
for sx in (-1, 1):
    pts = [Vector((sx * 0.25 * w ** 1.2, 0.42 + 0.3 * w, 0.18 * w ** 1.5)) for w in [i / 6 for i in range(7)]]
    tp.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.08 * (1 - 0.85 * u)), math.sin(a) * (0.08 * (1 - 0.85 * u))), m=7,
                  renk=lambda u, a, p: (0.85 if u > 0.7 else 0.0, 1.0 - 0.5 * u), b=0.5))
tp.kur("topla")

# ---------------------------------------------------------------- 5) çarpma: çene iki yana yayılır (iki geniş kıvrık su kanadı) + ortada dik taç
cp = S()
for sx in (-1, 1):
    yp = levha(1.1, 0.05, 2.2, 0.12, nu=6, nv=3, kivir=0.6, sivri=1.2, renk=lambda u, v, p: (0.85 if (u > 0.6 or abs(v) > 0.7) else 0.0, 1.0 - 0.7 * u), b=0.3 + 0.2 * sx)
    yp.don(lambda q, sx=sx: Matrix.Rotation(sx * 1.35, 3, 'Z') @ (Matrix.Rotation(0.35, 3, 'X') @ q))
    cp.ekle(yp)
for k in range(7):
    yp = levha(0.3, 0.02, random.uniform(1.0, 1.8), 0.08, nu=4, nv=2, kivir=0.3, sivri=0.9, renk=lambda u, v, p: (0.85 if u > 0.5 else 0.0, 1.0 - 0.7 * u))
    a = k / 7 * math.tau
    yp.don(lambda q, a=a: Matrix.Rotation(a, 3, 'Z') @ (Matrix.Rotation(1.15, 3, 'X') @ q + Vector((0, 0.3, 0))))
    cp.ekle(yp)
cp.kur("carp")

disa_aktar("terumi_suiton_suiryu", {"islak": islak_doku(128, 21.0)})
if "--onizle" in sys.argv:
    onizle_su("terumi_suiton_suiryu", "sD", yerlesim={"bas": (0, 0, 1.5), "cene": (0, 0, 1.5), "govde": (2.2, -1.5, 1.5), "topla": (-1.8, 0, 1.5), "carp": (0, 3.5, 0)},
              acilar=[("yan", (9, 0.5, 1.6), (0, 0.8, 1.4), 5.0), ("capraz", (-5, 5, 4), (0, 0.8, 1.2), 6.0), ("on", (0.3, 10, 1.8), (0, 0, 1.5), 3.4)])
