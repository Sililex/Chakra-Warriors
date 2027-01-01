"""Konoha ANBU karargâhı (26 x 20 x 9 m): karanlık, gizli. Koyu gri sıvalı iki katlı ana yapı, koyu kiremit kırma çatı,
cephede hiçbir işaret / levha yok; bütün pencereler kapalı dikey ahşap kafesle (kōshi) örtülü. Giriş ön cepheden değil:
binanın solundaki duvarla çevrili dar geçidin sonunda, yan duvarda (geçidin önünde kapalı kafes kanatlı kapı).
Arkada yüksek duvarla kapalı işaretsiz avlu: çakıl zemin, kuyu, koyu ahşap depo, kapalı kafes çit bölmesi.
Kaynak: refs/konoha_kat/Konoha_Crush (koyu çatılar üstünde ANBU), refs/konoha/_sheet (Uchiha polis: koyu yapı + yüksek
duvar), Naka_Shrine (koyu ahşap kafes). Orijin = geçit kapısı önü zemin, giriş -Y.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K
import _konoha_house_kit as H

NAME = "konoha_anbu_hq"
K.reset()
root = K.root(NAME)
p = H.P()
dk = K.mat("M_plaster_dark", (0.36, 0.36, 0.38))
dk2 = K.mat("M_plaster_dark_band", (0.25, 0.25, 0.27))
wd = K.mat("M_wood_black", (0.17, 0.13, 0.11))
grav = K.mat("M_gravel", (0.47, 0.46, 0.43))
p2 = dict(p); p2["wood_dk"] = wd; p2["plaster_dk"] = dk2; p2["plaster_w"] = dk2; p2["glass"] = K.mat("M_glass_dark", (0.10, 0.12, 0.14), rough=0.3)
T = 0.3
PZ, F1, F2 = 0.4, 3.6, 6.6
BX0, BX1, BY0, BY1 = -9.5, 12.5, 0.5, 11.0
WX = -12.5          # çevre duvarı dış yüzü (sol)
CY1 = 19.5          # avlu arka
WH = 3.4            # çevre duvarı yüksekliği


def koshi(name, axis, face, out, u, zc, w, h):
    """Pencereyi örten kapalı dikey ahşap kafes: çerçeve + sık çıtalar (pencere deliğinin önünde)."""
    n = int(w / 0.11)
    for i in range(n + 1):
        H._bx(root, "%s_ks%d" % (name, i), axis, face, out, u - w / 2 + i * w / n, zc, 0.05, h, 0.06, 0.12, wd)
    for z in (zc - h / 2 + 0.05, zc + h / 2 - 0.05, zc):
        H._bx(root, "%s_kh%d" % (name, int(z * 100)), axis, face, out, u, z, w + 0.1, 0.07, 0.04, 0.14, wd)


def win(name, axis, face, out, u, zc, w, h):
    r = H.window(root, name, axis, face, out, u, zc, w, h, p2, t=T, grid=(1, 1), sill=True)
    koshi(name, axis, face, out, u, zc, w, h)
    return r


# kaide
K.box(root, "plinth", ((BX0 + BX1) / 2, (BY0 + BY1) / 2, PZ / 2), (BX1 - BX0 + 0.1, BY1 - BY0 + 0.1, PZ), p["stone_dk"], col=True)
# ana yapı: ön cephe (işaretsiz; yalnız üst katta kafesli pencereler, altta dar yüksek havalandırma)
hf = [win("fU%d" % i, 'X', BY0, -1, x, F1 + 1.6, 1.6, 1.0) for i, x in enumerate((-6.0, -2.0, 2.0, 6.0, 10.0))]
hf += [win("fL%d" % i, 'X', BY0, -1, x, PZ + 2.4, 0.5, 0.6) for i, x in enumerate((-4.0, 4.0))]
H.wall(root, "front", 'X', BY0 + T / 2, BX0, BX1, PZ, F2, T, dk, holes=hf)
hr = [win("rU%d" % i, 'Y', BX1, 1, y, F1 + 1.6, 1.4, 1.0) for i, y in enumerate((3.0, 8.0))]
H.wall(root, "right", 'Y', BX1 - T / 2, BY0, BY1, PZ, F2, T, dk, holes=hr)
# sol yan duvar: gizli giriş (geçide bakar)
DY = 8.4
hl = [H.door(root, "door", 'Y', BX0, -1, DY, 1.0, 2.2, p2, t=T, recess=0.5, z0=PZ, kind="wood", step=True),
      win("lU0", 'Y', BX0, -1, 4.0, F1 + 1.6, 1.2, 0.9)]
H.wall(root, "left", 'Y', BX0 + T / 2, BY0, BY1, PZ, F2, T, dk, holes=hl)
hb = [win("bG%d" % i, 'X', BY1, 1, x, PZ + 1.8, 1.4, 1.0) for i, x in enumerate((-5.0, 0.0, 5.0))]
hb += [win("bU%d" % i, 'X', BY1, 1, x, F1 + 1.6, 1.4, 1.0) for i, x in enumerate((-5.0, 0.0, 5.0, 10.0))]
hb.append(H.door(root, "bdoor", 'X', BY1, 1, 9.5, 1.2, 2.2, p2, t=T, recess=0.4, z0=PZ, kind="slide", step=True))
H.wall(root, "back", 'X', BY1 - T / 2, BX0, BX1, PZ, F2, T, dk, holes=hb)
for z, m, hh in ((F1, dk2, 0.18), (F2 - 0.12, wd, 0.24)):
    K.box(root, "bandF%d" % int(z), ((BX0 + BX1) / 2, BY0 - 0.07, z), (BX1 - BX0 + 0.14, 0.14, hh), m)
    K.box(root, "bandB%d" % int(z), ((BX0 + BX1) / 2, BY1 + 0.07, z), (BX1 - BX0 + 0.14, 0.14, hh), m)
    for s, x in ((-1, BX0), (1, BX1)):
        K.box(root, "bandS%d_%d" % (s, int(z)), (x + s * 0.07, (BY0 + BY1) / 2, z), (0.14, BY1 - BY0 + 0.14, hh), m)
K.box(root, "skirt", ((BX0 + BX1) / 2, BY0 - 0.04, PZ + 0.45), (BX1 - BX0, 0.08, 0.9), dk2)
H.hip_roof(root, "roof", BX0 - 0.6, BX1 + 0.6, BY0 - 0.6, BY1 + 0.6, F2 + 0.02, 2.0, kind="dark", pal=p2, spacing=0.4)

# ---------------- çevre duvarı (geçit + avlu)
def cwall(name, axis, pos, u0, u1, holes=()):
    H.wall(root, name, axis, pos, u0, u1, 0.0, WH, 0.35, dk, holes=holes)
    if axis == 'X':
        c, s = ((u0 + u1) / 2, pos), (u1 - u0 + 0.3, 0.6)
    else:
        c, s = (pos, (u0 + u1) / 2), (0.6, u1 - u0 + 0.3)
    ro, rr = H.roof_mats("dark")
    H.slab(root, name + "_cap", [(c[0] - s[0] / 2, c[1] - s[1] / 2, WH + 0.15), (c[0] + s[0] / 2, c[1] - s[1] / 2, WH + 0.15),
                                 (c[0] + s[0] / 2, c[1] + s[1] / 2, WH + 0.15), (c[0] - s[0] / 2, c[1] + s[1] / 2, WH + 0.15)], 0.18, rr)
    K.box(root, name + "_base", (c[0], c[1], 0.2), (s[0] - 0.15 if axis == 'X' else 0.45, s[1] - 0.15 if axis == 'Y' else 0.45, 0.4), p["stone_dk"])

cwall("wLeft", 'Y', WX + 0.175, BY0, CY1)
cwall("wBack", 'X', CY1 - 0.175, WX, BX1)
cwall("wRight", 'Y', BX1 - 0.175, BY1, CY1, holes=[(13.0, 14.6, -0.01, 2.4)])   # avlu yan kapısı (kapalı kanat aşağıda)
# geçit önü: kapalı kafes kanatlı kapı (dikme + üst kiriş + iki kanat)
GX0, GX1 = WX + 0.35, BX0
for x in (GX0 + 0.1, GX1 - 0.1):
    K.box(root, "gPost%d" % int(x * 10), (x, BY0 + 0.1, WH / 2 + 0.2), (0.22, 0.22, WH + 0.4), wd, col=True)
K.box(root, "gBeam", ((GX0 + GX1) / 2, BY0 + 0.1, WH + 0.25), (GX1 - GX0 + 0.4, 0.26, 0.26), wd)
GW = (GX1 - GX0 - 0.2) / 2
for k in range(2):
    cx = GX0 + 0.1 + GW * (k + 0.5)
    ang = -0.55 if k == 0 else 0.0     # sol kanat yarı açık (geçilebilir), sağ kanat kapalı
    import math
    hx = GX0 + 0.1 if k == 0 else cx
    ob = [K.box(root, "gLeaf%d_f" % k, (cx, BY0 + 0.1, 1.45), (GW - 0.04, 0.08, 2.5), wd)]
    for i in range(int(GW / 0.12)):
        ob.append(K.box(root, "gLeaf%d_s%d" % (k, i), (cx - GW / 2 + 0.08 + i * 0.12, BY0 + 0.02, 1.45), (0.05, 0.06, 2.4), wd))
    o = H.join(ob, "gLeaf%d" % k)
    if k == 0:
        H.set_pivot(o, (GX0 + 0.12, BY0 + 0.1, 0.0))
        o.rotation_euler = (0, 0, ang)
    o.name = "gLeaf%d-col" % k
# geçit zemini (taş) + avlu çakılı
K.box(root, "passFloor", ((GX0 + GX1) / 2, (BY0 + BY1) / 2, 0.03), (GX1 - GX0, BY1 - BY0, 0.06), p["stone"])
K.box(root, "court", ((WX + BX1) / 2, (BY1 + CY1) / 2, 0.03), (BX1 - WX - 0.7, CY1 - BY1 - 0.35, 0.06), grav)
for i in range(5):
    K.box(root, "cStep%d" % i, (9.5 - 0.0, BY1 + 0.9 + i * 0.75, 0.07), (0.9, 0.5, 0.06), p["stone"])
# kuyu
K.cyl(root, "well", (-6.0, 15.5, 0.4), 0.75, 0.8, p["stone"], segs=16, col=True)
K.cyl(root, "wellIn", (-6.0, 15.5, 0.79), 0.55, 0.04, p["glass"], segs=16)
for s in (-1, 1):
    K.box(root, "wellPost%d" % s, (-6.0 + s * 0.7, 15.5, 1.2), (0.1, 0.1, 1.6), wd)
H.beam(root, "wellBeam", (-6.8, 15.5, 1.95), (-5.2, 15.5, 1.95), 0.12, 0.12, wd)
H.gable_roof(root, "wellRoof", -7.0, -5.0, 14.8, 16.2, 2.0, 0.45, kind="dark", pal=p2, axis='X', spacing=0.25, thick=0.08)
# koyu ahşap depo (avlu sağ arka)
SX0_, SX1_, SY0_, SY1_ = 6.0, 12.15, 15.0, 19.15
for nm, axis, pos, u0, u1 in (("sF", 'X', SY0_ + 0.1, SX0_, SX1_), ("sL", 'Y', SX0_ + 0.1, SY0_, SY1_)):
    holes = [H.door(root, "sdoor", 'X', SY0_, -1, 8.9, 1.6, 2.1, p2, t=0.2, recess=0.25, z0=0.0, kind="wood", step=False)] if nm == "sF" else []
    H.wall(root, nm, axis, pos, u0, u1, 0.0, 3.0, 0.2, wd, holes=holes)
for i in range(9):
    K.box(root, "sBoard%d" % i, (SX0_ + 0.25 + i * 0.68, SY0_ - 0.02, 1.5), (0.04, 0.04, 3.0), dk2)
H.gable_roof(root, "sRoof", SX0_ - 0.4, SX1_ + 0.3, SY0_ - 0.4, SY1_, 3.0, 1.0, kind="dark", pal=p2, axis='X', spacing=0.35, gable_mat=wd, wall_in=0.4)
# kapalı kafes çit bölmesi (avluyu ikiye ayırır)
FY = 14.0
for i in range(int(5.0 / 0.12)):
    K.box(root, "fence_s%d" % i, (-11.8 + i * 0.12, FY, 1.1), (0.06, 0.06, 2.2), wd)
for z in (0.3, 1.1, 2.0):
    K.box(root, "fence_r%d" % int(z * 10), (-9.4, FY, z), (5.0, 0.1, 0.08), wd)
K.box(root, "fenceC", (-9.4, FY, 1.1), (5.0, 0.1, 2.2), None).name = "fenceC-colonly"
# avlu yan kapısı kanadı (kapalı)
K.box(root, "sideGate", (BX1 - 0.175, 13.8, 1.2), (0.12, 1.6, 2.4), wd, col=True)

H.shift(root, -(GX0 + GX1) / 2, 0.0)
H.bevel_some(0.015, min_dim=4.0)
K.finish(root, NAME, video="--novideo" not in sys.argv)
H.report_tris(root)
