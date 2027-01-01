# Suiton: Ameshikō v2 (Suiton rehberi kart 033, palet D): dört dalıcıdan minik köpekbalığı yağmuruna.
# sutun: yerden göğe tek fıskiye (10 m), tepede dört kola ayrılır (kollar burunlarını aşağı çevirir); dip: avucun vurduğu yerde kabaran taç.
# kopek: ince, sivri burunlu dalıcı (boy 2.4 m, burun -Z/+Y önde; kuyruk ayrı: kuyruk_k). minik: damla boyu köpekbalığı (0.8 m; sırt ve
# kuyruk çentikli damla). carp: dalışın dar dik taç sıçraması. cit: minik damla vuruşu.
# Çıkış: godot/data/fx_suiton_ameshiko.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s3140_yardim import *

basla(33)

# ---------------------------------------------------------------- sutun: gövde 0 → 8.6 m (dibi kalın, yukarı incelir), 4 kol
s = Y2()
yol = [Vector((0.08 * math.sin(i * 0.7), 0.06 * math.cos(i * 0.9), 8.8 * i / 15)) for i in range(16)]
s.ekle(govde(yol, lambda u, a: ((0.85 - 0.5 * u ** 0.7) * math.cos(a) * (1 + 0.1 * math.sin(a * 5 + u * 14)), (0.85 - 0.5 * u ** 0.7) * math.sin(a) * (1 + 0.1 * math.sin(a * 5 + u * 14))),
             m=14, uc_bas=False, uc_son=False, gfn=lambda u, a: 0.7 if math.sin(a * 3 + u * 25) > 0.75 else 0.0, afn=lambda u: 1.0 - 0.75 * u, rfn=lambda u: 0.15 + 0.3 * u))
for k in range(4):
    a = k / 4 * math.tau + 0.4
    o = Vector((math.cos(a), math.sin(a), 0))
    pts = []
    for i in range(10):
        u = i / 9
        pts.append(Vector((0, 0, 8.2)) + o * (2.6 * u) + Vector((0, 0, 1.9 * math.sin(u * math.pi * 0.75) - 0.6 * u * u)))
    s.ekle(govde(pts, lambda u, aa: (math.cos(aa) * (0.38 * (1 - 0.65 * u)), math.sin(aa) * (0.38 * (1 - 0.65 * u))), m=10, uc_bas=False,
                 gfn=lambda u, aa: 0.8 if u > 0.8 else 0.0, afn=lambda u: 0.35 - 0.3 * u, rfn=lambda u: 0.5 + 0.5 * u))
s.kur("sutun")

# ---------------------------------------------------------------- dip: avucun vurduğu yerde kabaran alçak taç (yarıçap 1.4)
def f_dip(u, v):
    a = v * math.tau
    dil = 0.5 + 0.5 * math.cos(a * 6 + 0.3)
    r = 0.5 + 1.0 * u + 0.15 * dil * u
    z = 1.2 * math.sin(u * math.pi * 0.7) * (0.45 + 0.55 * dil)
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, 0.85 if u > 0.6 and dil > 0.45 else 0.0, 1.0 - 0.85 * u)
kat(izgara(f_dip, 6, 30, kapali_v=True, b=0.6), 0.08).kur("dip")

# ---------------------------------------------------------------- kopek: ince dalıcı (burun +Y 1.2, kuyruk kökü -1.0)
yol = [Vector((0, 1.25 - 2.25 * i / 13, 0.06 * math.sin(i / 13 * math.pi))) for i in range(14)]
def k_kopek(u, a):
    pr = min(1.0, (u / 0.3)) ** 0.55 * (1.0 - 0.75 * max(0.0, (u - 0.35) / 0.65) ** 1.3)
    s_ = math.sin(a)
    w = 0.34 * pr
    h = (0.38 if s_ > 0 else 0.3) * pr
    return (math.cos(a) * w, s_ * h)
kp = govde(yol, k_kopek, m=14, gfn=lambda u, a: 0.7 if (u < 0.08) or (abs(math.cos(a)) > 0.95 and u < 0.25) else 0.0,
           afn=lambda u: 1.0 - 0.55 * u, rfn=lambda u: 0.1 + 0.4 * u)
kp.ekle(bicak(Vector((0, 0.15, 0.3)), Vector((0, -0.45, 0.25)), Vector((0, -0.7, 0.95)), 0.07, n=5, m=8))
for sx in (-1, 1):
    kp.ekle(bicak(Vector((sx * 0.25, 0.4, -0.12)), Vector((sx * 0.26, -0.05, -0.12)), Vector((sx * 0.95, -0.35, -0.42)), 0.05, n=5, m=8))
kp.kur("kopek")
# kuyruk (kök 0,0,0 → Godot'ta gövde sonuna; savrulur)
ky = Y2()
ky.ekle(bicak(Vector((0, 0.1, 0.02)), Vector((0, -0.2, 0.0)), Vector((0, -0.8, 0.75)), 0.06, n=5, m=8, r0=0.4, kivir=Vector((0, -0.1, 0))))
ky.ekle(bicak(Vector((0, 0.1, -0.02)), Vector((0, -0.2, 0.0)), Vector((0, -0.6, -0.5)), 0.05, n=5, m=8, r0=0.4))
ky.kur("kuyruk_k")

# ---------------------------------------------------------------- minik: damla boyu köpekbalığı (0.8 m), sırt ve kuyruk çentiği
yol = [Vector((0, 0.42 - 0.72 * i / 9, 0.0)) for i in range(10)]
mn = govde(yol, lambda u, a: (math.cos(a) * 0.16 * math.sin(min(1.0, 0.25 + u * 1.15) * math.pi * 0.78) ** 0.8,
                              math.sin(a) * 0.17 * math.sin(min(1.0, 0.25 + u * 1.15) * math.pi * 0.78) ** 0.8),
           m=10, gfn=lambda u, a: 0.75 if u < 0.12 else 0.0, afn=lambda u: 1.0 - 0.5 * u, rfn=lambda u: 0.2 + 0.6 * u)
mn.ekle(bicak(Vector((0, 0.08, 0.12)), Vector((0, -0.12, 0.1)), Vector((0, -0.2, 0.36)), 0.035, n=3, m=6))
mn.ekle(bicak(Vector((0, -0.24, 0.0)), Vector((0, -0.32, 0.0)), Vector((0, -0.52, 0.26)), 0.03, n=3, m=6, r0=0.6))
mn.ekle(bicak(Vector((0, -0.24, 0.0)), Vector((0, -0.32, 0.0)), Vector((0, -0.48, -0.18)), 0.03, n=3, m=6, r0=0.6))
mn.kur("sert_minik")

# ---------------------------------------------------------------- carp: dar dik taç (yarıçap 0.9, boy 2.2)
def f_carp(u, v):
    a = v * math.tau
    dil = 0.5 + 0.5 * math.cos(a * 5 + 1.0)
    r = 0.35 + 0.55 * u + 0.12 * dil * u
    z = 2.2 * math.sin(u * math.pi * 0.55) * (0.35 + 0.65 * dil)
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, 0.85 if u > 0.55 and dil > 0.4 else 0.0, 1.0 - 0.85 * u)
kat(izgara(f_carp, 7, 25, kapali_v=True, b=0.5), 0.07).kur("carp")

def f_cit(u, v):
    a = v * math.tau
    dil = 0.5 + 0.5 * math.cos(a * 4)
    r = 0.15 + 0.3 * u
    z = 0.45 * math.sin(u * math.pi * 0.6) * (0.4 + 0.6 * dil)
    return (Vector((math.cos(a) * r, math.sin(a) * r, z)), u, 0.8 if u > 0.5 else 0.0, 1.0 - 0.8 * u)
kat(izgara(f_cit, 4, 16, kapali_v=True, b=0.5), 0.04).kur("sert_cit")

disa_aktar("suiton_ameshiko", {"islak": islak_doku(128, 7.7)})
if "--onizle" in sys.argv:
    onizle_su("suiton_ameshiko", "D",
              yerlesim={"kopek": (5, 0, 3), "kuyruk_k": (5, -1.0, 3.06), "minik": (5, 0, 1.4), "carp": (8.5, 0, 0), "cit": (5, 1.5, 0), "dip": (0, 0, 0)},
              acilar=[("yan", (3, -26, 5), (3.5, 0, 5), 13.0), ("capraz", (14, -14, 12), (3, 0, 4), 14.0), ("yakin", (9, -4, 4), (5, -0.2, 2.4), 4.5)])
