"""Konoha hanı (24 x 18 x 13 m): 0,9 m taş eşik (kaide) üstünde U planlı yapı. Arka kanat üç kat, yan kanatlar iki kat;
avlu öne açık. Avluyu saran üst kat yolcu balkonu (galeri) + üstünde kiremitli sundurma, avluda galeriye çıkan iç
merdiven, girişte küçük kiremit çatılı kapı çerçevesi ve iki asılı kırmızı fener, arka kanat girişinde noren
(üç parça kumaş perde, dalgalanır), sağ galeride çamaşır ipi (dalgalanır). Fenerler hafif sallanır (4 sn döngü).
Kaynak: refs/konoha/_sheet (Ichiraku: kırmızı fener + saçak), refs/konoha_kat/Konoha_New_Era (avlulu büyük çatılı yapılar),
refs/konoha_kat/Yamanaka_s_flower_shop (kiremit saçak + krem sıva + koyu ahşap).
Orijin = ön basamakların önü zemin, giriş -Y.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _konoha_house_kit as H
import duz_cati

NAME = "konoha_inn"
K.reset()
root = K.root(NAME)
p = H.P()
T = 0.25
PZ = 0.9                         # taş eşik üstü
SF1, SF2 = PZ + 3.1, PZ + 6.1    # yan kanat ara kat / saçak
BF1, BF2, BF3 = SF1, SF2, PZ + 9.1
CX = 5.5                         # avlu yarı genişliği
SY0, BY0, BY1 = 1.0, 11.0, 17.0  # yan kanat ön, arka kanat ön/arka
XO = 11.5
GD = 1.4                         # galeri derinliği
ro, rr = H.roof_mats("orange")

# ---------------- taş eşik + ön basamaklar
SW = 2.0; ST = 1.8
K.courses(root, "plinthF_L", (-(XO + 0.3 + SW) / 2, ST / 2, PZ / 2), (XO + 0.3 - SW, ST, PZ), p["stone"], p["stone_dk"], block=(0.8, 0.3), axis='X', seed=5)
K.courses(root, "plinthF_R", ((XO + 0.3 + SW) / 2, ST / 2, PZ / 2), (XO + 0.3 - SW, ST, PZ), p["stone"], p["stone_dk"], block=(0.8, 0.3), axis='X', seed=6)
K.box(root, "plinthMain", (0, (ST + BY1 + 0.3) / 2, PZ / 2), (2 * XO + 0.6, BY1 + 0.3 - ST, PZ), p["stone_dk"], col=True)
for s in (-1, 1):
    K.box(root, "plinthFc%d" % s, (s * (XO + 0.3 + SW) / 2, ST / 2, PZ / 2), (XO + 0.3 - SW, ST, PZ), None).name = "plinthFc%d-colonly" % s
    K.box(root, "plinthS%d" % s, (s * (XO + 0.15), (ST + BY1 + 0.3) / 2, PZ / 2), (0.3, BY1 + 0.3 - ST, PZ), p["stone"])
K.box(root, "plinthCap", (0, (BY1 + 0.3) / 2, PZ + 0.02), (2 * XO + 0.7, BY1 + 0.4, 0.04), p["stone"])
n = 5
for i in range(n):
    K.box(root, "fstep%d" % i, (0, ST * (i + 0.5) / n, PZ * (i + 1) / n / 2), (2 * SW, ST / n + 0.01, PZ * (i + 1) / n), p["stone"])
K.ramp_col(root, "framp", -SW, SW, 0, ST, 0, PZ)
# avlu döşeme taşları
K.box(root, "pave", (0, 5.6, PZ + 0.02), (2 * CX - 2 * GD, 9.0, 0.04), p["stone"])
for i in range(5):
    K.box(root, "paveJx%d" % i, (-3.6 + i * 1.8, 5.6, PZ + 0.045), (0.05, 9.0, 0.02), p["stone_dk"])
for j in range(4):
    K.box(root, "paveJy%d" % j, (0, 2.0 + j * 2.0, PZ + 0.045), (2 * CX - 2 * GD, 0.05, 0.02), p["stone_dk"])

# ---------------- yan kanatlar (iki kat)
def side_wing(s):
    xi, xo = s * CX, s * XO            # iç (avlu) ve dış yüz
    lo, hi = min(xi, xo), max(xi, xo)
    tag = "L" if s < 0 else "R"
    # ön cephe (y=SY0)
    hf = [H.window_inst(root, "%sF%d%d" % (tag, i, k), 'X', SY0, -1, (lo + hi) / 2 + dx, z, 1.2, 1.1, p, grid=(2, 2), shutter=False)
          for k, z in enumerate((PZ + 1.6, SF1 + 1.5)) for i, dx in enumerate((-1.6, 1.6))]
    H.wall(root, tag + "front", 'X', SY0 + T / 2, lo, hi, PZ, SF2, T, p["plaster"], holes=hf)
    # dış yan
    ho = [H.window_inst(root, "%sO%d%d" % (tag, i, k), 'Y', xo, s, y, z, 1.2, 1.1, p, grid=(2, 2)) for k, z in enumerate((PZ + 1.6, SF1 + 1.5)) for i, y in enumerate((3.2, 6.2, 9.0))]
    H.wall(root, tag + "out", 'Y', xo - s * T / 2, SY0, BY0, PZ, SF2, T, p["plaster"], holes=ho)
    # avlu yüzü: zeminde shōji kapılar, üstte oda kapıları (galeriye)
    hi_ = []
    for i, y in enumerate((3.0, 6.0, 9.0)):
        hi_.append(H.door_inst(root, "%sCd%d" % (tag, i), 'Y', xi, -s, y, 1.6, 2.1, p, recess=0.3, z0=PZ, kind="slide", step=False))
        hi_.append(H.door_inst(root, "%sCu%d" % (tag, i), 'Y', xi, -s, y, 0.9, 2.05, p, recess=0.3, z0=SF1 + 0.05, kind="wood", step=False))
        hi_.append(H.window_inst(root, "%sCw%d" % (tag, i), 'Y', xi, -s, y + 1.2, SF1 + 1.5, 0.7, 0.9, p, grid=(1, 2)))
    H.wall(root, tag + "court", 'Y', xi + s * T / 2, SY0, BY0, PZ, SF2, T, p["plaster_w"], holes=hi_)
    for z, m, hh in ((SF1, p["plaster_dk"], 0.16), (SF2 - 0.1, p["wood_dk"], 0.2)):
        K.box(root, "%sbandF%d" % (tag, int(z)), ((lo + hi) / 2, SY0 - 0.06, z), (hi - lo + 0.12, 0.12, hh), m)
        K.box(root, "%sbandO%d" % (tag, int(z)), (xo + s * 0.06, (SY0 + BY0) / 2, z), (0.12, BY0 - SY0, hh), m)
    duz_cati.kur(root, tag + "roof", lo - 0.8, hi + 0.8, SY0 - 0.9, BY0 + 1.25, SF2 + 0.02, *H.roof_mats("orange"), p["plaster_w"], s=0.95, tohum=31 + s, esya=("klima",) if s > 0 else ("ip",))

side_wing(-1)
side_wing(1)

# ---------------- arka kanat (üç kat)
hb = []
for k, z in enumerate((PZ + 1.6, BF1 + 1.5, BF2 + 1.5)):
    for i, x in enumerate((-9.0, -6.5, 6.5, 9.0)):
        hb.append(H.window_inst(root, "BBk%d%d" % (i, k), 'X', BY1, 1, x, z, 1.2, 1.1, p, grid=(2, 2)))
    for i, x in enumerate((-3.0, 0.0, 3.0)):
        hb.append(H.window_inst(root, "BBc%d%d" % (i, k), 'X', BY1, 1, x, z, 1.6, 1.1, p, grid=(3, 2)))
H.wall(root, "Bback", 'X', BY1 - T / 2, -XO, XO, PZ, BF3, T, p["plaster"], holes=hb)
for s in (-1, 1):
    hs = [H.window_inst(root, "BS%d%d" % (s, k), 'Y', s * XO, s, 14.0, z, 1.4, 1.1, p, grid=(2, 2)) for k, z in enumerate((PZ + 1.6, BF1 + 1.5, BF2 + 1.5))]
    H.wall(root, "Bside%d" % s, 'Y', s * (XO - T / 2), BY0, BY1, PZ, BF3, T, p["plaster"], holes=hs)
    # yan kanatların üstünde kalan arka kanat ön yüzü (3. kat)
hf = [H.door(root, "Bdoor", 'X', BY0, -1, 0.0, 1.9, 2.3, p, recess=0.6, z0=PZ, kind="slide", step=False)]
for i, x in enumerate((-3.6, 3.6)):
    hf.append(H.window_inst(root, "BCg%d" % i, 'X', BY0, -1, x, PZ + 1.6, 1.6, 1.1, p, grid=(3, 2)))
for i, x in enumerate((-3.2, 0.0, 3.2)):
    hf.append(H.door_inst(root, "BCu%d" % i, 'X', BY0, -1, x, 0.9, 2.05, p, recess=0.3, z0=BF1 + 0.05, kind="wood", step=False))
for i, x in enumerate((-9.0, -6.5, -3.2, 0.0, 3.2, 6.5, 9.0)):
    hf.append(H.window_inst(root, "BCt%d" % i, 'X', BY0, -1, x, BF2 + 1.5, 1.2, 1.1, p, grid=(2, 2)))
H.wall(root, "Bfront", 'X', BY0 + T / 2, -XO, XO, PZ, BF3, T, p["plaster_w"], holes=hf)
for z, m, hh in ((BF1, p["plaster_dk"], 0.16), (BF2, p["plaster_dk"], 0.16), (BF3 - 0.1, p["wood_dk"], 0.2)):
    K.box(root, "BbandB%d" % int(z), (0, BY1 + 0.06, z), (2 * XO + 0.12, 0.12, hh), m)
    K.box(root, "BbandF%d" % int(z), (0, BY0 - 0.06, z), (2 * XO + 0.12, 0.12, hh), m)
    for s in (-1, 1):
        K.box(root, "BbandS%d_%d" % (s, int(z)), (s * (XO + 0.06), (BY0 + BY1) / 2, z), (0.12, BY1 - BY0 + 0.12, hh), m)
duz_cati.kur(root, "Broof", -XO - 0.8, XO + 0.8, BY0 - 0.9, BY1 + 0.9, BF3 + 0.02, *H.roof_mats("orange"), p["plaster_w"], s=1.05, tohum=33, esya=("depo", "kulube", "ip"))

# ---------------- galeri (yolcu balkonu) + sundurma
GZ = SF1
segs = [("L", (-CX, -CX + GD), (SY0 + 0.3, BY0)), ("R", (CX - GD, CX), (SY0 + 0.3, BY0)), ("B", (-CX, CX), (BY0 - GD, BY0))]
for tag, (x0, x1), (y0, y1) in segs:
    K.box(root, "gal" + tag, ((x0 + x1) / 2, (y0 + y1) / 2, GZ + 0.07), (x1 - x0, y1 - y0, 0.18), p["wood"], col=True)
# dikmeler (avlu kenarı) + korkuluk + sundurma
SZ0, SZ1 = SF2 - 0.15, GZ + 2.75
postsL = [(-CX + GD, y) for y in (SY0 + 0.4, 4.5, 7.5)] + [(-CX + GD, BY0 - GD)]
postsR = [(CX - GD, y) for y in (SY0 + 0.4, 4.5, 7.5)] + [(CX - GD, BY0 - GD)]
postsB = [(x, BY0 - GD) for x in (-1.8, 1.8)]
for i, (x, y) in enumerate(postsL + postsR + postsB):
    K.box(root, "gpost%d" % i, (x, y, (PZ + SZ1) / 2), (0.2, 0.2, SZ1 - PZ), p["wood"], col=True)
    K.box(root, "gpostB%d" % i, (x, y, PZ + 0.08), (0.32, 0.32, 0.16), p["stone"])
H.rail(root, "rL", (-CX + GD, SY0 + 0.4, GZ + 0.16), (-CX + GD, BY0 - GD, GZ + 0.16), 1.0, p, step=1.1)   # merdiven ağzı 4.0..BY0-GD açık
H.rail(root, "rR", (CX - GD, SY0 + 0.4, GZ + 0.16), (CX - GD, BY0 - GD, GZ + 0.16), 1.0, p, step=1.1)
H.rail(root, "rB", (-CX + GD + 1.25, BY0 - GD, GZ + 0.16), (CX - GD, BY0 - GD, GZ + 0.16), 1.0, p, step=1.1)
for s in (-1, 1):
    H.rail(root, "rF%d" % s, (s * CX, SY0 + 0.4, GZ + 0.16), (s * (CX - GD), SY0 + 0.4, GZ + 0.16), 1.0, p, step=0.5)
# sundurma: duvardan dikme hattına eğik kiremit levha
def lean(tag, wall_pts, edge_pts, nrib):
    H.slab(root, "lean" + tag, wall_pts[:1] + wall_pts[1:] + edge_pts[::-1], 0.1, ro, col=True)
    a0, a1 = wall_pts; b0, b1 = edge_pts
    for i in range(nrib + 1):
        t = (i + 0.5) / (nrib + 1)
        pa = [a0[k] + (a1[k] - a0[k]) * t for k in range(3)]
        pb = [b0[k] + (b1[k] - b0[k]) * t for k in range(3)]
        H.beam(root, "lean%s_rib%d" % (tag, i), (pa[0], pa[1], pa[2] + 0.04), (pb[0], pb[1], pb[2] + 0.04), 0.08, 0.06, rr)
    H.beam(root, "lean%s_fas" % tag, (b0[0], b0[1], b0[2] - 0.12), (b1[0], b1[1], b1[2] - 0.12), 0.14, 0.14, p["wood_dk"])
lean("L", [(-CX, SY0 - 0.3, SZ0), (-CX, BY0 - GD - 0.3, SZ0)], [(-CX + GD + 0.35, SY0 - 0.3, SZ1), (-CX + GD + 0.35, BY0 - GD - 0.3, SZ1)], 20)
lean("R", [(CX, BY0 - GD - 0.3, SZ0), (CX, SY0 - 0.3, SZ0)], [(CX - GD - 0.35, BY0 - GD - 0.3, SZ1), (CX - GD - 0.35, SY0 - 0.3, SZ1)], 20)
lean("B", [(CX + 0.0, BY0, SZ0 + 0.1), (-CX, BY0, SZ0 + 0.1)], [(CX - GD - 0.35, BY0 - GD - 0.35, SZ1), (-CX + GD + 0.35, BY0 - GD - 0.35, SZ1)], 24)
for tag, a, b in (("L", (-CX + GD, SY0 + 0.4), (-CX + GD, BY0 - GD)), ("R", (CX - GD, SY0 + 0.4), (CX - GD, BY0 - GD)), ("B", (-CX + GD, BY0 - GD), (CX - GD, BY0 - GD))):
    H.beam(root, "gbeam" + tag, (a[0], a[1], SZ1 - 0.2), (b[0], b[1], SZ1 - 0.2), 0.18, 0.22, p["wood_dk"])

# ---------------- iç merdiven (avlu, sol galeriye)
top = H.stair(root, "istair", (-CX + GD + 0.6, 4.3), "Y+", 1.1, PZ, GZ + 0.16, p)
K.box(root, "istairLand", (-CX + GD + 0.6, (top.y + BY0 - GD) / 2 + 0.1, GZ + 0.08), (1.2, BY0 - GD - top.y + 0.2, 0.16), p["wood"], col=True)
H.beam(root, "istairRail", (-CX + GD + 1.18, 4.3, PZ + 1.0), (-CX + GD + 1.18, top.y, GZ + 1.16), 0.08, 0.08, p["wood"])
for i in range(5):
    t = i / 4.0
    K.box(root, "istairPost%d" % i, (-CX + GD + 1.18, 4.3 + (top.y - 4.3) * t, PZ + (GZ - PZ) * t + 0.6), (0.08, 0.08, 1.0), p["wood"])

# ---------------- giriş kapı çerçevesi + iki fener
GX = 2.4; GY = ST + 0.4; GT = 4.6
for s in (-1, 1):
    K.box(root, "gatePost%d" % s, (s * GX, GY, (PZ + GT) / 2), (0.3, 0.3, GT - PZ), p["wood_dk"], col=True)
    K.box(root, "gateFoot%d" % s, (s * GX, GY, PZ + 0.12), (0.45, 0.45, 0.24), p["stone"])
K.box(root, "gateBeam", (0, GY, GT - 0.3), (2 * GX + 0.8, 0.28, 0.3), p["wood_dk"])
K.box(root, "gateBeam2", (0, GY, GT - 1.0), (2 * GX, 0.2, 0.2), p["wood_dk"])
H.gable_roof(root, "gateRoof", -GX - 0.9, GX + 0.9, GY - 0.9, GY + 0.9, GT - 0.1, 0.7, kind="orange", pal=p, axis='X', spacing=0.3)
K.box(root, "gateSign", (0, GY - 0.12, GT - 0.65), (1.6, 0.06, 0.45), p["wood_lt"])   # boş levha (yazı yok)
for i, s in enumerate((-1, 1)):
    H.lantern(root, "lantern%d" % i, (s * (GX - 0.6), GY - 0.0, GT - 1.75), p, r=0.32, h=0.75, red=True, hang=0.4, phase=i * 1.7)

# ---------------- noren (arka kanat kapısı) + çamaşır ipi (sağ galeri)
for i in range(3):
    c = H.cloth(root, "noren%d_cloth" % i, (-0.62 + i * 0.62, BY0 - 0.08, PZ + 2.3), 0.6, 0.95, p["cloth_blue"], axis='X', nx=4, nz=5, thick=0.01)
    H.wave(c, axis='X', amp=0.07, periods=1, phase=i * 1.1, sway_deg=5.0)
K.cyl(root, "norenRod", (0, BY0 - 0.08, PZ + 2.32), 0.03, 2.1, p["wood_dk"], segs=8, axis='X')
LX = CX - GD + 0.1; LZ = GZ + 2.0
H.beam(root, "washLine", (LX, SY0 + 0.4, LZ), (LX, 7.5, LZ), 0.015, 0.015, p["cloth_w"])
for i, (y, w, h, m) in enumerate(((2.2, 0.8, 0.9, p["cloth_w"]), (3.4, 0.6, 0.7, p["cloth_blue"]), (4.6, 1.0, 0.6, p["cloth_w"]), (5.9, 0.7, 0.8, p["cloth_red"]))):
    c = H.cloth(root, "wash%d_cloth" % i, (LX, y, LZ - 0.01), w, h, m, axis='Y', nx=6, nz=4, thick=0.01)
    H.wave(c, axis='Y', amp=0.1, periods=1 + i % 2, phase=i * 0.8, sway_deg=8.0)

# mutfak (aş odası, sol kanat ortası) bacası: büyük, iki ağızlı
H.chimney(root, "chimney", -8.5, 7.5, SF2, SF2 + 0.62, p, size=1.0, above=1.9, flues=2)
H.finalize_anim(NAME)
H.bevel_some(0.015, min_dim=6.0)
K.finish(root, NAME, video="--novideo" not in sys.argv)
H.report_tris(root)
