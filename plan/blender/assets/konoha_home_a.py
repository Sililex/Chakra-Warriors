"""Konoha konut A (10 x 9 x 8 m): dar aks (3 m, iki kat, düz çatı + su deposu, geri çekilmiş kapı) +
geniş aks (6 m, zemin + ön cepheye 0,8 m çıkmalı üst kat, turuncu kiremit kırma çatı), arkada servis nişi.
Kaynak: refs/konoha/_sheet (Ichiraku sokağı: çatı tankları, borular, dar-geniş kütleler), refs/konoha_kat
(Naruto'nun evi: krem sıva, kırmızı-turuncu kırma çatı, koyu ahşap pencere çerçevesi; New Era: çatı tankları).
Orijin = kapı önü zemin, giriş -Y.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _konoha_house_kit as H

NAME = "konoha_home_a"
K.reset()
root = K.root(NAME)
p = H.P()
T = 0.25
F0, F1, F2 = 0.3, 3.3, 6.1          # zemin, ara kat, çatı kotları
NX0, NX1 = -4.5, -1.5               # dar aks
WX0, WX1 = -1.5, 4.5                # geniş aks
Y1 = 7.5
WY0 = 0.6                           # geniş aks zemin cephesi (geri)
UY0 = -0.2                          # üst kat çıkma cephesi

# kaide
K.courses(root, "plinthN", ((NX0 + NX1) / 2, Y1 / 2, F0 / 2), (NX1 - NX0 + 0.1, Y1 + 0.1, F0), p["stone"], p["stone_dk"], block=(0.6, 0.3), axis='X', seed=2)
K.box(root, "plinthW", ((WX0 + WX1) / 2, (WY0 + Y1) / 2, F0 / 2), (WX1 - WX0 + 0.1, Y1 - WY0 + 0.1, F0), p["stone_dk"], col=True)
K.box(root, "plinthN_c", ((NX0 + NX1) / 2, Y1 / 2, F0 / 2), (NX1 - NX0, Y1, F0), None).name = "plinthN-colonly"

# ---------------- dar aks
door_u = -3.0
hd = H.door(root, "door", 'X', 0.0, -1, door_u, 1.05, 2.2, p, t=T, recess=0.9, z0=F0, kind="wood")
hw1 = H.window(root, "nwF", 'X', 0.0, -1, door_u, 4.75, 0.9, 1.1, p, grid=(2, 2))
H.wall(root, "nFront", 'X', T / 2, NX0, NX1, F0, F2, T, p["plaster"], holes=[hd, hw1])
holesL = [H.window(root, "nwL0", 'Y', NX0, -1, 2.5, 1.9, 1.0, 1.1, p, grid=(2, 1), shutter=True),
          H.window(root, "nwL1", 'Y', NX0, -1, 2.5, 4.75, 1.0, 1.1, p, grid=(2, 1), shutter=True),
          H.window(root, "nwL2", 'Y', NX0, -1, 5.6, 4.75, 0.7, 0.7, p, grid=(1, 1))]
H.wall(root, "nLeft", 'Y', NX0 + T / 2, 0, Y1, F0, F2, T, p["plaster"], holes=holesL)
hb = [H.window(root, "nwB", 'X', Y1, 1, -3.0, 4.75, 0.8, 0.9, p)]
H.wall(root, "nBack", 'X', Y1 - T / 2, NX0, NX1, F0, F2, T, p["plaster"], holes=hb)
H.wall(root, "nRight", 'Y', NX1 - T / 2, 0, Y1, F0, F2, T, p["plaster"])
H.flat_roof(root, "nRoof", NX0 - 0.1, NX1, -0.1, Y1 + 0.1, F2, p)
# kat bandı (ara kat pervazı) dar aksın ön ve sol yüzünde
K.box(root, "nBandF", ((NX0 + NX1) / 2, -0.05, F1), (NX1 - NX0 + 0.1, 0.12, 0.16), p["plaster_dk"])
K.box(root, "nBandL", (NX0 - 0.05, Y1 / 2, F1), (0.12, Y1 + 0.1, 0.16), p["plaster_dk"])
K.box(root, "nBandB", ((NX0 + NX1) / 2, Y1 + 0.05, F1), (NX1 - NX0 + 0.1, 0.12, 0.16), p["plaster_dk"])
# kapı üstü küçük saçak
ro, rr = H.roof_mats("orange")
H.slab(root, "doorHood", [(door_u - 0.95, -0.02, F0 + 2.85), (door_u + 0.95, -0.02, F0 + 2.85), (door_u + 0.95, -0.85, F0 + 2.6), (door_u - 0.95, -0.85, F0 + 2.6)], 0.07, ro)
for i in range(9):
    x = door_u - 0.85 + i * 1.7 / 8
    H.beam(root, "doorHood_rib%d" % i, (x, -0.02, F0 + 2.89), (x, -0.86, F0 + 2.64), 0.07, 0.05, rr)
for s in (-1, 1):
    H.beam(root, "doorHood_br%d" % s, (door_u + s * 0.8, -0.02, F0 + 2.3), (door_u + s * 0.8, -0.7, F0 + 2.55), 0.08, 0.08, p["wood_dk"])
# su deposu + boru
top = H.tank(root, "tank", -3.0, 4.6, F2, 0.85, 1.05, p)
H.pipe(root, "tankPipe", [(-3.0 + 0.93, 4.6, F2 + 0.5), (NX0 + 0.35, 4.6, F2 + 0.5), (NX0 - 0.12, 4.6, F2 + 0.5), (NX0 - 0.12, 4.6, F1 + 0.4), (NX0 + 0.15, 4.6, F1 + 0.4)], 0.06, p["metal"])
for z in (1.5, 3.0, 4.5):
    K.box(root, "pipeClip%d" % int(z), (NX0 - 0.06, 4.6, z), (0.12, 0.16, 0.06), p["metal"])
# çatı havalandırma kutusu
K.box(root, "vent", (-2.4, 1.6, F2 + 0.3), (0.6, 0.6, 0.6), p["plaster_w"], col=True)
K.box(root, "ventCap", (-2.4, 1.6, F2 + 0.64), (0.75, 0.75, 0.08), p["metal"])

# ---------------- geniş aks
# zemin kat
hg = [H.window(root, "wgF0", 'X', WY0, -1, 1.6, 1.8, 2.4, 1.2, p, grid=(4, 1), hood=(ro, rr)),
      H.window(root, "wgF1", 'X', WY0, -1, 3.75, 1.9, 0.7, 0.9, p, grid=(1, 1))]
H.wall(root, "wgFront", 'X', WY0 + T / 2, WX0, WX1, F0, F1, T, p["plaster"], holes=hg)
hgr = [H.window(root, "wgR0", 'Y', WX1, 1, 3.0, 1.8, 1.4, 1.1, p, grid=(2, 1), shutter=True)]
H.wall(root, "wgRight", 'Y', WX1 - T / 2, WY0, Y1, F0, F1, T, p["plaster"], holes=hgr)
# servis nişi (arka): 2,0 m geniş, 0,9 m derin, kapı + tüpler
NIx0, NIx1, NID = 1.2, 3.4, 0.9
hn = (NIx0, NIx1, F0 - 0.01, F0 + 2.6)
H.wall(root, "wgBack", 'X', Y1 - T / 2, WX0, WX1, F0, F1, T, p["plaster"], holes=[hn])
K.box(root, "nicheL", (NIx0 - T / 2, Y1 - NID / 2, F0 + 1.3), (T, NID, 2.6), p["plaster_w"], col=True)
K.box(root, "nicheR", (NIx1 + T / 2, Y1 - NID / 2, F0 + 1.3), (T, NID, 2.6), p["plaster_w"], col=True)
K.box(root, "nicheTop", ((NIx0 + NIx1) / 2, Y1 - NID / 2, F0 + 2.6 + 0.1), (NIx1 - NIx0, NID, 0.2), p["plaster_w"], col=True)
hnd = H.door(root, "backDoor", 'X', Y1 - NID, 1, 1.75, 0.85, 2.1, p, recess=0.12, z0=F0, kind="wood", step=False)
H.wall(root, "nicheBack", 'X', Y1 - NID - T / 2, NIx0, NIx1, F0, F0 + 2.6, T, p["plaster"], holes=[hnd])
K.box(root, "nicheFloor", ((NIx0 + NIx1) / 2, Y1 - NID / 2 + 0.2, F0 / 2), (NIx1 - NIx0, NID + 0.4, F0), p["concrete"], col=True)
for i, x in enumerate((2.75, 3.1)):
    K.cyl(root, "gas%d" % i, (x, Y1 - 0.35, F0 + 0.5), 0.15, 1.0, p["metal_lt"], segs=12, col=True)
    K.cyl(root, "gasTop%d" % i, (x, Y1 - 0.35, F0 + 1.06), 0.1, 0.12, p["metal_lt"], segs=12, r2=0.05)
H.pipe(root, "gasPipe", [(2.9, Y1 - 0.35, F0 + 1.2), (2.9, Y1 - NID + 0.08, F0 + 1.2), (2.9, Y1 - NID + 0.08, F0 + 1.9), (2.9, Y1 - NID - 0.1, F0 + 1.9)], 0.03, p["metal"])
K.box(root, "bin", (1.5, Y1 - 0.15, F0 + 0.35), (0.45, 0.4, 0.7), p["wood"], col=True)

# ara kat döşemesi (çıkmalı) + konsollar
K.box(root, "wFloor", ((WX0 + WX1) / 2, (UY0 + Y1) / 2, F1), (WX1 - WX0 + 0.1, Y1 - UY0 + 0.1, 0.22), p["plaster_dk"], col=True)
for i, x in enumerate((-1.2, 1.5, 4.2)):
    H.beam(root, "brk%d" % i, (x, WY0 + 0.02, F1 - 0.9), (x, UY0 + 0.15, F1 - 0.12), 0.14, 0.14, p["wood_dk"])
    K.box(root, "brkJ%d" % i, (x, (WY0 + UY0) / 2, F1 - 0.15), (0.14, WY0 - UY0, 0.12), p["wood_dk"])
# üst kat
hu = [H.window(root, "wuF%d" % i, 'X', UY0, -1, x, 4.7, 1.2, 1.2, p, grid=(2, 2), sill=True) for i, x in enumerate((-0.2, 1.5, 3.2))]
H.wall(root, "wuFront", 'X', UY0 + T / 2, WX0, WX1, F1 + 0.1, F2, T, p["plaster_w"], holes=hu)
hur = [H.window(root, "wuR%d" % i, 'Y', WX1, 1, y, 4.7, 1.1, 1.1, p, grid=(2, 2)) for i, y in enumerate((1.6, 5.2))]
H.wall(root, "wuRight", 'Y', WX1 - T / 2, UY0, Y1, F1 + 0.1, F2, T, p["plaster_w"], holes=hur)
hub = [H.window(root, "wuB", 'X', Y1, 1, 1.5, 4.7, 1.6, 1.0, p, grid=(3, 1))]
H.wall(root, "wuBack", 'X', Y1 - T / 2, WX0, WX1, F1 + 0.1, F2, T, p["plaster_w"], holes=hub)
K.box(root, "wuLeftStub", (WX0 + T / 2 - 0.0, (UY0 + 0.0) / 2, (F1 + F2) / 2), (T, -UY0, F2 - F1), p["plaster_w"], col=True)
# üst kat ahşap kiriş bandı (saçak altı)
K.box(root, "wuBeamF", ((WX0 + WX1) / 2, UY0 - 0.06, F2 - 0.12), (WX1 - WX0 + 0.1, 0.14, 0.2), p["wood_dk"])
K.box(root, "wuBeamR", (WX1 + 0.06, (UY0 + Y1) / 2, F2 - 0.12), (0.14, Y1 - UY0 + 0.1, 0.2), p["wood_dk"])
K.box(root, "wuBeamB", ((WX0 + WX1) / 2, Y1 + 0.06, F2 - 0.12), (WX1 - WX0 + 0.1, 0.14, 0.2), p["wood_dk"])
# çatı (kırma, turuncu)
H.hip_roof(root, "wRoof", WX0, WX1 + 0.55, UY0 - 0.55, Y1 + 0.55, F2 + 0.02, 1.55, kind="orange", pal=p)
# yan duvar borusu
H.pipe(root, "sidePipe", [(WX1 + 0.12, 6.9, F2 - 0.3), (WX1 + 0.12, 6.9, F0 + 0.1), (WX1 + 0.35, 6.9, F0 + 0.1)], 0.05, p["metal"])

# mutfak bacası (iç plan: ocak sağ önde, alanlar.csv 0B)
H.chimney(root, "chimney", 2.35, 1.85, F2, H.hip_z(2.35, 1.85, WX0, WX1 + 0.55, UY0 - 0.55, Y1 + 0.55, F2 + 0.02, 1.55), p)
H.shift(root, -door_u, 0.0)
H.bevel_some(0.015)
K.finish(root, NAME, video="--novideo" not in sys.argv)
H.report_tris(root)
