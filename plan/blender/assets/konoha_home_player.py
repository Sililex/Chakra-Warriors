"""Konoha oyuncu evi (13 x 11 x 8 m): L planlı iki kat. Ön kanat (beşik çatı) + sağ kanat (kırma çatı) arka bahçeyi
(avlu) sarar; iki kanat da avluya büyük pencere / kayar kapı ile döner, ön kanadın üst katında avluya bakan balkon.
Kapı yanında ayakkabı sekisi (ahşap oturak + ayakkabı rafı + sandaletler). Avluda iki direkli çamaşır hattı
(çamaşırlar rüzgârda dalgalanır, 4 sn döngü). Bahçe duvarı kiremit başlıklı.
Kaynak: refs/konoha_kat/Barrier_around_Naruto_s_House (bahçe duvarlı iki katlı ev, turuncu-kırmızı kiremit),
refs/konoha_kat/Infiltrating_Naruto_s_House (avluya açılan büyük cam kapı, ahşap döşeme), refs/konoha/_sheet.
Orijin = ön kapı önü zemin, giriş -Y.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _konoha_house_kit as H

NAME = "konoha_home_player"
K.reset()
root = K.root(NAME)
p = H.P()
T = 0.25
F0, F1, F2 = 0.3, 3.1, 5.8
AX0, AX1, AY0, AY1 = -6.0, 1.0, 0.0, 4.5      # ön kanat
BX0, BX1, BY0, BY1 = 1.0, 6.0, 0.0, 10.0      # sağ kanat
GY1 = 10.0                                    # avlu arka duvarı
ro, rr = H.roof_mats("orange")

K.box(root, "plinthA", ((AX0 + AX1) / 2, (AY0 + AY1) / 2, F0 / 2), (AX1 - AX0 + 0.1, AY1 - AY0 + 0.1, F0), p["stone_dk"], col=True)
K.box(root, "plinthB", ((BX0 + BX1) / 2, (BY0 + BY1) / 2, F0 / 2), (BX1 - BX0 + 0.1, BY1 - BY0 + 0.1, F0), p["stone_dk"], col=True)

# ---------------- ön kanat
door_u = -2.0
hA = [H.door(root, "door", 'X', AY0, -1, door_u, 1.1, 2.2, p, recess=0.7, z0=F0, kind="wood"),
      H.window(root, "aF0", 'X', AY0, -1, -4.6, 1.85, 1.4, 1.0, p, grid=(2, 1), hood=(ro, rr)),
      H.window(root, "aF1", 'X', AY0, -1, -0.2, 1.85, 1.0, 1.0, p, grid=(2, 1)),
      H.window(root, "aU0", 'X', AY0, -1, -4.6, 4.5, 1.2, 1.1, p, grid=(2, 2)),
      H.window(root, "aU1", 'X', AY0, -1, -2.0, 4.5, 1.2, 1.1, p, grid=(2, 2)),
      H.window(root, "aU2", 'X', AY0, -1, 0.2, 4.5, 0.8, 1.1, p, grid=(1, 2))]
H.wall(root, "aFront", 'X', AY0 + T / 2, AX0, AX1, F0, F2, T, p["plaster"], holes=hA)
hAl = [H.window(root, "aL0", 'Y', AX0, -1, 2.25, 1.85, 1.0, 1.0, p, shutter=True), H.window(root, "aL1", 'Y', AX0, -1, 2.25, 4.5, 1.0, 1.0, p, shutter=True)]
H.wall(root, "aLeft", 'Y', AX0 + T / 2, AY0, AY1, F0, F2, T, p["plaster"], holes=hAl)
# avluya bakan cephe: zeminde iki kanatlı cam kayar kapı, üstte balkon kapısı + pencere
hAc = [H.window(root, "aC0", 'X', AY1, 1, -3.4, F0 + 1.15, 2.6, 2.2, p, grid=(4, 2), sill=False),
       H.window(root, "aC1", 'X', AY1, 1, -0.6, 1.85, 1.2, 1.0, p, grid=(2, 1)),
       H.window(root, "aCu0", 'X', AY1, 1, -3.4, F1 + 0.15 + 1.1, 1.8, 2.15, p, grid=(2, 2), sill=False),
       H.window(root, "aCu1", 'X', AY1, 1, -0.6, 4.5, 1.2, 1.0, p, grid=(2, 2))]
H.wall(root, "aCourt", 'X', AY1 - T / 2, AX0, AX1, F0, F2, T, p["plaster_w"], holes=hAc)
for z, m, hh in ((F1, p["plaster_dk"], 0.16), (F2 - 0.1, p["wood_dk"], 0.2)):
    K.box(root, "aBandF%d" % int(z), ((AX0 + AX1) / 2, AY0 - 0.06, z), (AX1 - AX0, 0.12, hh), m)
    K.box(root, "aBandL%d" % int(z), (AX0 - 0.06, (AY0 + AY1) / 2, z), (0.12, AY1 - AY0 + 0.12, hh), m)
    K.box(root, "aBandC%d" % int(z), ((AX0 + AX1) / 2, AY1 + 0.06, z), (AX1 - AX0, 0.12, hh), m)
H.gable_roof(root, "aRoof", AX0 - 0.5, AX1 + 0.6, AY0 - 0.5, AY1 + 0.5, F2, 1.75, kind="orange", pal=p, axis='X', gable_mat=p["plaster_w"], wall_in=0.5)
# kapı saçağı
H.slab(root, "doorHood", [(door_u - 1.0, -0.02, F0 + 2.85), (door_u + 1.0, -0.02, F0 + 2.85), (door_u + 1.0, -0.95, F0 + 2.58), (door_u - 1.0, -0.95, F0 + 2.58)], 0.07, ro)
for i in range(10):
    x = door_u - 0.9 + i * 1.8 / 9
    H.beam(root, "doorHood_rib%d" % i, (x, -0.02, F0 + 2.89), (x, -0.96, F0 + 2.62), 0.07, 0.05, rr)
for s in (-1, 1):
    H.beam(root, "doorHood_br%d" % s, (door_u + s * 0.85, -0.02, F0 + 2.2), (door_u + s * 0.85, -0.8, F0 + 2.55), 0.08, 0.08, p["wood_dk"])
# ayakkabı sekisi: kapının solunda ahşap oturak + iki raflı ayakkabılık + sandaletler
bx = door_u - 1.45
K.box(root, "benchTop", (bx, -0.3, 0.45), (1.1, 0.45, 0.07), p["wood_lt"], col=True)
for s in (-1, 1):
    K.box(root, "benchLeg%d" % s, (bx + s * 0.48, -0.3, 0.21), (0.07, 0.4, 0.42), p["wood"])
K.box(root, "benchShelf", (bx, -0.3, 0.15), (1.0, 0.4, 0.04), p["wood"])
for i, x in enumerate((bx - 0.3, bx + 0.05, bx + 0.32)):
    for s in (-1, 1):
        K.box(root, "sandal%d_%d" % (i, s), (x + s * 0.06, -0.3, 0.19), (0.09, 0.24, 0.03), p["wood_dk"] if i != 1 else p["cloth_blue"])
K.box(root, "sandalG0", (bx + 0.2, -0.32, 0.5), (0.1, 0.25, 0.04), p["wood_dk"])
K.box(root, "sandalG1", (bx + 0.33, -0.3, 0.5), (0.1, 0.25, 0.04), p["wood_dk"])
# şemsiye sepeti
K.cyl(root, "umbStand", (door_u + 0.95, -0.25, 0.3), 0.14, 0.6, p["wood"], segs=10)
K.cyl(root, "umbrella", (door_u + 0.95, -0.25, 0.75), 0.03, 0.6, p["cloth_red"], segs=6)
# isim levhası
K.box(root, "namePlate", (door_u + 0.9, -0.03, F0 + 1.7), (0.22, 0.04, 0.5), p["wood_lt"])
# balkon (avluya bakan üst kat)
K.box(root, "balcony", ((AX0 + AX1) / 2, AY1 + 0.6, F1 + 0.08), (AX1 - AX0 - 0.4, 1.2, 0.16), p["wood"], col=True)
for i, x in enumerate((-5.6, -3.4, -1.2, 0.6)):
    H.beam(root, "balBr%d" % i, (x, AY1, F1 - 0.75), (x, AY1 + 1.05, F1), 0.12, 0.12, p["wood_dk"])
H.rail(root, "balRail", (AX0 + 0.2, AY1 + 1.15, F1 + 0.16), (AX1 - 0.2, AY1 + 1.15, F1 + 0.16), 1.0, p, step=0.55)
H.rail(root, "balRailL", (AX0 + 0.2, AY1 + 0.05, F1 + 0.16), (AX0 + 0.2, AY1 + 1.15, F1 + 0.16), 1.0, p, step=0.55)
# avlu: zemin kat önünde basamak taşı
K.box(root, "courtStep", (-3.4, AY1 + 0.35, 0.12), (2.4, 0.7, 0.24), p["stone"], col=True)

# ---------------- sağ kanat
hB = [H.window(root, "bF0", 'X', BY0, -1, 3.5, 1.85, 2.0, 1.1, p, grid=(3, 1), hood=(ro, rr)),
      H.window(root, "bU0", 'X', BY0, -1, 3.5, 4.5, 2.0, 1.1, p, grid=(3, 2))]
H.wall(root, "bFront", 'X', BY0 + T / 2, BX0, BX1, F0, F2, T, p["plaster"], holes=hB)
hBr = [H.window(root, "bR%d" % i, 'Y', BX1, 1, y, z, 1.1, 1.0, p, grid=(2, 1)) for i, (y, z) in enumerate(((2.5, 1.85), (7.0, 1.85), (2.5, 4.5), (7.0, 4.5)))]
H.wall(root, "bRight", 'Y', BX1 - T / 2, BY0, BY1, F0, F2, T, p["plaster"], holes=hBr)
hBb = [H.window(root, "bB0", 'X', BY1, 1, 3.5, 4.5, 1.2, 1.0, p, grid=(2, 2))]
H.wall(root, "bBack", 'X', BY1 - T / 2, BX0, BX1, F0, F2, T, p["plaster"], holes=hBb)
hBc = [H.window(root, "bC0", 'Y', BX0, -1, 7.2, 1.85, 2.2, 1.2, p, grid=(4, 1)),
       H.window(root, "bC1", 'Y', BX0, -1, 7.2, 4.5, 2.2, 1.1, p, grid=(4, 2)),
       H.window(root, "bC2", 'Y', BX0, -1, 5.3, 4.5, 0.8, 1.1, p, grid=(1, 2))]
H.wall(root, "bCourt", 'Y', BX0 + T / 2, AY1, BY1, F0, F2, T, p["plaster_w"], holes=hBc)
for z, m, hh in ((F1, p["plaster_dk"], 0.16), (F2 - 0.1, p["wood_dk"], 0.2)):
    K.box(root, "bBandF%d" % int(z), ((BX0 + BX1) / 2, BY0 - 0.06, z), (BX1 - BX0 + 0.12, 0.12, hh), m)
    K.box(root, "bBandR%d" % int(z), (BX1 + 0.06, (BY0 + BY1) / 2, z), (0.12, BY1 - BY0 + 0.12, hh), m)
    K.box(root, "bBandB%d" % int(z), ((BX0 + BX1) / 2, BY1 + 0.06, z), (BX1 - BX0 + 0.12, 0.12, hh), m)
    K.box(root, "bBandC%d" % int(z), (BX0 - 0.06, (AY1 + BY1) / 2, z), (0.12, BY1 - AY1, hh), m)
H.hip_roof(root, "bRoof", BX0 - 0.5, BX1 + 0.5, BY0 - 0.5, BY1 + 0.5, F2 + 0.02, 1.9, kind="orange", pal=p)
# su deposu yerine yağmur oluğu + iniş borusu
H.pipe(root, "pipe", [(BX1 + 0.12, BY1 - 0.4, F2 - 0.2), (BX1 + 0.12, BY1 - 0.4, 0.15), (BX1 + 0.4, BY1 - 0.4, 0.15)], 0.05, p["metal"])

# ---------------- avlu bahçe duvarı + çamaşır hattı
GW = 0.3; GH = 1.7
gate = (6.2, 7.4, -0.01, GH + 0.2)     # sol duvarda bahçe kapısı boşluğu
H.wall(root, "gWallL", 'Y', AX0 + GW / 2, AY1, GY1, 0.0, GH, GW, p["plaster"], holes=[gate])
H.wall(root, "gWallB", 'X', GY1 - GW / 2, AX0, BX0, 0.0, GH, GW, p["plaster"])
for nm, c, s in (("capL0", (AX0 + GW / 2, (AY1 + 6.2) / 2), (GW + 0.2, 6.2 - AY1)), ("capL1", (AX0 + GW / 2, (7.4 + GY1) / 2), (GW + 0.2, GY1 - 7.4)),
                 ("capB", ((AX0 + BX0) / 2, GY1 - GW / 2), (BX0 - AX0, GW + 0.2))):
    H.slab(root, "g_" + nm, [(c[0] - s[0] / 2, c[1] - s[1] / 2, GH + 0.12), (c[0] + s[0] / 2, c[1] - s[1] / 2, GH + 0.12),
                             (c[0] + s[0] / 2, c[1] + s[1] / 2, GH + 0.12), (c[0] - s[0] / 2, c[1] + s[1] / 2, GH + 0.12)], 0.14, rr)
K.box(root, "gatePostA", (AX0 + GW / 2, 6.1, 1.0), (0.4, 0.2, 2.0), p["wood_dk"])
K.box(root, "gatePostB", (AX0 + GW / 2, 7.5, 1.0), (0.4, 0.2, 2.0), p["wood_dk"])
K.box(root, "gateBeam", (AX0 + GW / 2, 6.8, 2.0), (0.45, 1.6, 0.14), p["wood_dk"])
# avlu zemini: basamak taşları yolu
for i, (x, y) in enumerate(((-3.4, 5.4), (-3.0, 6.2), (-3.6, 7.0), (-4.4, 6.9), (-5.2, 6.8))):
    K.cyl(root, "stepstone%d" % i, (x, y, 0.04), 0.3, 0.08, p["stone"], segs=10)
# çamaşır hattı: iki T direk + ip + mandallı çamaşırlar
LX0, LX1, LY, LZ = -5.0, -0.6, 8.4, 2.05
for i, x in enumerate((LX0, LX1)):
    K.box(root, "lpole%d" % i, (x, LY, LZ / 2 + 0.05), (0.1, 0.1, LZ + 0.1), p["wood"], col=True)
    K.box(root, "lpoleT%d" % i, (x, LY, LZ), (0.08, 0.7, 0.08), p["wood"])
    K.box(root, "lpoleF%d" % i, (x, LY, 0.05), (0.4, 0.4, 0.1), p["stone"])
for dy in (-0.25, 0.25):
    H.beam(root, "line%d" % int(dy * 100), (LX0, LY + dy, LZ - 0.02), (LX1, LY + dy, LZ - 0.02), 0.015, 0.015, p["cloth_w"])
items = [(-4.4, 0.6, 0.75, p["cloth_w"], -0.25), (-3.6, 0.5, 0.6, p["cloth_blue"], -0.25), (-2.7, 0.9, 0.5, p["cloth_red"], -0.25),
         (-1.5, 0.55, 0.8, p["cloth_w"], -0.25), (-4.0, 0.7, 0.9, p["wood_lt"], 0.25), (-2.2, 0.8, 0.65, p["cloth_w"], 0.25),
         (-1.2, 0.4, 0.4, p["cloth_blue"], 0.25)]
for i, (x, w, h, m, dy) in enumerate(items):
    c = H.cloth(root, "wash%d_cloth" % i, (x, LY + dy, LZ - 0.03), w, h, m, axis='X', nx=6, nz=4, thick=0.01)
    H.wave(c, axis='X', amp=0.12, periods=2 if i % 2 else 1, phase=i * 0.9, sway_deg=10.0 if i % 2 else 7.0)
    for s in (-1, 1):
        K.box(root, "pin%d_%d" % (i, s), (x + s * (w / 2 - 0.06), LY + dy, LZ - 0.03), (0.025, 0.04, 0.09), p["wood_lt"])
# avlu fıçısı + saksılar
K.cyl(root, "tub", (0.3, 9.4, 0.3), 0.35, 0.6, p["wood"], segs=12, col=True)
for i, x in enumerate((-5.5, -5.0)):
    K.cyl(root, "pot%d" % i, (x, 9.6, 0.22), 0.2, 0.44, p["stone_dk"], segs=10, r2=0.24)
    K.cyl(root, "plant%d" % i, (x, 9.6, 0.6), 0.22, 0.35, K.mat("M_leaf", (0.36, 0.55, 0.28)), segs=8, r2=0.05)

# mutfak bacası (iç plan: mutfak sağ kanat önü, alanlar.csv 0B)
H.chimney(root, "chimney", 3.6, 2.5, F2, H.hip_z(3.6, 2.5, BX0 - 0.5, BX1 + 0.5, BY0 - 0.5, BY1 + 0.5, F2 + 0.02, 1.9), p)
H.finalize_anim(NAME)
H.shift(root, -door_u, 0.0)
H.bevel_some(0.015)
K.finish(root, NAME, video="--novideo" not in sys.argv)
H.report_tris(root)
