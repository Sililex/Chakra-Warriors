# Suiton: Mizuame Nabara v2 (Suiton rehberi kart 042): düşük parlaklıklı, loblu şurup zemini.
# akis: ağızdan yere kıvrılan kalın şurup kolu (kök ağızda, uç 5 m önde yerde); gol: kalın kıyılı, iki yana dallanan loblu göl (yarıçap 1);
# tel: ayakla yer arasında uzayıp ortadan kopan iplik; ayak: ayrılan ayağın izi (kabarık kenarlı çukur); topak: düşen ağır damla.
# Çıkış: godot/data/fx_suiton_mizuame_nabara.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s41_yardim import *

basla(42)

# ---------------------------------------------------------------- 1) dökülen kol: ağız (0,0,1.5) → yer (0,5,0); kalın, topaklı
yol = []
for i in range(16):
    u = i / 15
    yol.append(Vector((0.15 * math.sin(u * 5.0), 5.0 * u, 1.5 * (1 - u) ** 1.6 + 0.6 * math.sin(u * math.pi) * (1 - u) + 0.05)))
ak = tup(yol, lambda u: ((0.13 + 0.1 * u + 0.05 * math.sin(u * 23)) , (0.13 + 0.1 * u + 0.05 * math.sin(u * 23))), m=10, bas=0.85, ton=0.5)
y = Y()
for i in range(len(ak.V)):
    u = ak.R[i]
    y.nokta(ak.V[i], u, 0.0, 0.5, ak.UV[i], 1.0 - 0.85 * u)
y.F = ak.F
y.kur("akis", kapali=True)


# ---------------------------------------------------------------- 2) göl: loblu kontur, iki yanda (±X) dal; kalın kabarık kıyı, ortası düz
def kontur(a):
    r = 0.8 + 0.08 * noise.noise(Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, 0.7))) + 0.06 * math.sin(a * 5 + 1)
    r += 0.26 * math.exp(-((a % math.tau) - 0.15) ** 2 * 9) + 0.22 * math.exp(-((a % math.tau) - math.pi - 0.2) ** 2 * 9)   # iki yana dallar
    return r


def gol(u, v):
    a = v * math.tau
    R = kontur(a)
    # u 0..0.8 düz iç, 0.8..1 kıyı sırtı (kabarık, dışa yuvarlanır)
    if u < 0.78:
        r = R * (u / 0.78) * 0.9
        z = 0.03 + 0.012 * noise.noise(Vector((math.cos(a) * r * 3, math.sin(a) * r * 3, 2.0)))
        g = 0.0
    else:
        k = (u - 0.78) / 0.22               # sırt kesiti 0 → 1
        s = k * math.pi
        r = R * (0.9 + 0.1 * (1 - math.cos(s)) * 0.5 + 0.04 * math.sin(s))
        z = 0.03 + 0.12 * math.sin(s) * (0.85 + 0.3 * noise.noise(Vector((math.cos(a) * 4, math.sin(a) * 4, 0.3))))
        g = 0.75 if 0.2 < k < 0.55 else 0.0    # sırtın üstünde kesik parlak çizgi
    p = Vector((math.cos(a) * r, math.sin(a) * r, z))
    return p, u, g, 0.5, 1.0 - 0.8 * u
yuzey(gol, 12, 44, kutup=False).kur("gol")


# ---------------------------------------------------------------- 3) tel: ayakla yer arası (0 → 0.6 yukarı), ortası ince; A ortada en düşük (ortadan kopar)
def tel(u, v):
    a = v * math.tau
    z = 0.6 * u
    r = 0.025 + 0.06 * (abs(u - 0.5) * 2) ** 2.2 + (0.05 * (1 - u / 0.12) if u < 0.12 else 0.0)
    p = Vector((math.cos(a) * r + 0.03 * math.sin(u * 7), math.sin(a) * r, z))
    return p, u, 0.0, 0.5, 0.15 + 0.85 * abs(u - 0.5) * 2
yuzey(tel, 12, 8).kur("tel", kapali=True)


# ---------------------------------------------------------------- 4) ayak izi: oval çukur + kabarık dudak (yarıçap ~0.25)
def ayak(u, v):
    a = v * math.tau
    s = u * math.pi
    r = (0.06 + 0.22 * u) * (1.0 + 0.35 * math.cos(a) ** 2)
    z = -0.03 * (1 - u) + 0.07 * math.sin(s) ** 2 * (u > 0.4)
    p = Vector((math.cos(a) * r * 0.7, math.sin(a) * r * 1.2, z + 0.03))
    g = 0.7 if 0.6 < u < 0.8 else 0.0
    return p, u, g, 0.5, 1.0 - 0.6 * u
yuzey(ayak, 6, 18, kutup=False).kur("ayak")


# ---------------------------------------------------------------- 5) topak: düşen ağır şurup damlası (yassı, kuyruklu)
def topak(u, v):
    a = v * math.tau
    th = u * math.pi
    y_ = math.cos(th) * (0.18 if math.cos(th) > 0 else 0.32)
    r = math.sin(th) ** 0.9 * 0.16 * (1 + 0.1 * math.sin(a * 3))
    return Vector((math.cos(a) * r, math.sin(a) * r, y_)), u, 0.0, 0.5, 1.0 - 0.6 * u
yuzey(topak, 8, 10).kur("topak", kapali=True)

disa_aktar("suiton_mizuame_nabara")
if "--onizle" in sys.argv:
    onizle_su("suiton_mizuame_nabara", "Y", yerlesim={"gol": (0, 2.5, 0), "akis": (-3, -3, 0), "tel": (2.5, -1.5, 0), "ayak": (3.2, -1.5, 0), "topak": (3.8, -1.5, 0.3)},
              acilar=[("capraz", (-7, -7, 6), (0, 0.5, 0), 9.0), ("ust", (0.2, 2.3, 12), (0, 2.5, 0), 5.0)])
