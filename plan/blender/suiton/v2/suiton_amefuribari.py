# Suiton: Amefuribari v2 (Suiton rehberi kart 062, palet J): elden göğe fışkıran su, hedefin üstünde dalgalanan su tabakası;
# önce seyrek yuvarlak damlalar düşer, aynı irtifa bandında incelip iğneye döner; yere saplanan uç bir kare parlar, arkadaki sıvı
# nokta nokta yayılır. Gövde (damla / iğne), kaynak (fışkırma, tabaka), temas (saplanma noktaları) ayrı nesne.
# Çıkış: godot/data/fx_suiton_amefuribari.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s6170_yardim import *

basla(62)

# ---------------------------------------------------------------- 1) damla: dolgun yuvarlak su damlası (alt yüzü dolu, üstü hafif sivri), Ø 0.2
donel([(0.0, 0.13), (0.035, 0.11), (0.075, 0.06), (0.098, 0.0), (0.09, -0.05), (0.055, -0.085), (0.0, -0.095)], m=10,
      renk=lambda w, a, p: (1 - w, 0.8 if (0.3 < w < 0.5 and math.sin(a * 3) > 0.3) else 0.0, 1.0), b=0.4,
      kapa_alt=True).don(lambda p: Vector((p.x, -p.z, p.y))).kur("damla")   # Blender +Y = düşüş yönü (Godot -Z)

# ---------------------------------------------------------------- 2) iğne: ince, uzun, ucu keskin; arka ucu kesik kesik çözülür (saydam değil)
yol = [Vector((0, 0.45 - 1.0 * i / 9, 0)) for i in range(10)]   # u=0 uç (önde), u=1 arka


def k_igne(u, a):
    r = 0.004 + 0.04 * math.sin(min(1.0, u / 0.35) * math.pi / 2) if u < 0.35 else 0.044 * (1 - 0.55 * (u - 0.35) / 0.65)
    return (math.cos(a) * r, math.sin(a) * r)


supur(yol, k_igne, m=6, renk=lambda u, a, p: (0.9 if u < 0.12 else (0.65 if (u > 0.4 and math.sin(a * 2 + u * 9) > 0.5) else 0.0), 1.0 - 0.75 * u),
      b=0.7, kapa=(False, True)).renk(lambda p, r, g, b, a: (1 - r, g, b, a)).kur("igne")   # R: arka uç salınır

# ---------------------------------------------------------------- 3) fışkırma: elden göğe yükselen dar su sütunu, tepesi parmak parmak kopar (Godot'ta yukarı uzar)
f = S()
yolf = [Vector((0.03 * math.sin(i * 0.8), 0.02 * math.cos(i * 0.6), 3.0 * i / 11)) for i in range(12)]
f.ekle(supur(yolf, lambda u, a: (math.cos(a) * (0.13 - 0.06 * u) * (1 + 0.15 * math.sin(a * 3 + u * 8)), math.sin(a) * (0.13 - 0.06 * u) * (1 + 0.15 * math.sin(a * 3 + u * 8))),
             m=8, renk=lambda u, a, p: (0.8 if (u > 0.9 or (math.sin(a * 2 + u * 14) > 0.75)) else 0.0, 1.0 - 0.6 * u), b=0.1, kapa=(True, False)))
for k in range(4):   # tepede kopan parmaklar
    a0 = k / 4 * math.tau + 0.3
    p0 = Vector((math.cos(a0) * 0.05, math.sin(a0) * 0.05, 2.9))
    pts = [p0 + Vector((math.cos(a0) * 0.12 * (i / 5) ** 1.3, math.sin(a0) * 0.12 * (i / 5) ** 1.3, 0.55 * i / 5 + random.uniform(0, 0.15) * i / 5)) for i in range(6)]
    f.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.05 * (1 - u) + 0.008), math.sin(a) * (0.05 * (1 - u) + 0.008)), m=5,
                 renk=lambda u, a, p: (0.85 if u > 0.5 else 0.0, 0.5 - 0.3 * u), b=0.2 + k * 0.1))
f.kur("fiskir")

# ---------------------------------------------------------------- 4) tabaka: göğe asılı dalgalı su katı (yarıçap 1, Godot'ta 5.5 m); kenarı taraklı köpük, altında sarkan damla memeleri
pr = [(0.0, 0.07), (0.35, 0.075), (0.7, 0.05), (0.92, 0.02), (1.0, -0.02), (0.9, -0.06), (0.6, -0.07), (0.25, -0.06), (0.0, -0.065)]
tb = donel(pr, m=24, dalga=lambda a, w: 1.0 + 0.09 * math.sin(a * 7) + 0.05 * math.sin(a * 13 + 1.1),
           renk=lambda w, a, p: (0.2, 0.85 if (0.25 < w < 0.6 and math.sin(a * 11 + p.x * 3) > -0.3) else 0.0, 1.0), b=0.5, kapa_alt=True)
puruz(tb, 0.025, 2.2, 1.0)
tb.don(lambda p: Vector((p.x, p.y, p.z + 0.06 * math.sin(p.x * 4.0) * math.cos(p.y * 3.3))))
for k in range(9):   # sarkan memeler (damlanın doğduğu yer)
    a = random.uniform(0, math.tau); r = random.uniform(0.15, 0.8)
    c = Vector((math.cos(a) * r, math.sin(a) * r, -0.05))
    tb.ekle(donel([(0.0, 0.0), (0.05, -0.01), (0.04, -0.06), (0.018, -0.1), (0.0, -0.13)], m=6,
                  renk=lambda w, a, p: (w, 0.0, 1.0), kapa_alt=False).don(lambda p, c=c: p + c))
tb.kur("tabaka")

# ---------------------------------------------------------------- 5) noktalar: saplanmanın arkasından halka halinde yayılan yassı su noktaları (yarıçap 1)
nk = S()
for k in range(9):
    a = k / 9 * math.tau + random.uniform(-0.2, 0.2)
    r = random.uniform(0.75, 1.05)
    s = random.uniform(0.09, 0.15)
    d = donel([(0.0, 0.035), (s * 0.6, 0.03), (s, 0.0)], m=6, renk=lambda w, a, p: (w, 0.7 if w > 0.7 else 0.0, 1.0 - 0.3 * w), kapa_alt=True)
    d.don(lambda p, a=a, r=r: Matrix.Rotation(a, 3, 'Z') @ Vector((p.x * 1.5 + r, p.y, p.z)))
    nk.ekle(d)
nk.ekle(donel([(0.0, 0.05), (0.12, 0.035), (0.2, 0.0)], m=10, renk=lambda w, a, p: (w, 0.0, 1.0), kapa_alt=True))
nk.kur("nokta")

disa_aktar("suiton_amefuribari", {"islak": islak_doku(96, 3.3)})
if "--onizle" in sys.argv:
    onizle_su("suiton_amefuribari", "sJ", yerlesim={"damla": (-1.4, 0, 2.6), "igne": (-0.7, 0, 2.6), "fiskir": (-2.6, 0, 0), "tabaka": (1.2, 0, 2.6), "nokta": (1.2, 0, 0.3)},
              acilar=[("yan", (0, -12, 1.6), (0, 0, 1.6), 5.2), ("capraz", (-5, -6, 5), (0, 0, 1.4), 5.4)])
