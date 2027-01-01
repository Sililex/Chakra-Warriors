# Fūton: Kakeami v2 (Fūton rehberi kart 045, palet B): ileri atılan, hedefi saran GÖRÜNMEZ rüzgâr ağı.
# Ağın kendisi neredeyse görünmez: incecik, kesik akan teller; ağı ele veren DÜĞÜM noktalarıdır (küçük dört uçlu parıltı).
# ag        : yarıçap 1 düz ağ (8 ışın + 3 halka; halkalar ışın arasında içe sarkar), XY düzlemi, merkez 0
# dugum     : 25 düğüm (ışın x halka kesişimleri + merkez)
# sar       : bağlanan gövdeyi saran çapraz teller (yarıçap 0.55, 0.1-1.9 m; üç sağa, üç sola sarmal)
# sar_dugum : saran tellerin kesişim düğümleri
# Çıkış: godot/data/fx_futon_kakeami.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f41_yardim import *

basla(45)
ID = "futon_kakeami"
UST = lambda u, p, t: (0, 0, 1)
TEL = 0.022


def yildiz(y, p, nrm, boy=0.1, gen=0.035, don=0.0):
    """dört uçlu küçük parıltı: iki kesişen sivri şerit (nrm düzleminde)"""
    nrm = Vector(nrm).normalized()
    a = nrm.orthogonal().normalized()
    b = nrm.cross(a).normalized()
    for k in range(2):
        ang = don + k * math.pi / 2
        e = a * math.cos(ang) + b * math.sin(ang)
        pts = [p + e * (-boy + 2 * boy * i / 4) for i in range(5)]
        serit(y, pts, lambda u: 0.004 + gen * math.sin(u * math.pi) ** 1.5, lambda u, q, t: nrm, G=1.0, B=0.5, sirt=0.25, kesit=3, r0=0.05, r1=0.05)


# ---------------------------------------------------------------- düz ağ
y = Yap()
ISIN = 8
for k in range(ISIN):
    a = k / ISIN * math.tau
    pts = [Vector((math.cos(a) * u, math.sin(a) * u, 0.0)) for u in [i / 11 for i in range(12)]]
    serit(y, pts, lambda u: TEL * (1.0 - 0.3 * u), UST, G=0.15, B=k / ISIN, sirt=0.1, kesit=3, r0=0.1, r1=0.1)
for h in range(3):
    rr = (h + 1) / 3
    pts = []
    for k in range(ISIN * 4 + 1):
        a = k / (ISIN * 4) * math.tau
        sark = 1.0 - 0.07 * math.sin(((k % 4) / 4) * math.pi)     # ışın arasında içe sarkma
        pts.append(Vector((math.cos(a) * rr * sark, math.sin(a) * rr * sark, 0.0)))
    serit(y, pts, lambda u: TEL * 0.85, UST, G=0.15, B=0.3 + h * 0.2, sirt=0.1, kesit=3, r0=0.1, r1=0.1)
kur(y, "ag")

y = Yap()
yildiz(y, Vector((0, 0, 0.004)), (0, 0, 1), 0.08, 0.04)
for k in range(ISIN):
    a = k / ISIN * math.tau
    for h in range(3):
        rr = (h + 1) / 3
        yildiz(y, Vector((math.cos(a) * rr, math.sin(a) * rr, 0.004)), (0, 0, 1), 0.055 + 0.015 * h, 0.03, don=a)
kur(y, "dugum", sert=True)   # küçük parıltı: alt bölünmez (bütçe)

# ---------------------------------------------------------------- saran teller (silindir, +Z boyunca)
R = 0.55
y = Yap()
kes = []
for s in (-1, 1):
    for k in range(3):
        a0 = k / 3 * math.tau
        pts = []
        for i in range(28):
            u = i / 27
            a = a0 + s * u * math.radians(300)
            pts.append(Vector((math.cos(a) * R, math.sin(a) * R, 0.1 + 1.8 * u)))
        serit(y, pts, lambda u: TEL * 1.2, lambda u, p, t: (p.x, p.y, 0), G=0.2, B=k / 3, sirt=0.1, kesit=3, r0=0.1, r1=0.1)
kur(y, "sar")
# kesişimler: a0_i + u*300° = a0_j - u*300° (mod 360) → u = ((a0_j - a0_i) mod 360 + 360 m) / 600
y = Yap()
for i in range(3):
    for j in range(3):
        for m in range(3):
            u = (((j - i) % 3) * 120 + 360 * m) / 600.0
            if 0.02 < u < 0.98:
                a = math.radians(i * 120) + u * math.radians(300)
                p = Vector((math.cos(a) * R * 1.01, math.sin(a) * R * 1.01, 0.1 + 1.8 * u))
                yildiz(y, p, (p.x, p.y, 0), 0.06, 0.03)
kur(y, "sar_dugum", sert=True)

disa_aktar(ID)
if "--onizle" in sys.argv:
    onizle2(ID, "fB", yerlesim={"sar": (3, 0, -1), "sar_dugum": (3, 0, -1)},
            acilar=[("ust", (1.5, 0, 8), (1.5, 0.01, 0), 4.6), ("capraz", (-3, -4, 3), (1.2, 0, 0), 5.0)])
