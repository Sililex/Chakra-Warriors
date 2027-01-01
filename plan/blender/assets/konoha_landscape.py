"""Konoha çevre düzenleme setleri (yoğun köyde evler arası, sokak kenarı, teras kenarı, küçük parklar).
Kaynak: refs/konoha_kat/Barrier_around_Narutos_House.png (beyaz sıvalı bahçe duvarı + kırmızı-turuncu kiremit başlık, köşe
ayağı, duvar arkasında yuvarlak çalılar), refs/konoha/Naka_Shrine.png (kırmızı torii, gri ayak kılıfı, tablet), refs/konoha
_sheet (köy arası yuvarlak ağaç kümeleri), onaylı konoha_hill_access (taş merdiven + tōrō dili).

Kullanım: blender -b --python konoha_landscape.py -- <ad>
  garden_wall | garden_wall_gate | bamboo_fence | hedge_row | flower_bed | park_pavilion | pocket_park |
  small_shrine | terrace_planter | street_stair_8w | hill_stair_long
Orijin: zemindeki oturma noktası, ön yüz -Y. Merdivenler: ilk basamağın önü ortası z=0, +Y yönünde çıkar.
Asılı / esnek parçalar (ip, shide kâğıdı, sarmaşık, çalı yaprağı, ağaç tacı, çiçek) '<ad>_loop' animasyonu.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import asset_kit as K
import big_kit as BK
import konoha_shop_parts as P
import _konoha_house_kit as H
import _konoha_wall_kit as W
import _konoha_new_kit as KN
import _konoha_land_kit as L
import _flora_cards as FC

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V = argv[0] if argv else "garden_wall"
NAME = "konoha_" + V
UP = Vector((0, 0, 1))


def new(roof="red"):
    ctx = KN.Ctx(NAME, roof)
    return ctx, ctx.G, ctx.p, L.mats()


# ====================================================================== 1. bahçe duvarı (+ kapılı)
def garden_wall(gate=False):
    ctx, G, p, q = new("red")
    rnd = random.Random(3)
    T = 0.26; BASE = 0.4; ZC = 1.24
    plaster = p["plaster_w"]
    ridge = K.mat("M_roof_ridge_red", (0.62, 0.22, 0.16))
    spans = [(-4.0, -0.85), (0.85, 4.0)] if gate else [(-4.0, 4.0)]
    piers = [-4.0, 4.0] + ([-0.85, 0.85] if gate else [0.0])
    for (x0, x1) in spans:
        L.plinth_stones(G, q["stone_w"], p["stone_dk"], x0, x1, -T / 2 - 0.04, T / 2 + 0.04, 0.0, BASE, rnd, row=0.2, blen=(0.35, 0.65))
        G.box(p["stone"], ((x0 + x1) / 2, 0, BASE + 0.02), (x1 - x0, T + 0.1, 0.04))
        G.box(plaster, ((x0 + x1) / 2, 0, (BASE + ZC) / 2), (x1 - x0, T, ZC - BASE), col=True)
        # sıva altında hafif kirlenme bandı (anime duvar dibindeki gölge tonu)
        for s in (-1, 1):
            G.box(p["plaster"], ((x0 + x1) / 2, s * (T / 2 + 0.003), BASE + 0.1), (x1 - x0 - 0.02, 0.006, 0.12))
        L.tile_cap(G, ctx.tile, ctx.rib, ridge, x0, x1, 0, T + 0.24, ZC + 0.03, 0.11)
    # köşe / ara ayakları (biraz kalın, yüksek, kendi başlığı)
    for cx in ([-3.8, -1.05, 1.05, 3.8] if gate else [-3.8, 0.0, 3.8]):
        G.box(p["stone_dk"], (cx, 0, BASE / 2), (0.46, T + 0.18, BASE), col=True)
        G.box(plaster, (cx, 0, (BASE + 1.36) / 2), (0.4, T + 0.12, 1.36 - BASE), col=True)
        G.box(ctx.rib, (cx, 0, 1.4), (0.52, T + 0.32, 0.08), col=True)
        G.hull(ctx.tile, [(cx + a * 0.27, b * (T / 2 + 0.17), 1.44) for a in (-1, 1) for b in (-1, 1)] + [(cx, 0, 1.56)], col=True)
    if gate:
        GX = 0.75      # kapı direği ekseni
        # ahşap direkler + eşik + üst kiriş + küçük beşik çatı
        for s in (-1, 1):
            G.box(p["wood_dk"], (s * GX, 0, 1.1), (0.16, 0.16, 2.2), col=True)
            G.box(p["stone"], (s * GX, 0, 0.06), (0.26, 0.26, 0.12))
            G.box(p["wood_dk"], (s * GX, 0, 0.5), (0.2, 0.42, 0.1))         # dirsek ayağı (yan payanda)
        G.box(p["stone"], (0, 0, 0.04), (1.2, 0.5, 0.08), col=True)
        G.box(p["wood_dk"], (0, 0, 2.08), (1.6, 0.18, 0.2), col=True)
        G.box(p["wood_dk"], (0, 0, 1.92), (1.34, 0.12, 0.1))
        for s in (-1, 1):
            G.box(p["wood"], (0, s * 0.35, 2.16), (1.8, 0.08, 0.1))
        L.tile_cap(G, ctx.tile, ctx.rib, ridge, -1.15, 1.15, 0, 1.5, 2.3, 0.42, pitch=0.17)
        # iki kanat kapı: içeri (+Y) açık, 70 derece
        for s in (-1, 1):
            ang = s * math.radians(70)
            hinge = Vector((s * (GX - 0.08), 0.06, 0))
            xa = Vector((-s * math.cos(math.radians(70)), math.sin(math.radians(70)), 0))
            wl = 0.58
            c = hinge + xa * (wl / 2)
            G.obox(p["wood"], c + UP * 0.95, xa, UP, (wl, 1.6, 0.05), col=True)
            nrm = UP.cross(xa).normalized() * -1
            for zz in (0.35, 0.95, 1.55):
                G.obox(p["wood_dk"], c + UP * zz + nrm * 0.035, xa, UP, (wl - 0.04, 0.08, 0.025))
            for k in range(1, 4):
                G.obox(p["wood_dk"], hinge + xa * (wl * k / 4) + UP * 0.95 + nrm * 0.03, xa, UP, (0.012, 1.58, 0.012))
        # isim levhası (sol ayakta)
        G.box(p["wood_lt"], (-1.03, -T / 2 - 0.08, 1.05), (0.16, 0.03, 0.42))
        KN.text(ctx.root, "nameplate", "木葉", (-1.03, -T / 2 - 0.096, 1.05), 0.13, ctx.m["ink"], face='-Y', depth=0.01, vertical=True)
        cl = [((0, -0.3, 1.2), 4.5, 20, 10)]
    else:
        cl = [((-2.0, -0.2, 0.9), 3.2, 25, 15)]
    # duvar arkasında (bahçe tarafı) birkaç salınan çalı: referanstaki gibi duvarın üstünden görünür
    for k, x in enumerate((-2.6, 2.6) if gate else (-2.8, -0.6, 1.9)):
        L.shrub_sway(ctx.root, p, q, (x, 1.35, 0.0), rnd.uniform(0.8, 0.95), 40 + k, phase=k * 1.3, amp=0.025,
                     flowers=[q["fl_pink"], q["fl_white"]] if k % 2 else None)
    L.finish(ctx, anim=True, views=((25, 18), (-150, 22), (0, 8)), closeups=cl)


# ====================================================================== 2. bambu çit
def bamboo_fence():
    ctx, G, p, q = new()
    rnd = random.Random(5)
    bam = K.mat("M_bamboo_cane", (0.74, 0.70, 0.44))
    bam_o = K.mat("M_bamboo_cane_old", (0.64, 0.58, 0.38))
    bam_n = K.mat("M_bamboo_node", (0.55, 0.50, 0.32))
    rope = K.mat("M_rope_shuro", (0.16, 0.12, 0.10))
    L_, Hh = 6.0, 1.8
    # dikey sık bambu (kenninji-gaki): her biri gerçek kamış, çarpışma kendi şekli
    r = 0.026
    n = int(L_ / (2 * r - 0.002))
    for i in range(n):
        x = -L_ / 2 + (i + 0.5) * L_ / n
        h = Hh - 0.12 + rnd.uniform(-0.01, 0.01)
        G.cyl(bam if i % 3 else bam_o, (x, 0, h / 2), r, h, segs=6, col=True, cap=False)
    # ana dikmeler (kalın, boğumlu)
    for x in (-3.0, -1.5, 0.0, 1.5, 3.0):
        G.cyl(bam_o, (x, -0.075, (Hh + 0.1) / 2), 0.05, Hh + 0.1, segs=8, col=True)
        for z in (0.45, 0.95, 1.45):
            G.cyl(bam_n, (x, -0.075, z), 0.055, 0.03, segs=8)
        G.cyl(bam_n, (x, -0.075, Hh + 0.1), 0.045, 0.01, segs=8)
    # yatay yarım bambu kuşaklar (oshibuchi), önde ve arkada çift
    zs = (0.35, 0.9, 1.45)
    for z in zs:
        for s in (-1, 1):
            G.cyl(bam_o, (0, s * 0.045, z), 0.028, L_ + 0.1, segs=8, axis='X')
    # tepe kapağı (tamabuchi): yarım bambu demeti
    G.box(bam_o, (0, 0, Hh - 0.08), (L_ + 0.12, 0.13, 0.06), col=True)
    G.cyl(bam, (0, 0, Hh - 0.03), 0.035, L_ + 0.14, segs=8, axis='X')
    # kara ip bağları: kuşak üstünde çapraz sargı (önde), bazılarından sarkan iki uç (salınır)
    tails = 0
    for zi, z in enumerate(zs + (Hh - 0.05,)):
        xs = [-L_ / 2 + 0.25 + k * 0.5 for k in range(12)]
        for k, x in enumerate(xs):
            yy = -0.08 if z < Hh - 0.1 else -0.07
            G.box(rope, (x, yy, z), (0.018, 0.016, 0.085), rot=(0, 0.75, 0))
            G.box(rope, (x, yy - 0.003, z), (0.018, 0.016, 0.085), rot=(0, -0.75, 0))
            if (k + zi) % 3 == 0 and z < Hh - 0.1:
                def build(g, rr=rnd.uniform(0.08, 0.13)):
                    for s in (-1, 1):
                        g.box(rope, (s * 0.012, -0.004, -rr / 2), (0.012, 0.012, rr), rot=(0, s * 0.12, 0))
                    g.sphere(rope, (0, 0, -0.005), 0.018, segs=5, rings=3)
                L.sway(ctx.root, "tie%d" % tails, (x, yy - 0.02, z - 0.03), build, amp=0.12, ay=0.08, phase=tails * 0.9)
                tails += 1
    print("TIE_TAILS", tails)
    L.finish(ctx, anim=True, views=((25, 15), (-150, 18), (0, 6)), closeups=[((-1.5, -0.1, 1.0), 2.6, 20, 8)])


# ====================================================================== 3. çit-çalı
def hedge_row():
    ctx, G, p, q = new()
    rnd = random.Random(7)
    G.box(q["soil"], (0, 0, 0.03), (6.1, 1.0, 0.06), col=True)
    for x in (-3.07, 3.07):
        pass
    for s in (-1, 1):
        G.box(q["stone_w2"], (0, s * 0.5, 0.06), (6.2, 0.1, 0.12), col=True)
    for s in (-1, 1):
        G.box(q["stone_w2"], (s * 3.05, 0, 0.06), (0.1, 1.1, 0.12), col=True)
    L.hedge_seg(G, q, (-2.95, 0, 0.06), (2.95, 0, 0.06), 1.14, 0.82, 11, flowers=[q["fl_pink"], q["fl_white"], q["fl_pink"], q["fl_red"]], nfl=80, res=0.2)
    L.finish(ctx, anim=True, views=((25, 18), (-150, 20), (0, 8)), closeups=[((-1.0, -0.4, 0.7), 2.8, 20, 12)])


# ====================================================================== 4. çiçek tarhı
def flower_bed():
    ctx, G, p, q = new()
    rnd = random.Random(9)
    X, Y, HZ = 4.0, 1.5, 0.45
    t = 0.18
    # taş kenar (yükseltilmiş): dört kenar blok sırası + başlık taşı
    for (x0, x1, y0, y1, fs) in ((-X / 2, X / 2, -Y / 2, -Y / 2 + t, ('-Y',)), (-X / 2, X / 2, Y / 2 - t, Y / 2, ('+Y',)),
                                 (-X / 2, -X / 2 + t, -Y / 2 + t, Y / 2 - t, ('-X',)), (X / 2 - t, X / 2, -Y / 2 + t, Y / 2 - t, ('+X',))):
        L.plinth_stones(G, q["stone_w"], p["stone_dk"], x0, x1, y0, y1, 0.0, HZ - 0.05, rnd, row=0.2, blen=(0.3, 0.55), faces=fs)
    for (cx, cy, sx, sy) in ((0, -Y / 2 + t / 2, X + 0.06, t + 0.06), (0, Y / 2 - t / 2, X + 0.06, t + 0.06),
                             (-X / 2 + t / 2, 0, t + 0.06, Y - 2 * t), (X / 2 - t / 2, 0, t + 0.06, Y - 2 * t)):
        G.box(q["stone_w2"], (cx, cy, HZ - 0.025), (sx, sy, 0.05), col=True)
    G.box(q["soil"], (0, 0, (HZ - 0.08) / 2), (X - 2 * t, Y - 2 * t, HZ - 0.08), col=True)
    zt = HZ - 0.08
    # küçük ağaç (yeşil momiji fidanı) sağ uçta, iki çalı, karışık çiçek öbekleri
    L.tree(G, ctx.root, p, q, (1.35, 0.1, zt), 2.7, "small", 31, phase=0.3, amp=0.02)
    L.shrub_sway(ctx.root, p, q, (-1.55, 0.15, zt), 0.42, 32, phase=1.0)
    L.shrub_sway(ctx.root, p, q, (0.55, 0.28, zt), 0.34, 33, phase=2.0, flowers=[q["fl_white"]])
    cols = [[q["fl_red"], q["fl_yellow"]], [q["fl_purple"], q["fl_white"]], [q["fl_pink"], q["fl_white"]], [q["fl_yellow"], q["fl_red"]], [q["fl_blue"], q["fl_white"]]]
    # yatağı baştan sona örten öbekler (toprak çoğunlukla görünmez): üst üste binen elipsler
    spots = [(-1.45, -0.2), (-0.95, 0.22), (-0.45, -0.2), (0.0, 0.2), (0.4, -0.25), (0.95, 0.15), (1.5, -0.25), (-1.5, 0.3)]
    for k, (x, y) in enumerate(spots):
        L.flower_patch(ctx.root, q, (x, y, zt), 0.46, 0.4, 0, cols[k % len(cols)], 50 + k, phase=k * 0.8)
    L.finish(ctx, anim=True, views=((25, 22), (-150, 22), (0, 55)), closeups=[((-0.4, 0, 0.6), 3.2, 15, 18)])


# ====================================================================== 5. azumaya (park çardağı)
def park_pavilion():
    ctx, G, p, q = new("green")
    rnd = random.Random(11)
    S = 4.2; PZ = 0.25; PX = 1.75; PH = 2.55
    L.plinth_stones(G, q["stone_w"], p["stone_dk"], -S / 2, S / 2, -S / 2, S / 2, 0.0, PZ, rnd, row=0.25, blen=(0.5, 0.9))
    for i in range(4):          # döşeme taşları
        for j in range(4):
            G.box(q["pave"], (-S / 2 + S * (i + 0.5) / 4, -S / 2 + S * (j + 0.5) / 4, PZ + 0.01), (S / 4 - 0.04, S / 4 - 0.04, 0.02))
    G.box(q["stone_w2"], (0, -S / 2 - 0.25, 0.06), (1.6, 0.5, 0.12), col=True)      # ön basamak taşı
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.box(p["stone"], (sx * PX, sy * PX, PZ + 0.08), (0.32, 0.32, 0.16))
            G.box(p["wood_dk"], (sx * PX, sy * PX, PZ + PH / 2), (0.18, 0.18, PH), col=True)
    # çevre kirişleri (keta) + dirsekler
    ZB = PZ + PH
    for s in (-1, 1):
        G.box(p["wood_dk"], (0, s * PX, ZB - 0.1), (2 * PX + 0.3, 0.16, 0.2), col=True)
        G.box(p["wood_dk"], (s * PX, 0, ZB - 0.1), (0.16, 2 * PX + 0.3, 0.2), col=True)
        G.box(p["wood"], (0, s * PX, ZB - 0.42), (2 * PX, 0.1, 0.08))
        G.box(p["wood"], (s * PX, 0, ZB - 0.42), (0.1, 2 * PX, 0.08))
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.seg_box(p["wood"], (sx * PX, sy * PX, ZB - 0.75), (sx * (PX - 0.45), sy * PX, ZB - 0.2), 0.08, 0.08)
            G.seg_box(p["wood"], (sx * PX, sy * PX, ZB - 0.75), (sx * PX, sy * (PX - 0.45), ZB - 0.2), 0.08, 0.08)
    # piramit (hōgyō) çatı, yeşil oluklu kiremit + tepe hōju
    G.roof(ctx.tile, ctx.rib, 0, 0, ZB + 0.12, 2 * PX, 2 * PX, 1.45, ov=0.75, kind='hip', thick=0.14, rib=0.3, rib_w=0.09, rib_h=0.05)
    G.box(p["wood_dk"], (0, 0, ZB + 0.0), (2 * PX + 1.4, 2 * PX + 1.4, 0.1))
    G.cyl(p["wood_dk"], (0, 0, ZB + 1.62), 0.16, 0.2, segs=10)
    G.sphere(p["metal"], (0, 0, ZB + 1.82), 0.13, segs=10, rings=6, scale=(1, 1, 1.15))
    G.cyl(p["metal"], (0, 0, ZB + 2.0), 0.03, 0.18, segs=6, r2=0.0)
    # üç yanda sırtsız bank (direkler arasında) + ortada alçak masa
    for (xa, c) in (((1, 0, 0), (0, PX - 0.22, 0)), ((0, 1, 0), (-PX + 0.22, 0, 0)), ((0, 1, 0), (PX - 0.22, 0, 0))):
        c = Vector(c); xa = Vector(xa); ya = UP.cross(xa)
        G.obox(p["wood"], c + UP * (PZ + 0.44), xa, ya, (2 * PX - 0.3, 0.42, 0.06), col=True)
        for u in (-1.2, 0, 1.2):
            G.obox(p["wood_dk"], c + xa * u + UP * (PZ + 0.21), xa, ya, (0.08, 0.36, 0.42), col=True)
        G.obox(p["wood_dk"], c + UP * (PZ + 0.1), xa, ya, (2 * PX - 0.4, 0.06, 0.06))
    G.box(p["wood"], (0, 0, PZ + 0.62), (1.2, 0.8, 0.06), col=True)
    for sx in (-1, 1):
        G.box(p["wood_dk"], (sx * 0.45, 0, PZ + 0.3), (0.08, 0.6, 0.6), col=True)
    # çay seti
    G.cyl(K.mat("M_cup_tea", (0.85, 0.82, 0.74)), (0.2, 0.1, PZ + 0.69), 0.07, 0.09, segs=10)
    G.cyl(K.mat("M_cup_tea", (0.85, 0.82, 0.74)), (-0.15, -0.1, PZ + 0.68), 0.04, 0.06, segs=8)
    # asılı küçük fener (sallanır) + önde iki salınan çalı
    hook = (0, 0, ZB - 0.02)
    G.box(p["metal"], (0, 0, ZB + 0.02), (0.04, 0.04, 0.1))
    KN.hang_lantern(ctx.root, "lantern", (0, 0, ZB - 0.15), p, r=0.16, h=0.36, red=False, seed=2, phase=0.5)
    for k, (x, y) in enumerate(((-2.4, -2.3), (2.5, -2.2), (2.4, 2.4))):
        L.shrub_sway(ctx.root, p, q, (x, y, 0.0), 0.55, 60 + k, phase=k, flowers=[q["fl_pink"]] if k == 1 else None)
    L.finish(ctx, anim=True, views=((35, 22), (-140, 20), (10, 60)), closeups=[((0, 0, 1.0), 5.5, 15, 8)])


# ====================================================================== 6. mahalle parkı
def pocket_park():
    """Mahalle bahçesi (2026-12-24, kullanıcı: "en çirkin yapı şu park, güzel bir şeyle değiş"): çim plakası yok, zemin köyün kendi çimi;
    kenar taşlı kıvrımlı yol, kayalı havuz + nilüfer + koi, kırmızı kemer köprü, kiremit çatılı çardak, mor salkım kemeri, sakura altında halka bank."""
    ctx, G, p, q = new()
    rnd = random.Random(13)
    red = K.mat("M_lacquer_red", (0.80, 0.21, 0.13)); red_d = K.mat("M_lacquer_red_dark", (0.52, 0.12, 0.09)); gold = K.mat("M_metal_brass", (0.86, 0.66, 0.30))
    water = K.mat("M_water_pond", (0.13, 0.42, 0.46), rough=0.06); water.blend_method = 'BLEND'; water.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.70
    bed = K.mat("M_pond_bed", (0.13, 0.24, 0.21)); yer = K.mat("M_dirt_garden_path", (0.70, 0.58, 0.43)); pad = K.mat("M_leaf_lily", (0.30, 0.56, 0.24)); lot = K.mat("M_flower_lotus", (0.97, 0.66, 0.78)); lot_c = K.mat("M_flower_lotus_core", (0.98, 0.84, 0.36))

    def egri(P_, ad=0.45):      # yumuşak eğri: Catmull-Rom, eşit aralık
        P_ = [Vector((x, y, 0)) for x, y in P_]; Q = [P_[0] * 2 - P_[1]] + P_ + [P_[-1] * 2 - P_[-2]]; R = []
        for a0, a1, a2, a3 in zip(Q, Q[1:], Q[2:], Q[3:]):
            m = max(2, int((a2 - a1).length / ad))
            for i in range(m):
                t = i / m; R.append(0.5 * ((2 * a1) + (a2 - a0) * t + (2 * a0 - 5 * a1 + 4 * a2 - a3) * t * t + (3 * a1 - a0 - 3 * a2 + a3) * t ** 3))
        return R + [P_[-1]]

    YOLLAR = []

    def yolda(x, y, pay=0.0):
        return any((Vector((x, y, 0)) - c).length < w / 2 + pay for R, w in YOLLAR for c in R)

    def yol(P_, w=1.7, tas=True):
        R = egri(P_); T = [((R[min(i + 1, len(R) - 1)] - R[max(i - 1, 0)]).normalized()) for i in range(len(R))]; S_ = [UP.cross(t) for t in T]; once = list(YOLLAR); YOLLAR.append((R, w))
        for i in range(len(R) - 1):
            G.prism(yer, [tuple((R[i] + S_[i] * w / 2).xy), tuple((R[i] - S_[i] * w / 2).xy), tuple((R[i + 1] - S_[i + 1] * w / 2).xy), tuple((R[i + 1] + S_[i + 1] * w / 2).xy)], -0.35, 0.045)
        for sd in (-1, 1):      # kenar taşları: tek tek, boyu / açısı değişken
            for i in range(len(R)):
                c = R[i] + S_[i] * sd * (w / 2 + 0.05)
                if any((c - o).length < w2 / 2 + 0.02 for R2, w2 in once for o in R2) or abs(c.x) > 10.05 or c.y < -0.05: continue
                G.obox(q["stone_w2"] if rnd.random() < .6 else p["stone"], c + UP * (0.02 + rnd.uniform(0, .025)), (T[i] + S_[i] * rnd.uniform(-.12, .12)).normalized(), S_[i], (rnd.uniform(.34, .44), rnd.uniform(.13, .19), 0.17))
        if tas:                 # ortada düz yürüyüş taşları
            i = 1
            while i < len(R) - 1:
                c = R[i] + S_[i] * rnd.uniform(-.16, .16); m = rnd.randint(6, 7); f0 = rnd.uniform(0, 6.28); rx = rnd.uniform(.36, .5)
                if not any((c - o).length < w2 / 2 for R2, w2 in once for o in R2):
                    G.prism(q["pave"] if rnd.random() < .55 else q["stone_w"], [(c.x + math.cos(f0 + 6.28 * k / m) * rx * rnd.uniform(.86, 1.08), c.y + math.sin(f0 + 6.28 * k / m) * rx * rnd.uniform(.8, 1.0)) for k in range(m)], 0.0, 0.075)
                i += 2
    yol([(0, -0.1), (0.1, 2.2), (1.1, 5.0), (0.5, 8.2), (1.6, 11.4), (3.2, 13.6)], 1.9)
    yol([(-10.1, 6.0), (-7.0, 6.3), (-3.4, 7.3), (0.3, 7.7)])
    yol([(10.1, 12.0), (7.4, 11.4), (4.4, 11.7), (1.9, 11.7)])
    KB0, KB1 = Vector((-5.35, 9.15, 0)), Vector((-4.55, 16.35, 0))      # köprü ayakları
    yol([(-4.6, 7.1), (-5.2, 8.1), (-5.4, 9.3)], 1.5); yol([(-4.55, 16.2), (-3.6, 17.5), (-0.6, 17.6), (2.2, 16.7), (3.7, 16.1)], 1.4)
    # ---- havuz: böbrek biçimli, yerden yüksek kaya kenarlı
    HX, HY = -5.1, 12.75
    hav = lambda a, k=1.0: (HX + math.cos(a) * 3.75 * k * (1 + .13 * math.cos(2 * a + .6) + .08 * math.cos(3 * a - 1.)), HY + math.sin(a) * 2.75 * k * (1 + .13 * math.cos(2 * a + .6) + .08 * math.cos(3 * a - 1.)))
    A_ = [2 * math.pi * k / 40 for k in range(40)]
    G.prism(bed, [hav(a, 1.02) for a in A_], -0.05, 0.03); G.prism(water, [hav(a, 1.03) for a in A_], 0.235, 0.25)
    ks = (KB1 - KB0).normalized(); kn = UP.cross(ks); kop = lambda x, y, pay: abs((Vector((x, y, 0)) - KB0).dot(kn)) < pay and -.4 < (Vector((x, y, 0)) - KB0).dot(ks) < (KB1 - KB0).length + .4
    a = 0.0
    while a < 2 * math.pi - .05:
        s_ = rnd.uniform(.30, .50); x, y = hav(a, 1.05)
        if not kop(x, y, .95): W.boulder(G, (q["stone_w2"], p["stone"], q["stone_w"])[rnd.randint(0, 2)], (x, y, rnd.uniform(.06, .13)), s_, 200 + int(a * 100), col=True, flat=rnd.uniform(.62, .85))
        a += s_ * 1.55 / 3.2
    for x, y, s_, z in ((-8.75, 14.3, .8, .25), (-8.95, 13.2, .62, .2), (-7.7, 15.2, .66, .2), (-1.6, 14.0, .62, .18), (-1.75, 11.1, .5, .15)): W.boulder(G, p["stone"], (x, y, z), s_, int(900 + x * 10), col=True, flat=1.05)
    for x, y, r in ((-7.4, 12.0, .34), (-7.0, 12.55, .26), (-7.75, 12.7, .29), (-3.0, 13.9, .33), (-2.75, 13.3, .24), (-3.45, 11.35, .28), (-6.6, 14.35, .3)):      # nilüfer yaprakları (kertikli)
        f0 = rnd.uniform(0, 6.28); G.prism(pad, [(x, y)] + [(x + math.cos(f0 + .25 + 5.8 * k / 11) * r, y + math.sin(f0 + .25 + 5.8 * k / 11) * r) for k in range(12)], 0.252, 0.268)
    for x, y in ((-7.35, 12.45), (-3.05, 13.55), (-6.85, 14.2)):          # nilüfer çiçekleri: iki sıra taç yaprak
        for kat, (n_, eg, bo) in enumerate(((8, .45, .19), (6, .95, .15))):
            for k in range(n_):
                f = 6.28 * (k + kat * .5) / n_; o = Vector((math.cos(f), math.sin(f), 0)); t = UP.cross(o); c = Vector((x, y, .27)); u = c + o * bo * math.cos(eg) + UP * bo * math.sin(eg); m_ = c + (u - c) * .55
                G.hull(lot, [c, u, m_ + t * .055, m_ - t * .055, m_ - UP * .015 - o * .0])
        G.sphere(lot_c, (x, y, .30), .045, segs=8, rings=5)
    pv = BK.pivot(ctx.root, "koi", (-6.55, 13.1, 0.0)); g = BK.Geo(pv)      # koi: suyun içinde halka çizer
    koi_o = K.mat("M_koi_orange", (0.98, 0.42, 0.10)); koi_w = K.mat("M_koi_white", (0.97, 0.95, 0.92))
    for k in range(4):
        a = 2 * math.pi * k / 4 + (k % 2) * .4; r = .62 + .17 * k; c = Vector((math.cos(a) * r, math.sin(a) * r, .17)); tg = Vector((-math.sin(a), math.cos(a), 0)); m1, m2 = (koi_o, koi_w) if k % 2 else (koi_w, koi_o)
        for u, rr, m in ((.13, .055, m1), (.05, .085, m1), (-.05, .08, m2), (-.15, .05, m1)): g.sphere(m, tuple(c + tg * u), rr, segs=8, rings=5, scale=(1, 1, .8))
        g.hull(m1, [c - tg * .17, c - tg * .33 + UP * .05, c - tg * .33 - UP * .04, c - tg * .28 + Vector((0, 0, .005)) + tg.cross(UP) * .02])
    g.flush(); pv.rotation_mode = 'XYZ'; N = P.LOOP_FRAMES
    for f in range(0, N + 1, 4): pv.rotation_euler = (0, 0, 2 * math.pi * f / N); pv.keyframe_insert("rotation_euler", frame=1 + f)
    pv.rotation_euler = (0, 0, 0); P._anim.append(pv)
    # ---- kırmızı kemer köprü
    L_ = (KB1 - KB0).length; HK = 0.98; egim = lambda t: KB0 + ks * (L_ * t) + UP * (.06 + HK * (1 - (2 * t - 1) ** 2)); n_ = 22
    for i in range(n_):
        a0, b0 = egim(i / n_), egim((i + 1) / n_); d = (b0 - a0).normalized(); up_ = d.cross(kn) * -1; c = (a0 + b0) / 2
        G.obox(p["wood"] if i % 3 else p["wood_dk"], c, kn, d, (1.42, (b0 - a0).length - .025, .07), col=True)
        for sd in (-1, 1): G.seg_box(red_d, a0 + kn * sd * .62 - UP * .14, b0 + kn * sd * .62 - UP * .14, .13, .2)
    for sd in (-1, 1):
        o = kn * sd * .66
        for i in range(n_):
            a0, b0 = egim(i / n_), egim((i + 1) / n_); G.seg_box(red, a0 + o + UP * .80, b0 + o + UP * .80, .1, .09, col=True); G.seg_box(red, a0 + o + UP * .45, b0 + o + UP * .45, .055, .06)
        for i in range(7):
            c = egim(i / 6) + o; bas = i in (0, 6); h_ = 1.08 if bas else .82; G.box(red, tuple(c + UP * (h_ / 2 - .1)), (.15 if bas else .11, .15 if bas else .11, h_ + .2), col=True)
            if bas: G.cyl(gold, tuple(c + UP * (h_ + .03)), .085, .07, segs=10); G.sphere(gold, tuple(c + UP * (h_ + .13)), .085, segs=10, rings=7, scale=(1, 1, 1.15)); G.cyl(gold, tuple(c + UP * (h_ + .26)), .035, .09, segs=8, r2=0.0)
        for uc in (egim(0) - ks * .12, egim(1) + ks * .12): G.box(q["stone_w2"], (uc.x, uc.y, -.02), (1.0, .5, .16), rot=(0, 0, math.atan2(ks.y, ks.x) - math.pi / 2))
    # ---- çardak (azumaya)
    CX, CY = 6.1, 16.2; PZ = .22; S = 4.0; PX = 1.62; PH = 2.4
    L.plinth_stones(G, q["stone_w"], p["stone_dk"], CX - S / 2, CX + S / 2, CY - S / 2, CY + S / 2, -.2, PZ, rnd, row=0.21, blen=(0.45, 0.8))
    for i in range(4):
        for j in range(4): G.box(q["pave"], (CX - S / 2 + S * (i + .5) / 4, CY - S / 2 + S * (j + .5) / 4, PZ + .01), (S / 4 - .04, S / 4 - .04, .03))
    G.box(q["stone_w2"], (CX - S / 2 - .25, CY - .1, .03), (.5, 1.5, .16), col=True); G.box(p["stone_dk"], (CX, CY, PZ - .06), (S - .1, S - .1, .1), col=True)
    ZB = PZ + PH
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.box(p["stone"], (CX + sx * PX, CY + sy * PX, PZ + .08), (.32, .32, .16)); G.cyl(p["wood_dk"], (CX + sx * PX, CY + sy * PX, PZ + PH / 2), .1, PH, segs=10, col=True)
            G.seg_box(p["wood"], (CX + sx * PX, CY + sy * PX, ZB - .7), (CX + sx * (PX - .42), CY + sy * PX, ZB - .2), .08, .08); G.seg_box(p["wood"], (CX + sx * PX, CY + sy * PX, ZB - .7), (CX + sx * PX, CY + sy * (PX - .42), ZB - .2), .08, .08)
    for sd in (-1, 1):
        G.box(p["wood_dk"], (CX, CY + sd * PX, ZB - .1), (2 * PX + .5, .15, .2), col=True); G.box(p["wood_dk"], (CX + sd * PX, CY, ZB - .1), (.15, 2 * PX + .5, .2), col=True)
        for u in range(-4, 5): G.box(p["wood"], (CX + u * .36, CY + sd * PX, ZB - .36), (.035, .035, .34)); G.box(p["wood"], (CX + sd * PX, CY + u * .36, ZB - .36), (.035, .035, .34))      # ranma çıtaları
        G.box(p["wood"], (CX, CY + sd * PX, ZB - .54), (2 * PX, .07, .06)); G.box(p["wood"], (CX + sd * PX, CY, ZB - .54), (.07, 2 * PX, .06))
    G.box(p["wood_dk"], (CX, CY, ZB + .02), (2 * PX + 1.5, 2 * PX + 1.5, .08))
    for u in range(-6, 7):
        for sd in (-1, 1): G.box(p["wood"], (CX + u * .36, CY + sd * (PX + .45), ZB - .05), (.07, .8, .07)); G.box(p["wood"], (CX + sd * (PX + .45), CY + u * .36, ZB - .05), (.8, .07, .07))      # saçak altı mertekler
    G.roof(ctx.tile, ctx.rib, CX, CY, ZB + .12, 2 * PX, 2 * PX, 1.35, ov=.85, kind='hip', thick=.14, rib=.3, rib_w=.09, rib_h=.05)
    G.cyl(p["wood_dk"], (CX, CY, ZB + 1.52), .17, .2, segs=10); G.sphere(gold, (CX, CY, ZB + 1.73), .14, segs=10, rings=7, scale=(1, 1, 1.15)); G.cyl(gold, (CX, CY, ZB + 1.92), .035, .18, segs=8, r2=0.0)
    for xa, c in (((1, 0, 0), (CX, CY + PX - .22, 0)), ((1, 0, 0), (CX, CY - PX + .22, 0)), ((0, 1, 0), (CX + PX - .22, CY, 0))):
        c = Vector(c); xa = Vector(xa); ya = UP.cross(xa); G.obox(p["wood"], c + UP * (PZ + .44), xa, ya, (2 * PX - .3, .42, .06), col=True)
        for u in (-1.2, 0, 1.2): G.obox(p["wood_dk"], c + xa * u + UP * (PZ + .21), xa, ya, (.08, .36, .42), col=True)
    KN.hang_lantern(ctx.root, "lantern", (CX, CY, ZB - .1), p, r=.17, h=.38, red=False, seed=2, phase=.5)
    # ---- giriş: mor salkım kemeri
    for sx in (-1, 1):
        for y in (.9, 2.7): G.box(p["stone"], (sx * 1.4 + .05, y, .06), (.3, .3, .18)); G.box(p["wood_dk"], (sx * 1.4 + .05, y, 1.3), (.15, .15, 2.5), col=True)
        G.box(p["wood_dk"], (sx * 1.4 + .05, 1.8, 2.56), (.13, 2.7, .15))
    for i in range(8): G.box(p["wood"], (.05, .62 + i * .34, 2.68), (3.7, .075, .09))
    for i in range(6): G.box(p["wood"], (-1.55 + i * .64, 1.8, 2.75), (.055, 2.75, .055))
    for sx in (-1, 1): FC.strands(ctx.root, "salkim_sap%d" % sx, (sx * 1.45, 2.65, 2.6), [[(sx * 1.52 + .05, 2.62, 0), (sx * 1.56 + .05, 2.75, .8), (sx * 1.46 + .05, 2.6, 1.7), (sx * 1.3, 2.4, 2.75), (sx * .6, 1.9, 2.86), (0, 1.3, 2.84)]], 31 + sx, per_m=9.0, stem_r=.04, amp=(.002, .006), outward=(0, -1, .4), anim=False)
    mor = [(0.66, 0.50, 0.92), (0.78, 0.62, 0.98), (0.56, 0.42, 0.84)]
    for k in range(3):
        yl = [(rnd.uniform(-1.6, 1.7), rnd.uniform(.55, 3.05), rnd.uniform(.55, 1.05)) for _ in range(13)]
        FC.strands(ctx.root, "salkim_%d" % k, (.05, 1.8, 2.72), [[(x, y, 2.74), (x + rnd.uniform(-.05, .05), y, 2.74 - b_ * .5), (x + rnd.uniform(-.06, .06), y, 2.74 - b_)] for x, y, b_ in yl], 60 + k, tex="fc_leaf_sakura_bloom", tints=mor, card=.24, per_m=20.0, stem_r=.006, amp=(.02, .05), phase=k * 1.3)
    FC.strands(ctx.root, "salkim_ust", (.05, 1.8, 2.8), [[(-1.7, .6 + i * .5, 2.82), (0, .7 + i * .5, 2.92), (1.8, .6 + i * .5, 2.82)] for i in range(6)], 77, card=.34, per_m=10.0, stem_r=.012, amp=(.004, .01), outward=(0, 0, 1))
    # ---- sakura + altında halka bank, akçaağaçlar
    SX, SY = 5.7, 5.9
    L.tree(G, ctx.root, p, q, (SX, SY, 0.0), 6.2, "sakura", 73, phase=2.6)
    for k in range(10):
        a = 6.283 * k / 10; o = Vector((math.cos(a), math.sin(a), 0)); t = UP.cross(o); c = Vector((SX, SY, 0))
        G.obox(p["wood"], c + o * 1.28 + UP * .44, t, o, (.84, .20, .055), col=True); G.obox(p["wood"], c + o * 1.05 + UP * .44, t, o, (.70, .20, .055), col=True)
        a2 = a + .314; o2 = Vector((math.cos(a2), math.sin(a2), 0)); G.obox(p["wood_dk"], c + o2 * 1.16 + UP * .2, o2, UP.cross(o2), (.42, .09, .42), col=True)
    L.tree(G, ctx.root, p, q, (-8.0, 17.3, 0.0), 4.7, "maple_red", 72, phase=1.4)
    L.tree(G, ctx.root, p, q, (-7.2, 2.9, 0.0), 4.6, "maple", 71, phase=.2)
    # ---- fener, bank, çalı, çiçek
    L.toro(G, p, q, (-1.35, 9.4, 0.0), s=.95); L.toro(G, p, q, (2.35, 9.5, 0.0), s=.8); L.toro(G, p, q, (3.5, 18.4, 0.0), s=.8)
    L.bench(G, p, (-1.0, 13.9, 0.0), -math.pi / 2); L.bench(G, p, (-2.2, 5.1, 0.0), math.pi * .95)
    for k, (x, y, r, ci) in enumerate(((-2.2, 9.5, .42, 1), (-.6, 9.9, .36, 0), (-7.9, 9.9, .55, 1), (-8.8, 11.4, .45, 0), (-2.0, 15.6, .5, 1), (-.9, 15.4, .36, 0), (3.3, 10.2, .4, 1), (8.9, 9.8, .5, 1), (9.0, 13.6, .45, 0), (2.2, 1.0, .42, 0), (-2.1, 1.0, .42, 0), (-9.0, 4.4, .5, 1), (3.1, 14.6, .36, 1))):
        L.shrub_sway(ctx.root, p, q, (x, y, 0.0), r, 80 + k, phase=k * .9, flowers=[q["fl_pink"], q["fl_white"]] if ci else None)
    for k, (x, y, rx, ry, cs) in enumerate(((-5.2, .75, 1.9, .42, ("fl_white", "fl_purple")), (5.2, .75, 1.9, .42, ("fl_yellow", "fl_white")), (8.9, 3.4, .5, 1.6, ("fl_pink", "fl_white")), (-3.0, 3.2, .8, .6, ("fl_blue", "fl_white")), (2.9, 7.7, .7, .5, ("fl_purple", "fl_pink")), (1.0, 14.8, .8, .5, ("fl_red", "fl_yellow")))):
        L.flower_patch(ctx.root, q, (x, y, 0.0), rx, ry, 10, [q[c] for c in cs], 500 + k, phase=k, h=.4)
    e = 9.6
    for k, (a, b) in enumerate((((-e, 19.6), (e, 19.6)), ((-e, 8.4), (-e, 19.3)), ((e, 13.9), (e, 19.3)))): L.hedge_seg(G, q, (a[0], a[1], 0.0), (b[0], b[1], 0.0), .7, .55, 400 + k, res=.45, K_=8, amp=.09)
    for x0, x1 in ((-9.9, -1.7), (1.8, 9.9)):      # ön kenar: tek sıra yontma taş
        x = x0
        while x < x1 - .2: w = min(rnd.uniform(.5, .85), x1 - x); G.box(q["stone_w"] if rnd.random() < .5 else q["stone_w2"], (x + w / 2, .1, .02), (w - .03, .2, .26 + rnd.uniform(0, .03)), col=True); x += w
    # oyun süs klibi oynatmıyor (rüzgârı yaprak malzemesi yapıyor): hareket silinir ki malzeme başına tek parça olsun (152 -> birkaç parça)
    for o in bpy.data.objects: o.animation_data_clear()
    bpy.context.view_layer.update()
    yp = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.polygons and o.material_slots and all(m.material and m.material.name.startswith("M_fc_") for m in o.material_slots)]
    for o in bpy.data.objects: o.select_set(False)
    for o in yp: mw = o.matrix_world.copy(); o.parent = ctx.root; o.matrix_world = mw; o.select_set(True)
    bpy.context.view_layer.objects.active = yp[0]; bpy.ops.object.join(); yp[0].name = "yaprak"
    L.finish(ctx, anim=False, views=((25, 30), (-140, 28), (0, 72)), closeups=[((-4.8, 12.6, 0.6), 9.0, 20, 18), ((0, 2.5, 1.4), 8.0, 0, 10), ((5.8, 14.5, 1.4), 9.0, -30, 12)])


# ====================================================================== 7. yol kenarı hokora + torii
def small_shrine():
    ctx, G, p, q = new()
    rnd = random.Random(17)
    red = K.mat("M_paint_torii_red", (0.80, 0.20, 0.14))
    red_d = K.mat("M_paint_torii_red_dark", (0.52, 0.13, 0.10))
    black = K.mat("M_paint_black", (0.12, 0.10, 0.10))
    paper = K.mat("M_paper_shide", (0.98, 0.97, 0.94))
    copper = K.mat("M_roof_copper_green", (0.36, 0.58, 0.50), rough=0.6, metal=0.2)
    copper_d = K.mat("M_roof_copper_green_dark", (0.24, 0.44, 0.38), rough=0.6, metal=0.2)
    straw = K.mat("M_rope_straw", (0.86, 0.76, 0.48))
    sake = K.mat("M_ceramic_white", (0.95, 0.94, 0.90), rough=0.3)
    mochi = K.mat("M_mochi", (0.97, 0.95, 0.88))
    sakaki = K.mat("M_leaf_sakaki", (0.18, 0.40, 0.20))
    # taş zemin + yol taşları
    G.box(q["pave"], (0, 0.75, 0.03), (2.4, 2.9, 0.06), col=True)
    for k in range(3):
        G.box(p["stone"], (0, -0.95 + k * 0.55, 0.075), (0.7, 0.42, 0.03))
    # kaide: iki kademe taş
    L.plinth_stones(G, q["stone_w"], p["stone_dk"], -0.6, 0.6, 1.0, 2.0, 0.06, 0.5, rnd, row=0.22, blen=(0.3, 0.5))
    G.box(q["stone_w2"], (0, 1.5, 0.53), (1.3, 1.1, 0.06), col=True)
    G.box(p["stone"], (0, 1.55, 0.7), (0.9, 0.75, 0.28), col=True)
    # hokora gövdesi (ahşap küçük tapınak)
    ZB = 0.84
    G.box(p["wood"], (0, 1.6, ZB + 0.3), (0.56, 0.5, 0.6), col=True)
    G.box(p["wood_dk"], (0, 1.6, ZB + 0.02), (0.66, 0.6, 0.06))
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.box(p["wood_dk"], (sx * 0.29, 1.6 + sy * 0.26, ZB + 0.31), (0.05, 0.05, 0.62))
    # ön kafes kapılar + küçük ayna
    G.box(ctx.m["dark"], (0, 1.34, ZB + 0.3), (0.42, 0.02, 0.48))
    for k in range(5):
        G.box(p["wood_dk"], (-0.2 + k * 0.1, 1.33, ZB + 0.3), (0.02, 0.02, 0.48))
    for k in range(4):
        G.box(p["wood_dk"], (0, 1.33, ZB + 0.1 + k * 0.13), (0.44, 0.02, 0.02))
    G.cyl(p["metal_lt"], (0, 1.36, ZB + 0.38), 0.06, 0.015, segs=12, axis='Y')
    # beşik bakır çatı (mahya X boyunca, önde geniş saçak) + gable uçlarında chigi + mahyada katsuogi
    L.tile_cap(G, copper, copper_d, copper_d, -0.44, 0.44, 1.6, 0.92, ZB + 0.64, 0.24, pitch=0.08, end_disc=False)
    for sx in (-1, 1):
        x = sx * 0.43
        for sy in (-1, 1):
            G.seg_box(p["wood_dk"], (x, 1.6, ZB + 0.84), (x + sx * 0.03, 1.6 + sy * 0.17, ZB + 1.06), 0.035, 0.035)
    for k in range(3):
        G.cyl(p["wood_dk"], (-0.22 + k * 0.22, 1.6, ZB + 0.92), 0.03, 0.2, segs=6, axis='Y')
    # sunular: iki sake şişesi, mochi tabağı, iki sakaki vazosu, sunak kutusu
    G.box(p["wood_lt"], (0, 1.22, 0.88), (0.6, 0.18, 0.03))
    for sx in (-1, 1):
        G.cyl(sake, (sx * 0.2, 1.22, 0.95), 0.035, 0.1, segs=8, r2=0.02)
        G.cyl(sake, (sx * 0.2, 1.22, 1.01), 0.012, 0.04, segs=6)
    G.cyl(sake, (0, 1.22, 0.905), 0.07, 0.012, segs=10)
    G.sphere(mochi, (0, 1.22, 0.93), 0.055, segs=8, rings=4, scale=(1, 1, 0.6))
    G.sphere(mochi, (0, 1.22, 0.97), 0.04, segs=8, rings=4, scale=(1, 1, 0.6))
    G.sphere(K.mat("M_mikan", (0.98, 0.58, 0.12)), (0, 1.22, 1.0), 0.022, segs=6, rings=4)
    for sx in (-1, 1):
        G.cyl(sake, (sx * 0.55, 1.12, 0.62), 0.04, 0.12, segs=8)

        paths = []
        for j in range(4):
            a = j * 1.6 + 0.3
            d = Vector((math.cos(a), math.sin(a), 0))
            paths.append([Vector((sx * 0.55, 1.12, 0.62)) + d * 0.01, Vector((sx * 0.55, 1.12, 0.62)) + d * 0.04 + Vector((0, 0, 0.14)),
                          Vector((sx * 0.55, 1.12, 0.62)) + d * 0.09 + Vector((0, 0, 0.27 + 0.03 * j))])
        FC.strands(ctx.root, "sakaki%d" % (sx + 1), (sx * 0.55, 1.12, 0.68), paths, 400 + sx, card=0.11, per_m=30.0,
                   outward=(0, -1, 0.3), stem_r=0.004, amp=(0.04, 0.05), phase=sx + 1.5,
                   tints=[(0.30, 0.50, 0.26), (0.24, 0.42, 0.22), (0.36, 0.56, 0.30)])
    # sunak kutusu (saisen-bako) kaide önünde
    G.box(p["wood"], (0, 0.7, 0.26), (0.5, 0.3, 0.36), col=True)
    for k in range(4):
        G.box(p["wood_dk"], (0, 0.7 - 0.1 + k * 0.065, 0.45), (0.46, 0.025, 0.02))
    KN.text(ctx.root, "saisen", "奉納", (0, 0.546, 0.24), 0.09, ctx.m["ink"], face='-Y', depth=0.008)
    # kırmızı torii (gri ayak kılıflı, Naka tapınağı dili), y = 0
    TX = 0.75; TH = 2.25
    for s in (-1, 1):
        G.cyl(red, (s * TX, 0, TH / 2), 0.075, TH, segs=12, r2=0.066, col=True)
        G.cyl(p["stone"], (s * TX, 0, 0.17), 0.095, 0.34, segs=12, col=True)
        G.cyl(black, (s * TX, 0, 0.35), 0.088, 0.04, segs=12)
    G.box(red, (0, 0, TH - 0.32), (2 * TX + 0.45, 0.11, 0.12), col=True)          # nuki
    # kasagi: uçları kalkık kalın üst kiriş (siyah üst kapak) + shimaki
    prof = []
    Lh = TX + 0.45
    for i in range(9):
        u = -Lh + 2 * Lh * i / 8
        prof.append((u, TH + 0.02 + 0.07 * (abs(u) / Lh) ** 2.5))
    top = [(u, z + 0.13) for u, z in prof]
    G.yprism(red, prof + list(reversed(top)), -0.09, 0.09, col=True)
    blk = [(u, z + 0.13) for u, z in prof]
    G.yprism(black, blk + list(reversed([(u, z + 0.06) for u, z in blk])), -0.11, 0.11)
    G.box(red_d, (0, 0, TH + 0.02 - 0.06), (2 * TX + 0.3, 0.13, 0.1))
    G.box(red, (0, 0, TH - 0.13), (0.1, 0.1, 0.3))                               # gakuzuka
    G.box(black, (0, -0.07, TH - 0.17), (0.24, 0.03, 0.26))                        # tablet
    G.box(K.mat("M_gold_paint", (0.86, 0.70, 0.30), rough=0.4, metal=0.5), (0, -0.088, TH - 0.14), (0.2, 0.006, 0.22))
    KN.text(ctx.root, "gaku", "稲荷", (0, -0.093, TH - 0.17), 0.09, black, face='-Y', depth=0.006, vertical=True)
    # shimenawa: torii direkleri arasında sarkan saman ip + shide kâğıtları (salınır)
    rz = TH - 0.55

    def rope_build(g):
        pts = []; rad = []
        for i in range(11):
            u = -TX + 0.08 + (2 * TX - 0.16) * i / 10
            t = (u / (TX - 0.08))
            pts.append((u, 0.0, -0.18 * (1 - t * t)))
            rad.append(0.03 + 0.025 * (1 - t * t))
        g.tube(straw, pts, rad, segs=7)
        # ipin bükümü: çapraz ince sargılar
        for i in range(1, 10):
            u, _, z = pts[i]
            d_ = Vector(pts[i + 1]) - Vector(pts[i - 1])
            g.cyl(K.mat("M_rope_straw_dark", (0.72, 0.62, 0.36)), (u, 0, z), rad[i] * 1.08, 0.022, segs=7, axis='X', rot=(0, -math.atan2(d_.z, d_.x), 0))
        # sarkan saman püsküller
        for u in (-0.4, 0.0, 0.4):
            z = -0.18 * (1 - (u / (TX - 0.08)) ** 2)
            g.cyl(straw, (u, 0, z - 0.12), 0.012, 0.18, segs=5, r2=0.02)
    L.sway(ctx.root, "shimenawa", (0, 0.0, rz), rope_build, ax=0.05, ay=0.0, phase=0.0)
    for k, u in enumerate((-0.52, -0.2, 0.2, 0.52)):
        z = rz - 0.18 * (1 - (u / (TX - 0.08)) ** 2) - 0.02

        def shide(g):
            w = 0.05; zz = 0.0; x = 0.0
            for j in range(4):
                g.box(paper, (x, 0, zz - 0.045), (w, 0.004, 0.09))
                zz -= 0.08; x += w * (0.55 if j % 2 == 0 else -0.55)
        L.sway(ctx.root, "shide%d" % k, (u, -0.05, z), shide, ax=0.22, ay=0.1, phase=k * 1.3)
    # kaide yanında bir çift küçük tilki? (kanon dışı süs yok) — iki küçük salınan çalı
    L.shrub_sway(ctx.root, p, q, (-0.95, 1.7, 0.06), 0.4, 91, phase=0.4)
    L.shrub_sway(ctx.root, p, q, (0.95, 1.8, 0.06), 0.35, 92, phase=1.7, flowers=[q["fl_white"]])
    L.finish(ctx, anim=True, views=((25, 15), (-140, 20), (0, 5)), closeups=[((0, 1.2, 1.0), 2.6, 15, 10), ((0, 0, 1.8), 2.4, 0, 0)])


# ====================================================================== 8. teras kenarı saksı şeridi
def terrace_planter():
    ctx, G, p, q = new()
    rnd = random.Random(19)
    LX = 8.0
    vine = K.mat("M_leaf_vine", (0.30, 0.50, 0.22))
    vine_l = K.mat("M_leaf_vine_light", (0.44, 0.62, 0.28))
    # ön başlık taşı: duvar yüzünden 8 cm taşar (z 0..0.22)
    G.box(q["stone_w2"], (0, 0.13, 0.11), (LX, 0.42, 0.22), col=True)
    G.box(p["stone"], (0, 0.13, 0.235), (LX + 0.02, 0.44, 0.03))
    # arka bordür + toprak
    G.box(q["stone_w2"], (0, 1.58, 0.16), (LX, 0.16, 0.32), col=True)
    for s in (-1, 1):
        G.box(q["stone_w2"], (s * (LX / 2 - 0.08), 0.96, 0.16), (0.16, 1.1, 0.32), col=True)
    G.box(q["soil"], (0, 0.96, 0.13), (LX - 0.32, 1.08, 0.26), col=True)
    # alçak korkuluk (başlık taşı üstünde, koyu ahşap): oyuncu düşmesin
    W.wood_rail(G, ctx.root, "rail", (-LX / 2 + 0.1, 0.16, 0.25), (LX / 2 - 0.1, 0.16, 0.25), 0.75, p["wood_dk"], p["wood"], step=1.6, post=0.09)
    # çalılar + çiçek öbekleri (salınır)
    for k in range(7):
        x = -LX / 2 + 0.6 + k * (LX - 1.2) / 6 + rnd.uniform(-0.2, 0.2)
        L.shrub_sway(ctx.root, p, q, (x, 1.0 + rnd.uniform(-0.15, 0.15), 0.26), rnd.uniform(0.38, 0.5), 110 + k, phase=k * 0.7,
                     flowers=[q["fl_pink"], q["fl_white"]] if k % 3 == 0 else ([q["fl_yellow"]] if k % 3 == 1 else None), n=3)
    # sarkan sarmaşık perdeleri: başlık taşının üstünden kıvrılıp duvar yüzü boyunca -Z sarkan saplar, sap boyunca dışa
    # bakan yaprak kartları (küre / topak yok); boylar düzensiz, alt kenar dağınık. Her perde kendi pivotunda salınır.
    curtains = [(-3.3, 1.3, 2.6), (-2.0, 1.1, 1.6), (-0.7, 1.5, 3.0), (0.8, 1.0, 1.9), (2.0, 1.4, 2.7), (3.3, 1.1, 1.5)]
    for k, (cx, wd, ln) in enumerate(curtains):
        r2 = random.Random(700 + k)
        paths = []
        ns = max(3, int(wd / 0.2))
        for i in range(ns + 1):
            x = cx - wd / 2 + wd * i / ns + r2.uniform(-0.05, 0.05)
            L_ = ln * (0.5 + 0.5 * abs(math.sin(math.pi * (i + 0.3) / (ns + 0.6))) ** 0.6) * r2.uniform(0.7, 1.1)
            pts = [Vector((x, 0.12, 0.25)), Vector((x, -0.03, 0.2))]
            for j in range(1, 6):
                pts.append(Vector((x + 0.06 * math.sin(j * 1.3 + i), -0.06 - 0.02 * math.sin(j + i), 0.2 - L_ * j / 5)))
            paths.append(pts)
        FC.strands(ctx.root, "drape%d" % k, (cx, -0.1, 0.2), paths, 700 + k, card=0.3, per_m=7.0, outward=(0, -1, 0),
                   stem_r=0.0, amp=(0.01, 0.025), phase=k * 0.9,
                   tints=[(0.56, 0.76, 0.44), (0.46, 0.64, 0.38), (0.66, 0.84, 0.5), (0.5, 0.7, 0.4)])
    for k, x in enumerate((-2.65, -1.35, 0.15, 1.45, 2.7)):
        ln = rnd.uniform(2.6, 3.6)
        pts = [Vector((x, -0.12, 0.05))] + [Vector((x + 0.05 * math.sin(i + k), -0.15, 0.05 - ln * i / 5)) for i in range(1, 6)]
        FC.strands(ctx.root, "tendril%d" % k, (x, -0.12, 0.05), [pts], 900 + k, card=0.22, per_m=3.0, outward=(0, -1, 0),
                   stem_r=0.006, amp=(0.015, 0.05), phase=k * 1.3)
    # görüntü için duvar (glb'ye girmez): 4 m taş teras duvarı + üst zemin
    W.preview_box((0, 2.0, -2.0), (LX + 4, 4.0, 4.0), (0.66, 0.60, 0.50), "terrace_wall")
    L.finish(ctx, anim=True, ground_z=-4.0, views=((25, 10), (-150, 25), (0, 2)), closeups=[((-1.5, -0.2, -0.8), 5.0, 20, 8)])


# ====================================================================== 9-10. merdivenler
def stair_core(G, root, p, q, x0, x1, y0, z0, n, R, T, land, m_tread, m_nose, name, fill=True):
    """Düz kol: n rıht; i. basamak üstü z0+(i+1)R, y0+iT..y0+(i+1)T (son basamağın derinliği 'land' — sahanlık).
    Basamaklar dolu kütle (z=0'a kadar, çarpışma kendisi). Kolun üstündeki rampa -colonly. Döner: (y_end, z_top)."""
    for i in range(n):
        zt = z0 + (i + 1) * R
        ya = y0 + i * T
        yb = ya + (land if i == n - 1 else T)
        G.box(m_tread, ((x0 + x1) / 2, (ya + yb) / 2, zt / 2), (x1 - x0, yb - ya, zt), col=True)
        G.box(m_nose, ((x0 + x1) / 2, ya + 0.035, zt - 0.025), (x1 - x0 - 0.01, 0.075, 0.052))
    yt = y0 + (n - 1) * T
    W.ramp(root, name + "_ramp", ((x0 + x1) / 2, y0, z0 + R * 0.5), ((x0 + x1) / 2, yt, z0 + n * R), x1 - x0)
    return y0 + (n - 1) * T + land, z0 + n * R


def cheek(G, p, q, x0, x1, prof, H=0.85, cap=True):
    """Yan yanak duvarı: prof = [(y, z_yüzey)...] boyunca yüzeyden H yükselen dolu taş (zeminden) + başlık."""
    pts = [(prof[0][0], 0.0)] + [(y, z + H) for y, z in prof] + [(prof[-1][0], 0.0)]
    G.xprism(p["stone"], pts, x0, x1, col=True)
    if cap:
        for (ya, za), (yb, zb) in zip(prof[:-1], prof[1:]):
            G.seg_box(p["stone_dk"], Vector(((x0 + x1) / 2, ya, za + H + 0.05)), Vector(((x0 + x1) / 2, yb, zb + H + 0.05)), (x1 - x0) + 0.08, 0.1)


def joint_lines(G, m, x, y0, y1, zmax_fn, step=0.6, side=1):
    """Yanak dış yüzünde yatay derz çizgileri (taş sıraları)."""
    z = step
    while True:
        segs = []
        ys = [y0 + (y1 - y0) * i / 40 for i in range(41)]
        inside = [yy for yy in ys if zmax_fn(yy) > z + 0.1]
        if not inside:
            break
        G.box(m, (x + side * 0.006, (inside[0] + inside[-1]) / 2, z), (0.012, inside[-1] - inside[0], 0.025))
        z += step


def handrail(G, root, m, pts, h=0.9, post_step=1.6):
    """Tırabzan: dikmeler + yuvarlak tutamak (pts = yüzey noktaları dizisi)."""
    pts = [Vector(v) for v in pts]
    for a, b in zip(pts[:-1], pts[1:]):
        d = (b - a); Ln = d.length
        nn = max(1, int(Ln / post_step))
        for i in range(nn + 1):
            c = a.lerp(b, i / nn)
            G.cyl(m, (c.x, c.y, c.z + h / 2), 0.025, h, segs=6)
        G.tube(m, [a + UP * h, b + UP * h], 0.03, segs=6)


def street_stair_8w():
    ctx, G, p, q = new()
    WID = 8.0; R = 0.16; T = 0.29; LAND = 1.54; CW = 0.6
    n1, n2 = 13, 12
    xa, xb = -WID / 2, WID / 2
    y1, z1 = stair_core(G, ctx.root, p, q, xa, xb, 0.0, 0.0, n1, R, T, LAND, q["stone_w"], q["stone_d"], "f1")
    # sahanlık döşeme derzleri
    for k in range(8):
        G.box(q["pave"], (xa + WID * (k + 0.5) / 8, y1 - LAND / 2 - (T / 2 if False else 0), z1 + 0.005), (WID / 8 - 0.04, LAND - 0.1, 0.012))
    y2, z2 = stair_core(G, ctx.root, p, q, xa, xb, y1, z1, n2, R, T, T, q["stone_w"], q["stone_d"], "f2")
    print("STAIR_DESIGN top_y=%.4f top_z=%.4f" % (y2, z2))
    # profil (basamak burun çizgisi) — yanak duvarları + tırabzan
    prof = [(0.0, 0.0), (0.0 + (n1 - 1) * T, z1), (y1, z1), (y1 + (n2 - 1) * T, z2), (y2, z2)]
    for s in (-1, 1):
        x0, x1 = sorted((s * WID / 2, s * (WID / 2 + CW)))
        cheek(G, p, q, x0, x1, [(0.0, 0.25)] + prof[1:], H=0.75)
        # dış yüz taş sıraları
        zf = lambda yy: (min(z2, max(0.25, yy / max(prof[1][0], 1e-6) * z1)) if yy <= y1 else min(z2, z1 + (yy - y1) / ((n2 - 1) * T) * (z2 - z1))) + 0.75
        joint_lines(G, p["stone_dk"], x1 if s > 0 else x0, 0.0, y2, zf, step=0.55, side=s)
        # tırabzan yanak üstünde (iç kenar)
        xr = s * (WID / 2 + 0.12)
        handrail(G, ctx.root, p["wood_dk"], [(xr, 0.15, 0.25 + 0.75), (xr, prof[1][0], z1 + 0.75), (xr, y1, z1 + 0.75), (xr, prof[3][0], z2 + 0.75), (xr, y2 - 0.1, z2 + 0.75)], h=0.35)
        # yanak üstünde taş fenerler: dipte, sahanlıkta, tepede
        xl = s * (WID / 2 + CW / 2)
        G.box(p["stone"], (xl, -0.35, 0.5), (CW + 0.2, 0.7, 1.0), col=True)
        L.toro(G, p, q, (xl, -0.35, 1.0), s=0.62)
        L.toro(G, p, q, (xl, y1 - LAND / 2, z1 + 0.85), s=0.62)
        L.toro(G, p, q, (xl, y2 - 0.45, z2 + 0.85), s=0.62)
    # orta tırabzan (8 m geniş merdivende ikiye böler)
    handrail(G, ctx.root, p["metal"], [(0, 0.2, 0.16), (0, prof[1][0], z1), (0, y1 - 0.2, z1)], h=0.9, post_step=1.4)
    handrail(G, ctx.root, p["metal"], [(0, y1 + 0.1, z1), (0, prof[3][0], z2)], h=0.9, post_step=1.4)
    for (a, b) in (((0, 0.2, 0.16), (0, y1 - 0.2, z1)), ((0, y1 + 0.1, z1), (0, prof[3][0], z2))):
        KN.colonly_box(ctx.root, "midrail", (Vector(a) + Vector(b)) / 2 + UP * 0.5, Vector((0, 1, 0)), (Vector(b).y - Vector(a).y, 0.08, abs(b[2] - a[2]) + 1.0))
    # üst sahanlık (2026-12-24, oyuncu: "merdiven yere oturmuyor"): set kenarında arazi 2-5 m'lik bir üçgenle aşağı iniyor, merdivenin tepesiyle
    # yol arasında çukur kalıyordu. Taş döşeli, bordürlü düzlük merdivenden duvarların arkasına uzanır, araziyle aynı kotta biter.
    HW, DER = 6.6, 5.6
    G.box(q["stone_w2"], (0, y2 + DER / 2, z2 - 1.0), (WID + 2 * CW, DER, 2.0), col=True)
    G.box(q["stone_w2"], (0, y2 + (DER + 0.5) / 2, z2 - 1.02), (2 * HW, DER - 0.5, 2.0), col=True)
    for s in (-1, 1): G.box(p["stone"], (s * (HW - 0.16), y2 + (DER + 0.5) / 2, z2 - 0.1), (0.32, DER - 0.5, 0.3))
    G.box(p["stone"], (0, y2 + DER - 0.16, z2 - 0.1), (2 * HW, 0.32, 0.3))
    rnd = random.Random(8); y = y2 + 0.06
    for sira, d in enumerate((0.92, 1.1, 0.98, 1.12, 1.1)):
        w = HW - 0.36 if y > y2 + 0.5 else WID / 2 + CW - 0.04
        x = -w; ilk = True
        while x < w - 0.05:
            u = min(w - x, (0.8 if ilk and sira % 2 else 1.0) * rnd.uniform(1.25, 1.75)); ilk = False
            if w - x - u < 0.5: u = w - x
            G.box(q["pave"], (x + u / 2, y + d / 2, z2 + 0.012), (u - 0.05, d - 0.05, 0.05)); x += u
        y += d
    L.finish(ctx, anim=False, views=((35, 22), (-130, 18), (90, 20)), closeups=[((0, 7.0, 3.5), 9.0, 200, 25), ((0, 1.0, 0.5), 8.0, 15, 15)])


def hill_stair_long():
    ctx, G, p, q = new()
    rnd = random.Random(23)
    R = 13.0 / 80; T = 0.34; LAND = 3.0; TOPL = 2.5
    FW = 6.0; CW = 0.5
    flights = [27, 27, 26]
    xs = [-3.25, 3.25, -3.25]      # kol ekseni: sol, sağ, sol (zikzak)
    XL, XR = -6.25 - CW, 6.25 + CW
    y = 0.0; z = 0.0
    lands = []
    for fi, n in enumerate(flights):
        cx = xs[fi]
        x0, x1 = cx - FW / 2, cx + FW / 2
        last = fi == len(flights) - 1
        y_end, z_top = stair_core(G, ctx.root, p, q, x0, x1, y, z, n, R, T, TOPL if last else LAND, q["stone_w"], q["stone_d"], "f%d" % fi)
        yl0 = y + (n - 1) * T
        lands.append((fi, cx, y, z, yl0, y_end, z_top))
        # sahanlık / üst düzlük: tam genişlik (iki kol arası geçiş), dolu kütle
        ox = xs[fi + 1] if not last else -cx
        lx0, lx1 = sorted((x1 if cx < 0 else x0, ox + FW / 2 if ox > 0 else ox - FW / 2))
        G.box(q["stone_w2"], ((lx0 + lx1) / 2, (yl0 + y_end) / 2, z_top / 2), (lx1 - lx0, y_end - yl0, z_top), col=True)
        for k in range(10):
            G.box(q["pave"], (-6.25 + 12.5 * (k + 0.5) / 10, (yl0 + y_end) / 2, z_top + 0.005), (12.5 / 10 - 0.05, y_end - yl0 - 0.1, 0.012))
        y, z = y_end, z_top
    print("STAIR_DESIGN top_y=%.4f top_z=%.4f" % (y, z))
    Y_END = y
    # kolun yanındaki ekili şev: kolun karşı yarısında, yüzeyi kol çizgisinin 0,35 m altında (çimen + çalı, yürünür)
    for fi, cx, ya, za, yl0, ye, zt in lands:
        bx = -cx
        bx0, bx1 = bx - FW / 2, bx + FW / 2
        bxa, bxb = (0.25, 6.25) if bx > 0 else (-6.25, -0.25)
        base = max(0.25, za + 0.25)
        G.xprism(q["grass"], [(ya, 0.0), (ya, base), (yl0, zt - 0.12), (yl0, 0.0)], bxa, bxb, col=True)
        if za > 0:            # alt sahanlığa bakan şev ön yüzü taş
            G.box(p["stone"], (bx, ya + 0.1, (za + 0.25) / 2), (FW, 0.2, za + 0.25), col=True)
        # kol ile şev arası orta yanak duvarı (x -0,25..0,25): kol çizgisinin 0,35 m üstü
        G.xprism(p["stone"], [(ya, 0.0), (ya, za + 0.16 + 0.35), (yl0, zt + 0.35), (yl0, 0.0)], -0.25, 0.25, col=True)
        G.seg_box(p["stone_dk"], Vector((0, ya, za + 0.16 + 0.4)), Vector((0, yl0, zt + 0.4)), 0.58, 0.1)
        # şeve çalılar, çimen tutamları
        nsh = 3
        for k in range(nsh):
            t = (k + 0.5) / nsh
            yy = ya + (yl0 - ya) * t
            zz = max(0.25, za + 0.25) + (zt - 0.12 - max(0.25, za + 0.25)) * t
            L.shrub_sway(ctx.root, p, q, (bx + rnd.uniform(-1.8, 1.8), yy, zz - 0.05), rnd.uniform(0.45, 0.65), 600 + fi * 10 + k, phase=k * 0.8 + fi,
                         flowers=[q["fl_pink"], q["fl_white"]] if (k + fi) % 2 else None, n=3)
        # şevin ortasında küçük ağaç (salınır): sakura / momiji fidanı / sakura
        tt = 0.55; ty = ya + (yl0 - ya) * tt; tz = base + (zt - 0.12 - base) * tt
        L.tree(G, ctx.root, p, q, (bx + (1.4 if fi % 2 else -1.4), ty, tz - 0.05), 3.4 if fi != 1 else 2.8,
               "sakura" if fi != 1 else "maple_red", 650 + fi, phase=fi * 1.7, amp=0.015)
        # kol boyunca yanak fenerleri: kol ortasında ve sahanlıkta
        for t in (0.5,):
            yy = ya + (yl0 - ya) * t; zz = za + (zt - za) * t
            for ex in (cx - FW / 2 - 0.0, cx + FW / 2):
                pass
    # dış yanak duvarları (x = ±6,25..±6,75) boyunca: basamak çizgisi + 0,8 m
    prof = []
    for fi, cx, ya, za, yl0, ye, zt in lands:
        prof += [(ya, max(za, 0.0)), (yl0, zt), (ye, zt)]
    for s in (-1, 1):
        x0, x1 = sorted((s * 6.25, s * (6.25 + CW)))
        cheek(G, p, q, x0, x1, prof, H=0.8)
        xr = s * (6.25 - 0.12)
        hp = [(xr, max(0.15, yy), zz + 0.0) for yy, zz in prof]
        # tırabzan yalnız merdiven kolunun bulunduğu tarafta (diğer tarafta şev)
        for fi, cx, ya, za, yl0, ye, zt in lands:
            if (cx < 0) == (s < 0):
                handrail(G, ctx.root, p["wood_dk"], [(xr, ya + 0.15, za + 0.16), (xr, yl0, zt)], h=0.9)
                KN.colonly_box(ctx.root, "hr", Vector((xr, (ya + yl0) / 2, (za + zt) / 2 + 0.6)), Vector((0, 1, 0)), (yl0 - ya, 0.08, zt - za + 1.2))
    # kol ile şev arasındaki iç yanak (x = 0 hattı) boyunca tırabzan
    for fi, cx, ya, za, yl0, ye, zt in lands:
        handrail(G, ctx.root, p["metal"], [(0.0, ya + 0.2, za + 0.16 + 0.35), (0.0, yl0, zt + 0.35)], h=0.75)
    # fenerler: dipte iki yanda, her sahanlıkta iki uçta, tepede iki yanda (yanak üstünde)
    for s in (-1, 1):
        xl = s * (6.25 + CW / 2)
        G.box(p["stone"], (xl, -0.4, 0.55), (CW + 0.3, 0.8, 1.1), col=True)
        L.toro(G, p, q, (xl, -0.4, 1.1), s=0.7)
        for fi, cx, ya, za, yl0, ye, zt in lands:
            L.toro(G, p, q, (xl, (yl0 + ye) / 2, zt + 0.8 + 0.05), s=0.7)
            yy = (ya + yl0) / 2; zz = (za + zt) / 2
            L.toro(G, p, q, (xl, yy, zz + 0.8 + 0.05), s=0.6)
    # dibe iki salınan çalı
    for k, s in enumerate((-1, 1)):
        L.shrub_sway(ctx.root, p, q, (s * 7.6, 0.3, 0.0), 0.6, 700 + k, phase=k)
    L.finish(ctx, anim=True, views=((35, 26), (-130, 22), (90, 22)), closeups=[((0, 10.0, 4.0), 14.0, 205, 30), ((0, 2.0, 1.0), 10.0, 20, 18)])


FN = {"garden_wall": lambda: garden_wall(False), "garden_wall_gate": lambda: garden_wall(True), "bamboo_fence": bamboo_fence,
      "hedge_row": hedge_row, "flower_bed": flower_bed, "park_pavilion": park_pavilion, "pocket_park": pocket_park,
      "small_shrine": small_shrine, "terrace_planter": terrace_planter, "street_stair_8w": street_stair_8w,
      "hill_stair_long": hill_stair_long}
# kartlı flora yoğunluğu (bütçe: prop <= 5k, park / merdiven <= 15k üçgen)
FC.DENS = {"garden_wall": 0.45, "garden_wall_gate": 0.3, "flower_bed": 0.3, "park_pavilion": 0.5, "pocket_park": 0.28,
           "small_shrine": 0.3, "terrace_planter": 0.35, "hill_stair_long": 0.26, "hedge_row": 1.0}.get(V, 1.0)
FN[V]()
