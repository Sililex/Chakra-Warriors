"""YU simge yapısı: KAYNAK -> HAMAM -> AYAK HAVUZU MERDİVENİ — cities2: "1'den 4'e kadar kaynak → hamam → ayak havuzu
merdiveni; su yan kanalda basamak basamak iner, merdiven yüzeyi kuru." Kaynak: refs/villages_small/yu (Yugakure: kırmızı
korkuluklar, taş merdiven, yeşil çatılar; Mori_No_Yu: kaplıca cephesi). Buhar kartı YOK (kural).
Düzen (yamaç +Y yönünde yükselir):
  * Üst sekide (+2,88) kaynak: kaya yarığından çıkan su küçük kaynak gözüne dolar; shimenawa ipi + shide (kutsal kaynak).
  * Kaynak gözünden taşan su, sağdaki taş kanalda 6 rıhtlık merdivenin yanından basamak basamak iner, orta sekideki
    (+1,92) açık hamam havuzuna (rotenburo, kaya kenarlı) bambu oluktan dökülür.
  * Hamam havuzunun güney taşma ağzından su yine sağ kanalda 12 rıhtlık ana merdiven boyunca iner, zemindeki uzun AYAK
    HAVUZU teknesine (ashiyu) dolar; tekne sonundaki gidere akar. Merdiven basamakları kuru, su yalnız kanalda.
  * Hamam çevresinde bambu çit (perde), yeşil çatılı soyunma kulübesi; ayak havuzunun üstünde yeşil çatılı gölgelik,
    iki yanda taş oturak. Sekilerin kenarında 1,1 m kırmızı (vermilyon) korkuluk.
Hareket: kanal ve havuz suları akar / dalgalanır, shide ve noren, fenerler.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _rural_kit as RK
import _small_kit as S

NAME = "yu_bath_stair"
K.reset()
root = K.root(NAME)
P = S.pal('yu')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)


def water_plane(name, x0, x1, y0, y1, z, nx=6, ny=4, amp=0.012):
    bm = bmesh.new()
    vs = [[bm.verts.new((x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, z)) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
    o = K.mesh_obj(root, name, bm, P['hotw'])
    RK.ripple(an, "rp_" + name, o, x0, x1, y0, y1, z, nx=3, ny=2, amp=amp, k=1)
    return o


SW = 2.0                        # merdiven genişliği
CHX = SW / 2 + 0.55             # kanal ekseni (merdivenin sağı)
Z1, Z2 = 1.92, 2.88
YA0 = 4.0                       # ana merdiven başlangıcı
YA1 = YA0 + 12 * 0.34           # 8.08
YM1 = YA1 + 7.0                 # orta seki sonu 15.08
YB1 = YM1 + 6 * 0.34            # 17.12
YT1 = YB1 + 5.0                 # üst seki sonu
XL, XR = -7.0, 4.0
# ---------------------------------------------------------------- sekiler (taş istinat + dolgu)
RK.block(root, "terr_m", XL, XR, YA1, YT1, 0.0, Z1, P['stone_dk'])
RK.block(root, "terr_t", XL, XR, YB1, YT1, Z1, Z2, P['stone_dk'])
RK.stone_face(root, "sf_m_l", (XL, YA1), (-SW / 2 - 0.3, YA1), 0.0, Z1, P['stone'], out=(0, -1), seed=2)
RK.stone_face(root, "sf_m_r", (CHX + 0.5, YA1), (XR, YA1), 0.0, Z1, P['stone'], out=(0, -1), seed=3)
RK.stone_face(root, "sf_t_l", (XL, YB1), (-SW / 2 - 0.3, YB1), Z1, Z2, P['stone'], out=(0, -1), seed=4)
RK.stone_face(root, "sf_t_r", (CHX + 0.5, YB1), (XR, YB1), Z1, Z2, P['stone'], out=(0, -1), seed=5)
S.walk_col(root, "terr_m", XL, XR, YA1, YB1, Z1 + 0.0)
S.walk_col(root, "terr_t", XL, XR, YB1, YT1, Z2)
# ---------------------------------------------------------------- merdivenler (kuru) + yan duvarlar
st_a = RK.stairs(root, "st_a", (0.0, YA0), 0, SW, 0.0, Z1, P, kind='stone', rails=(False, False), fill=0.0)
st_b = RK.stairs(root, "st_b", (0.0, YM1), 0, SW, Z1, Z2, P, kind='stone', rails=(False, False), fill=Z1)
print("ST", st_a['end'], st_b['end'])
for nm, ya, yb, za, zb in (("a", YA0, YA1, 0.0, Z1), ("b", YM1, YB1, Z1, Z2)):
    for s, xx in ((-1, -SW / 2 - 0.15), (1, CHX + 0.4)):
        K.side_prism(root, "sw_%s%d" % (nm, s), [(ya, za), (yb, za), (yb, zb + 0.3), (ya, za + 0.3)], xx - 0.15, xx + 0.15, P['stone'], col=True)
    # vermilyon korkuluk: merdivenin sol yanı ve kanal duvarı üstü (eğimli)
    RK.rail(root, "rl_%s_l" % nm, [(-SW / 2 - 0.15, ya, za + 0.3), (-SW / 2 - 0.15, yb, zb + 0.3)], P, h=0.85, m=P['vermil'])
    RK.rail(root, "rl_%s_r" % nm, [(CHX + 0.4, ya, za + 0.3), (CHX + 0.4, yb, zb + 0.3)], P, h=0.85, m=P['vermil'])
# seki kenar korkulukları (merdiven ağzı açık)
for z, y in ((Z1, YA1 + 0.15), (Z2, YB1 + 0.15)):
    RK.rail(root, "edge_l%d" % int(z * 10), [(XL + 0.15, y, z), (-SW / 2 - 0.3, y, z)], P, h=1.1, m=P['vermil'])
    RK.rail(root, "edge_r%d" % int(z * 10), [(CHX + 0.6, y, z), (XR - 0.15, y, z)], P, h=1.1, m=P['vermil'])
# ---------------------------------------------------------------- üst seki: kaynak
SPX, SPY = 2.0, YT1 - 2.0
for i, (dx, dy, r) in enumerate(((-0.6, 1.2, 1.1), (0.9, 1.0, 0.9), (1.7, -0.2, 0.7), (-1.6, 0.4, 0.8), (0.2, 1.9, 1.0))):
    RK.rock(root, "src_rock%d" % i, (SPX + dx, SPY + dy, Z2 + r * 0.45), r, P['stone_dk'], seed=11 + i)
RK.block(root, "spring_rim", SPX - 1.2, SPX + 1.2, SPY - 1.0, SPY + 0.6, Z2, Z2 + 0.25, P['stone'])
water_plane("spring_w", SPX - 1.0, SPX + 1.0, SPY - 0.8, SPY + 0.4, Z2 + 0.2, amp=0.02)
S.shide_rope(an, root, "shime", (SPX - 1.6, SPY + 0.9, Z2 + 1.6), (SPX + 1.6, SPY + 0.9, Z2 + 1.6), 0.25, P, n_shide=4)
for s in (-1, 1):
    K.cyl(root, "shime_post%d" % s, (SPX + s * 1.6, SPY + 0.9, Z2 + 0.85), 0.09, 1.7, P['cedar'], segs=8, col=True)
# kaynak taşması -> sağ kanal (üst seki kenarı boyunca, merdiven B yanında iner)
S.channel(root, "ch_t", [(SPX - 0.2, SPY - 1.0, Z2 + 0.02), (CHX, SPY - 1.0, Z2 + 0.0), (CHX, YB1, Z2 - 0.02)], P, w=0.3, d=0.18)
S.channel(root, "ch_b", [(CHX, YB1, Z2 - 0.02), (CHX, YM1, Z1 + 0.04)], P, w=0.3, d=0.18)
# ---------------------------------------------------------------- orta seki: hamam (rotenburo)
PX0, PX1, PY0, PY1 = -5.6, -0.4, YA1 + 1.6, YM1 - 1.4
RK.block(root, "bath_bed", PX0, PX1, PY0, PY1, Z1 - 0.65, Z1 - 0.6, P['stone_dk'])
for nm, a0, a1, b0, b1 in (("s", PX0 - 0.4, PX1 + 0.4, PY0 - 0.4, PY0), ("n", PX0 - 0.4, PX1 + 0.4, PY1, PY1 + 0.4),
                           ("w", PX0 - 0.4, PX0, PY0, PY1), ("e", PX1, PX1 + 0.4, PY0, PY1)):
    RK.block(root, "bath_rim_" + nm, a0, a1, b0, b1, Z1 - 0.6, Z1 + 0.2, P['stone'])
random.seed(7)
k = 0
for side in ("n", "s", "w", "e"):
    n = 10 if side in ("n", "s") else 6
    for i in range(n):
        t = (i + 0.5) / n
        if side == "s" and PX1 - 1.0 < PX0 + (PX1 - PX0) * t:
            continue                       # taşma ağzı açık
        if side == "e" and t > 0.6:
            continue                       # bambu oluğun düştüğü yer
        x = {"n": PX0 + (PX1 - PX0) * t, "s": PX0 + (PX1 - PX0) * t, "w": PX0 - 0.15, "e": PX1 + 0.15}[side]
        y = {"n": PY1 + 0.2, "s": PY0 - 0.2, "w": PY0 + (PY1 - PY0) * t, "e": PY0 + (PY1 - PY0) * t}[side]
        RK.rock(root, "bath_rk%d" % k, (x, y, Z1 + 0.2), 0.3 + random.random() * 0.22, P['stone_dk'] if k % 3 else P['stone'], seed=30 + k, flat=0.5)
        k += 1
water_plane("bath_w", PX0, PX1, PY0, PY1, Z1 + 0.08, nx=8, ny=5, amp=0.015)
# bambu oluktan hamama dökülen su (kanaldan alınır: kanal yan ağzı)
SPOUT = Vector((PX1 + 0.1, YM1 - 1.0, Z1 + 0.55))
PH.pipe(root, "bamboo_sp", (CHX - 0.15, YM1 - 1.0, Z1 + 0.62), tuple(SPOUT), 0.07, P['wood_lt'], segs=8)
K.box(root, "sp_post", (0.4, YM1 - 1.0, Z1 + 0.3), (0.1, 0.1, 0.6), P['cedar'])
S.channel(root, "ch_m", [(CHX, YM1, Z1 + 0.04), (CHX, YM1 - 1.0, Z1 + 0.02)], P, w=0.3, d=0.18)
# hamam taşma ağzı (güney) -> sağ kanal -> merdiven A boyunca aşağı
S.channel(root, "ch_ov", [(PX1 - 0.6, PY0 - 0.2, Z1 + 0.02), (CHX, PY0 - 0.2, Z1 + 0.0), (CHX, YA1, Z1 - 0.02)], P, w=0.3, d=0.18)
S.channel(root, "ch_a", [(CHX, YA1, Z1 - 0.02), (CHX, YA0, 0.04)], P, w=0.3, d=0.18)
# bambu çit (hamam batı + kuzey) + soyunma kulübesi
for i in range(30):
    y = PY0 - 0.6 + i * ((PY1 - PY0 + 1.0) / 29)
    K.cyl(root, "fence_w%d" % i, (XL + 0.35, y, Z1 + 0.9), 0.05, 1.8, P['wood_lt'], segs=6)
PH.beam(root, "fence_w_rail", (XL + 0.4, PY0 - 0.6, Z1 + 1.5), (XL + 0.4, PY1 + 0.4, Z1 + 1.5), 0.06, 0.06, P['cedar'])
RK.colonly_box(root, "fence_w_col", (XL + 0.35, (PY0 + PY1) / 2, Z1 + 0.9), (0.15, PY1 - PY0 + 1.0, 1.8))
HX0, HX1, HY0, HY1 = XL + 0.6, XL + 3.6, YB1 + 0.5, YT1 - 0.5
RK.wall(root, "hut_f", HX0, HX1, HY0, HY0 + 0.15, Z2, Z2 + 2.4, P['cedar'], holes=[(HX0 + 1.0, HX0 + 2.0, Z2, Z2 + 2.0)])
RK.block(root, "hut_b", HX0, HX1, HY1 - 0.15, HY1, Z2, Z2 + 2.4, P['cedar'])
RK.block(root, "hut_l", HX0, HX0 + 0.15, HY0, HY1, Z2, Z2 + 2.4, P['cedar'])
RK.block(root, "hut_r", HX1 - 0.15, HX1, HY0, HY1, Z2, Z2 + 2.4, P['cedar'])
RK.roof(root, "hut_roof", HX0, HX1, HY0, HY1, Z2 + 2.4, P, axis='X', pitch=28, ov=0.5)
for o in root.children:
    if o.name.startswith("hut_roof") and o.type == 'MESH' and o.active_material is not None and "roof" in o.active_material.name.lower():
        o.active_material = P['green_roof']
rise = (HY1 - HY0) / 2 * math.tan(math.radians(28))
for xx in (HX0, HX1):
    RK.gable_wall(root, "hut_gab%d" % int(xx * 10), HY0, HY1, xx, Z2 + 2.4, rise, P['plaster'], t=0.15, axis='Y')
nor = A.cloth(root, "hut_noren", 1.0, 0.8, 4, 2, [P['curtain']], origin=(HX0 + 1.5, HY0 - 0.04, Z2 + 1.98), thick=0.006)
an.sheet("hnor", nor, (HX0 + 1.0, HY0 - 0.04, Z2 + 1.98), (HX0 + 2.0, HY0 - 0.04, Z2 + 1.98), 0.8, cols=2, nseg=2, amp=7.0, k=1, lag=0.5)
# ---------------------------------------------------------------- zemin: ayak havuzu (ashiyu) + gölgelik
FX0, FX1, FY0, FY1 = -4.5, CHX + 0.3, 0.6, 2.2
RK.block(root, "ashi_bed", FX0, FX1, FY0, FY1, -0.35, -0.3, P['stone_dk'])
for nm, a0, a1, b0, b1 in (("s", FX0 - 0.3, FX1 + 0.3, FY0 - 0.3, FY0), ("n", FX0 - 0.3, FX1 + 0.3, FY1, FY1 + 0.3),
                           ("w", FX0 - 0.3, FX0, FY0, FY1), ("e", FX1, FX1 + 0.3, FY0, FY1)):
    RK.block(root, "ashi_rim_" + nm, a0, a1, b0, b1, -0.35, 0.42, P['stone'])
water_plane("ashi_w", FX0, FX1, FY0, FY1, 0.12, nx=8, ny=2, amp=0.01)
S.channel(root, "ch_in", [(CHX, YA0, 0.04), (CHX, FY1 + 0.15, 0.02)], P, w=0.3, d=0.18)
S.channel(root, "ch_out", [(FX0 + 0.2, FY0 - 0.15, 0.0), (FX0 - 1.8, FY0 - 0.15, -0.05)], P, w=0.22, d=0.15)
for nm, yy in (("s", FY0 - 1.0), ("n", FY1 + 1.0)):
    RK.block(root, "bench_" + nm, FX0, FX1 - 0.8, yy - 0.3, yy + 0.3, 0.0, 0.42, P['cedar_lt'])
for i, (x, y) in enumerate(((FX0 - 0.5, FY0 - 1.6), (FX1 + 0.5, FY0 - 1.6), (FX0 - 0.5, FY1 + 1.6), (FX1 + 0.5, FY1 + 1.6))):
    K.box(root, "gz_post%d" % i, (x, y, 1.3), (0.18, 0.18, 2.6), P['vermil'], col=True)
S.hip_roof(root, "gz_roof", FX0 - 0.6, FX1 + 0.6, FY0 - 1.7, FY1 + 1.7, 2.6 + 0.2, 24, 0.6, P['green_roof'], th=0.16)
S.tile_rows(root, "gz_tr", FX0 - 0.6, FX1 + 0.6, FY0 - 1.7, FY1 + 1.7, 2.6 + 0.2, 24, 0.6, P['green_rib'], th=0.16, step=0.5, w=0.06)
for i, x in enumerate((FX0 - 0.5, FX1 + 0.5)):
    KK.hang_lantern(an, root, "lan%d" % i, (x, FY0 - 1.75, 2.55), P, r=0.15, h=0.4, phase=i * 1.3)
# ---------------------------------------------------------------- akan su (kanal içinde; merdiven yüzeyi kuru)
fl = dict(P=P, w=0.24, lanes=(-0.35, 0.35), per_lane=6, k=2, side=(0, 0, 1), th=0.03, m_body=P['hotw'])
S.flow(an, "f_top", [(SPX - 0.2, SPY - 1.0, Z2 - 0.02), (CHX, SPY - 1.0, Z2 - 0.04), (CHX, YB1, Z2 - 0.06), (CHX, YM1, Z1 + 0.0), (CHX, YM1 - 0.9, Z1 - 0.02)], **fl)
S.flow(an, "f_spout", [tuple(SPOUT), tuple(SPOUT + Vector((-0.15, 0, -0.25))), (PX1 - 0.3, YM1 - 1.0, Z1 + 0.08)], P, w=0.08, lanes=(0.0,), per_lane=3, k=4,
       side=(0, 1, 0), th=0.03, m_body=P['hotw'], length=0.14)
S.flow(an, "f_low", [(PX1 - 0.6, PY0 - 0.2, Z1 - 0.02), (CHX, PY0 - 0.2, Z1 - 0.04), (CHX, YA1, Z1 - 0.06), (CHX, YA0, 0.0), (CHX, FY1 + 0.05, -0.02)], **fl)
S.flow(an, "f_out", [(FX0 + 0.2, FY0 - 0.15, -0.04), (FX0 - 1.8, FY0 - 0.15, -0.09)], P, w=0.18, lanes=(0.0,), per_lane=4, k=2, side=(0, 0, 1), th=0.03, m_body=P['hotw'])
S.plant(root, NAME, "flora_egrelti_A", (XR - 1.0, YA1 + 1.5, Z1), scale=0.8)
S.plant(root, NAME, "flora_egrelti_A", (XL + 1.2, YT1 - 0.8, Z2), scale=0.7)

RK.figure(cx, "fig_low", -1.8, -0.5, 0.0)
RK.figure(cx, "fig_mid", -0.8, YA1 + 0.8, Z1)
RK.figure(cx, "fig_top", -0.6, YB1 + 1.2, Z2)
RK.finish(root, NAME, an, view=(20, 24), zoom=0.85, details=(
    ("detail_channel", (4.4, 1.0, 2.4), (CHX - 0.6, YA0 + 2.0, 1.0), 32),
    ("detail_bath", (1.8, YA1 - 1.0, Z1 + 2.4), (-3.0, YA1 + 4.0, Z1), 30),
))
