"""Hokage kayalığı tepesi su deposu (K4): köyün suyu yukarıda toplanır, borularla kayalık yüzünden aşağı iner.
Kaynak: plan 02_KONOHA §2 K4 (su deposu), refs/konoha/_sheet.jpg + konoha.jpg (Konoha çatılarındaki açık gri silindir
su tankları: kapaklı, çember bantlı, merdivenli). Mantık: yağmur / kaynak suyu tepedeki tanklarda toplanır, cazibe ile
kayalık yüzündeki iki boru hattından (taşıma + taşkın) köye iner; boru başında vanalar, bekçi / pompa kulübesi.
Yapı: beton havuz kaidesi, iki büyük metal tank (koyu çember bantlar, konik kapak, havalandırma başlığı), tanklar arası
tepe geçidi + merdiven, kenarda vanalı boru başı (kırmızı vana çarkları), borular kenardan kıvrılıp kayalık yüzü boyunca
70 m iner (yüz eğimini izler, 6 m'de bir kayaya çakılı kelepçe kolları, 3 m'de bir flanş), dipte toprağa girer.
Kaide, tanklar, kulübe, borular çarpışmalı.
Orijin = kayalık tepe dudağı (ön kenar) ortası, z=0 = kaya tepesi (modül tepesi), yüz -Y'ye bakar.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import asset_kit as K
import _konoha_wall_kit as W

NAME = "konoha_water_reservoir"
root, G = W.setup(NAME)
p = W.pal()
m_conc = K.mat("M_concrete", (0.72, 0.70, 0.65))
m_valve = K.mat("M_paint_red_valve", (0.78, 0.18, 0.15), rough=0.6)
rnd = random.Random(91)
# ---------------------------------------------------------------- kaide + tanklar
BX0, BX1, BY0, BY1, BZ = -7.0, 7.0, 4.0, 13.0, 1.4
G.box(m_conc, (0, (BY0 + BY1) / 2, (BZ - 0.6) / 2), (BX1 - BX0, BY1 - BY0, BZ + 0.6), col=True)
G.box(p["stone_d"], (0, (BY0 + BY1) / 2, BZ + 0.05), (BX1 - BX0 + 0.2, BY1 - BY0 + 0.2, 0.1))
for i in range(3):     # kaideye çıkış basamakları
    G.box(m_conc, (-4.5, BY0 - 0.17 - i * 0.34, (BZ - (i + 1) * BZ / 4) / 2 + 0.0), (1.6, 0.34, BZ - (i + 1) * BZ / 4 + 0.02), col=True)
W.ramp(root, "base_ramp", (-4.5, BY0 - 1.02, 0.1), (-4.5, BY0, BZ), 1.6)
TANKS = [(-3.3, 8.5, 3.0, 5.6), (3.4, 8.5, 2.6, 4.8)]
for (tx, ty, r, h) in TANKS:
    z0 = BZ + 0.1
    G.cyl(p["tank"], (tx, ty, z0 + h / 2), r, h, segs=28, col=True)
    for zz in (0.35, h * 0.36, h * 0.68, h - 0.3):
        G.cyl(p["metal"], (tx, ty, z0 + zz), r + 0.05, 0.14, segs=28)
    for k in range(10):   # dikey dikiş levhaları
        a = 2 * math.pi * k / 10
        G.box(p["pipe"], (tx + math.cos(a) * (r + 0.02), ty + math.sin(a) * (r + 0.02), z0 + h / 2), (0.06, 0.06, h), rot=(0, 0, a))
    G.cyl(p["tank"], (tx, ty, z0 + h + 0.45), r + 0.15, 0.9, segs=28, r2=0.5, col=True)        # konik kapak
    G.cyl(p["metal"], (tx, ty, z0 + h + 0.05), r + 0.2, 0.1, segs=28)
    G.cyl(p["pipe"], (tx, ty, z0 + h + 1.1), 0.3, 0.5, segs=12)                                  # havalandırma
    G.cyl(p["metal"], (tx, ty, z0 + h + 1.45), 0.5, 0.25, segs=12, r2=0.1)
    G.cyl(p["metal"], (tx, ty, z0 + 0.06), r + 0.25, 0.12, segs=28, col=True)
    # kapak (bakım) + merdiven
    a = -math.pi / 2 + (0.5 if tx < 0 else -0.5)
    lx, ly = tx + math.cos(a) * (r + 0.35), ty + math.sin(a) * (r + 0.35)
    tg = Vector((-math.sin(a), math.cos(a), 0))
    for s in (-0.25, 0.25):
        G.box(p["metal"], (lx + tg.x * s, ly + tg.y * s, z0 + h / 2 + 0.5), (0.06, 0.06, h + 1.0))
    for k in range(int(h / 0.3)):
        G.seg_box(p["metal"], (lx - tg.x * 0.25, ly - tg.y * 0.25, z0 + 0.3 + k * 0.3), (lx + tg.x * 0.25, ly + tg.y * 0.25, z0 + 0.3 + k * 0.3), 0.04, 0.04)
    G.box(p["dark"], (tx + math.cos(a) * (r + 0.03), ty + math.sin(a) * (r + 0.03), z0 + 0.9), (0.7, 0.7, 0.9), rot=(0, 0, a))
# tanklar arası tepe geçidi
zc = BZ + 0.1 + 4.8 + 0.05
G.box(p["plank"], (0.05, 8.5, zc), (1.4, 1.2, 0.1), col=True)
W.wood_rail(G, root, "cw0", (-0.6, 7.95, zc), (0.7, 7.95, zc), 1.0, p["metal"], p["metal"], step=1.3, post=0.06)
W.wood_rail(G, root, "cw1", (-0.6, 9.05, zc), (0.7, 9.05, zc), 1.0, p["metal"], p["metal"], step=1.3, post=0.06)
# bekçi / pompa kulübesi
HX, HY = 5.5, 15.5
G.box(p["stone_d"], (HX, HY, 0.15), (3.6, 3.2, 0.5), col=True)
G.box(p["wall"], (HX, HY, 1.55), (3.2, 2.8, 2.4), col=True)
G.box(p["dark"], (HX - 1.61, HY, 1.3), (0.04, 0.9, 1.9))
G.box(p["beam"], (HX - 1.62, HY, 2.3), (0.06, 1.1, 0.1))
G.box(p["dark"], (HX, HY - 1.41, 1.8), (0.9, 0.04, 0.6))
G.box(p["beam"], (HX, HY - 1.43, 1.8), (1.0, 0.05, 0.08))
G.roof(p["roof"], p["rib"], HX, HY, 2.75, 3.2, 2.8, 0.9, ov=0.45, kind='hip', rib=0.32, rib_w=0.09, rib_h=0.05, ridge_m=p["rib"])
# ---------------------------------------------------------------- boru hatları
def face_y(zz):
    """Modül kenar profiline göre kaya yüzü (bu asset koordinatında)."""
    y = 0.07 * (70 + zz) - 6.1
    if zz > -4:
        y += ((zz + 4) / 4) ** 2 * 1.2
    return y


lines = [(-3.3, 0.30, TANKS[0]), (-1.9, 0.22, TANKS[1])]
for li, (px, pr, (tx, ty, r, h)) in enumerate(lines):
    OUT = 3.2 + li * 0.2
    # tank çıkışından kenara (yerde, beton mesnetler üstünde)
    pts = [Vector((tx + (0.6 if li else 0.0), ty - r + 0.2, BZ + 0.6)), Vector((px, BY0 + 0.6, BZ + 0.6)), Vector((px, BY0 - 0.4, 0.6)),
           Vector((px, 1.2, 0.6)), Vector((px, 0.2, 0.4)), Vector((px, -0.9, -0.2)), Vector((px, -1.7, -1.2)),
           Vector((px, face_y(-3.0) - OUT, -3.0))]
    zz = -6.0
    while zz > -71.5:
        pts.append(Vector((px, face_y(zz) - OUT, zz)))
        zz -= 3.0
    pts.append(Vector((px, face_y(-70) - OUT, -71.5)))
    G.tube(p["pipe"], pts, pr, segs=10, col=True)
    for k in range(7, len(pts) - 1):   # flanşlar (dikey hat)
        q = (pts[k] + pts[k + 1]) / 2
        G.cyl(p["metal"], tuple(q), pr + 0.08, 0.12, segs=10)
    # vana (kenarda, yatay kısım)
    G.cyl(p["metal"], (px, 2.0, 0.6), pr + 0.14, 0.5, segs=12, axis='Y')
    G.cyl(p["metal"], (px, 2.0, 1.1), 0.05, 0.6, segs=6)
    G.tube(m_valve, [(px + 0.35 * math.cos(2 * math.pi * k / 16), 2.0 + 0.35 * math.sin(2 * math.pi * k / 16), 1.42) for k in range(17)], 0.04, segs=6, cap=False)
    G.seg_box(m_valve, (px - 0.35, 2.0, 1.42), (px + 0.35, 2.0, 1.42), 0.04, 0.04)
    G.seg_box(m_valve, (px, 1.65, 1.42), (px, 2.35, 1.42), 0.04, 0.04)
    # yerdeki beton mesnetler
    for yy in (3.0, 1.0):
        G.box(m_conc, (px, yy, 0.12), (0.8, 0.5, 0.3), col=True)
    # kayaya çakılı kelepçe kolları
    zz = -5.0
    while zz > -69:
        fy = face_y(zz)
        G.box(p["metal"], (px, (fy - OUT + fy + 0.8) / 2, zz), (0.14, OUT + 0.8, 0.14))
        G.cyl(p["metal"], (px, fy - OUT, zz), pr + 0.07, 0.2, segs=10)
        G.box(p["metal"], (px, fy + 0.1, zz), (0.5, 0.2, 0.5))
        zz -= 6.0
# dipte toprağa giriş (beton yaka)
for (px, pr, _) in lines:
    G.cyl(m_conc, (px, face_y(-70) - 3.3, -70 + 0.25), pr + 0.35, 0.7, segs=12, col=True)
G.flush()
W.preview_cliff((0, -6.1, -70))
W.finish(root, NAME, views=((30, 20), (-140, 25), (20, 8)))
W.closeup(NAME, (0, 7, 2.5), (-14, -20, 8), "close")
W.closeup(NAME, (-2.5, -5, -60), (-12, -18, -4), "bottom")
