# Suiton: Mizu Shibari v2 (Suiton rehberi kart 063, palet W): eller kapanırken iki su ucu hedefin yanlarına ulaşır; şeritler gövdede
# çaprazlanır (bedene ve bileklere yakın yerde yassı, açıkta yuvarlak kesit); kurtuluşta düğüm gevşer, uçlardan su akar.
# Nesneler: ip (yol gölgelendiricisiyle bükülen düz şerit, Godot -Z 0..1), kusak (1.75 m boy / 0.3 m gövde için), akinti (uçtan dökülen su).
# Çıkış: godot/data/fx_suiton_mizu_shibari.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s6170_yardim import *

basla(63)

# ---------------------------------------------------------------- 1) ip: elden uzanan su ucu (düz; Godot'ta 24 noktalık eğriye bükülür). kökte kalın, uçta yuvarlak topuz
yol = [Vector((0, i / 23, 0)) for i in range(24)]


def k_ip(u, a):
    r = 0.075 - 0.035 * u + (0.025 * math.sin(min(1.0, (u - 0.88) / 0.12) * math.pi) if u > 0.88 else 0.0)
    r *= 1.0 + 0.08 * math.sin(a * 2 + u * 20)
    return (math.cos(a) * r, math.sin(a) * r)


supur(yol, k_ip, m=7, renk=lambda u, a, p: (0.8 if (u > 0.9 or math.sin(u * 37 + a) > 0.92) else 0.0, 1.0 - 0.3 * u), b=0.3).kur("ip")

# ---------------------------------------------------------------- 2) kuşak: iki çapraz sarmal şerit + kolları gövdeye bastıran halka + diz bağı + önde düğüm ve sarkan iki uç
GOV = lambda z: 0.30 + 0.06 * math.exp(-((z - 1.12) / 0.22) ** 2) - 0.03 * math.exp(-((z - 0.95) / 0.1) ** 2)   # göğüs geniş, bel dar
ks = S()


def serit(z0, z1, a0, tur, wide=0.065, thin=0.02, n=20, b=0.0, ad_yon=1):
    pts = []
    for i in range(n):
        u = i / (n - 1)
        z = z0 + (z1 - z0) * u
        a = a0 + ad_yon * tur * math.tau * u
        r = GOV(z) + thin + 0.01
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, z)))
    def nf(u, p):
        return Vector((p.x, p.y, 0.0)).normalized()
    return supur(pts, lambda u, a: (math.cos(a) * thin, math.sin(a) * wide), m=6, nrm_fn=nf,
                 renk=lambda u, a, p: (0.75 if abs(math.sin(a)) > 0.92 and math.sin(u * 23) > 0.2 else 0.0, 0.15 + 0.85 * abs(u - 0.5) * 2), b=b)


ks.ekle(serit(0.55, 1.42, -1.2, 1.15, b=0.1, ad_yon=1))      # çapraz 1 (sağdan yukarı)
ks.ekle(serit(0.55, 1.42, math.pi + 1.2, 1.15, b=0.5, ad_yon=-1))   # çapraz 2 (soldan yukarı) → önde X
# kolları gövdeye bastıran yassı halka (bilek / dirsek hizası; kollar dahil daha geniş)
hal = [Vector((math.cos(a) * 0.47, math.sin(a) * 0.43, 1.02 + 0.03 * math.sin(a * 2))) for a in [i / 24 * math.tau for i in range(25)]]
ks.ekle(supur(hal, lambda u, a: (math.cos(a) * 0.022, math.sin(a) * 0.07), m=6, kapa=(False, False),
              nrm_fn=lambda u, p: Vector((p.x, p.y, 0)).normalized(), renk=lambda u, a, p: (0.0, 0.2 + 0.8 * abs(u - 0.5) * 2), b=0.8))
# diz bağı
diz = [Vector((math.cos(a) * 0.24, math.sin(a) * 0.2, 0.48 + 0.02 * math.sin(a * 3))) for a in [i / 24 * math.tau for i in range(25)]]
ks.ekle(supur(diz, lambda u, a: (math.cos(a) * 0.02, math.sin(a) * 0.055), m=6, kapa=(False, False),
              nrm_fn=lambda u, p: Vector((p.x, p.y, 0)).normalized(), renk=lambda u, a, p: (0.0, 0.3 + 0.7 * abs(u - 0.5) * 2), b=0.9))
# önde (Blender +Y) göğüs düğümü: basık, loblu topak
dg = donel([(0.0, 0.07), (0.06, 0.06), (0.1, 0.02), (0.09, -0.04), (0.04, -0.07), (0.0, -0.075)], m=10,
           dalga=lambda a, w: 1.0 + 0.2 * math.sin(a * 3), renk=lambda w, a, p: (w, 0.8 if math.sin(a * 3 + 1) > 0.6 else 0.0, 0.05), kapa_alt=True)
dg.don(lambda p: Vector((p.x, p.z * 0.8 + GOV(1.18) + 0.06, p.y + 1.18)))
ks.ekle(dg)
# düğümden sarkan iki uç: açıkta yuvarlak kesit, ucu topuz (Godot'ta sallanır, kurtuluşta su buradan akar)
for sx in (-1, 1):
    p0 = Vector((0.03 * sx, GOV(1.18) + 0.1, 1.15))
    pts = [p0 + Vector((sx * 0.08 * (i / 8) ** 1.2, 0.08 * math.sin(i / 8 * 2.0), -0.5 * i / 8)) for i in range(9)]
    ks.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.045 - 0.015 * u), math.sin(a) * (0.045 - 0.015 * u)), m=7,
                  renk=lambda u, a, p: (0.85 if u > 0.85 else 0.0, 0.05), b=0.3 + 0.2 * sx))
ks.kur("kusak")

# ---------------------------------------------------------------- 3) akıntı: gevşeyen uçtan dökülen ince su (aşağı, 1.0 m; kökte dolu, uçta damlaya bölünür)
ak = S()
pts = [Vector((0.02 * math.sin(i * 0.7), 0.0, -1.0 * i / 9)) for i in range(10)]
ak.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.04 * (1 - 0.6 * u)), math.sin(a) * (0.04 * (1 - 0.6 * u))), m=6,
              renk=lambda u, a, p: (0.7 if u > 0.8 else 0.0, 1.0 - 0.7 * u), b=0.4))
for k in range(3):
    zz = -1.08 - 0.13 * k
    ak.ekle(donel([(0.0, 0.03), (0.025, 0.01), (0.022, -0.02), (0.0, -0.035)], m=6, renk=lambda w, a, p: (1.0, 0.0, 0.3), kapa_alt=True)
            .don(lambda p, zz=zz: p + Vector((0.01 * k, 0, zz))))
ak.kur("akinti")

disa_aktar("suiton_mizu_shibari", {"islak": islak_doku(128, 9.2)})
if "--onizle" in sys.argv:
    onizle_su("suiton_mizu_shibari", "sW", yerlesim={"ip": (-1.4, -0.5, 1.0), "kusak": (0, 0, 0), "akinti": (1.0, 0, 1.6)},
              acilar=[("on", (0, 10, 1.0), (0, 0, 1.0), 2.6), ("capraz", (-5, 5, 2.5), (0, 0, 0.95), 2.6), ("yan", (10, 0, 1.0), (0, 0, 1.0), 2.6)])
