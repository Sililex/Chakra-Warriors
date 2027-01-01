"""Iwa taş ustası atölyesi: basamaklı kesilmiş kaya yüzü (ocak) önünde, arka kirişi kayaya çivili tek eğimli ahşap
sundurma; altında keski tezgâhı (yarım yontulmuş taş fener gövdesi, tokmak, keskiler, bileği taşı), yanda istif edilmiş
kesme bloklar + yonga yığını; solda ahşap vinç (direk + menteşeli bom + tepe halatı + gergi halatları kazıklara),
bomun ucundan sapanla asılı taş blok. Kaynak: DUNYA_PLANI §6.3 (taş ustası atölyesi), cw02 cities2 Iwa fişi
("1-5 arasında oymacı sırası", "kesim tozu alt avluda"), refs/iwa/Iwagakure_no_Sato.png (kaya tonu).
Hareket: vinç bomu yavaşça sağa-sola döner (±22°), asılı blok sarkaç gibi salınır, sundurma saçağındaki bez dalgalanır.
Orijin = atölye önü zemin ortası; kaya yüzü +Y'de."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix
import asset_kit as K
import big_kit as BK
import _iwa_kit as I
import _kiri_kit as KK
import _pass_helpers as PH
import _prop_anim as A

NAME = "iwa_stonemason_workshop"
root, G = I.setup(NAME)
p = I.pal()
I.rock_block(G, p, 20.0, 7.0, 7.0, seed=71, y0=3.0, rough=1.0)
rock = I.rock_objs(G.flush())
cut = I.Cutter()
# ocak basamakları (dikdörtgen kesim izleri)
cut.box((6.5, 3.6, 0.9), (5.0, 2.2, 1.8))
cut.box((6.5, 3.2, 2.6), (5.0, 1.2, 1.6))
cut.box((-1.0, 2.6, 2.9), (9.0, 1.4, 5.8))     # sundurma arkası düz kesilmiş yüz
I.carve(rock, cut)
# sundurma
SX0, SX1 = -4.5, 3.5
YF, YB = -1.5, 3.3
ZF, ZB = 2.7, 3.6
for x in (SX0, (SX0 + SX1) / 2, SX1):
    G.box(p["carve_dk"], (x, YF, 0.12), (0.5, 0.5, 0.24), col=True)
    G.box(p["wood"], (x, YF, ZF / 2 + 0.12), (0.22, 0.22, ZF - 0.24), col=True)
    G.seg_box(p["wood"], (x, YF, ZF), (x, YB + 0.2, ZB), 0.16, 0.2)              # mertek (kayaya gömülü uç)
    G.seg_box(p["wood"], (x, YF, ZF - 0.7), (x + 0.6 if x < SX1 else x - 0.6, YF, ZF - 0.05), 0.1, 0.1)
G.box(p["wood"], ((SX0 + SX1) / 2, YF, ZF), (SX1 - SX0 + 0.6, 0.22, 0.22), col=True)
G.box(p["wood"], ((SX0 + SX1) / 2, YB - 0.05, ZB - 0.1), (SX1 - SX0 + 0.6, 0.22, 0.22), col=True)   # kayaya çivili kiriş
for k in range(10):
    x = SX0 - 0.3 + (k + 0.5) * (SX1 - SX0 + 0.6) / 10
    G.seg_box(p["plank"] if k % 2 else p["wood_lt"], (x, YF - 0.5, ZF + 0.08 - 0.12), (x, YB + 0.1, ZB + 0.15), (SX1 - SX0 + 0.6) / 10 - 0.02, 0.06)
# keski tezgâhı + yarım yontulmuş fener + aletler
BX, BY = -1.0, 0.6
G.box(p["wood"], (BX, BY, 0.82), (2.6, 1.0, 0.14), col=True)
for sx in (-1, 1):
    for sy in (-1, 1):
        G.box(p["wood"], (BX + sx * 1.15, BY + sy * 0.38, 0.38), (0.16, 0.16, 0.76), col=True)
G.box(p["wood"], (BX, BY, 0.25), (2.3, 0.08, 0.1))
# fener (tōrō) gövdesi: alt yarı bitmiş (yuvarlak), üst yarı kaba blok
G.lathe(p["carve"], BX - 0.4, BY, [(0, 0.89), (0.32, 0.89), (0.3, 1.0), (0.16, 1.05), (0.14, 1.45), (0.24, 1.5), (0, 1.5)], 14)
G.box(p["irock"], (BX - 0.4, BY, 1.72), (0.6, 0.55, 0.45))
G.cyl(p["wood_lt"], (BX + 0.5, BY - 0.15, 0.97), 0.07, 0.24, segs=8, axis='X')                  # tokmak başı
G.seg_box(p["wood"], (BX + 0.5, BY - 0.15, 0.97), (BX + 0.85, BY + 0.1, 0.93), 0.035, 0.035)    # sap
for k in range(4):
    G.cyl(p["iron"], (BX + 0.3 + k * 0.12, BY + 0.3, 0.9), 0.015, 0.28, segs=6, axis='Y')
G.box(p["carve_dk"], (BX + 0.9, BY + 0.25, 0.93), (0.3, 0.12, 0.08))
G.box(p["wood"], (BX - 1.9, BY + 0.2, 0.25), (0.5, 0.5, 0.5), col=True)                          # tabure
# istif bloklar
rnd = random.Random(5)
def stack(x0, y0, nx, ny, nz, s=(1.0, 0.6, 0.5)):
    for iz in range(nz):
        for ix in range(nx - iz):
            for iy in range(ny):
                G.box(p["carve"] if (ix + iy + iz) % 3 else p["carve_dk"],
                      (x0 + (ix + iz * 0.5) * (s[0] + 0.04) + rnd.uniform(-0.03, 0.03), y0 + iy * (s[1] + 0.04), s[2] * (iz + 0.5) + 0.01),
                      (s[0], s[1], s[2] - 0.01), col=True)
stack(4.6, -2.6, 3, 2, 2)
stack(5.0, 0.2, 4, 1, 3, s=(0.8, 0.8, 0.4))
# yonga yığını
I.boulders(G, p, 2.4, -2.8, 10, 0.9, 0.28, 17, m_list=[p["carve"], p["carve_dk"]])
# vinç direği + gergi halatları
MX, MY = -7.5, -1.0
MH = 7.0
G.box(p["carve_dk"], (MX, MY, 0.2), (1.1, 1.1, 0.4), col=True)
G.cyl(p["wood"], (MX, MY, MH / 2 + 0.4), 0.17, MH, segs=10, col=True)
G.cyl(p["iron"], (MX, MY, MH + 0.45), 0.2, 0.12, segs=10)
for a in (0.6, 2.6, 4.4):
    st = Vector((MX + 5.0 * math.cos(a), MY + 5.0 * math.sin(a), 0.0))
    G.cyl(p["wood"], tuple(st + Vector((0, 0, 0.2))), 0.07, 0.5, segs=6)
    G.tube(p["rope"], [Vector((MX, MY, MH + 0.3)), st + Vector((0, 0, 0.4))], 0.025, segs=5)
G.flush()

an = KK.Anim(root, NAME)
# bom (direk dibinde menteşe), tepe halatı, uç makarası, asılı blok
BL = 6.2; BA = math.radians(52); AZ0 = math.radians(-60)   # bom boyu, eğim, yön (-Y'ye doğru öne)
d = Vector((math.cos(AZ0) * math.cos(BA), math.sin(AZ0) * math.cos(BA), math.sin(BA)))
hinge = Vector((MX, MY, 0.9))
tip = hinge + d * BL
gbm = BK.Geo(root)
gbm.tube(p["wood_lt"], [hinge, tip], [0.14, 0.09], segs=8)
gbm.cyl(p["iron"], tuple(hinge), 0.2, 0.36, segs=10)
gbm.cyl(p["iron"], tuple(tip), 0.14, 0.1, segs=10, axis='X')
gbm.tube(p["rope"], [Vector((MX, MY, MH + 0.3)), tip], 0.025, segs=5)
boom = gbm.flush()
slew = an.rigid("slew", (MX, MY, 0.9), boom, tail=(MX, MY, 1.9), roll=(0, 1, 0))
L_ROPE = 3.0
blk = tip - Vector((0, 0, L_ROPE))
ghb = BK.Geo(root)
ghb.tube(p["rope"], [tip, blk + Vector((0, 0, 0.5))], 0.02, segs=5)
for sx in (-1, 1):
    ghb.tube(p["rope"], [blk + Vector((0, 0, 0.5)), blk + Vector((sx * 0.4, 0, 0.12))], 0.018, segs=5)
ghb.cyl(p["iron"], tuple(blk + Vector((0, 0, 0.55))), 0.06, 0.12, segs=6)
ghb.box(p["carve"], tuple(blk - Vector((0, 0, 0.2))), (0.9, 0.55, 0.6))
hang = ghb.flush()
an.sway("hang", tuple(tip), hang, amp=(5.0, 4.0), k=(2, 1), phase=(0.0, 1.2), length=0.4, parent="slew")
def pose(f, ph, out):
    out["slew"] = (0.0, math.radians(22.0) * math.sin(ph), 0.0)
an.pose(pose)
# sundurma saçağı bezi
top = Vector(((SX0 + SX1) / 2, YF - 0.62, ZF + 0.02))
o = A.cloth(root, "eave_cloth", 3.0, 0.5, 14, 4, [p["iwa_red"], p["cloth_w"]], mat_fn=lambda u, v: 1 if 0.35 < v < 0.6 else 0, origin=(0, 0, 0), thick=0.008)
o.data.transform(Matrix.Translation(top))
an.sheet("eave_cloth", o, top - Vector((1.5, 0, 0)), top + Vector((1.5, 0, 0)), 0.5, cols=3, nseg=2, amp=8.0, k=1, lag=0.5, side=0.3)
an.build()
I.finish(root, NAME, an, view=(25, 18), zoom=0.85)
