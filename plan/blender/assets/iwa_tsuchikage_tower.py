"""Tsuchikage kulesi (Iwagakure merkezi): köyün en büyük kaya kütlesinin düz tepesine oturan, arkadaki kaya zirvesine
yapışık kat kat taş bina. Kaynak oranları (refs/iwa/Iwagakure_no_Sato.png piksel ölçüsü, ana tambur çapı 205 px = 24 m):
- ana tambur Ø24 m, ~26 m (220 px), tuğla sıralı, ara bantlar, küçük koyu pencere sıraları;
- üstte dışa taşan silme + korkuluklu balkon halkası (Iwa_Infinite_Tsukuyomi.png), üst tambur Ø21 m / 3,5 m;
- taşan başlık halkası, üstte 5 basamak bantlı koni çatı: yükseklik / çap = 90/205 = 0,44 -> 10,5 m; tepe topuzu;
- konide kırmızı halkalı yuvarlak madalyon içinde 土 (3B kabartma), madalyon çapı ~30 px -> 3,6 m;
- yanlarda daha küçük silindir kuleler: sağda yapışık turuncu başlıklı (Ø ~75 px = 8,8 m), solda mor başlıklı, önde
  mavi-gri başlıklı; sol önde dikdörtgen pencereli blok kule.
Hareket: balkondan sarkan iki kırmızı Iwa sancağı + kapı fenerleri. Çarpışma: kaya kendi şekli, kule gövdeleri ve balkon
katı. Orijin = kaya kütlesi tabanı merkezi; kule ön kapısı −Y."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix
import bpy
import asset_kit as K
import _iwa_kit as I
import _kiri_kit as KK
import _kumo_kit as U
import _prop_anim as A

NAME = "iwa_tsuchikage_tower"
root, G = I.setup(NAME)
p = I.pal()
Z0 = 28.0
# kaya kütlesi + arkasındaki zirve (kule arkası zirveye yaslanır)
base, bc, _ = I.spire(root, "base_rock", Z0, 36.0, 27.0, 71, p, segs=40, layer=(2.2, 4.2), bottom=-4.0, top_flat=1.0,
                      cracks=12, expo=1.6, flat_frac=0.9)
peak, _, _ = I.spire(root, "peak_rock", 78.0, 22.0, 3.5, 72, p, segs=14, layer=(1.1, 5.2), bottom=-4.0, lean=(-4.0, 6.0),
                     cracks=6, expo=1.05, ledge=(0.86, 0.96), shift=1.0, nk=1.35, apex_off=(1.2, -0.8), apex_k=1.7)
peak.location = (6.0, 30.0, 0.0)
print("BASE_TOP", tuple(round(c, 2) for c in bc))
cx, cy = bc.x, bc.y - 4.0
# zeminden platoya kayaya oyulmuş merdiven yolu (12 rıht + 2,4 m sahanlık kolları, ön yüzde saat yönünde sarmal)
cst, cst_end = I.cliff_stair(G, root, p, base, (bc.x, bc.y), Z0, a0=0.35, sense=-1)
I.carve([base], cst)
# plato döşemesi (kule çevresi yürüme)
G.lathe(p["pave"], cx, cy, [(0, Z0), (24.0, Z0), (24.0, Z0 + 0.1), (0, Z0 + 0.1)], 40, col=True)

# --- ana tambur
R = 12.0
G.lathe(p["brick"], cx, cy, [(0, Z0), (R, Z0), (R, Z0 + 26.0), (0, Z0 + 26.0)], 48, col=True)
for zb in (Z0 + 0.6, Z0 + 9.0, Z0 + 17.5):
    G.lathe(p["carve_dk"], cx, cy, [(R - 0.1, zb - 0.25), (R + 0.25, zb - 0.25), (R + 0.25, zb + 0.25), (R - 0.1, zb + 0.25)], 48)
door_a = -math.pi / 2
skipd = lambda a: abs(((a - door_a + math.pi) % (2 * math.pi)) - math.pi) < 0.22
KK.slit_windows(root, "win_main", cx, cy, R, [Z0 + 5.0, Z0 + 12.5, Z0 + 14.5, Z0 + 21.5], 14, 1.1, 1.3, p, a0=0.1, skip=skipd)
# kapı: kemerli büyük kapı (tambur önünde çerçeve çıkıntısı)
dx, dy = cx, cy - R
M = I.frame_x(dx, dy - 0.4, Z0 + 0.1)
import _suna_kit as S
S.arch_wall(G, p["carve"], M, -2.6, 2.6, 0.0, 6.2, 3.2, 3.2, -0.2, 0.9, col=True)    # kemerli açıklıklı kapı çıkıntısı
I.door(G, p, dx, dy - 0.4 + 0.2, Z0 + 0.1, w=3.2, h=4.8)
I.arch_mold(G, p["carve_dk"], dx, dy - 1.3, Z0 + 0.1, 3.3, 4.9, r=0.16)
G.box(p["carve_dk"], (dx, dy - 1.6, Z0 + 0.1), (5.6, 2.6, 0.24), col=True)

# --- balkon halkası (taşan silme + döşeme + korkuluk), üst tambur, başlık halkası
ZB = Z0 + 26.0
G.lathe(p["carve_dk"], cx, cy, [(R - 0.5, ZB - 1.2), (R + 0.3, ZB - 1.2), (R + 1.7, ZB - 0.3), (R + 1.7, ZB), (R - 0.5, ZB)], 48, col=True)
G.lathe(p["pave"], cx, cy, [(R - 0.5, ZB), (R + 1.6, ZB), (R + 1.6, ZB + 0.08), (R - 0.5, ZB + 0.08)], 48, col=True)
U.rail_arc(G, p["carve"], cx, cy, R + 1.45, ZB, 0, 2 * math.pi, h=1.1, step=1.6, r_top=0.09, r_post=0.08, mids=(0.15, 0.55))
U.col_arc(root, "balc_col", cx, cy, R + 1.45, ZB, 0, 2 * math.pi, h=1.1)
R2 = 10.5
G.lathe(p["brick"], cx, cy, [(0, ZB), (R2, ZB), (R2, ZB + 3.6), (0, ZB + 3.6)], 48, col=True)
KK.slit_windows(root, "win_up", cx, cy, R2, [ZB + 1.8], 16, 0.9, 1.1, p, a0=0.2)
ZC = ZB + 3.6
G.lathe(p["carve_dk"], cx, cy, [(R2 - 0.3, ZC), (R2 + 1.1, ZC), (R2 + 1.2, ZC + 0.35), (R2 + 0.9, ZC + 0.6), (R2 - 0.3, ZC + 0.6)], 48, col=True)
# --- konik çatı: 5 basamaklı bant (her bant altta küçük çıkıntı)
HC = 10.5; RC = 11.0; Zr = ZC + 0.6
prof = [(0, Zr), (RC, Zr)]
nb = 5
for k in range(nb):
    t0 = k / nb; t1 = (k + 1) / nb
    r0 = RC * (1 - t0); r1 = RC * (1 - t1)
    prof += [(r0 + 0.25, Zr + HC * t0 + 0.12), (r0 + 0.25, Zr + HC * t0 + 0.32), (r1 + 0.08, Zr + HC * t1)]
prof.append((0, Zr + HC))
G.lathe(p["carve"], cx, cy, prof, 48, col=True)
G.sphere(p["carve_dk"], (cx, cy, Zr + HC + 0.5), 0.8, segs=12, rings=8)
G.cyl(p["iron"], (cx, cy, Zr + HC + 2.0), 0.12, 2.2, segs=8, r2=0.02)
# 土 madalyon: konik yüzeye eğik oturur (ön, −Y)
t = 0.42
rm = RC * (1 - t) + 0.25
zc_ = Zr + HC * t + 0.25
tilt = -math.atan2(RC, HC)
c = Vector((cx, cy - rm, zc_))
Mm = Matrix.Translation(c) @ Matrix.Rotation(tilt, 4, 'X')
def disc(m, r, y0, y1, segs=32, r_in=0.0, col=False):
    bm = G._bm(m, col)
    rings = []
    for yy in (y0, y1):
        rings.append([bm.verts.new(Mm @ Vector((r * math.cos(2 * math.pi * s / segs), yy, r * math.sin(2 * math.pi * s / segs)))) for s in range(segs)])
        if r_in > 0:
            rings.append([bm.verts.new(Mm @ Vector((r_in * math.cos(2 * math.pi * s / segs), yy, r_in * math.sin(2 * math.pi * s / segs)))) for s in range(segs)])
    if r_in > 0:
        o0, i0, o1, i1 = rings
        for s in range(segs):
            q = (s + 1) % segs
            bm.faces.new((o0[s], o0[q], o1[q], o1[s])); bm.faces.new((i0[q], i0[s], i1[s], i1[q]))
            bm.faces.new((o0[q], o0[s], i0[s], i0[q])); bm.faces.new((o1[s], o1[q], i1[q], i1[s]))
    else:
        a, b = rings
        bm.faces.new(a[::-1]); bm.faces.new(b)
        for s in range(segs):
            q = (s + 1) % segs
            bm.faces.new((a[s], a[q], b[q], b[s]))
disc(p["medal_in"], 1.55, 0.3, -0.25)
disc(p["medal"], 1.85, 0.3, -0.4, r_in=1.5)
kj = U.kanji(root, "kanji_tsuchi", "土", (0, 0, 0), 2.2, 0.16, p["medal"])
kj.data.transform(Matrix.Translation((0, -0.32, 0.12)))
kj.data.transform(Mm)

# --- yan kuleler (kaynak: sağ yapışık turuncu, sol mor, ön mavi-gri; sol ön dikdörtgen blok)
def side_tower(nm, x, y, r, h, capm, caph, rows):
    G.lathe(p["brick"], x, y, [(0, Z0), (r, Z0), (r, Z0 + h), (0, Z0 + h)], 28, col=True)
    for zb in (Z0 + h * 0.5, Z0 + h - 0.3):
        G.lathe(p["carve_dk"], x, y, [(r - 0.1, zb - 0.2), (r + 0.2, zb - 0.2), (r + 0.2, zb + 0.2), (r - 0.1, zb + 0.2)], 28)
    KK.slit_windows(root, "win_" + nm, x, y, r, [Z0 + z for z in rows], 6, 0.7, 1.0, p, a0=0.3)
    I.cap(G, capm, x, y, Z0 + h, r, caph, rings=3, finial=True, pal_=p)
side_tower("r", cx + 13.0, cy + 1.0, 4.4, 21.0, p["cap_orange"], 2.6, [4.0, 9.0, 15.0, 18.5])
side_tower("l", cx - 12.6, cy + 2.0, 4.6, 18.0, p["cap_purple"], 3.8, [4.0, 9.5, 14.5])
side_tower("f", cx + 5.5, cy - 14.0, 4.0, 13.0, p["cap_blue"], 3.2, [3.5, 9.0])
# blok kule
bx, by = cx - 9.5, cy - 11.0
G.box(p["brick"], (bx, by, Z0 + 8.0), (7.0, 6.0, 16.0), col=True)
G.box(p["carve_dk"], (bx, by, Z0 + 16.2), (7.6, 6.6, 0.5), col=True)
I.cap(G, p["cap_purple"], bx, by, Z0 + 16.4, 2.6, 2.4, rings=2, finial=True, pal_=p)
for zz in (Z0 + 4, Z0 + 8, Z0 + 12):
    for u in (-2.0, 0.0, 2.0):
        G.box(p["glass"], (bx + u, by - 3.02, zz), (0.8, 0.1, 1.0))
        G.box(p["stone_dk"], (bx + u, by - 3.08, zz - 0.56), (1.0, 0.14, 0.08))
G.flush()

an = KK.Anim(root, NAME)
# balkondan sarkan iki kırmızı sancak (korkuluk başlığına bağlı)
for i, a in enumerate((-math.pi / 2 - 0.28, -math.pi / 2 + 0.28)):
    rr = R + 1.62
    top = Vector((cx + rr * math.cos(a), cy + rr * math.sin(a), ZB + 1.05))
    o = A.cloth(root, "banner%d" % i, 1.6, 6.5, 6, 16, [p["iwa_red"], p["ochre"]],
                mat_fn=lambda u, v: 1 if (v < 0.04 or v > 0.95 or abs(u - 0.5) > 0.44) else 0, origin=(0, 0, 0), thick=0.01)
    o.data.transform(Matrix.Rotation(a + math.pi / 2, 4, 'Z'))
    o.data.transform(Matrix.Translation(top))
    tng = Vector((-math.sin(a), math.cos(a), 0))
    an.sheet("banner%d" % i, o, top - tng * 0.8, top + tng * 0.8, 6.5, cols=2, nseg=5, amp=4.0, k=1, lag=0.5, side=0.3)
for s in (-1, 1):
    I.wall_lantern(an, root, p, "dl%d" % (s > 0), (dx + s * 2.7, dy - 1.32, Z0 + 4.2), (0, -1, 0), phase=1.3 * (s > 0))
an.build()
I.finish(root, NAME, an, view=(20, 12), zoom=0.8)
import _suna_kit as S2
S2.extra_shot(NAME, "stair", (cx + 70, cy - 55, 30), (cx + 8, cy - 22, 12), lens=35)
S2.extra_shot(NAME, "front", (cx + 10, cy - 62, Z0 + 26), (cx, cy, Z0 + 26), lens=40)
