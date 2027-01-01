# Mizuame Teppō (Suiton rehberi kart 025, palet Y): uzayan kuyruklu şurup mermileri.
# Parçalar (Blender +Y = uçuş yönü, +Z yukarı):
#   agiz  : çıkış noktasında ağırlaşıp ileri gerilen kısa damla (alt sarkık)
#   top   : önden dolgun, arkadan ipliksi şurup kütlesi — kalın kuyruk + iki ince tel (geç toparlanan)
#   sicra : temas: kalın, küt dilli yapışkan taç; dillerin ucundan sarkan teller
#   gol   : kalın kıyılı, loblu şurup göleti (r ≈ 2.2 m: yavaşlatma alanı 2 m)
#   kopru : ayak çevresinden yere uzanan 6 yapışkan köprü (her telin A'sı ayrı: teller teker teker kopar)
#   kapla : bedeni saran kalın şurup tabakası (omuzdan bele, alt kenardan uzayan damlalar)
#   islak : şurup izi dokusu
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s21_30_yardim import *

ID = "mizuame_teppo"
basla(25)


def agiz_fn(u, v):
    a = v * math.tau
    y = -0.1 + 0.5 * u
    r = 0.16 * math.sin(u * math.pi) ** 0.7 * (1.0 + 0.4 * u)
    z = math.sin(a) * r - 0.06 * u * u
    return Vector((math.cos(a) * r, y, z - (0.05 * u if math.sin(a) < 0 else 0))), u, 0.0, 0.5, 1.0 - 0.5 * u


yuzey(agiz_fn, 14, 16).kur("agiz")

# top: dolgun ön + kalın kuyruk + iki ince tel
tp = Y()


def top_fn(u, v):
    # u: 0 ön burun .. 1 kuyruk ucu
    a = v * math.tau
    y = 0.35 - 1.3 * u
    if u < 0.25:
        r = 0.3 * math.sin(u / 0.25 * math.pi / 2) ** 0.55
    else:
        r = 0.3 * (1.0 - (u - 0.25) / 0.75) ** 1.6 + 0.015
    r *= 1.0 + 0.08 * math.sin(a * 3 + u * 5) * u
    z = math.sin(a) * r * 0.9 - 0.12 * u * u          # kuyruk aşağı sarkar
    p = Vector((math.cos(a) * r, y, z))
    g = 0.68 if (u < 0.2 and math.sin(a) > 0.4) else 0.0   # ön tepede ışık şeridi
    return p, u, g, 0.4, 1.0 - 0.8 * u


tp.ekle(yuzey(top_fn, 26, 18))
for s_ in (1, -1):
    yol_ = [Vector((s_ * (0.12 + 0.06 * t), -0.2 - 1.2 * t, -0.08 - 0.25 * t * t + 0.05 * math.sin(t * 5) * s_)) for t in [0, 0.2, 0.4, 0.6, 0.8, 1]]
    tl = tup(yol_, lambda u: (0.03 * (1 - u) + 0.008, 0.03 * (1 - u) + 0.008), m=6, bas=1.0, ton=0.4)
    t2 = Y()
    t2.V, t2.F, t2.R, t2.G, t2.B, t2.UV = tl.V, tl.F, [0.4 + 0.6 * r_ for r_ in tl.R], [0.0] * len(tl.V), tl.B, tl.UV
    t2.A = [0.5 - 0.45 * r_ for r_ in tl.R]
    tp.ekle(t2)
tp.kur("top")

# sıçrama: küt yapışkan diller + uçlarından sarkan teller (yere bakan taç)
sc = Y()
for i in range(8):
    a0 = i / 8 * math.tau + random.uniform(-0.2, 0.2)
    bo = random.uniform(0.45, 0.75)

    def dil(u, v, a0=a0, bo=bo):
        o = Vector((math.cos(a0), math.sin(a0), 0))
        yan = Vector((-math.sin(a0), math.cos(a0), 0))
        p = o * (0.1 + bo * u) + Vector((0, 0, 0.35 * math.sin(u * 2.0) * bo - 0.1 * u * u))
        p += yan * (v - 0.5) * 0.3 * (1 - 0.55 * u)
        return p, Vector((0, 0, 1)), u, (0.68 if (u < 0.5 and v > 0.4) else 0.0), 0.4, 1.0 - 0.7 * u
    sc.ekle(kalin(dil, 6, 3, lambda u, v: 0.12 * (1 - 0.5 * u)))
    # uçtan sarkan tel
    uc = Vector((math.cos(a0), math.sin(a0), 0)) * (0.1 + bo) + Vector((0, 0, 0.35 * math.sin(2.0) * bo - 0.1))
    yol_ = [uc + Vector((0, 0, -0.35 * t)) + Vector((math.cos(a0), math.sin(a0), 0)) * 0.05 * t for t in [0, 0.33, 0.66, 1]]
    tl = tup(yol_, lambda u: (0.03 * (1 - 0.5 * u), 0.03 * (1 - 0.5 * u)), m=6)
    t2 = Y()
    t2.V, t2.F, t2.R, t2.G, t2.B, t2.UV = tl.V, tl.F, [1.0] * len(tl.V), [0.0] * len(tl.V), tl.B, tl.UV
    t2.A = [0.3] * len(tl.V)
    sc.ekle(t2)
sc.kur("sicra")


def gol_fn(u, v):
    a = v * math.tau
    R = 2.15 * (1.0 + 0.14 * math.sin(a * 5 + 0.7) + 0.08 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 1.1))))
    r = R * u
    h = 0.06 + 0.12 * math.exp(-((u - 0.86) / 0.07) ** 2)     # kalın kıyı
    h += 0.015 * noise.noise(Vector((math.cos(a) * r, math.sin(a) * r, 0.5)) * 1.5)
    if u > 0.97:
        h = -0.02
    p = Vector((math.cos(a) * r, math.sin(a) * r, h))
    g = 0.66 if (0.8 < u < 0.9 and math.sin(a * 7) > 0.0) else 0.0
    return p, u, g, 0.4, 1.0 - 0.6 * u


yuzey(gol_fn, 16, 56, kutup=False).kur("gol")

# köprüler: ayak bileği çevresinden (0.15-0.45 m yükseklik) dışarı ve aşağı sarkarak yere inen teller
kp = Y()
for i in range(6):
    a0 = i / 6 * math.tau + random.uniform(-0.25, 0.25)
    o = Vector((math.cos(a0), math.sin(a0), 0))
    h0 = random.uniform(0.15, 0.5)
    uz = random.uniform(0.5, 0.85)
    yol_ = []
    for k in range(8):
        t = k / 7
        p = o * (0.2 + uz * t) + Vector((0, 0, h0 * (1 - t) - 0.12 * math.sin(t * math.pi)))
        yol_.append(Vector((p.x, p.y, max(0.0, p.z))))
    tl = tup(yol_, lambda u: (0.035 * (1 - 0.6 * math.sin(u * math.pi)) + 0.01, 0.03 * (1 - 0.6 * math.sin(u * math.pi)) + 0.01), m=6)
    t2 = Y()
    t2.V, t2.F, t2.R, t2.G, t2.B, t2.UV = tl.V, tl.F, tl.R, [0.0] * len(tl.V), [i / 6] * len(tl.V), tl.UV
    t2.A = [0.15 + 0.14 * i + 0.05 * math.sin(r_ * math.pi) for r_ in tl.R]   # tel başına ayrı kopma anı
    kp.ekle(t2)
kp.kur("kopru")


def kapla_fn(u, v):
    # u: 0 omuz .. 1 bel altı (alt kenar damlalı), v çevre
    a = v * math.tau
    z = 1.45 - 0.95 * u
    damla = max(0.0, math.sin(a * 5 + 0.4)) ** 6
    if u > 0.75:
        z -= 0.35 * (u - 0.75) / 0.25 * damla
    r = 0.33 + 0.04 * math.sin(a * 3) + 0.06 * (1 - u) - (0.08 * (1 - u) ** 6)
    n = Vector((math.cos(a), math.sin(a) * 1.0, 0.2))
    p = Vector((math.cos(a) * r, math.sin(a) * r * 0.75, z))
    g = 0.66 if (u < 0.2 and math.sin(a * 2) > 0.5) else 0.0
    return p, n.normalized(), u, g, 0.4, 1.0 - 0.6 * u


kalin(kapla_fn, 14, 32, lambda u, v: 0.07, acik_v=False).kur("kapla")

disa_aktar(ID, dokular={"islak": iz_dokusu(64, 9.2, renk=(0.16, 0.24, 0.22), lob=0.2)})

if onizle_mi():
    onizle(ID, "Y", yerlesim={"agiz": (-2.5, 0, 1.4), "top": (-1.2, 0, 1.2), "sicra": (0.6, 0, 1.0), "gol": (0.6, 1.0, 0),
                              "kopru": (2.4, -0.6, 0), "kapla": (2.4, -0.6, 0)},
           acilar=dort((0.3, 0, 0.8), 7, 6.0))
