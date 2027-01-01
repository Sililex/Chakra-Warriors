"""Kazekage Binası (Kazekage no Yakata).
Kaynak: refs/suna/Kazekage_Residence.jpg + köyler/Kazekage_Residence.PNG.webp (yakın: altın okr soğan gövde, ön yüzde
altın çerçeveli gri-beyaz daire içinde koyu kırmızı 風, gövdeye dağılmış yatay kapsül pencereler, tepe altında pencere
halkası + yastık silme, düz tepe korkuluklu, tepede iki küçük kubbeli silindir, dibinde alçak kalın halka duvar),
refs/suna/Sunagakure.jpg (uzak: köyün ortasında en büyük yuvarlak yapı, çevresinde halka avlu).
Ölçü: DUNYA_PLANI §3.3 — gövde çapı 60 m, tepe terası ~40 m; 4 bağlı küçük kubbe. Orijin = ana kapı eşiği önü; kapı -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import asset_kit as K
import big_kit as BK
import _suna_kit as S
import _pass_helpers as P

NAME = "suna_kazekage_tower"
root, G = S.setup(NAME)
M = S.mats("ochre")
W, B = M["wall"], M["band"]
m_gold = K.mat("M_kaze_gold", (0.86, 0.66, 0.26), rough=0.55, metal=0.3)
m_disc = K.mat("M_kaze_disc", (0.80, 0.80, 0.76), rough=0.8)
m_red = K.mat("M_kaze_red", (0.50, 0.12, 0.08), rough=0.7)
m_rail = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
D = math.radians

PLINTH_R = 26.0
CX, CY = 0.0, PLINTH_R + 0.9
PROF = [(26.0, 0.0), (26.3, 0.4), (26.3, 4.6), (26.0, 5.0), (27.4, 7.0), (29.1, 11.0), (30.0, 16.0), (29.6, 21.0),
        (28.0, 26.0), (25.2, 30.5), (21.8, 33.4), (19.6, 34.7)]
G.lathe(W, CX, CY, [(0.0, 0.0)] + PROF + [(0.0, 34.7)], 48, col=True)


def rprof(z):
    for (r0, z0), (r1, z1) in zip(PROF[:-1], PROF[1:]):
        if z0 <= z <= z1 and z1 > z0:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return PROF[-1][0]


# tepe: yastık silme + pencere halkası (gerçek gömme pencereler) + yastık + düz teras
S.cushion(G, B, CX, CY, 19.4, 34.9, h=0.9, out=0.6, segs=48, arc=4)
R_TOP = 18.4
S.drum(G, W, CX, CY, R_TOP, 34.6, 35.9, segs=48)
wins = [D(-90 + 360.0 * k / 24) for k in range(24)]
S.window_band(G, M, CX, CY, R_TOP, 35.9, 37.6, wins, 0.55 / R_TOP, segs_per=2)
S.drum(G, W, CX, CY, R_TOP, 37.6, 38.6, segs=48)
S.cushion(G, B, CX, CY, R_TOP, 38.7, h=0.8, out=0.55, segs=48, arc=4)
Z_TOP = 39.1
S.drum(G, W, CX, CY, R_TOP + 0.2, 38.6, Z_TOP, segs=48)
# korkuluk (kaynakta tepe kenarında ince demir parmaklık)
ring = [(CX + (R_TOP - 0.5) * math.cos(2 * math.pi * k / 32), CY + (R_TOP - 0.5) * math.sin(2 * math.pi * k / 32), Z_TOP) for k in range(33)]
P.rail(root, "toprail", ring, m_rail, h=1.1, spacing=3.0, col=True)
P.rail_col(root, "toprail_c", ring)

# tepede iki küçük kubbeli silindir: iç merdivenin çatı çıkışı (kapılı) + havalandırma kulesi
for k, (dx, dy, rr, hh) in enumerate(((-4.5, -1.0, 2.2, 3.4), (4.8, 1.5, 1.9, 2.8))):
    x, y = CX + dx, CY + dy
    S.drum(G, W, x, y, rr, Z_TOP, Z_TOP + hh, segs=28)
    S.cushion(G, B, x, y, rr, Z_TOP + hh - 0.6, h=0.35, out=0.2, segs=28, arc=4)
    zt = S.dome(G, W, x, y, rr + 0.1, Z_TOP + hh, rr * 0.75, segs=28, top_r=0.35 if k else 0.0)
    if k == 0:
        S.arch_door(G, M, S.wframe(x, y, rr, D(-90), Z_TOP), w=1.1, h=2.3, depth=0.3, t=0.28)
        S.knob(G, W, x, y, zt - 0.15, 0.4)
    else:
        S.vent(G, M, x, y, zt, r=0.55, h=0.8)
        for a in range(0, 360, 60):   # havalandırma kulesinin yarıkları
            S.round_window(G, M, S.wframe(x, y, rr + 0.02, D(a), Z_TOP + 1.5), ri=0.3)

# 4 bağlı küçük kubbe (yan ve arka): her biri gövdeye yarı gömülü tambur + kubbe, zeminde kapı
for k, a in enumerate((D(-10), D(190), D(130), D(50))):
    rr, hh = 7.5 if k < 2 else 6.5, 12.0 if k < 2 else 10.0
    x, y = CX + 29.0 * math.cos(a), CY + 29.0 * math.sin(a)
    S.drum(G, W, x, y, rr, 0, hh, segs=32)
    S.cushion(G, B, x, y, rr, 0.2, h=0.4, out=0.18, segs=32, arc=4)
    S.cushion(G, B, x, y, rr, hh * 0.55, h=0.5, out=0.3, segs=32, arc=4)
    S.cushion(G, B, x, y, rr, hh, h=0.7, out=0.45, segs=32, arc=4)
    zt = S.dome(G, W, x, y, rr, hh, rr * 0.7, top_r=0.0, segs=32)
    S.knob(G, W, x, y, zt - 0.2, 0.7)
    S.arch_door(G, M, S.wframe(x, y, rr, a, 0), w=1.6, h=2.9)
    for s in (-1, 1):
        S.capsule_slot(G, M, S.wframe(x, y, rr + 0.02, a + s * D(28), hh * 0.75), 3.0, 0.75, 4)

# ana kapı (önde, plinth tamburunda)
S.arch_door(G, M, S.wframe(CX, CY, PLINTH_R + 0.3, D(-90), 0), w=3.0, h=4.4, depth=0.8, t=0.7)
S.capsule_slot(G, M, S.wframe(CX, CY, PLINTH_R + 0.3, D(-90), 5.6), 5.0, 0.7, 5)   # kapı üstü yarık

# --- gövdeye sarılan çıkartmalar (amblem + kapsül pencereler) ayrı toplayıcıda, sonra gövde yüzeyine oturtulur
dec = P.empty(root, "kz_dec")
G2 = BK.Geo(dec)
from mathutils import Matrix
ID = Matrix.Identity(4)
EZ = 16.5
ER = 10.5
# altın çerçeve halkası + gri-beyaz disk + 風
S.olathe(G2, m_gold, Matrix.Translation((0, EZ, 0)), [(ER, -0.3), (ER + 1.1, -0.3), (ER + 1.2, 0.35), (ER + 0.9, 0.75), (ER + 0.2, 0.75), (ER, 0.5)], 48)
S.olathe(G2, m_disc, Matrix.Translation((0, EZ, 0)), [(0, -0.3), (ER + 0.05, -0.3)] + [(ER + 0.05 - k * (ER + 0.05) / 14, 0.12) for k in range(15)], 48)
S.kanji(G2, m_red, Matrix.Translation((0, EZ, 0.1)), S.KANJI_KAZE, ER * 0.78, 0.75, d=0.22, seg_max=0.7)
# amblemin sağında dikey kapsül levha (kaynakta)
for s in (1,):
    S.olathe(G2, m_gold, Matrix.Translation((ER + 2.6, EZ + 2.2, 0)), [(0, -0.3), (0.6, -0.3), (0.6, 0.3), (0, 0.3)], 12)
    S.olathe(G2, m_gold, Matrix.Translation((ER + 2.6, EZ - 2.2, 0)), [(0, -0.3), (0.6, -0.3), (0.6, 0.3), (0, 0.3)], 12)
    S.lbox(G2, m_gold, ID, (ER + 2.6, EZ, 0.0), (1.2, 4.4, 0.6))
    S.lbox(G2, M["dark"], ID, (ER + 2.6, EZ, 0.25), (0.35, 3.8, 0.12))
# kapsül pencereler (kaynaktaki gibi gövdeye serpiştirilmiş, amblemin çevresi boş)
slots = [(-150, 9.5), (-30, 9.5), (150, 9.5), (30, 9.5), (90, 9.5), (-180, 16), (-50, 21), (-130, 21), (0, 16), (180, 21),
         (120, 16), (60, 16), (-20, 27), (60, 27), (140, 27), (-60, 29.5), (-120, 29.5)]
R0 = 29.0
for k, (adeg, z) in enumerate(slots):
    u = D(adeg + 90) * R0   # -90° (ön) = u 0
    S.capsule_slot(G2, M, Matrix.Translation((u, z, 0.0)), 7.0, 1.3, 6, plate=False, tsegs=4)


def wrap(geo, ang0, r0):
    """Yerel (u, v=z, d) çıkartmayı gövdeye sar: açı = ang0 + u/r0, yarıçap = profil(z) + d."""
    for bm, m in geo.parts.values():
        for v in bm.verts:
            u, z, d = v.co
            a = ang0 + u / r0
            rr = rprof(z) + d
            v.co = Vector((CX + rr * math.cos(a), CY + rr * math.sin(a), z))


wrap(G2, D(-90), R0)
G2.flush()

# alçak kalın halka duvar (önde giriş açıklığı)
S.parapet_ring(G, W, CX, CY, 41.5, 0.0, h=2.0, t=1.4, gaps=[(D(-101), D(-79))], segs=72)
S.cushion(G, B, CX, CY, 41.5, 1.95, h=0.4, out=0.12, segs=72, a0=D(-78), a1=D(258), arc=4)

# avlu girişinden ana kapıya taş döşeme yol (taşlar arası ince derz, iki yanda bordür)
m_path = S.tmat("M_path_stone", "ground_paving", (0.69, 0.56, 0.39))
Y0, Y1 = CY - 41.5 - 2.0, CY - PLINTH_R - 0.4
nrow = 13; L_ = (Y1 - Y0) / nrow
for i in range(nrow):
    for j, xo in enumerate((-1.0, 1.0)):
        sh = 0.5 * L_ if (i % 2 and j) else 0.0
        y0 = Y0 + i * L_ + (sh if i < nrow - 1 else 0)
        y1 = min(Y1, y0 + L_)
        G.box(m_path, (CX + xo, (y0 + y1) / 2, 0.04), (1.94, y1 - y0 - 0.06, 0.08), col=True)
for sx in (-1, 1):
    G.box(B, (CX + sx * 2.15, (Y0 + Y1) / 2, 0.09), (0.3, Y1 - Y0, 0.18), col=True)
G.flush()
S.box_uv(root, scale=4.0)
S.report(root)
K.finish(root, NAME)
