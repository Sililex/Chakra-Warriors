# Katon: En'arare v2 (Katon rehberi kart 57): koyu aralıklar arasından yağan kısa ve ufak ateş dolusu.
# Parçalar: tane (ufak akkor dolu tanesi + çok kısa damla izi, +Y = düşüş yönü), bulut (hedef alanın üstünde koyu kül dilimleri arasında
# kesik sıcak çizgiler; ±1 kare, oyunda alana ölçeklenir), sek (zeminde anlık nokta parlaması: yıldız gibi minik diller),
# sinir (alan kenarı: kesik sıcak çizgili yuvarlak köşeli kare dokusu), benek (kavruk benek dokusu). Çıkış: godot/data/fx_katon_enarare.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(57)

# ---------------------------------------------------------------- 1) tane: küçük, önü yuvarlak akkor tane + iki çok kısa iz (büyük meteor kuyruğu YOK)
t_ = Yap()
t_.ekle(kutle("_", 0.07, -0.08, 0.07, 0.92, loblar=3, kivrim=4, lob_guc=0.15, kiv_guc=0.05, gurultu=0.01, basik=0.8, evre=0.2, m=7, n=5))
for s in range(2):
    a = s * math.pi + 0.5
    pts = [Vector((math.cos(a) * 0.03 * (1 - u), -0.05 - 0.38 * u * (1 - 0.3 * s), math.sin(a) * 0.03 * (1 - u))) for u in [j / 4 for j in range(5)]]
    t_.ekle(tup(pts, lambda u: (0.05 * (1 - u) + 0.004, 0.05 * (1 - u) + 0.004), m=4, bas=0.6, ton=0.6 - 0.1 * s))
t_.kur("tane")

# ---------------------------------------------------------------- 2) bulut: koyu kül dilimleri (aralıklı) + aralarında kesik sıcak çizgiler
b = Yap()
for i in range(13):
    x, y = random.uniform(-0.95, 0.95), random.uniform(-0.95, 0.95)
    lob = kutle("_", 0.12, -0.12, random.uniform(0.11, 0.17), 0.08, loblar=4, kivrim=5, lob_guc=0.3, kiv_guc=0.1, gurultu=0.02, basik=0.8, evre=random.random(), m=8, n=5)
    for k in range(len(lob.V)):
        p = lob.V[k]
        lob.V[k] = Vector((p.x * 1.6 + x, p.y * 1.4 + y, p.z * 0.35))
    b.ekle(lob)
yon = Vector((0.8, 0.35, 0)).normalized()
for i in range(22):
    o = Vector((random.uniform(-1.0, 1.0), random.uniform(-1.0, 1.0), random.uniform(-0.03, 0.03)))
    L = random.uniform(0.12, 0.3)
    pts = [o + yon * L * u for u in [j / 3 for j in range(4)]]
    b.ekle(tup(pts, lambda u: (0.018, 0.018), m=4, bas=1.0, ton=0.95, evre=random.random()))
b.kur("bulut")

# ---------------------------------------------------------------- 3) sek: zeminde anlık nokta parlaması (5 minik dil yıldız gibi + 1 yukarı)
random.seed(571)
s_ = Yap()
for i in range(5):
    a = i / 5 * math.tau + random.uniform(-0.2, 0.2)
    pts = [Vector((math.cos(a) * 0.32 * u, math.sin(a) * 0.32 * u, 0.12 * math.sin(u * math.pi))) for u in [j / 4 for j in range(5)]]
    s_.ekle(tup(pts, lambda u: (0.05 * (1 - u) + 0.004, 0.05 * (1 - u) + 0.004), m=4, bas=0.5, ton=0.75))
pts = [Vector((0, 0, 0.28 * u)) for u in [j / 4 for j in range(5)]]
s_.ekle(tup(pts, lambda u: (0.06 * (1 - u) + 0.004, 0.06 * (1 - u) + 0.004), m=4, bas=0.7, ton=0.85))
s_.kur("sek")

# ---------------------------------------------------------------- dokular: sinir (alan kenarı, kesik sıcak çizgi) + benek (kavruk benek)
S = 256
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        # yuvarlak köşeli kare mesafe (süper elips)
        d = (abs(x) ** 6 + abs(z) ** 6) ** (1 / 6)
        a = math.atan2(z, x)
        i = (yy * S + xx) * 4
        if abs(d - 0.92) < 0.018:
            seg = (a / math.tau * 36 + 36) % 1.0
            if seg < 0.6:
                px[i:i + 4] = [1.0, 0.55, 0.12, 1.0]
        elif abs(d - 0.88) < 0.008:
            px[i:i + 4] = [0.35, 0.1, 0.05, 0.7]
SB = 128
pb = [0.0] * (SB * SB * 4)
for yy in range(SB):
    for xx in range(SB):
        x = xx / SB * 2 - 1; z = yy / SB * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        sinir = 0.55 + 0.15 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.3)))
        i = (yy * SB + xx) * 4
        if r < sinir:
            ton = 0.06 if r < sinir * 0.6 else 0.14
            pb[i:i + 4] = [ton * 1.2, ton * 0.85, ton * 0.6, 0.85]
        elif r < 0.95 and noise.noise(Vector((x * 7, z * 7, 1.1))) > 0.45:
            pb[i:i + 4] = [0.14, 0.1, 0.08, 0.6]   # minik sekme lekeleri
disa_aktar("katon_enarare", {"sinir": (S, px), "benek": (SB, pb)})
if "--onizle" in sys.argv:
    onizle("katon_enarare", "F", yerlesim={"tane": (-2.0, 0, 0), "bulut": (0.5, 0, 0), "sek": (-2.0, -1.2, 0)},
           acilar=[("ust", (0, 0, 8), (0, 0, 0), 5.0), ("capraz", (-3, -3, 2.0), (0, 0, 0), 4.5)])
