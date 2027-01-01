# Suiton: Suisandan v2 (Suiton rehberi kart 061, palet J): ağızda tek sıkışmış kütle → ayrılınca beş küçük dolgun mermi yelpaze açar
# → her temasta küçük yıldız sıçraması. Gövde / iz / temas tacı ayrı nesne (rehber: ayrı kökler). Çıkış: godot/data/fx_suiton_suisandan.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s6170_yardim import *

basla(61)

# ---------------------------------------------------------------- 1) mermi: küt, dolgun alın; omuzda kırılan dudak (köpük yalnız orada), incelen kısa kuyruk
yol = [Vector((0, 0.26 - 0.9 * i / 7, 0.012 * math.sin(i * 0.9))) for i in range(8)]


def r_mermi(u):
    if u < 0.2:
        return 0.105 + 0.075 * math.sin(u / 0.2 * math.pi / 2) ** 0.7
    return 0.18 * (1 - ((u - 0.2) / 0.8) ** 1.35) + 0.012


def k_mermi(u, a):
    r = r_mermi(u) * (1.0 + 0.06 * math.sin(a * 3 + u * 5) * u)
    return (math.cos(a) * r, math.sin(a) * r * 0.94)


def c_mermi(u, a, p):
    dudak = 0.12 < u < 0.3 and math.sin(a * 5 + 0.7) > -0.15      # alnın arkasında kesik beyaz dudak
    return (0.8 if dudak else (0.35 if u > 0.85 else 0.0), 1.0 - 0.55 * u)


supur(yol, k_mermi, m=10, renk=c_mermi, b=0.2).kur("mermi")

# ---------------------------------------------------------------- 2) iz: gövdenin arkasından açılan üç ince, yassı şerit (hız çizgisi değil, kopan su)
iz = S()
for k in range(3):
    a0 = k / 3 * math.tau + 0.4
    pts = []
    for i in range(7):
        u = i / 6
        r = 0.07 + 0.06 * u
        pts.append(Vector((math.cos(a0 + u * 0.9) * r, -0.42 - 0.75 * u, math.sin(a0 + u * 0.9) * r)))
    iz.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.07 * (1 - u) ** 0.8 + 0.006), math.sin(a) * (0.07 * (1 - u) ** 0.8 + 0.006) * 0.45), m=5,
                  renk=lambda u, a, p: (0.7 if u < 0.25 else 0.0, 1.0 - 0.8 * u), b=0.3 + k * 0.2))
iz.kur("iz")

# ---------------------------------------------------------------- 3) kütle: ağız önünde sıkışan tek su kütlesi (öne basık, üç loblu, ön kenarı kesik köpük)
yk = [Vector((0, 0.16 - 0.42 * i / 7, 0)) for i in range(8)]


def k_kutle(u, a):
    pr = math.sin(min(1.0, u / 0.25) * math.pi / 2) ** 0.6 if u < 0.25 else 1.0 - 0.8 * ((u - 0.25) / 0.75) ** 1.5
    r = 0.17 * pr * (1.0 + 0.16 * math.sin(a * 3 + u * 3.5))
    return (math.cos(a) * r, math.sin(a) * r * 0.85)


supur(yk, k_kutle, m=10, renk=lambda u, a, p: (0.75 if (u < 0.2 and math.sin(a * 4) > 0.1) else 0.0, 1.0), b=0.6).kur("kutle")

# ---------------------------------------------------------------- 4) temas tacı: yedi sivri kol (yıldız) + alçak orta tümsek; kökler merkezde, uçları yukarı kıvrık
tac = S()
for k in range(7):
    boy = random.uniform(0.42, 0.62)
    p = levha(0.2, 0.012, boy, 0.06, nu=4, nv=2, kivir=0.22, sivri=0.8,
              renk=lambda u, v, p: (0.85 if u > 0.55 else 0.0, 1.0 - 0.6 * u), b=random.random())
    a = k / 7 * math.tau + random.uniform(-0.15, 0.15)
    p.don(lambda q, a=a: Matrix.Rotation(a, 3, 'Z') @ Vector((q.x, q.y + 0.08, q.z + 0.02)))
    tac.ekle(p)
tum = donel([(0.0, 0.1), (0.1, 0.085), (0.17, 0.04), (0.2, 0.0)], m=10, renk=lambda w, a, p: (0.3 * w, 0.0, 1.0), kapa_alt=True)
tac.ekle(tum)
tac.kur("tac")

disa_aktar("suiton_suisandan", {"islak": islak_doku(128, 6.1)})
if "--onizle" in sys.argv:
    onizle_su("suiton_suisandan", "sJ", yerlesim={"mermi": (0, 0, 1.0), "iz": (0, 0, 1.0), "kutle": (1.6, 0, 1.0), "tac": (3.2, 0, 0.3)},
              acilar=[("yan", (1.6, -10, 1.0), (1.6, 0, 0.8), 4.6), ("capraz", (-3.5, -4, 3.2), (1.5, 0, 0.6), 4.6),
                      ("ust", (1.6, -0.3, 10), (1.6, 0, 0), 4.6)])
