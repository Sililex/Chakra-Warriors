"""UZUSHIO — yıkık ev duvarları (cities2.txt uzushio: "Yalnız harabe ... yaşayan mahalle yok"; tarif: koyu taş çekirdek + kireç
dış kat + kiremit kırığı). Kanon: refs/villages_small/uzushio/Uzushio.png — çok katlı, sıcak bej-turuncu sıvalı kagir yapı
kalıntıları, kırık sütunlarda girdap oymaları; Uzumaki_Clan_Temple.png — çatlak taş, yıkık merdiven.
Varyant a: iki katlı köşe evi — L biçimli iki duvar (uzun duvar 6,4'e kadar ayakta, kat kirişi yuvaları + iki sıra pencere,
  kısa duvar kırık alçalır), köşede ayakta kalmış üst kat döşeme parçası (kiriş + döşeme; yürünür, ayrı çarpışma), içeride
  yere oturan moloz + kiremit kırığı yığını, bir ucu yerde bir ucu duvar kırığına dayalı düşmüş çatı kirişi, pencereden
  sarkan yırtık perde, sarmaşıklar.
Varyant b: tek katlı ev — dört duvarın alt kısmı (kapı gözü taş lentolu, pencere gözleri), içinde ocak taşı, çökmüş çatının
  kiremit yığını, yere düşmüş girdap oymalı taş sütun (iki parça), kapıda yırtık kırmızı bez, sarmaşıklar.
Zemin: çatlak taş döşeme (eksik plakalarda toprak/çim). Hareket: yırtık bezler ve sarmaşıklar rüzgârla salınır.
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

V = RK.variant('a')
NAME = "uzushio_house_ruin_" + V
root, P, an, cx = S.setup(NAME, 'kiyi')
S.village(P, 'uzushio')
T = 0.55
rnd = random.Random(5 if V == 'a' else 9)
soil = K.mat("M_uzu_soil", (0.42, 0.40, 0.28))
pave = K.mat("M_uzu_pave", (0.62, 0.57, 0.50)); pave2 = K.mat("M_uzu_pave2", (0.52, 0.48, 0.43))


def paving(x0, x1, y0, y1, holes_frac=0.12):
    K.box(root, "soil", ((x0 + x1) / 2, (y0 + y1) / 2, -0.06), (x1 - x0, y1 - y0, 0.12), soil)
    bm = bmesh.new()
    for i in range(int((x1 - x0) / 1.0)):
        for j in range(int((y1 - y0) / 1.0)):
            if rnd.random() < holes_frac:
                continue
            c = Vector((x0 + 0.5 + i, y0 + 0.5 + j, 0.02 + rnd.uniform(-0.015, 0.02)))
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(rnd.uniform(-0.05, 0.05), 4, 'Z') @
                                  Matrix.Rotation(rnd.uniform(-0.03, 0.03), 4, 'X') @ Matrix.Diagonal(Vector((0.94, 0.94, 0.06, 1))))
    o = S.obj_from_bm(root, "pave", bm, pave)
    S.colonly(root, "ground_c", ((x0 + x1) / 2, (y0 + y1) / 2, -0.1), (x1 - x0, y1 - y0, 0.2))
    return o


if V == 'a':
    # duvarlar: uzun duvar (y = 0, x 0..9) ve kısa duvar (x = 0, y 0..7) — köşe (0,0)
    paving(-3.0, 11.0, -3.0, 9.0)
    top_a = [(0, 6.6), (2.4, 6.6), (3.1, 5.9), (4.4, 6.1), (5.0, 4.6), (6.3, 4.2), (7.0, 2.6), (8.2, 2.1), (9.0, 1.3)]
    S.ruin_wall(root, "wall_long", (0, 0), (9.0, 0), 0.0, top_a, T, P, seed=3,
                holes=[(1.0, 2.0, 0.9, 2.3), (4.0, 5.0, 0.9, 2.3), (6.6, 7.6, 0.0, 2.2), (1.1, 1.9, 4.0, 5.3), (4.0, 4.9, 4.0, 5.1)])
    for (u0, u1, z) in ((1.0, 2.0, 2.3), (4.0, 5.0, 2.3), (6.6, 7.6, 2.2), (1.1, 1.9, 5.3)):
        S.lintel(root, "lin%d" % int(u0 * 10 + z), (0, 0), (9.0, 0), u0, u1, z, T, P['core2'])
    top_b = [(0, 6.6), (1.3, 6.4), (2.0, 4.9), (3.2, 4.4), (3.9, 2.8), (5.2, 2.3), (6.0, 1.1), (7.0, 0.8)]
    S.ruin_wall(root, "wall_short", (0, T / 2), (0, 7.0), 0.0, top_b, T, P, seed=7, holes=[(2.5, 3.4, 0.9, 2.2)])
    S.lintel(root, "lin_s", (0, T / 2), (0, 7.0), 2.5, 3.4, 2.2, T, P['core2'])
    # kat kirişi yuvaları (uzun duvar iç yüzü, 3,2) + köşede kalmış üst kat döşemesi
    for k in range(5):
        x = 0.9 + k * 1.6
        K.box(root, "pocket%d" % k, (x, T / 2 + 0.01, 3.25), (0.26, 0.04, 0.3), P['mask_dk'])
    FZ = 3.3
    for k, x in enumerate((0.9, 2.5)):
        PH.beam(root, "joist%d" % k, (x, T / 2 - 0.1, FZ - 0.15), (x, 2.6, FZ - 0.15), 0.24, 0.28, P['wood_dk'])
    PH.beam(root, "joist_broken", (4.1, T / 2 - 0.1, FZ - 0.15), (4.1, 1.5, FZ - 0.35), 0.24, 0.28, P['wood_dk'])
    S.deck(root, "upper", T / 2, 3.0, T / 2, 2.4, FZ, [P['wood'], P['wood_dk']], along='Y', step=0.3, seed=4, col=False)
    S.colonly(root, "upper_c", ((T / 2 + 3.0) / 2, (T / 2 + 2.4) / 2, FZ - 0.05), (3.0 - T / 2, 2.4 - T / 2, 0.14))
    for k in range(4):     # kırık uçtan sarkan döşeme tahtaları
        K.box(root, "dangle%d" % k, (0.6 + 0.6 * k, 2.4 + 0.1 + 0.1 * k, FZ - 0.25 - 0.1 * k), (0.28, 0.6, 0.04), P['wood'], rot=(-0.6 - 0.15 * k, 0, 0))
    # içeride moloz yığını + düşmüş çatı kirişi (yerden duvar kırığına)
    S.rubble(root, "rub_in", (4.0, 3.5), (2.6, 2.0), 26, 4, [P['core'], P['core2'], P['lime']], shards=[P['tile'], P['tile_dk']], nshard=22)
    RK.rock(root, "mound", (4.3, 3.6, -0.2), 1.1, P['core2'], seed=3, flat=0.45, col=True)
    PH.beam(root, "fallen_beam", (7.6, 5.0, 0.15), (3.0, T / 2 + 0.15, 5.0), 0.26, 0.3, P['wood_dk'], col=True)
    S.rubble(root, "rub_out", (5.0, -1.6), (3.5, 0.9), 14, 8, [P['core'], P['lime'], P['lime2']], shards=[P['tile']], nshard=8)
    # pencereden sarkan yırtık perde (üst pencere)
    cl = S.torn_cloth(root, "curtain", 0.7, 1.4, 4, 6, P['cloth_t'], origin=(1.5, -T / 2 - 0.04, 5.2), seed=2)
    an.sheet("curtain", cl, (1.15, -T / 2 - 0.04, 5.2), (1.85, -T / 2 - 0.04, 5.2), 1.4, cols=2, nseg=4, amp=14.0, k=1, lag=0.8, col_lag=0.5)
    for i, (x, z) in enumerate(((0.4, 6.5), (3.4, 5.9), (6.0, 4.3))):
        S.ivy(root, an, "ivy%d" % i, (x, -T / 2 - 0.02, z), P, n=5 + i, drop=0.5, out=(0, -1), phase=i * 1.1)
    S.ivy(root, an, "ivy_s", (-T / 2 - 0.02, 1.0, 6.3), P, n=7, drop=0.5, out=(-1, 0), phase=2.0)
    RK.figure(cx, "fig_in", 5.5, 4.5, 0.0)
    RK.figure(cx, "fig_up", 1.5, 1.4, FZ)
    RK.finish(root, NAME, an, view=(-35, 18), zoom=0.85, details=(
        ("detail_face", (3.0, -8.0, 3.5), (3.0, 0.0, 3.2), 32),
        ("detail_inside", (8.5, 7.5, 4.0), (2.5, 1.5, 2.0), 30),
    ))
else:
    paving(-3.0, 10.0, -3.0, 9.0)
    X0, X1, Y0, Y1 = 0.0, 7.0, 0.0, 6.0
    S.ruin_wall(root, "w_front", (X0, Y0), (X1, Y0), 0.0, [(0, 2.9), (1.2, 3.1), (2.0, 2.4), (4.6, 2.6), (5.4, 1.6), (7.0, 1.2)], T, P, seed=2,
                holes=[(1.4, 2.5, 0.0, 2.15), (4.0, 4.9, 0.9, 2.0)])
    S.lintel(root, "lin_d", (X0, Y0), (X1, Y0), 1.4, 2.5, 2.15, T, P['core2'])
    S.ruin_wall(root, "w_right", (X1, Y0 + T / 2), (X1, Y1), 0.0, [(0, 1.3), (1.6, 1.0), (2.6, 0.5), (3.8, 0.7), (5.6, 0.9)], T, P, seed=4)
    S.ruin_wall(root, "w_back", (X1, Y1), (X0, Y1), 0.0, [(0, 1.0), (2.0, 1.7), (3.4, 3.2), (5.0, 3.4), (7.0, 3.6)], T, P, seed=6,
                holes=[(4.3, 5.2, 1.0, 2.0)])
    S.ruin_wall(root, "w_left", (X0, Y1), (X0, Y0 + T / 2), 0.0, [(0, 3.6), (1.8, 3.4), (3.2, 2.2), (4.6, 2.9), (5.6, 2.7)], T, P, seed=8,
                holes=[(1.8, 2.8, 0.9, 2.0)])
    # ocak (sol arka köşe) + kiremit yığını + düşmüş girdap sütunu
    RK.block(root, "hearth", 0.4, 1.8, 4.3, 5.6, 0.0, 0.5, P['core2'])
    K.box(root, "hearth_pit", (1.1, 4.95, 0.47), (0.9, 0.8, 0.08), P['mask_dk'])
    S.rubble(root, "tiles", (4.0, 3.4), (2.0, 1.6), 14, 3, [P['core'], P['lime']], shards=[P['tile'], P['tile_dk']], nshard=40)
    RK.rock(root, "tile_mound", (4.2, 3.6, -0.25), 1.0, P['tile_dk'], seed=7, flat=0.4, col=True)
    for k, (c, yaw, L) in enumerate((((8.4, 2.0, 0.42), 0.4, 2.4), ((8.0, 5.0, 0.42), 1.5, 1.6))):
        dirv = Vector((math.cos(yaw), math.sin(yaw), 0))
        p0 = Vector(c) - dirv * L / 2; p1 = Vector(c) + dirv * L / 2
        col = K.cyl(root, "pillar%d" % k, (0, 0, 0), 0.42, L, P['lime'], segs=12, col=True, axis='X')
        col.data.transform(Matrix.Translation(Vector(c)) @ Matrix.Rotation(yaw, 4, 'Z'))
        # girdap oyması (sütun yan yüzünde, yukarı bakan)
        S.spiral(root, "pspiral%d" % k, (c[0], c[1], c[2] + 0.42), dirv, (-dirv.y, dirv.x, 0), (0, 0, 1), 0.32, 2.2, 0.06, 0.03, P['red'])
    K.cyl(root, "pillar_base", (8.6, 0.2, 0.25), 0.55, 0.5, P['core2'], segs=12, col=True)
    K.cyl(root, "pillar_stump", (8.6, 0.2, 0.85), 0.42, 0.7, P['lime'], segs=12, col=True)
    S.rubble(root, "rub_out", (3.0, -1.4), (3.0, 0.8), 12, 5, [P['core'], P['lime2']], shards=[P['tile']], nshard=8)
    cl = S.torn_cloth(root, "door_cloth", 1.0, 1.4, 5, 5, P['cloth_t'], origin=(1.95, -T / 2 - 0.04, 2.1), seed=4)
    an.sheet("door_cloth", cl, (1.45, -T / 2 - 0.04, 2.1), (2.45, -T / 2 - 0.04, 2.1), 1.4, cols=3, nseg=3, amp=14.0, k=1, lag=0.8, col_lag=0.5)
    for i, (x, z) in enumerate(((0.6, 2.9), (4.8, 2.6))):
        S.ivy(root, an, "ivy%d" % i, (x, -T / 2 - 0.02, z), P, n=4, drop=0.5, out=(0, -1), phase=i * 1.3)
    S.ivy(root, an, "ivy_l", (-T / 2 - 0.02, 4.0, 3.3), P, n=5, drop=0.5, out=(-1, 0), phase=2.2)
    RK.figure(cx, "fig_in", 3.0, 2.0, 0.0)
    RK.figure(cx, "fig_out", 9.5, 3.5, 0.0)
    RK.finish(root, NAME, an, view=(-35, 22), zoom=0.85, details=(
        ("detail_door", (2.5, -7.0, 2.0), (2.5, 0.0, 1.4), 32),
        ("detail_pillar", (11.0, -1.0, 2.5), (8.0, 3.0, 0.5), 30),
    ))
