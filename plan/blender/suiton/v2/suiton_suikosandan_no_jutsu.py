# Suiton: Suikōsandan no Jutsu v2 (Suiton rehberi kart 034, palet D): zemin altından ardışık gelen beş avcı.
# yuzgec: toprağı yaran sırt yüzgeci + önünde kabaran su tümseği (kök yerde 0,0,0; ileri +Y). iz: ardında V açan alçak iki sırt (ayrı kök).
# atla: yerden fırlayıp kısa yay çizerek dalan tıknaz köpekbalığı (burun +Y, boy 2.3 m; kuyruk ayrı: kuyruk_a).
# tac: inişte dar dik taç. cikis: fırladığı yerde yırtılan alçak su halkası. Çıkış: godot/data/fx_suiton_suikosandan_no_jutsu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3140_yardim import *

basla(34)

# ---------------------------------------------------------------- yuzgec: yüzgeç + önünde kabaran tümsek (yerin altı gömülü)
y = Y2()
y.ekle(bicak(Vector((0, 0.35, -0.1)), Vector((0, -0.55, -0.1)), Vector((0, -0.85, 1.05)), 0.12, n=7, m=10, kivir=Vector((0, -0.15, 0))))
def f_tumsek(u, v):
    # u: önden (y=+1.1) arkaya (y=-1.4), v: yandan yana
    yy = 1.1 - 2.5 * u
    x = (v * 2 - 1) * (0.25 + 0.75 * math.sin(min(1.0, u * 1.6) * math.pi * 0.5))
    k = 1 - abs(v * 2 - 1) ** 2
    z = 0.45 * k * math.sin(min(1.0, u * 2.2) * math.pi * 0.5) * (1 - 0.6 * u) - 0.12
    g = 0.8 if (u < 0.25 and k > 0.3) or abs(v * 2 - 1) > 0.82 else 0.0
    return (Vector((x, yy, z)), 0.3 + 0.5 * u, g, 1.0 - 0.6 * u)
y.ekle(izgara(f_tumsek, 12, 10, b=0.6))
y.kur("yuzgec")

# ---------------------------------------------------------------- iz: V açan iki alçak sırt (kök 0,0,0, arkaya -Y 3 m)
def f_iz(u, v):
    s = -1 if v < 0.5 else 1
    w = abs(v * 2 - 1)
    yy = -3.2 * u
    x = s * (0.35 + 1.2 * u) + s * (w - 0.5) * 0.5
    z = 0.28 * math.sin(w * math.pi) * (1 - u) ** 0.7 - 0.05
    return (Vector((x, yy, z)), u, 0.8 if 0.3 < w < 0.75 and u < 0.7 else 0.0, 1.0 - u)
izgara(f_iz, 12, 12, b=0.4).kur("iz")

# ---------------------------------------------------------------- atla: tıknaz köpekbalığı (burun +Y 1.2, gövde sonu -1.1)
yol = [Vector((0, 1.2 - 2.3 * i / 13, 0.05 * math.sin(i / 13 * math.pi))) for i in range(14)]
def k_atla(u, a):
    pr = min(1.0, (u / 0.22)) ** 0.5 * (1.0 - 0.7 * max(0.0, (u - 0.4) / 0.6) ** 1.2)
    s_ = math.sin(a)
    return (math.cos(a) * 0.42 * pr, s_ * (0.44 if s_ > 0 else 0.36) * pr)
at = govde(yol, k_atla, m=14, gfn=lambda u, a: 0.7 if u < 0.07 or (math.sin(a) < -0.6 and u < 0.2) else 0.0,
           afn=lambda u: 1.0 - 0.5 * u, rfn=lambda u: 0.1 + 0.4 * u)
at.ekle(bicak(Vector((0, 0.2, 0.36)), Vector((0, -0.4, 0.3)), Vector((0, -0.65, 1.0)), 0.08, n=5, m=8))
for sx in (-1, 1):
    at.ekle(bicak(Vector((sx * 0.3, 0.45, -0.15)), Vector((sx * 0.32, 0.0, -0.15)), Vector((sx * 1.05, -0.3, -0.5)), 0.06, n=5, m=8))
at.kur("atla")
ky = Y2()
ky.ekle(bicak(Vector((0, 0.1, 0.02)), Vector((0, -0.2, 0.0)), Vector((0, -0.8, 0.8)), 0.07, n=5, m=8, r0=0.4))
ky.ekle(bicak(Vector((0, 0.1, -0.02)), Vector((0, -0.2, 0.0)), Vector((0, -0.6, -0.55)), 0.06, n=5, m=8, r0=0.4))
ky.kur("kuyruk_a")

# ---------------------------------------------------------------- tac: dar dik taç (yarıçap 0.8, boy 2.6)
def f_tac(u, v):
    a = v * math.tau
    dil = 0.5 + 0.5 * math.cos(a * 6 + 0.7)
    r = 0.3 + 0.45 * u + 0.1 * dil * u
    z = 2.6 * math.sin(u * math.pi * 0.52) * (0.4 + 0.6 * dil)
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, 0.85 if u > 0.55 and dil > 0.35 else 0.0, 1.0 - 0.85 * u)
kat(izgara(f_tac, 7, 24, kapali_v=True, b=0.5), 0.07).kur("tac")

# ---------------------------------------------------------------- cikis: yerin yırtıldığı alçak halka (yarıçap 1)
def f_cik(u, v):
    a = v * math.tau
    r = 0.4 + 0.7 * u
    z = 0.55 * math.sin(u * math.pi) * (0.6 + 0.4 * math.cos(a * 5))
    return (Vector((math.cos(a) * r * 1.3, math.sin(a) * r, z)), u, 0.8 if 0.4 < u < 0.8 else 0.0, 1.0 - 0.8 * u)
kat(izgara(f_cik, 5, 20, kapali_v=True, b=0.6), 0.06).kur("cikis")

disa_aktar("suiton_suikosandan_no_jutsu", {"islak": islak_doku(128, 9.1)})
if "--onizle" in sys.argv:
    onizle_su("suiton_suikosandan_no_jutsu", "D",
              yerlesim={"iz": (0, -0.8, 0), "atla": (4, 0, 1.5), "kuyruk_a": (4, -1.1, 1.55), "tac": (8, 0, 0), "cikis": (11, 0, 0)},
              acilar=[("yan", (5, -14, 2), (5, 0, 1), 13.0), ("capraz", (-5, 6, 5), (3, -1, 0.5), 11.0)])
