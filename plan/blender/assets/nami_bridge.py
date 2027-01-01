"""NAMI — Büyük Naruto Köprüsü modülleri (DUNYA_PLANI §9: "denizi geçen büyük köprü. Taş ayaklar, çelik/ahşap üst yapı,
korkuluk; altında tekneler; ortasında yapımdan kalma iskele"; cities2.txt nami: "Kuzeyde büyük köprünün çıkışı").
Kanon: refs/villages_small/nami/Great_Naruto_Bridge.png — denizin üstünde alçak, düz, açık renkli tabliye, düzenli ayaklar;
kıyı ucunda turuncu çatılı kapı yapısı, kıyı ormanlık sırt.
Varyant 'span' (nami_bridge_span): tekrarlanan 30 m açıklık modülü (x -15..15), ortada ayak (x 0). Su 0, taban -4.
  Ayak: taban kaidesi 4×11 (-4..0,6) + 2,6×9 gövde iki ucu mahmuzlu (akıntı ±Y) + başlık kirişi; tabliye 8,0 üst, 8 m yol +
  iki yanda 0,8 kaldırım, beton dikmeli korkuluk 1,1 m. Ayak yanında yapımdan kalma ahşap iskele kulesi (ayak kaidesine
  oturur, tabliyeye kadar; içinde merdiven-iskele katları), tabliyeden taşan makara kolu, ipte sallanan harç kovası.
Varyant 'abut' (nami_bridge_abut): kıyı çıkış ayağı. x 0 = açıklık modülünün -15 ucuna bağlanan yüz. Son yarım açıklık
  (x 0..-15) kıyı kayalığındaki mesnet duvarına oturur; sırt üstünde köprü başı meydanı (8,0), yol üstünde turuncu çatılı
  kapı yapısı (iki bekçi odası + kapı çatısı), meydanın +Y kenarından alt kasabaya (1,5) inen U dönüşlü taş merdiven
  (4 kol, rıht 0,16, her dönüşte 2,4 m sahanlık, 1,1 m korkuluk).
Hareket: span — kova ve makara ipi sallanır, ayak dibinde köpük, korkuluk fenerleri; abut — kapı fenerleri sallanır, bekçi odası
  nörenleri dalgalanır, kayalık dibinde köpük.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _rural_kit as RK
import _small_kit2 as S

V = RK.variant('span')
NAME = "nami_bridge_" + V
root, P, an, cx = S.setup(NAME, 'kiyi')
S.village(P, 'nami')
ZD = 8.0
BED = -4.0
HW = 4.0 + 0.8          # yol yarı genişliği + kaldırım
cc, ccd = P['concrete'], P['concrete_dk']
stone = K.mat("M_nami_bridge_stone", (0.70, 0.68, 0.62))


def deck(tag, xa, xb, rail_gap=None):
    """Tabliye: iki kutu kiriş + plak + kaldırım bordürü + korkuluk; çarpışma yol düzlemi."""
    x0, x1 = min(xa, xb), max(xa, xb)
    for y in (-2.6, 2.6):
        RK.block(root, "%s_gird%d" % (tag, int(y)), x0, x1, y - 0.9, y + 0.9, ZD - 1.2, ZD - 0.35, ccd, col=False)
    RK.block(root, "%s_slab" % tag, x0, x1, -HW - 0.1, HW + 0.1, ZD - 0.35, ZD - 0.05, cc, col=False)
    K.box(root, "%s_road" % tag, ((x0 + x1) / 2, 0, ZD - 0.03), (x1 - x0, 8.0, 0.05), K.mat("M_nami_road", (0.58, 0.56, 0.52)))
    for s_ in (-1, 1):
        RK.block(root, "%s_walk%d" % (tag, s_), x0, x1, (4.0 if s_ > 0 else -HW), (HW if s_ > 0 else -4.0), ZD - 0.05, ZD + 0.12, cc, col=False)
        K.box(root, "%s_fascia%d" % (tag, s_), ((x0 + x1) / 2, s_ * (HW + 0.12), ZD - 0.25), (x1 - x0, 0.06, 0.45), P['white'])
        # korkuluk: beton dikmeler (her 1,5 m) + ahşap tutamak + orta lata
        n = int(round((x1 - x0) / 1.5))
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            if rail_gap and s_ == rail_gap[0] and rail_gap[1] < x < rail_gap[2]:
                continue
            K.box(root, "%s_rp%d_%d" % (tag, s_, i), (x, s_ * (HW - 0.12), ZD + 0.12 + 0.5), (0.18, 0.18, 1.0), cc)
        segs = [(x0, x1)] if not (rail_gap and rail_gap[0] == s_) else [(x0, rail_gap[1]), (rail_gap[2], x1)]
        for (a, b) in segs:
            PH.beam(root, "%s_rt%d_%d" % (tag, s_, int(a)), (a, s_ * (HW - 0.12), ZD + 1.08), (b, s_ * (HW - 0.12), ZD + 1.08), 0.14, 0.08, P['wood'])
            PH.beam(root, "%s_rm%d_%d" % (tag, s_, int(a)), (a, s_ * (HW - 0.12), ZD + 0.6), (b, s_ * (HW - 0.12), ZD + 0.6), 0.08, 0.06, P['wood'])
            PH.rail_col(root, "%s_rc%d_%d" % (tag, s_, int(a)), [Vector((a, s_ * (HW - 0.12), ZD + 0.12)), Vector((b, s_ * (HW - 0.12), ZD + 0.12))], h=1.0)
    S.colonly(root, tag + "_walkc", ((x0 + x1) / 2, 0, ZD - 0.15), (x1 - x0, 2 * HW, 0.3))


def lamp(tag, x, s_, phase=0.0):
    y = s_ * (HW - 0.12)
    K.box(root, tag + "_post", (x, y, ZD + 1.2), (0.16, 0.16, 2.2), P['wood_dk'], col=True)
    PH.beam(root, tag + "_arm", (x, y, ZD + 2.2), (x, y - s_ * 0.6, ZD + 2.2), 0.06, 0.08, P['wood_dk'])
    S.lantern(an, root, tag + "_lan", (x, y - s_ * 0.55, ZD + 2.17), P, r=0.16, h=0.4, phase=phase)


if V == 'span':
    # ------------------------------------------------------------ ayak
    RK.block(root, "pier_foot", -2.0, 2.0, -5.5, 5.5, BED, 0.6, ccd)
    bm = bmesh.new()
    pts = [(-1.3, -3.8), (0.0, -4.6), (1.3, -3.8), (1.3, 3.8), (0.0, 4.6), (-1.3, 3.8)]
    K.poly_prism(root, "pier", pts, 0.6, ZD - 1.6, stone, col=True)
    for k in range(int((ZD - 2.2) / 0.8)):          # taş sıra derzleri (yatay kabarık kuşaklar)
        z = 0.6 + 0.8 * (k + 1)
        K.poly_prism(root, "pier_c%d" % k, [(x * 1.02, y * 1.006) for x, y in pts], z - 0.03, z + 0.03, ccd)
    RK.block(root, "pier_cap", -1.7, 1.7, -5.3, 5.3, ZD - 1.6, ZD - 1.2, cc)
    for i, (x, y) in enumerate(((-2.0, -5.5), (2.0, 5.5), (0.0, -5.4), (-1.9, 3.5), (1.9, -3.5))):
        S.foam_ring(root, an, "foam%d" % i, x, y, 0.9, P, k=2, phase=i * 1.3, amp=0.05)
    K.box(root, "foot_moss", (0, 0, 0.1), (4.06, 11.06, 0.35), P['moss'])
    deck("dk", -15.0, 15.0)
    # genleşme derzi (modül uçları)
    for x in (-14.95, 14.95):
        K.box(root, "joint%d" % int(x), (x, 0, ZD - 0.01), (0.06, 8.0, 0.04), P['iron'])
    lamp("l0", -7.5, -1, 0.0); lamp("l1", 7.5, 1, 1.5)
    # ------------------------------------------------------------ yapımdan kalma iskele kulesi (ayak kaidesine oturur, +Y yanda)
    sx0, sx1, sy0, sy1 = 2.1, 4.3, 4.9, 7.1       # kaide köşesinden dışa taşan kısım kazıklarla suya
    wd, wdd = P['wood'], P['wood_dk']
    for i, (x, y) in enumerate(((sx0, sy0), (sx1, sy0), (sx0, sy1), (sx1, sy1))):
        K.box(root, "sc_leg%d" % i, (x, y, (BED + ZD - 0.4) / 2), (0.16, 0.16, ZD - 0.4 - BED), wdd, col=True)
    lv = [0.6 + 1.9 * k for k in range(4)]
    for k, z in enumerate(lv):
        for (a, b) in (((sx0, sy0), (sx1, sy0)), ((sx0, sy1), (sx1, sy1)), ((sx0, sy0), (sx0, sy1)), ((sx1, sy0), (sx1, sy1))):
            PH.beam(root, "sc_ring%d_%d_%d" % (k, int(a[0] * 10), int(a[1] * 10 + b[0])), (a[0], a[1], z), (b[0], b[1], z), 0.1, 0.12, wd)
        if k < 3:
            PH.beam(root, "sc_x%d" % k, (sx1, sy0, z), (sx1, sy1, lv[k + 1]), 0.08, 0.08, wd)
            PH.beam(root, "sc_y%d" % k, (sx0, sy1, z), (sx1, sy1, lv[k + 1]), 0.08, 0.08, wd)
        S.deck(root, "sc_pl%d" % k, sx0 + 0.05, sx1 - 0.05, sy0 + 0.05, sy1 - 0.05, z + 0.08, [wd, P['wood_lt']], along='Y', step=0.3, seed=k)
    for k in range(int((lv[-1] - 0.6) / 0.3)):      # iskele merdiveni (iç yüzde basamak çıtaları)
        K.box(root, "sc_rung%d" % k, (sx0 + 0.25, sy1 - 0.05, 0.75 + 0.3 * k), (0.45, 0.04, 0.04), wdd)
    # makara kolu: tabliye kaldırımından dışa taşan kiriş, ip + kova
    PH.beam(root, "crane", (3.2, HW - 0.3, ZD + 1.4), (3.2, 7.4, ZD + 1.4), 0.14, 0.16, wdd)
    K.box(root, "crane_post", (3.2, HW - 0.3, ZD + 0.75), (0.16, 0.16, 1.3), wdd, col=True)
    PH.beam(root, "crane_brace", (3.2, HW - 0.3, ZD + 0.2), (3.2, 5.8, ZD + 1.35), 0.1, 0.1, wdd)
    K.cyl(root, "pulley", (3.2, 7.2, ZD + 1.25), 0.16, 0.08, P['iron'], segs=10, axis='X')
    top = Vector((3.2, 7.2, ZD + 1.1))
    rope = PH.pipe(root, "rope", top, top - Vector((0, 0, 3.4)), 0.015, P['rope'], segs=4)
    bucket = A.lathe(root, "bucket", [(0.16, 0.0), (0.2, 0.32), (0.21, 0.34), (0.0, 0.05)], P['wood_dk'], segs=10, center=tuple(top - Vector((0, 0, 3.75))))
    an.sway("bucket", tuple(top), [rope, bucket], amp=(5.0, 4.0), k=(1, 1), phase=(0.0, 1.2), length=3.4)
    RK.water_plane(cx, -40, 40, -30, 30, z=0.0, bed=BED)
    RK.figure(cx, "fig_deck", 2.0, -1.0, ZD)
    RK.figure(cx, "fig_sc", sx0 + 1.0, sy0 + 1.0, lv[-1] + 0.08)
    RK.finish(root, NAME, an, view=(30, 14), zoom=0.85, details=(
        ("detail_pier", (12.0, 14.0, 3.0), (1.0, 4.0, 3.0), 30),
        ("detail_deck", (-10.0, -2.5, ZD + 2.0), (6.0, 1.0, ZD + 0.6), 30),
    ))
else:
    # ------------------------------------------------------------ son yarım açıklık + kıyı mesnedi
    XA = -15.0
    deck("dk", 0.0, XA, rail_gap=None)
    for x in (-0.05,):
        K.box(root, "joint0", (x, 0, ZD - 0.01), (0.06, 8.0, 0.04), P['iron'])
    lamp("l0", -7.5, -1, 0.0); lamp("l1", -7.5, 1, 1.2)
    # mesnet duvarı (kayaya oturur) + kıyı sırtı (köprü başı meydanı 8,0)
    RK.block(root, "abut", XA - 3.0, XA, -6.0, 6.0, BED, ZD - 0.35, stone)
    S.coursed(root, "abut_f", (XA, -6.0), (XA, 6.0), 0.0, ZD - 0.35, stone, ccd, out=(1, 0), bw=1.6, bh=0.7, seed=3)
    PX0, PX1, PY0, PY1 = -40.0, XA - 3.0, -9.0, 8.0
    S.strata_cliff(root, "bluff", PX0 - 6.0, PX1, PY0 - 3.0, PY1, BED, ZD - 0.3,
                   [P['stone'], ccd, stone, P['stone']], seed=5, jag=(True, True, True, False), out=2.6, fallen=8)
    for i, (x, y) in enumerate(((XA - 2.0, -9.5), (XA - 4.0, -12.0), (XA - 0.8, 4.5))):
        S.foam_ring(root, an, "foam%d" % i, x, y, 1.4, P, k=2, phase=i * 1.4, amp=0.05)
    # meydan döşemesi (taş plaka) + çarpışma
    rnd = random.Random(2)
    for i in range(int((PX1 - PX0) / 2.0)):
        for j in range(int((PY1 - PY0) / 2.0)):
            K.box(root, "pv%d_%d" % (i, j), (PX0 + 1.0 + i * 2.0, PY0 + 1.0 + j * 2.0, ZD - 0.04), (1.96, 1.96, 0.08), cc if rnd.random() > 0.3 else ccd)
    RK.block(root, "plaza_base", PX0, PX1, PY0, PY1, ZD - 2.0, ZD - 0.08, ccd, col=False)
    S.colonly(root, "plaza_walk", ((PX0 + PX1) / 2, (PY0 + PY1) / 2, ZD - 0.15), (PX1 - PX0, PY1 - PY0, 0.3))
    # ------------------------------------------------------------ kapı yapısı (turuncu çatı): iki bekçi odası + yol üstü çatı
    GX0, GX1 = -27.0, -21.0
    orange = K.mat("M_nami_gate_roof", (0.86, 0.48, 0.22)); orange_r = K.mat("M_nami_gate_roof_rib", (0.70, 0.36, 0.16))
    PG = dict(P); PG['roof'] = orange; PG['roof_rib'] = orange_r
    for s_ in (-1, 1):
        y0, y1 = (4.2, 7.4) if s_ > 0 else (-7.4, -4.2)
        RK.wall(root, "gh_n%d" % s_, GX0, GX1, (y0 if s_ < 0 else y0), (y0 + 0.2 if s_ < 0 else y0 + 0.2), ZD, ZD + 3.0, P['white'],
                holes=[((GX0 + GX1) / 2 - 0.5, (GX0 + GX1) / 2 + 0.5, ZD, ZD + 2.1)] if s_ > 0 else [((GX0 + GX1) / 2 - 0.5, (GX0 + GX1) / 2 + 0.5, ZD, ZD + 2.1)])
        RK.wall(root, "gh_f%d" % s_, GX0, GX1, y1 - 0.2, y1, ZD, ZD + 3.0, P['white'])
        RK.wall(root, "gh_l%d" % s_, GX0, GX0 + 0.2, y0, y1, ZD, ZD + 3.0, P['white'], holes=[((y0 + y1) / 2 - 0.5, (y0 + y1) / 2 + 0.5, ZD + 1.0, ZD + 2.0)])
        RK.wall(root, "gh_r%d" % s_, GX1 - 0.2, GX1, y0, y1, ZD, ZD + 3.0, P['white'], holes=[((y0 + y1) / 2 - 0.5, (y0 + y1) / 2 + 0.5, ZD + 1.0, ZD + 2.0)])
        for x in (GX0, GX1):
            S.window(root, "gh_w%d_%d" % (s_, int(x)), (x, (y0 + y1) / 2, ZD + 1.5), 1.0, 1.0, '-X' if x == GX0 else '+X', P, bars=2)
        for i, (x, y) in enumerate(((GX0, y0), (GX1, y0), (GX0, y1), (GX1, y1))):
            K.box(root, "gh_c%d_%d" % (s_, i), (x, y, ZD + 1.5), (0.26, 0.26, 3.0), P['wood_dk'])
        RK.roof(root, "gh_roof%d" % s_, GX0, GX1, y0, y1, ZD + 3.0, PG, axis='X', pitch=28, ov=0.45, kind='tile')
        ydoor = y0 if s_ > 0 else y0 + 0.2
        S.door(root, "gh_d%d" % s_, ((GX0 + GX1) / 2, ydoor if s_ > 0 else y0 + 0.2, ZD), 0.95, 2.05, '-Y' if s_ > 0 else '+Y', P, leaf_m=P['wood_lt'])
        ny = (y0 - 0.12) if s_ > 0 else (y0 + 0.32)
        nr = A.cloth(root, "gh_noren%d" % s_, 1.1, 0.55, 5, 3, [K.mat("M_nami_noren", (0.24, 0.34, 0.56), rough=0.95)], origin=((GX0 + GX1) / 2, ny, ZD + 2.3), thick=0.008)
        an.sheet("gh_noren%d" % s_, nr, ((GX0 + GX1) / 2 - 0.55, ny, ZD + 2.3), ((GX0 + GX1) / 2 + 0.55, ny, ZD + 2.3), 0.55, cols=3, nseg=2, amp=9.0, k=1, lag=0.6, col_lag=0.6 + s_)
    # yol üstü kapı: 4 direk + iki kiriş + beşik turuncu çatı (net yükseklik 4,4)
    for i, (x, y) in enumerate(((GX0 + 0.6, -4.1), (GX1 - 0.6, -4.1), (GX0 + 0.6, 4.1), (GX1 - 0.6, 4.1))):
        K.box(root, "gate_post%d" % i, (x, y, ZD + 2.3), (0.34, 0.34, 4.6), P['wood_dk'], col=True)
    for x in (GX0 + 0.6, GX1 - 0.6):
        PH.beam(root, "gate_beam%d" % int(x), (x, -4.5, ZD + 4.45), (x, 4.5, ZD + 4.45), 0.3, 0.4, P['wood_dk'])
    RK.roof(root, "gate_roof", GX0, GX1, -4.4, 4.4, ZD + 4.65, PG, axis='X', pitch=26, ov=0.7, kind='tile')
    K.box(root, "gate_sign", (GX1 - 0.4, 0, ZD + 3.9), (0.08, 2.6, 0.7), P['wood_lt'])
    K.box(root, "gate_sign_fr", (GX1 - 0.37, 0, ZD + 3.9), (0.05, 2.8, 0.85), P['wood_dk'])
    for i, y in enumerate((-2.0, 2.0)):
        S.lantern(an, root, "gate_lan%d" % i, (GX1 - 0.6, y, ZD + 4.2), P, r=0.2, h=0.5, phase=i * 1.4)
    # ------------------------------------------------------------ alt kasabaya U dönüşlü merdiven (+Y kenar, 8,0 -> 1,5)
    LZ = 1.5
    w = 2.4
    yB = PY1 + w + 0.15 + w / 2      # dış şerit ekseni
    s = RK.stairs(root, "down", (-38.0, yB), -90, w, LZ, ZD, P, kind='stone', rails=(False, True), fill=LZ, turn='U', max_n=11, gap=0.15)
    ex, ey, ez = s['end']
    # merdiven ağzı: meydan korkuluğunda boşluk (çıkış noktası)
    gap_x0, gap_x1 = ex - 0.2, ex + 2.6
    pts = [(PX0 + 0.1, PY1 - 0.1, ZD), (gap_x0, PY1 - 0.1, ZD)]
    RK.rail(root, "pl_rl_a", pts, P, m=P['wood_dk'])
    RK.rail(root, "pl_rl_b", [(gap_x1, PY1 - 0.1, ZD), (PX1 - 0.1, PY1 - 0.1, ZD)], P, m=P['wood_dk'])
    RK.rail(root, "pl_rl_c", [(PX0 + 0.1, PY0 + 0.1, ZD), (PX1 - 0.1, PY0 + 0.1, ZD)], P, m=P['wood_dk'])
    S.deck(root, "stair_head", ex - 0.2, ex + 2.6, PY1 - 0.1, ey - w / 2, ZD, [cc], along='X', step=0.6, seed=3) if ey - w / 2 > PY1 else None
    K.box(cx, "town", (-20, 40, (BED + LZ) / 2), (120, 60, LZ - BED), K.mat("_ctx_town", (0.60, 0.62, 0.50)))
    RK.water_plane(cx, -60, 40, -40, 60, z=0.0, bed=BED)
    RK.figure(cx, "fig_deck", -6.0, -1.0, ZD)
    RK.figure(cx, "fig_gate", -24.0, 1.0, ZD)
    RK.figure(cx, "fig_low", -37.0, yB + 1.5, LZ)
    RK.finish(root, NAME, an, view=(25, 16), zoom=0.85, details=(
        ("detail_gate", (-10.0, -12.0, ZD + 4.0), (-24.0, 0.0, ZD + 2.5), 30),
        ("detail_stair", (-30.0, 26.0, 7.0), (-36.0, 11.0, 4.5), 32),
    ))
