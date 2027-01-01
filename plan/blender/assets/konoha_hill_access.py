"""Hastane Tepesi (K2b, 14 m kaya sırtı) çıkışları, 02_KONOHA §3 "tepeye üç taraftan merdiven, bir rampa (sedye)".
Kaynak: refs/konoha/Konoha_Hospital.png + refs/konoha_kat/Konoha_Hospital_rebuilt.png (hastane önü açık taş zemin, alçak
taş korkuluk), konoha_cliff_stair / konoha_wall_stair (onaylı taş basamak dili: sıcak bej taş blok + koyu burun şeridi,
dolu alt kütle, sahanlık), Japon tapınak merdivenlerindeki taş fenerler (tōrō).
stair: 5 m genişlikte taş merdiven, 13 m yükselir, 80 rıht (16,25 cm) x 34 cm, 6 kol + 5 sahanlık (2,4 m), toplam ~39 m;
  iki yanda basamakla yükselen taş korkuluk duvarı (başlıklı), her sahanlıkta iki yanda taş fener (tōrō, ateş
  kutusunda ışıklı kâğıt pencere). Basamaklar dolu kütle (çarpışma kendisi), her kolun altında rampa (-colonly).
ramp: sedye rampası, eğim 1:8, 13 m yükselir: 4 zikzak kol x 26 m (2,4 m genişlik, beton yüzey + taş bordür), uçlarda
  2,6 m düz dönüş sahanlıkları, iki yanda boyalı demir boru korkuluk (tutamak), kollar dolu taş kütle.
Orijin = ilk basamağın / rampanın alt önü ortası, z=0; çıkış +Y yönünde (ön yüz -Y).
Kullanım: blender -b --python konoha_hill_access.py -- stair|ramp
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import asset_kit as K
import _konoha_wall_kit as W
import _konoha_new_kit as KN

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V = argv[0] if argv else "stair"
NAME = "konoha_hill_" + V
root, G = W.setup(NAME)
p = W.pal()
glow = K.mat("M_lantern_glow_paper", (1.0, 0.90, 0.70), emit=(1.0, 0.78, 0.45))
glow.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.0
UP = Vector((0, 0, 1))


def toro(c, s=1.0):
    """Taş fener: kaide, sütun, ateş kutusu (dört yüzde ışıklı pencere), kırma başlık, tepe topuzu."""
    x, y, z = c
    G.box(p["stone_d"], (x, y, z + 0.1 * s), (0.7 * s, 0.7 * s, 0.2 * s), col=True)
    G.cyl(p["stone"], (x, y, z + 0.65 * s), 0.13 * s, 0.9 * s, segs=8, col=True)
    G.box(p["stone_d"], (x, y, z + 1.15 * s), (0.6 * s, 0.6 * s, 0.12 * s))
    G.box(p["stone"], (x, y, z + 1.45 * s), (0.44 * s, 0.44 * s, 0.48 * s))
    for (dx, dy, sx, sy) in ((0, -0.225, 0.22, 0.02), (0, 0.225, 0.22, 0.02), (-0.225, 0, 0.02, 0.22), (0.225, 0, 0.02, 0.22)):
        G.box(glow, (x + dx * s, y + dy * s, z + 1.46 * s), (sx * s, sy * s, 0.26 * s))
    G.hull(p["stone_d"], [Vector((x + a * 0.42 * s, y + b * 0.42 * s, z + 1.72 * s)) for a in (-1, 1) for b in (-1, 1)] +
           [Vector((x + a * 0.42 * s, y + b * 0.42 * s, z + 1.78 * s)) for a in (-1, 1) for b in (-1, 1)] +
           [Vector((x, y, z + 2.02 * s))])
    G.sphere(p["stone"], (x, y, z + 2.1 * s), 0.08 * s, segs=8, rings=5)


if V == "stair":
    WID = 5.0
    R = 13.0 / 80
    T = 0.34
    LAND = 2.4
    flights = [14, 14, 13, 13, 13, 13]
    y = 0.0; z = 0.0
    segs = []           # (y0, y1, z0, z1) korkuluk boyunca
    d = Vector((0, 1, 0))
    for fi, n in enumerate(flights):
        top = W.flight(G, root, "fl%d" % fi, (0, y, z), d, n, R, WID, p["stone_w"], m_nose=p["stone_d"], fill_to=0.0)
        segs.append((y, top.y, z, top.z))
        y, z = top.y, top.z
        if fi < len(flights) - 1:
            G.box(p["stone_w2"], (0, y + LAND / 2, z / 2), (WID, LAND, z), col=True)
            for k in range(4):           # sahanlık döşeme taşları (derz)
                G.box(p["pave"], (-WID / 2 + WID * (k + 0.5) / 4, y + LAND / 2, z + 0.01), (WID / 4 - 0.04, LAND - 0.06, 0.02))
            segs.append((y, y + LAND, z, z))
            for sx in (-1, 1):
                toro((sx * (WID / 2 + 0.45), y + LAND / 2, z + 0.75), s=0.95)
            y += LAND
    # üst düzlük şeridi (tepeye bağlanır)
    G.box(p["stone_w2"], (0, y + 1.0, z / 2), (WID, 2.0, z), col=True)
    segs.append((y, y + 2.0, z, z))
    # iki yanda taş korkuluk duvarı (dolu, basamakla yükselir) + başlık
    for sx in (-1, 1):
        x0, x1 = sorted((sx * WID / 2, sx * (WID / 2 + 0.9)))
        for (a, b, za, zb) in segs:
            H = 0.75
            G.xprism(p["stone"], [(a, 0.0), (b, 0.0), (b, zb + H), (a, za + H)], x0, x1, col=True)
            G.seg_box(p["stone_d"], Vector(((x0 + x1) / 2, a, za + H + 0.06)), Vector(((x0 + x1) / 2, b, zb + H + 0.06)), 1.02, 0.12)
        toro((sx * (WID / 2 + 0.45), -0.3, 0.75), s=0.95)
        G.box(p["stone"], (sx * (WID / 2 + 0.45), -0.3, 0.38), (0.9, 0.9, 0.75), col=True)
    G.flush()
    W.finish(root, NAME, views=((35, 22), (-120, 18), (90, 25)), video=False)
    W.closeup(NAME, (0, 12.0, 4.0), (-9.0, -12.0, 5.0), "close")
else:
    RW = 2.4               # kol genişliği
    GAP = 0.5              # kollar arası taş duvar
    L = 26.0
    NR = 4
    rise = 13.0 / NR
    LND = 2.6
    pitch = RW + GAP
    rails = []
    for k in range(NR):
        x = k * pitch
        z0, z1 = k * rise, (k + 1) * rise
        if k % 2 == 0:
            ya, yb = 0.0, L
        else:
            ya, yb = L, 0.0
        # dolu kütle + eğik yüzey
        lo, hi = min(ya, yb), max(ya, yb)
        zl = z0 if ya < yb else z1; zh = z1 if ya < yb else z0
        G.xprism(p["stone_w2"], [(lo, 0.0), (hi, 0.0), (hi, zh), (lo, zl)], x - RW / 2 - GAP / 2, x + RW / 2 + GAP / 2, col=True)
        G.xprism(p["pave"], [(lo, zl - 0.02), (hi, zh - 0.02), (hi, zh + 0.04), (lo, zl + 0.04)], x - RW / 2 + 0.15, x + RW / 2 - 0.15)
        for sx in (-1, 1):
            cx0 = x - RW / 2 if sx < 0 else x + RW / 2 - 0.15
            G.xprism(p["stone_d"], [(lo, zl), (hi, zh), (hi, zh + 0.15), (lo, zl + 0.15)], cx0, cx0 + 0.15, col=True)
            rx = x + sx * (RW / 2 - 0.08)
            rails.append((Vector((rx, ya, z0 + 0.15)), Vector((rx, yb, z1 + 0.15))))
        # kaymaz çizgiler (sedye tekerleği için enine oluk şeritleri)
        n = int(L / 0.6)
        for i in range(1, n):
            t = i / n
            yy = ya + (yb - ya) * t; zz = z0 + rise * t
            G.box(p["stone_d"], (x, yy, zz + 0.045), (RW - 0.4, 0.05, 0.02))
        # dönüş sahanlığı (bu kolun üst ucu, bir sonraki kolla ortak)
        if k < NR - 1:
            ye0 = L if yb == L else -LND
            ycen = ye0 + LND / 2
            G.box(p["stone_w2"], (x + pitch / 2, ycen, z1 / 2), (2 * RW + GAP, LND, z1), col=True)
            G.box(p["pave"], (x + pitch / 2, ycen, z1 + 0.02), (2 * RW + GAP - 0.3, LND - 0.3, 0.04))
            yo = ye0 + LND if yb == L else ye0
            rails.append((Vector((x - RW / 2 + 0.08, yo, z1 + 0.06)), Vector((x + pitch + RW / 2 - 0.08, yo, z1 + 0.06))))
            ys = ye0 if yb == L else ye0 + LND
            rails.append((Vector((x - RW / 2 + 0.08, ys, z1 + 0.06)), Vector((x - RW / 2 + 0.08, yo, z1 + 0.06))))
            rails.append((Vector((x + pitch + RW / 2 - 0.08, ys, z1 + 0.06)), Vector((x + pitch + RW / 2 - 0.08, yo, z1 + 0.06))))
    # üst çıkış düzlüğü
    xl = (NR - 1) * pitch
    yexit = L if (NR - 1) % 2 == 0 else -LND
    G.box(p["stone_w2"], (xl, yexit + LND / 2, 6.5), (RW + GAP, LND, 13.0), col=True)
    paint = K.mat("M_metal_rail_paint", (0.30, 0.48, 0.42), rough=0.5, metal=0.3)
    for a, b in rails:
        # boru korkuluk: 1,0 m tutamak + 0,7 m alt tutamak (sedye taşıyan için iki kot)
        dv = b - a
        Lh = dv.length
        nposts = max(1, int(Lh / 1.6))
        for i in range(nposts + 1):
            q = a.lerp(b, i / nposts)
            G.cyl(paint, (q.x, q.y, q.z + 0.5), 0.03, 1.0, segs=6)
        for hh in (1.0, 0.65):
            G.tube(paint, [a + UP * hh, b + UP * hh], 0.025, segs=6, cap=True)
        KN.colonly_box(root, "rampRail", (a + b) / 2 + UP * 0.55, Vector((dv.x, dv.y, 0)) if (dv.x, dv.y) != (0, 0) else Vector((1, 0, 0)),
                       (math.hypot(dv.x, dv.y), 0.08, 1.1 + abs(dv.z)))
    G.flush()
    W.finish(root, NAME, views=((35, 26), (-130, 22), (0, 70)), video=False)
    W.closeup(NAME, (2.9, 4.0, 1.5), (-5.0, -8.0, 4.0), "close")
