# Suiton: Abare Kurage v2 (Suiton rehberi kart 064, palet D): kasılıp patlayan denizanası çanları. Opak çan (sivri taraklı çeper,
# kenarda dar beyaz gerilim bandı), altından farklı uzunlukta lifler sarkar (ayrı nesne: çan kasılınca gecikmeli kıvrılır);
# temas: çan içe çöker, radyal su halkasıyla tersine açılır. Çan tepesi Blender +Y (Godot -Z = uçuş yönü), lifler -Y'ye uzanır.
# Çıkış: godot/data/fx_suiton_abare_kurage.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s6170_yardim import *

basla(64)
YUKARI_ON = lambda p: Vector((p.x, p.z, -p.y))   # Z yukarı modeli → tepe +Y (ileri)

# ---------------------------------------------------------------- 1) çan: dış kubbe → sivri taraklı çeper → içe kıvrılan iç yüz (kalınlık), Ø 1.1
dis = [(0.0, 0.48), (0.2, 0.45), (0.36, 0.37), (0.48, 0.23), (0.55, 0.08), (0.58, -0.02)]
ic = [(0.5, -0.01), (0.44, 0.08), (0.32, 0.2), (0.16, 0.27), (0.0, 0.29)]
prof = dis + ic
N = len(prof)


def dalga(a, w):   # 8 sivri tarak: yalnız çeper civarında (w ~ 0.45-0.6)
    t = max(0.0, 1.0 - abs(w - 0.5) / 0.25)
    return 1.0 + 0.11 * t * (abs(math.sin(a * 4)) ** 0.5 * 2 - 1)


def renk_can(w, a, p):
    g = 0.0
    if 0.4 < w < 0.62:
        g = 0.85 if (0.47 < w < 0.56 or math.sin(a * 16) > 0.6) else 0.0   # dar beyaz gerilim bandı
    return (0.0, g, 1.0 - 0.4 * w)


can = donel(prof, m=24, dalga=dalga, renk=renk_can, b=0.3, kapa_ust=False, kapa_alt=False)
# çeper sivrisi: tarak uçlarını aşağı çek
can.don(lambda p: Vector((p.x, p.y, p.z - 0.07 * max(0.0, (math.hypot(p.x, p.y) - 0.5) / 0.1) * abs(math.sin(math.atan2(p.y, p.x) * 4)))))
puruz(can, 0.012, 3.0, 2.0)
can.don(YUKARI_ON).kur("can")

# ---------------------------------------------------------------- 2) lifler: 4 kalın kıvrımlı ağız kolu + 8 farklı uzunlukta ince lif (çeperden)
lf = S()
for k in range(4):
    a0 = k / 4 * math.tau + 0.4
    boy = random.uniform(1.0, 1.35)
    pts = []
    for i in range(9):
        u = i / 8
        r = 0.1 + 0.08 * u
        aa = a0 + 1.6 * u
        pts.append(Vector((math.cos(aa) * r + 0.05 * math.sin(u * 9 + k), math.sin(aa) * r, 0.2 - boy * u)))
    lf.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.075 * (1 - 0.7 * u)) * (1 + 0.35 * math.sin(a * 3 + u * 14)), math.sin(a) * 0.03 * (1 - 0.6 * u)),
                  m=6, renk=lambda u, a, p: (0.75 if math.sin(a * 3 + u * 14) > 0.75 else 0.0, 1.0 - 0.6 * u), b=random.random()))
for k in range(8):
    a0 = k / 8 * math.tau + 0.2
    boy = random.uniform(0.6, 1.7)
    pts = [Vector((math.cos(a0) * 0.52 * (1 - 0.15 * u) + 0.04 * math.sin(u * 7 + k), math.sin(a0) * 0.52 * (1 - 0.15 * u), -0.03 - boy * u))
           for u in [i / 6 for i in range(7)]]
    lf.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.022 * (1 - 0.7 * u) + 0.004), math.sin(a) * (0.022 * (1 - 0.7 * u) + 0.004)), m=4,
                  renk=lambda u, a, p: (0.0, 1.0 - 0.7 * u), b=random.random(), kapa=(True, True)))
lf.don(YUKARI_ON).kur("lif")

# ---------------------------------------------------------------- 3) halka: temasta yayılan radyal su halkası (yarıçap 1; alçak dalga + dışa eğik sivri taç)
hl = S()
pts = [Vector((math.cos(a), math.sin(a), 0.03 * math.sin(a * 5))) for a in [i / 28 * math.tau for i in range(29)]]
hl.ekle(supur(pts, lambda u, a: (math.cos(a) * 0.16, math.sin(a) * 0.045 + 0.02), m=5, kapa=(False, False),
              nrm_fn=lambda u, p: Vector((p.x, p.y, 0)).normalized(),
              renk=lambda u, a, p: (0.8 if math.sin(a) > 0.3 else 0.0, 1.0), b=0.5))
for k in range(10):
    a = k / 10 * math.tau + random.uniform(-0.1, 0.1)
    boy = random.uniform(0.25, 0.45)
    yp = levha(0.13, 0.01, boy, 0.04, nu=4, nv=2, kivir=0.0, sivri=0.9, renk=lambda u, v, p: (0.85 if u > 0.5 else 0.2, 1.0 - 0.5 * u))
    yp.don(lambda q, a=a: Matrix.Rotation(a - math.pi / 2, 3, 'Z') @ (Matrix.Rotation(1.05, 3, 'X') @ q + Vector((0, 1.0, 0.03))))
    hl.ekle(yp)
hl.kur("halka")

disa_aktar("suiton_abare_kurage", {"islak": islak_doku(128, 4.4)})
if "--onizle" in sys.argv:
    onizle_su("suiton_abare_kurage", "sD", yerlesim={"can": (0, 0, 1.6), "lif": (0, 0, 1.6), "halka": (3.0, 0, 0.2)},
              acilar=[("yan", (1.4, -9, 1.2), (1.4, 0, 1.0), 4.4), ("capraz", (-4, -6, 3.5), (1.4, 0, 1.0), 4.6), ("arka", (0, 9, 2.5), (0, 0, 1.3), 3.4)])
