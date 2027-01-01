# Doton: Doryū Taiga v2 (Doton rehberi kart 032, palet M): zeminde yatay akan ağır toprak nehri.
# Eksen: +Y akış yönü (Godot -Z), +Z yukarı. Tek yüksek dalga DEĞİL: uzun, alçak akış yatağı.
#   yatak   : 4 m'lik nehir modülü (X ±2.5 m): iki yanda kalkık koyu kıyı (R düşük), ortada üç uzun oluk; dış kenar zemin altına kıvrılır.
#             UV.x = enine (0..1), UV.y = boyuna (0..1). A = kuruma sırası (kıyıdan ortaya). Godot'ta 0.3 m bindirilerek dizilir.
#   cephe   : akışın ucundaki alçak, kalın yuvarlanan balçık dudağı (yükseklik ~0.55 m, genişlik 4.4 m).
#   tas_ada0..2 : yanlarda geride kalan toprak adaları (yassı, birkaç geniş pah).
#   v_iz    : sürüklenen bacakların arkasında açılan V izi (arkaya açılan iki alçak balçık sırtı).
#   damla   : kıyıdan sıçrayan ağır balçık topağı.
import sys, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *
from d25_32_yardim import *

ID = "doton_doryu_taiga"
basla(32)


def yatak_fn(u, v):
    # u boyuna 0..1 (4 m), v enine 0..1
    y = u * 4.0
    x = (v - 0.5) * 5.0
    ax = abs(x)
    kiyi = math.exp(-((ax - 2.05) / 0.22) ** 2)
    olukk = sum(math.exp(-((x - o) / 0.16) ** 2) for o in (-0.9, 0.0, 0.9))
    n = noise.noise(Vector((x * 0.9, y * 0.7, 3.3)))
    z = 0.08 + 0.16 * kiyi - 0.04 * olukk * (ax < 1.5) + 0.02 * n * (ax < 1.8)
    z -= 0.17 * max(0.0, (ax - 2.3) / 0.2) ** 1.5             # toplam kalınlık < 0.4 m: zemin örtüsü eğime oturtur
    R = 0.12 if kiyi > 0.45 or ax > 2.3 else (0.55 if olukk > 0.5 else 1.0)
    G = 0.7 if (kiyi > 0.8) else 0.3
    A = 0.15 + 0.85 * (1.0 - min(1.0, ax / 2.4))
    return (x, y, z), R, G, u, A


izgara("yatak", 10, 26, yatak_fn)


def cephe_fn(u, v):
    # u enine 0..1, v kesit (arkadan üste, öne, alta yuvarlak)
    x = (u - 0.5) * 4.4
    hx = 1.0 - abs(2 * u - 1) ** 3
    a = v * math.pi * 1.15
    rr = 0.5 * hx + 0.05
    y = -0.6 * (1 - v) + math.sin(a) * rr * 0.9 + 0.2
    z = (1 - math.cos(a)) * 0.5 * rr * 1.1 + 0.05
    n = noise.noise(Vector((x * 1.3, v * 2, 8.0)))
    z += 0.05 * n * hx
    return (x, y, z), 0.25 + 0.75 * min(1.0, z / 0.4), 0.3, u, 0.3 + 0.7 * hx


izgara("cephe", 16, 12, cephe_fn)
for i in range(3):
    sert("tas_ada%d" % i, tas_nokta(0.65 - i * 0.12, 0.45 - i * 0.07, 0.2, n=12 + i, tohum=1.3 + i * 1.9, basik=0.5, alt=0.5), b=i / 3)


def viz_fn(u, v):
    # u: boy (0 bacak → 1 arka), v: kesit; iki kol: v<0.5 sol, >=0.5 sağ
    s = -1 if v < 0.5 else 1
    w = (v % 0.5) * 2
    yy = -u * 1.2
    xx = s * (0.12 + u * 0.55) + (w - 0.5) * 0.18
    z = 0.13 * math.sin(math.pi * w) * (1 - u) ** 0.7 * min(1.0, u * 6 + 0.3)
    return (xx, yy, z - 0.01), 0.4 + 0.6 * math.sin(math.pi * w), 0.3, u, 1.0 - 0.8 * u


izgara("v_iz", 10, 13, viz_fn)


def damla_fn(u, v):
    a = v * math.tau
    el = (u - 0.5) * math.pi
    r = 0.15 * (1.0 + 0.15 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, u * 3 + 1))))
    return (math.cos(el) * math.cos(a) * r, math.cos(el) * math.sin(a) * r, math.sin(el) * r * 0.85), 0.3 + 0.7 * u, 0.3, u, u


izgara("damla", 6, 10, damla_fn, kapali_v=True)

disa_aktar(ID)
if "--onizle" in sys.argv:
    yer = {"yatak": (0, 0, 0), "cephe": (0, 4.2, 0), "tas_ada0": (-2.3, 1.2, 0.2), "tas_ada1": (2.4, 2.8, 0.2), "tas_ada2": (-2.0, 3.3, 0.15),
           "v_iz": (0.4, 2.2, 0.12), "damla": (1.5, 5.0, 0.5)}
    onizle_d(ID, "dM", camurlar=("yatak", "cephe", "v_iz", "damla"), renkler={"tas_ada0": "dT", "tas_ada1": "dT", "tas_ada2": "dT"},
             yerlesim=yer, acilar=dort_aci((0, 2.4, 0), 6.0, 7.5))
