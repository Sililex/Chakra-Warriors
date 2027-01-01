# Katon: Tenka v2 (Katon rehberi kart 70, palet F): mühür biter bitmez hedefin tam yerinde ansızın açılan küçük alev ocağı.
#   kivilcim  hedefte çakan dört uçlu ince kıvılcım (mühür anı; uçuş yok)
#   centik    ince sarı çentik: üç ince, dik alev bıçağı (yıldız kesit: üstten de okunur), bir anda yukarı açılır (boy 1)
#   diller    hedefin alt çevresine yapışan kısa kızıl diller: içe kıvrık halka (yarıçap 1, boy ~0.4)
#   kucuk     uzun yanmada aralıklı beliren küçük dil
#   (doku) iz küçük yanık
# Çıkış godot/data/fx_katon_tenka.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(70)

# ---------------------------------------------------------------- 1) çakan kıvılcım: dört ince sivri ışın (XZ düzleminde değil: kameraya her açıdan okunsun diye 3 eksende)
k = Yap()
for yon, boy in ((Vector((1, 0, 0)), 0.32), (Vector((-1, 0, 0)), 0.32), (Vector((0, 0, 1)), 0.45), (Vector((0, 0, -1)), 0.3), (Vector((0, 1, 0)), 0.25), (Vector((0, -1, 0)), 0.25)):
    pts = [yon * boy * w for w in [i / 3 for i in range(4)]]
    k.ekle(tup(pts, lambda w: (0.035 * (1 - w) + 0.002, 0.035 * (1 - w) + 0.002), m=4, bas=1.0, ton=1.15))
k.kur("kivilcim")

# ---------------------------------------------------------------- 2) çentik: üç ince dik bıçak (yıldız), hafif burgulu, uçları yana kıvrık
c = Yap()
for j in range(3):
    a = j / 3 * math.tau + 0.3
    pts = [Vector((0.05 * u + 0.08 * math.sin(u * 4 + j) * u, 0.0, 1.0 * u)) for u in [i / 7 for i in range(8)]]
    t = tup(pts, lambda u: (0.11 * (1 - u) ** 0.6 + 0.004, 0.012), m=4, bas=1.0, ton=1.0, evre=j * 0.3)
    # bıçak x-z düzleminde yassı kurulur, kendi açısına döndürülür (üç bıçak yıldız kesit)
    t.V = [Vector((p.x * math.cos(a) - p.y * math.sin(a), p.x * math.sin(a) + p.y * math.cos(a), p.z)) for p in t.V]
    c.ekle(t)
c.kur("centik")

# ---------------------------------------------------------------- 3) dibe yapışan diller: yarıçap 1 halkada 10 kısa dil, içe (hedefe) kıvrılır
d = Yap()
for j in range(10):
    a = j / 10 * math.tau + random.uniform(-0.15, 0.15)
    dis = Vector((math.cos(a), math.sin(a), 0))
    boy = random.uniform(0.28, 0.45)
    ev = random.random()
    pts = [dis * (1.0 - 0.45 * u ** 1.5) + Vector((0, 0, boy * u)) + Vector((-math.sin(a), math.cos(a), 0)) * 0.05 * math.sin(u * 5 + ev * 6) for u in [i / 6 for i in range(7)]]
    d.ekle(tup(pts, lambda u: (0.16 * (1 - u) ** 0.8 + 0.006, 0.07 * (1 - u) ** 0.8 + 0.004), m=5, bas=1.0, ton=0.42, evre=ev))
d.kur("diller")

# ---------------------------------------------------------------- 4) küçük dil
pts = [Vector((0.03 * math.sin(i * 1.3), 0.02 * math.cos(i), 0.3 * i / 6)) for i in range(7)]
tup(pts, lambda u: (0.08 * (1 - u) ** 0.7 + 0.004, 0.05 * (1 - u) ** 0.7 + 0.004), m=5, bas=1.0, ton=0.55).kur("kucuk")

# ---------------------------------------------------------------- yanık izi
S = 128
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        sinir = 0.62 + 0.18 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 5.1)))
        i = (yy_ * S + xx) * 4
        if r < sinir:
            kk = r / sinir
            ton = 0.05 if kk < 0.6 else 0.13
            px[i:i + 4] = [ton * 1.3, ton * 0.85, ton * 0.6, 0.85 if kk < 0.6 else 0.6]
disa_aktar("katon_tenka", {"iz": (S, px)})
if "--onizle" in sys.argv:
    import k65_onizle
    k65_onizle.onizle("katon_tenka", "F", yerlesim={"kivilcim": (-2.2, 0, 1.2), "centik": (0, 0, 0), "diller": (0, 0, 0), "kucuk": (2.0, 0, 0)},
                      acilar=[("yan", (0, 8, 0.6), (0, 0, 0.6), 5.0), ("ust", (0, 0.01, 8), (0, 0, 0), 4.0)])
