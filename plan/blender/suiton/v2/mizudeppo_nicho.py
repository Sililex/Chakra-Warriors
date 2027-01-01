# Mizudeppō: Nichō v2 (Suiton rehberi kart 051): iki parmak namlusundan çift ince iz. Palet J (basınç ve kesiş).
# Parçalar ayrı köklerde (rehber: gövde, iz ve temas tacı ayrı): govde (basınçlı sümüklü mermi, önü küt beyaz kenar), iz (gövdenin ardında
# kesik iki ince lif), namlu (parmak ucunda öne açılan küçük taç), tac0/tac1 (temasta düz, sivri kollu küçük sıçrama).
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış: godot/data/fx_mizudeppo_nicho.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s51_yardim import *

basla(51)

# ---------------------------------------------------------------- 1) gövde: Ø 0.12, boy 0.62; önü basık, arkası incelen; ön kenarda kısa beyaz basınç kenarı
g = kutle("govde", 0.10, -0.52, 0.06, 0.6, loblar=3, kivrim=5, lob_guc=0.12, kiv_guc=0.05, gurultu=0.006, m=8, n=9, basik=0.4, evre=0.2)
kanal(g, G=lambda p, r, uv: 0.85 if r < 0.1 else (0.62 if (r < 0.3 and abs(math.sin(uv[1] * math.tau * 3)) > 0.8) else 0.1),
      B=0.2, A=lambda p, r, uv: 1.0 - 0.6 * r)
kur(g, "govde")

# ---------------------------------------------------------------- 2) iz: iki ince kesik lif (gövdeye değmez, aralarında boşluk), dönerek incelir
iz = []
for k in range(2):
    ev = 0.3 + k * 0.4
    y0, y1 = -0.35 - k * 0.12, -1.9 + k * 0.5
    pts = [Vector((0.022 * math.sin(i * 0.9 + k * 2.5) * (i / 9), y0 + (y1 - y0) * i / 9, 0.022 * math.cos(i * 0.8 + k * 2.0) * (i / 9) + (0.01 if k else -0.01)))
           for i in range(10)]
    r0 = 0.032 - k * 0.008
    t = tup(pts, lambda u, r0=r0: (r0 * (1 - u) ** 0.8 + 0.003, r0 * (1 - u) ** 0.8 + 0.003), m=5, bas=0.75, evre=ev)
    kanal(t, G=lambda p, r, uv: 0.7 if r < 0.08 else 0.0, B=ev, A=lambda p, r, uv: 1.0 - 0.95 * r)
    iz.append(t)
kur(birlestir(*iz), "iz")

# ---------------------------------------------------------------- 3) namlu: parmak ucunda öne açılan 6 yaprak (eşit değil), yassı, uçları köpüklü
nm = []
for k in range(6):
    a = k / 6 * math.tau + random.uniform(-0.25, 0.25)
    boy = random.uniform(0.11, 0.19)
    yon = Vector((math.cos(a) * 0.75, 0.9, math.sin(a) * 0.75)).normalized()
    p0 = Vector((math.cos(a) * 0.025, 0.0, math.sin(a) * 0.025))
    pts = [p0 + yon * boy * (i / 4) + Vector((math.cos(a), 0, math.sin(a))) * 0.04 * (i / 4) ** 2 for i in range(5)]
    t = tup(pts, lambda u: (0.026 * (1 - u) ** 0.7 + 0.002, 0.026 * (1 - u) ** 0.7 + 0.002), m=4, bas=0.4, evre=k / 6)
    kanal(t, G=lambda p, r, uv: 0.85 if r > 0.55 else 0.15, B=k / 6, A=lambda p, r, uv: 1.0 - 0.9 * r)
    nm.append(t)
kok = tup([Vector((0, -0.04, 0)), Vector((0, 0.0, 0)), Vector((0, 0.03, 0))], lambda u: (0.035, 0.035), m=8, bas=1.0)
kanal(kok, G=0.2, B=0.0, A=0.9)
nm.append(kok)
kur(birlestir(*nm), "namlu")

# ---------------------------------------------------------------- 4) temas tacı: düz, kesik kollu yıldız (Ø ~0.8), atıcıya doğru hafif çanak; 2 çeşit
for v in range(2):
    t = yildiz_tabak(7 + v, 0.1, 0.4 - 0.05 * v, 0.022, cukur=0.1, sivri=0.75, halka=2, evre=0.3 + v * 0.5, duzensiz=0.35, seg=4)
    kanal(t, G=lambda p, r, uv: 0.85 if r > 0.62 else (0.3 if r > 0.35 else 0.0), B=0.3 + v * 0.3, A=lambda p, r, uv: 1.0 - 0.85 * r)
    kur(t, "tac%d" % v)

print("UCGEN (bölmeden önce)", ucgen_say())
disa_aktar("mizudeppo_nicho")
if "--onizle" in sys.argv:
    onizle_su("mizudeppo_nicho", "J", yerlesim={"iz": (0, 0, 0), "namlu": (0.8, 0.6, 0), "tac0": (1.6, 0, 0), "tac1": (2.6, 0, 0)},
              acilar=[("yan", (0.9, -0.4, 6), (0.9, -0.4, 0), 3.6), ("capraz", (-2.5, 3.0, 1.8), (0.9, -0.4, 0), 3.6),
                      ("on", (1.0, 5, 0.4), (1.0, 0, 0), 3.6)])
