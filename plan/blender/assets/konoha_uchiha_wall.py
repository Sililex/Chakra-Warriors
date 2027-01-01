"""Uchiha semti alçak suru: düz parça (8 m) ve armalı kapı (8 m modül). 02_KONOHA §4.4 "kendi alçak suru, yelpaze arması".
Kaynak: refs/konoha/Uchiha_Clan_massacre.png (semt sınırında beyaz sıvalı duvar + büyük yelpaze arması),
refs/konoha/Naka_Shrine.png (koyu kiremit başlıklı geleneksel duvar), Japon geleneksel tsuiji-bei (sıvalı duvar +
kiremit başlık + taş temel) ve yakuimon kapı (iki ana dikme, beşik saçak, açık iki kanat).
straight: taş temel + beyaz sıva duvar (2,4 m) + koyu ahşap dikmeler + iki yana kiremit başlık; her 4 m'de bir arma (dış yüz).
gate: 3,6 m açıklık, kalın dikmeler + kiriş + kiremit beşik saçak, kiriş üstünde büyük arma levhası, içe açılmış iki
ahşap kanat, saçak altında kancalı iki kâğıt fener (salınır); iki yanda 2,2 m duvar parçası (düz parçayla birleşir).
Modül: X boyunca -4..+4, dış yüz -Y; orijin = parça ortası zemin. Kullanım: blender -b --python konoha_uchiha_wall.py -- straight|gate
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _konoha_new_kit as KN
import asset_kit as K
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V = argv[0] if argv else "straight"
NAME = "konoha_uchiha_wall_" + V
ctx = KN.Ctx(NAME, "dark")
G, p, m = ctx.G, ctx.p, ctx.m
pw = p["plaster_w"]
up = Vector((0, 0, 1))
T = 0.45
WH = 2.4


def wall_run(x0, x1, crest_xs=()):
    G.box(p["stone_dk"], ((x0 + x1) / 2, 0, 0.25), (x1 - x0, T + 0.2, 0.5), col=True)
    G.box(p["stone"], ((x0 + x1) / 2, 0, 0.52), (x1 - x0, T + 0.24, 0.05))
    G.box(pw, ((x0 + x1) / 2, 0, (0.5 + WH) / 2), (x1 - x0, T, WH - 0.5), col=True)
    # dikmeler (iki yüzde, 2 m aralık)
    n = max(1, int(round((x1 - x0) / 2.0)))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        x = min(max(x, x0 + 0.08), x1 - 0.08)
        for s in (-1, 1):
            G.box(p["wood_dk"], (x, s * (T / 2 + 0.03), (0.55 + WH) / 2), (0.14, 0.06, WH - 0.55))
    for s in (-1, 1):
        G.box(p["wood_dk"], ((x0 + x1) / 2, s * (T / 2 + 0.035), WH - 0.18), (x1 - x0, 0.07, 0.1))
    # kiremit başlık: iki yana eğik + mahya
    for s in (-1, 1):
        G.xprism(ctx.tile, [(0, WH + 0.42), (s * (T / 2 + 0.38), WH + 0.05), (s * (T / 2 + 0.38), WH - 0.05), (0, WH + 0.3)], x0 - 0.02, x1 + 0.02, col=True)
        k = int((x1 - x0) / 0.26)
        for i in range(k + 1):
            x = x0 + 0.05 + (x1 - x0 - 0.1) * i / k
            G._rib(ctx.rib, Vector((x, 0, WH + 0.42)), Vector((x, s * (T / 2 + 0.38), WH + 0.05)), 0.09, 0.06)
    G.box(ctx.rib, ((x0 + x1) / 2, 0, WH + 0.5), (x1 - x0 + 0.04, 0.26, 0.18))
    G.box(pw, ((x0 + x1) / 2, 0, WH + 0.04), (x1 - x0, T + 0.1, 0.18))
    for x in crest_xs:
        KN.fan_crest(G, m, Vector((x, -T / 2 - 0.01, 1.62)), (1, 0, 0), (0, -1, 0), 0.4, depth=0.03)


if V == "straight":
    wall_run(-4.0, 4.0, crest_xs=(-3.0, 1.0))
    KN.finish(ctx, anim=False)
elif V == "corner":   # köşe direği: iki duvarın başlığı köşede birleşmiyor, arada çentik kalıyordu (2026-12-23)
    G.box(p["stone_dk"], (0, 0, 0.2), (0.95, 0.95, 1.0), col=True)
    G.box(p["stone"], (0, 0, 0.72), (1.0, 1.0, 0.06))
    G.box(pw, (0, 0, (0.7 + WH + 0.2) / 2), (0.74, 0.74, WH + 0.2 - 0.7), col=True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.box(p["wood_dk"], (sx * 0.34, sy * 0.34, (0.75 + WH + 0.2) / 2), (0.14, 0.14, WH + 0.2 - 0.75))
    for a in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        G.box(p["wood_dk"], (a[0] * 0.38, a[1] * 0.38, WH + 0.12), (0.8 if a[0] == 0 else 0.08, 0.8 if a[1] == 0 else 0.08, 0.16))
    G.roof(ctx.tile, ctx.rib, 0, 0, WH + 0.2, 0.8, 0.8, 0.62, ov=0.42, kind='hip', rib=0.2, rib_w=0.08, rib_h=0.05)
    G.box(ctx.rib, (0, 0, WH + 0.88), (0.26, 0.26, 0.2))
    KN.finish(ctx, anim=False)
else:
    OW = 3.6               # açıklık
    PX = OW / 2 + 0.2      # dikme ekseni
    wall_run(-4.0, -PX - 0.2, crest_xs=())
    wall_run(PX + 0.2, 4.0, crest_xs=())
    GH = 3.4               # kiriş altı
    for s in (-1, 1):
        x = s * PX
        G.box(p["stone"], (x, 0, 0.2), (0.75, 0.75, 0.4), col=True)
        G.box(p["wood_dk"], (x, 0, (0.4 + GH + 0.4) / 2), (0.4, 0.4, GH + 0.4 - 0.4 + 0.02), col=True)
        # arka destek dikmesi (hikae-bashira) + bağ kirişi
        G.box(p["stone"], (x, 1.3, 0.15), (0.45, 0.45, 0.3), col=True)
        G.box(p["wood_dk"], (x, 1.3, 1.35), (0.22, 0.22, 2.4), col=True)
        G.box(p["wood_dk"], (x, 0.65, 2.3), (0.14, 1.5, 0.18))
        # metal kuşak
        for z in (0.6, GH - 0.2):
            G.box(p["metal"], (x, 0, z), (0.44, 0.44, 0.08))
    # üst kiriş (kabuki) + ikinci kiriş
    G.box(p["wood_dk"], (0, 0, GH + 0.2), (2 * PX + 1.2, 0.45, 0.4), col=True)
    G.box(p["wood_dk"], (0, 0, GH + 0.75), (2 * PX + 0.6, 0.35, 0.25))
    for x in (-1.0, 0.0, 1.0):
        G.box(p["wood_dk"], (x, 0, GH + 0.52), (0.2, 0.3, 0.3))
    # beşik saçak (kapı üstü, Y yönünde iner, mahya X boyunca)
    G.roof(ctx.tile, ctx.rib, 0, 0, GH + 1.0, 2 * PX + 0.6, 1.0, 1.15, ov=0.75, kind='gable', rib=0.28, rib_w=0.1, rib_h=0.06)
    for s in (-1, 1):   # alın üçgeni (koyu ahşap)
        G.xprism(p["wood_dk"], [(-0.9, GH + 0.95), (0.9, GH + 0.95), (0, GH + 1.95)], s * (PX + 0.42) - 0.06, s * (PX + 0.42) + 0.06)
    # arma levhası (kiriş önünde)
    G.box(pw, (0, -0.3, GH + 0.25), (1.3, 0.06, 0.95 * 0 + 0.9))
    G.box(p["wood_dk"], (0, -0.31, GH + 0.25), (1.42, 0.05, 1.02))
    G.box(pw, (0, -0.34, GH + 0.25), (1.26, 0.04, 0.86))
    KN.fan_crest(G, m, Vector((0, -0.36, GH + 0.38)), (1, 0, 0), (0, -1, 0), 0.26, depth=0.03)
    # içe açılmış iki ahşap kanat (kanat başına çerçeve + tahtalar + çivi başları)
    for s in (-1, 1):
        hinge = Vector((s * (PX - 0.22), 0.2, 0))
        ang = math.radians(78)
        dirv = Vector((-s * math.cos(ang), math.sin(ang), 0))
        L = OW / 2 - 0.05
        c = hinge + dirv * (L / 2)
        G.obox(p["wood"], c + up * 1.62, dirv, up, (L, 3.0, 0.09), col=True)
        for z in (0.35, 1.6, 2.85):
            G.obox(p["wood_dk"], c + up * (0.12 + z) + Vector((0, 0, 0)) + dirv.cross(up) * 0.06, dirv, up, (L, 0.14, 0.05))
            for k in range(5):
                G.obox(p["metal"], hinge + dirv * (0.15 + k * (L - 0.3) / 4) + up * (0.12 + z) + dirv.cross(up) * 0.09, dirv, up, (0.05, 0.05, 0.03))
        for e in (0.05, L - 0.05):
            G.obox(p["wood_dk"], hinge + dirv * e + up * 1.62 + dirv.cross(up) * 0.06, dirv, up, (0.1, 3.0, 0.05))
    # eşik taşı + ramp yok (düz)
    G.box(p["stone"], (0, 0, 0.04), (OW, 0.6, 0.08))
    # fener kancaları (saçak altı kirişten) + asılı fenerler
    for s, ph in ((-1, 0.0), (1, 1.7)):
        hook_pt = Vector((s * (PX - 0.55), -0.5, GH + 0.95))
        G.box(p["wood_dk"], (hook_pt.x, -0.35, GH + 1.0), (0.08, 0.5, 0.08))
        G.box(p["metal"], (hook_pt.x, hook_pt.y, hook_pt.z - 0.06), (0.03, 0.03, 0.12))
        KN.hang_lantern(ctx.root, "lantern%d" % (s + 1), (hook_pt.x, hook_pt.y, hook_pt.z - 0.12), p, r=0.22, h=0.55, red=False, seed=4 + s, phase=ph)
    KN.finish(ctx, anim=True, closeups=[((0, 0, 2.4), 9.0, 15, 8)])
