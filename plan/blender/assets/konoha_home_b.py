"""Konoha konut B (9 x 12 x 9 m): mahyası cepheye dik (Y yönünde) beşik çatı, ön-sağ köşede yuvarlak (çokgen) kule
+ konik kiremit çatı, sol yanda dış merdivenle çıkılan ikinci kat kapısı ve sahanlık.
Kaynak: refs/konoha_kat/Barrier_around_Naruto_s_House (yuvarlak köşe kütlesi + kırmızı kiremit), refs/konoha/_sheet
(silindir binalar, dış borular), refs/konoha_kat/Konoha_New_Era (konik kule çatıları).
Orijin = ön kapı önü zemin, giriş -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _konoha_house_kit as H

NAME = "konoha_home_b"
K.reset()
root = K.root(NAME)
p = H.P()
T = 0.25
F0, F1, F2 = 0.3, 3.2, 6.0
X0, X1, Y0, Y1 = -3.2, 3.0, 0.0, 10.0
TX, TY, TR = 2.6, 0.6, 1.6          # kule

K.box(root, "plinth", ((X0 + X1) / 2, (Y0 + Y1) / 2, F0 / 2), (X1 - X0 + 0.1, Y1 - Y0 + 0.1, F0), p["stone_dk"], col=True)
K.cyl(root, "towerPlinth", (TX, TY, F0 / 2), TR + 0.06, F0, p["stone_dk"], segs=20, col=True)

# ön cephe (kule ile kesişen kısım kulenin içinde kalır)
door_u = -1.2
hd = H.door(root, "door", 'X', Y0, -1, door_u, 1.0, 2.2, p, recess=0.55, z0=F0, kind="slide")
hf = [hd,
      H.window(root, "wF0", 'X', Y0, -1, -2.6, 1.9, 0.6, 1.0, p, grid=(1, 2)),
      H.window(root, "wF1", 'X', Y0, -1, -1.2, 4.6, 1.4, 1.1, p, grid=(2, 2)),
      H.window(root, "wF2", 'X', Y0, -1, 0.35, 1.9, 0.6, 1.0, p, grid=(1, 2))]
H.wall(root, "front", 'X', Y0 + T / 2, X0, TX - 1.3, F0, F2, T, p["plaster"], holes=hf)
# sol duvar: üst kat dış kapısı
DY = 8.6
hl = [H.door(root, "upDoor", 'Y', X0, -1, DY, 0.95, 2.15, p, recess=0.4, z0=F1 + 0.1, kind="wood", step=False),
      H.window(root, "wL0", 'Y', X0, -1, 2.0, 1.9, 1.2, 1.0, p, grid=(2, 1), shutter=True),
      H.window(root, "wL1", 'Y', X0, -1, 6.4, 1.9, 1.2, 1.0, p, grid=(2, 1), shutter=True),
      H.window(root, "wL2", 'Y', X0, -1, 2.0, 4.6, 0.8, 1.0, p, grid=(1, 2)),
      H.window(root, "wL3", 'Y', X0, -1, 5.6, 4.6, 0.8, 1.0, p, grid=(1, 2))]
H.wall(root, "left", 'Y', X0 + T / 2, Y0, Y1, F0, F2, T, p["plaster"], holes=hl)
hr = [H.window(root, "wR%d" % i, 'Y', X1, 1, y, z, 1.0, 1.0, p, grid=(2, 1)) for i, (y, z) in enumerate(((4.5, 1.9), (7.7, 1.9), (4.5, 4.6), (7.7, 4.6)))]
H.wall(root, "right", 'Y', X1 - T / 2, TY + 1.3, Y1, F0, F2, T, p["plaster"], holes=hr)
hb = [H.window(root, "wB0", 'X', Y1, 1, -1.5, 1.9, 1.0, 1.0, p), H.window(root, "wB1", 'X', Y1, 1, 1.2, 4.6, 1.6, 1.0, p, grid=(3, 1))]
H.wall(root, "back", 'X', Y1 - T / 2, X0, X1, F0, F2, T, p["plaster"], holes=hb)
# kat bandı + saçak altı kirişi
for z, m, hh in ((F1, p["plaster_dk"], 0.16), (F2 - 0.1, p["wood_dk"], 0.2)):
    K.box(root, "bandF%d" % int(z), ((X0 + TX - 1.3) / 2, Y0 - 0.06, z), (TX - 1.3 - X0, 0.12, hh), m)
    K.box(root, "bandL%d" % int(z), (X0 - 0.06, (Y0 + Y1) / 2, z), (0.12, Y1 - Y0 + 0.12, hh), m)
    K.box(root, "bandR%d" % int(z), (X1 + 0.06, (TY + 1.3 + Y1) / 2, z), (0.12, Y1 - TY - 1.3 + 0.12, hh), m)
    K.box(root, "bandB%d" % int(z), ((X0 + X1) / 2, Y1 + 0.06, z), (X1 - X0 + 0.12, 0.12, hh), m)
# çatı: beşik, mahya Y yönünde (alın cephede), kırmızı
H.gable_roof(root, "roof", X0 - 0.55, X1 + 0.55, Y0 - 0.5, Y1 + 0.5, F2, 2.1, kind="red", pal=p, axis='Y', gable_mat=p["plaster_w"], wall_in=0.5)
# alın üçgenine yuvarlak havalandırma penceresi (ön)
K.cyl(root, "gableVent", ((X0 + X1) / 2, Y0 - 0.16, F2 + 0.75), 0.32, 0.12, p["wood_dk"], segs=16, axis='Y')
K.cyl(root, "gableVentG", ((X0 + X1) / 2, Y0 - 0.2, F2 + 0.75), 0.24, 0.06, p["glass"], segs=16, axis='Y')

# kule: 20 yüz, üç pencere dizisi, konik çatı
n = 20
def face_of(deg):
    return int(round(deg / 360.0 * n)) % n
skip = [i for i in range(n) if math.cos(2 * math.pi * i / n) < 0.15 and math.sin(2 * math.pi * i / n) > -0.3]   # gövde içinde kalan yüzler
wins = []
for deg in (-90, -45, 0, 45):
    f = face_of(deg)
    wins += [(f, 1.9, 0.5, 1.0), (f, 4.6, 0.5, 1.0)]
for deg in (-60, 0, 60):
    wins.append((face_of(deg), 6.9, 0.45, 0.6))
TZ = 7.75
H.tower(root, "tower", TX, TY, TR, F0, TZ, p, n=n, windows=wins, mat=p["plaster_w"], skip=())
for z, hh in ((F1, 0.16), (F2, 0.16), (TZ - 0.1, 0.2)):
    K.cyl(root, "tBand%d" % int(z * 10), (TX, TY, z), TR + 0.06, hh, p["plaster_dk"] if z < 7 else p["wood_dk"], segs=n, cap=False)
K.cyl(root, "tCeil", (TX, TY, TZ - 0.05), TR, 0.1, p["plaster_w"], segs=n, col=True)
H.cone_roof(root, "tRoof", TX, TY, TZ, TR + 0.25, 1.15, kind="red", pal=p, n=n)

# dış merdiven + sahanlık (sol yan)
SW = 1.0
sx = X0 - SW / 2 - 0.05
top = H.stair(root, "stair", (sx, 3.0), "Y+", SW, 0.0, F1 + 0.1, p)
LY0, LY1 = top.y, 9.7
K.box(root, "landing", (sx, (LY0 + LY1) / 2, F1 + 0.1 - 0.08), (SW + 0.1, LY1 - LY0, 0.16), p["wood"], col=True)
for i in range(int((LY1 - LY0) / 0.25)):
    K.box(root, "landingSlat%d" % i, (sx, LY0 + 0.12 + i * 0.25, F1 + 0.1 + 0.005), (SW, 0.2, 0.01), p["wood_lt"])
for y in (LY0 + 0.1, LY1 - 0.1):
    K.box(root, "lpost%d" % int(y * 10), (sx - SW / 2 + 0.06, y, (F1 + 0.1) / 2), (0.14, 0.14, F1 + 0.1), p["wood_dk"])
H.beam(root, "lbrace", (X0, LY0 + 1.0, F1 - 1.0), (sx - SW / 2 + 0.1, LY0 + 0.15, F1 - 0.1), 0.1, 0.1, p["wood_dk"])
H.rail(root, "railL", (sx - SW / 2 + 0.05, LY0, F1 + 0.1), (sx - SW / 2 + 0.05, LY1, F1 + 0.1), 1.0, p, step=0.8)
H.rail(root, "railE", (sx - SW / 2 + 0.05, LY1, F1 + 0.1), (X0, LY1, F1 + 0.1), 1.0, p, step=0.6)
# merdiven korkuluğu (dış yan, eğik)
H.beam(root, "srail", (sx - SW / 2 + 0.05, 3.0, 1.0), (sx - SW / 2 + 0.05, LY0, F1 + 1.1), 0.08, 0.08, p["wood"])
for i in range(5):
    y = 3.0 + (LY0 - 3.0) * i / 4; z = (F1 + 0.1) * i / 4
    K.box(root, "spost%d" % i, (sx - SW / 2 + 0.05, y, z + 0.5), (0.08, 0.08, 1.0), p["wood"])
# üst kapı saçağı
ro, rr = H.roof_mats("red")
H.slab(root, "upHood", [(X0 - 0.02, DY - 0.9, F1 + 2.75), (X0 - 0.02, DY + 0.9, F1 + 2.75), (X0 - 0.9, DY + 0.9, F1 + 2.5), (X0 - 0.9, DY - 0.9, F1 + 2.5)], 0.07, ro)
for i in range(9):
    y = DY - 0.8 + i * 0.2
    H.beam(root, "upHood_rib%d" % i, (X0 - 0.02, y, F1 + 2.79), (X0 - 0.92, y, F1 + 2.54), 0.07, 0.05, rr)
# duvar boruları
H.pipe(root, "pipe", [(X1 + 0.12, 9.2, F2 - 0.2), (X1 + 0.12, 9.2, 0.15), (X1 + 0.4, 9.2, 0.15)], 0.05, p["metal"])
K.box(root, "meter", (X1 + 0.12, 7.0, 1.5), (0.18, 0.4, 0.5), p["metal_lt"])

# mutfak bacası (iç plan: ocak sağ önde, alanlar.csv 0B)
H.chimney(root, "chimney", 1.9, 3.0, F2, H.gable_z(1.9, 3.0, X0 - 0.55, X1 + 0.55, Y0 - 0.5, Y1 + 0.5, F2, 2.1, axis='Y'), p, kind="red")
H.shift(root, -door_u, 0.0)
H.bevel_some(0.015)
K.finish(root, NAME, video="--novideo" not in sys.argv)
H.report_tris(root)
