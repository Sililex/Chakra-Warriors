"""GECE 2026-12-16 Amegakure eksik yapıları. Kullanım: blender -b --python vx_ame.py -- <asset>
Kaynak: refs/ame/Amegakure.png (gri beton kuleler, cepheye dikey yeşil-gri boru demetleri + dirsekler, her katta dışa taşan
ince beton saçak / sundurma, ızgaralı yatay pencere bantları, tepede anten ve sivri boru taçları), Pain_s_Tower.png,
Kakashi_at_Amegakure.png, Team_25_In_Amegakure.png (ıslak beton zemin, bej yağmurluk kumaşı).
Kapı -Y; orijin = ana kapı önü zemin. Yağmur kenti: her kapının üstünde saçak + oluk, damlarda oluk ağzı.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vx_kit as V
import _vx_dress as Dr
import _suna_kit as S
from mathutils import Vector

D = math.radians
VIL = "ame"


def pipe_run(G, P, x, y, z0, z1, r=0.16, bend=None, clamps=True):
    """Cepheye dikey boru; bend=(dx,dy,z) verilirse o kotta dirsekle yana kayar (kaynaktaki dirsekli demetler)."""
    if bend:
        dx, dy, zb = bend
        G.tube(P["pipe"], [(x, y, z0), (x, y, zb - 0.4), (x + dx * 0.5, y + dy * 0.5, zb), (x + dx, y + dy, zb + 0.4), (x + dx, y + dy, z1)], r, segs=8, cap=True)
    else:
        G.cyl(P["pipe"], (x, y, (z0 + z1) / 2), r, z1 - z0, segs=8)
    if clamps:
        z = z0 + 1.2
        while z < z1 - 0.3:
            xx, yy = (x, y) if not bend or z < bend[2] else (x + bend[0], y + bend[1])
            G.cyl(P["metal"], (xx, yy, z), r + 0.04, 0.1, segs=8)
            z += 1.6


def pipe_bundle(G, P, face, x0, x1, y0, y1, z0, z1, n=3, start=0.0, bend_at=None):
    """Bir cephe boyunca n boru (aralık 0.38)."""
    for i in range(n):
        o = start + i * 0.38
        if face == '-Y':
            x, y = x0 + o, y0 - 0.22
            b = (0.0, -0.35, bend_at + i * 0.4) if bend_at else None
        elif face == '+X':
            x, y = x1 + 0.22, y0 + o
            b = (0.35, 0.0, bend_at + i * 0.4) if bend_at else None
        elif face == '-X':
            x, y = x0 - 0.22, y0 + o
            b = (-0.35, 0.0, bend_at + i * 0.4) if bend_at else None
        else:
            x, y = x0 + o, y1 + 0.22
            b = (0.0, 0.35, bend_at + i * 0.4) if bend_at else None
        pipe_run(G, P, x, y, z0, z1, r=0.14 + 0.03 * (i % 2), bend=b)


def ledge(G, P, x0, x1, y0, y1, z, out=0.45, slope=True):
    """Kat saçağı: dışa taşan ince beton (kaynak: her katta sundurma)."""
    V.slab(G, P["band"], x0 - out, x1 + out, y0 - out, y1 + out, z - 0.12, z + 0.06)
    if slope:
        G.xprism(P["roof"], [(y0 - out, z + 0.06), (y0 - out, z + 0.12), (y0 - out + 0.6, z + 0.3), (y0 - out + 0.6, z + 0.06)], x0 - out, x1 + out)


def gutter(G, P, x0, x1, y, z, down_x=None, z_bottom=0.0):
    """Oluk + iniş borusu (yağmur kenti; suyun aktığı yol mantıklı)."""
    G.seg_box(P["metal"], (x0, y, z), (x1, y, z - 0.05), 0.14, 0.12)
    if down_x is not None:
        G.cyl(P["metal"], (down_x, y, (z + z_bottom) / 2), 0.06, z - z_bottom, segs=8)
        G.seg_box(P["metal"], (down_x, y, z_bottom + 0.1), (down_x, y - 0.3, z_bottom + 0.05), 0.12, 0.12)


def door_hood(G, P, x, y, z, w=1.8, d=0.9):
    G.roof(P["band"], P["roof"], x, y - d / 2, z, w, d, 0.25, ov=0.1, kind='shed', shed_dir='-Y', thick=0.1, rib=0.3)
    for s in (-1, 1):
        G.seg_box(P["iron"], (x + s * (w / 2 - 0.1), y - 0.02, z - 0.6), (x + s * (w / 2 - 0.1), y - d + 0.1, z), 0.05, 0.05)
    gutter(G, P, x - w / 2, x + w / 2, y - d, z + 0.02, down_x=x + w / 2 - 0.05, z_bottom=0.0)


def antenna(G, P, x, y, z, h=4.0):
    G.cyl(P["iron"], (x, y, z + h / 2), 0.04, h, segs=6)
    for k in range(3):
        zz = z + h * (0.45 + 0.18 * k)
        G.seg_box(P["iron"], (x - 0.5 + 0.12 * k, y, zz), (x + 0.5 - 0.12 * k, y, zz), 0.03, 0.03)


def tower_body(G, P, x0, x1, y0, y1, floors, fh=3.2, open_=None, pipes=(), crown=True, roof_rail=True, gaps=()):
    h = floors * fh
    V.slab(G, P["stone"], x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, 0.0, 0.3)
    V.shell(G, P, x0, x1, y0, y1, 0.0, h, t=0.3, open_=open_)
    for f in range(1, floors):
        ledge(G, P, x0, x1, y0, y1, f * fh, out=0.35)
    V.slab(G, P["band"], x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, h, h + 0.3)
    V.slab(G, P["band"], x0 + 0.25, x1 - 0.25, y0 + 0.25, y1 - 0.25, h - 0.3, h)
    if roof_rail:
        V.parapet(G, P["wall"], x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, h + 0.3, h=0.9, t=0.25, gaps=gaps, cap=P["band"])
    for args in pipes:
        pipe_bundle(G, P, *args[:1], x0, x1, y0, y1, 0.3, h + (0.9 if crown else 0.3), *args[1:])
    return h + 0.3


def railing_rect(G, P, x0, x1, y0, y1, z, skip=()):
    for k, (a, b) in enumerate((((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))):
        if k in skip:
            continue
        V.rail_line(G, P["iron"], (a[0], a[1], z), (b[0], b[1], z), h=1.0, post=1.2, r=0.03)


def stilts(G, P, x0, x1, y0, y1, z, step=2.0):
    nx = max(1, int((x1 - x0) / step)); ny = max(1, int((y1 - y0) / step))
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = x0 + (x1 - x0) * i / nx; y = y0 + (y1 - y0) * j / ny
            G.cyl(P["wood_dk"], (x, y, z / 2 - 0.5), 0.13, z + 1.0, segs=8, col=True)
            G.cyl(P["moss"], (x, y, 0.1), 0.145, 0.5, segs=8)


# =================================================================== OYUNCU EVİ
def player_home():
    """İki katlı beton ev: dikey boru demeti, kat saçağı, ızgaralı pencereler, saçaklı + oluklu kapı, damda korkuluklu teras
    (yağmur tenteli oturma köşesi, saksılar, çamaşır), dış metal merdiven, önde ıslak beton avlu + kapı aralıklı korkuluk."""
    root, G = V.begin(VIL, "ame_player_home")
    P = V.pal(VIL)
    x0, x1, y0, y1 = -3.6, 3.6, 2.4, 9.0
    op = {'-Y': [(-1.4, 0.3, 1.2, 2.3, "door"), (1.6, 1.3, 1.8, 1.0, "win_b"), (-1.4, 4.4, 1.4, 1.0, "win_b"), (1.6, 4.4, 1.8, 1.0, "win_b")],
          '-X': [(0, 1.3, 1.4, 1.0, "win_b"), (0, 4.4, 1.4, 1.0, "win_b")], '+X': [(1.0, 4.4, 1.4, 1.0, "win_b")], '+Y': [(0, 4.4, 1.2, 1.0, "win_b")]}
    top = 2 * 3.2 + 0.3
    # dış merdiven: doğu cephesinde iki kol (dış kol kuzeye 0→%60, sahanlık, iç kol güneye → dam), damda korkuluk aralığı
    zm = round(top * 0.6, 2)
    s1 = x1 + 0.85; s2 = x1 + 2.0
    t1, R, n = V.stair(G, root, P, (s2, y0 + 0.2, 0.0), (0, 1, 0), 1.0, zm, tag="stair1", m=P["step"], solid=False,
                       rails=(True, True), rail_m=P["iron"], land_every=40, lip=0.2)
    V.slab(G, P["step"], x1 + 0.3, s2 + 0.55, t1.y - 0.2, t1.y + 1.1, zm - 0.1, zm, col=True)
    t2, R, n = V.stair(G, root, P, (s1, t1.y - 0.2, zm), (0, -1, 0), 1.0, top, tag="stair2", m=P["step"], solid=False,
                       rails=(True, True), rail_m=P["iron"], land_every=40, lip=0.2)
    V.slab(G, P["step"], x1 + 0.3, s1 + 0.55, t2.y - 1.2, t2.y, top - 0.1, top, col=True)
    V.ramp_strip(root, "land2", [Vector((s1, t2.y - 0.6, top)), Vector((x1 - 0.6, t2.y - 0.6, top))], (0, 1, 0), 1.0)
    for (xx, yy, zz) in ((s2 + 0.5, t1.y + 1.0, zm), (s2 + 0.5, t1.y - 0.2, zm), (s1 + 0.5, t2.y - 1.1, top), (s2 + 0.5, y0 + 3.0, zm * 0.45)):
        G.cyl(P["iron"], (xx, yy, zz / 2), 0.06, zz, segs=6, col=True)
    top = tower_body(G, P, x0, x1, y0, y1, 2, open_=op, pipes=(('-X', 3, 2.0, 4.0), ('-Y', 2, 5.4)), gaps=[('+X', t2.y - 0.6, 1.2)])
    door_hood(G, P, -1.4, y0, 2.9, w=1.9)
    V.board(G, P, V.fr('-Y', -1.4, y0, 0), 0, 2.95, 0.6, 0.18, None, m=P["c2"]) if False else None
    G.box(P["c2"], (-0.4, y0 - 0.03, 1.6), (0.25, 0.04, 0.5))   # isim levhası
    # dam terası: tente (yağmur), bank, saksılar, çamaşır ipi
    for (x, y) in ((-3.0, 6.6), (-0.4, 6.6), (-3.0, 8.5), (-0.4, 8.5)):
        G.cyl(P["iron"], (x, y, top + 1.1), 0.05, 2.2, segs=6, col=True)
    V.cloth_awning("awn", -3.2, -0.2, 6.4, 8.7, top + 2.2, 0.12, [P["c2"]], z_end=top + 2.3)
    G.box(P["wood"], (-1.7, 8.3, top + 0.45), (2.2, 0.5, 0.08), col=True)
    for s in (-1, 1):
        G.box(P["iron"], (-1.7 + s * 0.95, 8.3, top + 0.22), (0.08, 0.45, 0.44))
    for k, (px, py) in enumerate(((2.8, 8.4), (2.8, 6.8), (-3.0, 3.1))):
        V.pot(G, P, px, py, r=0.32, h=0.5, m=P["roof2"]) if False else None
        G.lathe(P["roof2"], px, py, [(0, top), (0.28, top), (0.34, top + 0.5), (0, top + 0.45)], 12, col=True)
        V.shrub(G, P, px, py, top + 0.45, r=0.42, h=0.55, n=10)
    G.cyl(P["iron"], (0.6, 3.2, top + 1.0), 0.04, 2.0, segs=6)
    G.cyl(P["iron"], (0.6, 6.2, top + 1.0), 0.04, 2.0, segs=6)
    G.seg_box(P["rope"], (0.6, 3.2, top + 1.95), (0.6, 6.2, top + 1.95), 0.012, 0.012)
    for i, m in enumerate((P["c1"], P["c2"])):
        V.q("hang", "wash%d" % i, (0.6, 4.0 + i * 1.2, top + 1.93), 0.6, 0.8, [m], axis='Y', ncol=2, nb=3, amp=8.0, phase=i)
    antenna(G, P, 2.6, 4.0, top, 3.2)
    # avlu: ıslak beton döşeme + alçak korkuluk (kapı aralığı) + iniş oluğu kanalı + fener
    V.slab(G, P["pave"], -4.6, 4.6, -0.2, y0, 0.0, 0.08)
    V.rail_line(G, P["iron"], (-4.6, -0.2, 0.08), (-2.4, -0.2, 0.08), h=0.95, post=1.1, r=0.03)
    V.rail_line(G, P["iron"], (-0.4, -0.2, 0.08), (4.6, -0.2, 0.08), h=0.95, post=1.1, r=0.03)
    V.rail_line(G, P["iron"], (-4.6, -0.2, 0.08), (-4.6, y0, 0.08), h=0.95, post=1.1, r=0.03)
    G.box(P["band"], (0, -0.05, 0.02), (9.2, 0.3, 0.04))
    G.seg_box(P["iron"], (-2.6, y0 - 0.05, 2.6), (-2.6, y0 - 0.7, 2.6), 0.04, 0.04)
    V.lantern(root, P, "lamp", (-2.6, y0 - 0.7, 2.58), h=0.42, r=0.15, paper=P["glow"])
    V.barrel(G, P, 3.8, 1.6, 0.08, m=P["metal"])
    V.finish(root, G, close=((2.0, -4.0, 2.0), (-1.0, 1.0, 1.6)), door=(-1.4, 0, 2.4),
             extra_note="avlu girişi Godot x=-1.4 z=0.2; ev kapısı (-1.4,0,-2.4); doğu cephesinde iki kollu metal merdivenle dam terası (kot %.1f)" % top)


# =================================================================== EVLER
def house_stilt():
    """Kazık ev (plan YENİ: göl üstü): ahşap kazıklar üstünde beton/ahşap kulübe, metal dam, iskele + merdiven, kayık halkası."""
    root, G = V.begin(VIL, "ame_house_stilt")
    P = V.pal(VIL)
    Z = 1.6
    stilts(G, P, -3.5, 3.5, 1.5, 7.5, Z)
    V.slab(G, P["wood"], -4.2, 4.2, 0.0, 8.0, Z - 0.15, Z, col=True)
    P2 = dict(P); P2["wall"] = P["wood"]
    V.shell(G, P2, -3.3, 3.3, 2.0, 7.4, Z, Z + 3.0, t=0.18, open_={'-Y': [(-1.2, 0, 1.1, 2.1, "door"), (1.4, 1.0, 1.4, 0.9, "win_b")],
                                                                     '-X': [(0, 1.0, 1.2, 0.9, "win_b")], '+X': [(0, 1.0, 1.2, 0.9, "win_b")]})
    for x in (-3.3, 0.0, 3.3):
        G.box(P["wood_dk"], (x, 1.95, Z + 1.5), (0.16, 0.16, 3.0))
    G.roof(P["band"], P["roof2"], 0, 4.7, Z + 3.0, 6.6, 5.4, 0.9, ov=0.6, kind='shed', shed_dir='-Y', thick=0.12, rib=0.3)
    gutter(G, P, -3.9, 3.9, 1.4, Z + 3.0, down_x=3.8, z_bottom=Z)
    railing_rect(G, P, -4.2, 4.2, 0.0, 8.0, Z, skip=(1,)) if False else None
    V.rail_line(G, P["wood_dk"], (-4.2, 0.0, Z), (-2.2, 0.0, Z), h=0.9, post=1.0, r=0.04)
    V.rail_line(G, P["wood_dk"], (0.4, 0.0, Z), (4.2, 0.0, Z), h=0.9, post=1.0, r=0.04)
    tp, R, n = V.stair(G, root, P, (-1.2, -2.6, 0.0), (0, 1, 0), 1.1, Z, tag="stair", m=P["wood"], solid=False, rails=(True, True), rail_m=P["wood_dk"])
    G.cyl(P["iron"], (4.0, 0.1, Z - 0.3), 0.12, 0.04, segs=10, axis='Y')
    V.barrel(G, P, 3.4, 0.8, Z, m=P["wood"])
    G.cyl(P["iron"], (2.3, 7.8, Z + 3.4), 0.12, 2.0, segs=8)
    V.finish(root, G, close=((2.0, -5.0, 2.5), (-1.0, 0, 2.0)), door=(-1.2, Z, 2.0),
             extra_note="döşeme kot %.1f (kazıklar zemine -1 m gömülü); merdiven dibi Godot z=+2.6" % Z)


def house_narrow():
    """Dar kule ev: 4 kat, boru demeti iki cephede, her katta saçak, ızgara pencere bantları, tepede anten (kaynak ön plan)."""
    root, G = V.begin(VIL, "ame_house_narrow")
    P = V.pal(VIL)
    x0, x1, y0, y1 = -2.6, 2.6, 0.4, 5.4
    op = {'-Y': [(-0.9, 0.3, 1.1, 2.2, "door")] + [(0, 1.0 + f * 3.2, 3.6, 1.0, "win_b") for f in (1, 2, 3)] + [(1.3, 1.2, 1.2, 0.9, "win_b")],
          '-X': [(0, 1.0 + f * 3.2, 2.6, 1.0, "win_b") for f in range(4)], '+X': [(0, 1.0 + f * 3.2, 1.4, 1.0, "win_b") for f in (1, 3)],
          '+Y': [(0, 1.0 + f * 3.2, 1.4, 1.0, "win_b") for f in (1, 2)]}
    top = tower_body(G, P, x0, x1, y0, y1, 4, open_=op, pipes=(('+X', 5, 1.4, 6.0), ('-Y', 2, 3.3)))
    door_hood(G, P, -0.9, y0, 2.8, w=1.7)
    antenna(G, P, -1.4, 2.0, top, 4.5)
    antenna(G, P, 1.5, 4.0, top, 3.0)
    G.box(P["metal"], (0.6, 4.4, top + 0.8), (1.4, 1.0, 1.6), col=True)   # dam su deposu / makine kutusu
    V.finish(root, G, close=((2.0, -4.0, 2.0), (0, 0.5, 2.0)), door=(-0.9, 0, 0))


# =================================================================== HİZMET
def _shop(name, w, d, floors, op, pipes=(('+X', 3, 0.6),), hood=(0.0, 1.8)):
    root, G = V.begin(VIL, name)
    P = V.pal(VIL)
    x0, x1, y0, y1 = -w / 2, w / 2, 0.6, 0.6 + d
    top = tower_body(G, P, x0, x1, y0, y1, floors, open_=op, pipes=pipes)
    if hood:
        door_hood(G, P, hood[0], y0, 2.85, w=hood[1])
    return root, G, P, x0, x1, y0, y1, top


def eatery():
    root, G, P, x0, x1, y0, y1, top = _shop("ame_eatery", 7.0, 6.0, 1, {'-Y': [(0, 0.95, 5.0, 1.6, "gap"), (2.9, 0.3, 0.9, 2.2, "door")], '-X': [(0, 1.3, 1.4, 0.9, "win_b")]}, hood=None)
    V.slab(G, P["dark"], x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.3, 0.5, 2.9, col=False)
    Dr.counter(G, P, Dr.Tf(0, y0 - 0.25, 0.0), w=4.6, d=0.55, h=1.0, stools=5, top=P["wood"])
    V.noren("noren", (0, y0 - 0.12, 2.55), 4.8, 0.6, [P["c1"]], axis='X', panels=5)
    G.box(P["iron"], (0, y0 - 0.12, 2.58), (5.0, 0.06, 0.06))
    for s in (-1, 1):
        G.cyl(P["iron"], (s * 2.7, y0 - 2.0, 1.4), 0.05, 2.8, segs=6, col=True)
    G.roof(P["band"], P["roof"], 0, y0 - 1.0, 2.8, 6.0, 2.2, 0.3, ov=0.1, kind='shed', shed_dir='-Y', thick=0.1, rib=0.3)
    gutter(G, P, -3.0, 3.0, y0 - 2.1, 2.82, down_x=-2.9)
    Dr.menu_board(G, P, Dr.Tf(0, y0 - 0.05, 0.0), w=2.6, h=0.55, z=3.3, key="ramen")
    G.cyl(P["metal"], (2.4, y1 - 1.0, top + 1.5), 0.3, 3.0, segs=10)
    V.finish(root, G, close=((2.0, -4.0, 1.8), (0, 0.5, 1.5)), door=(2.9, 0, 0))


def weapon_shop():
    root, G, P, x0, x1, y0, y1, top = _shop("ame_weapon_shop", 6.0, 6.0, 2, {'-Y': [(-0.8, 0.3, 1.4, 2.3, "door_m"), (1.6, 1.2, 1.4, 1.0, "win_b"), (0, 4.4, 4.0, 1.0, "win_b")],
                                                                              '-X': [(0, 1.2, 1.2, 1.0, "win_b")]}, hood=(-0.8, 2.0))
    Dr.weapon_rack(G, P, Dr.Tf(-2.6, -0.9, 0.1), w=1.6)
    V.board(G, P, V.fr('-Y', 0, y0, 0), 1.6, 2.6, 1.5, 0.45, "buki", m=P["band"])
    G.seg_box(P["iron"], (2.6, y0 - 0.05, 3.6), (2.6, y0 - 0.8, 3.6), 0.04, 0.04)
    V.swing_sign(root, P, "sign", (2.6, y0 - 0.75, 3.58), 0.6, 0.45, "buki", axis='X')
    V.finish(root, G, close=((2.5, -4.5, 2.0), (0, 0.5, 1.6)), door=(-0.8, 0, 0))


def tailor():
    root, G, P, x0, x1, y0, y1, top = _shop("ame_tailor", 6.0, 5.5, 2, {'-Y': [(0, 0.3, 1.4, 2.3, "door"), (-2.0, 1.0, 1.4, 1.4, "win"), (2.0, 1.0, 1.4, 1.4, "win"), (0, 4.4, 3.6, 1.0, "win_b")]},
                                                                        hood=(0, 1.9))
    G.box(P["iron"], (0, y0 - 1.3, 3.25), (5.4, 0.06, 0.06))
    for s in (-1, 1):
        G.seg_box(P["iron"], (s * 2.7, y0 - 0.05, 3.4), (s * 2.7, y0 - 1.3, 3.25), 0.05, 0.05)
    for i, (x, m) in enumerate(((-2.2, P["c2"]), (-1.4, P["c1"]), (1.4, P["c2"]), (2.2, P["c3"]))):
        V.q("hang", "fabric%d" % i, (x, y0 - 1.3, 3.23), 0.7, 1.5, [m], axis='X', ncol=2, nb=4, amp=6.0, phase=i)
    Dr.mannequin(G, P, Dr.Tf(-3.6, -0.6, 0.3), m=P["c2"])
    Dr.bolts_rack(G, P, Dr.Tf(3.7, 0.2, -0.4))
    V.board(G, P, V.fr('-Y', 0, y0, 0), 0, 3.6, 1.4, 0.4, "fuku", m=P["band"])
    V.finish(root, G, close=((1.8, -4.0, 2.0), (0, 0.4, 1.8)))


def pharmacy():
    root, G, P, x0, x1, y0, y1, top = _shop("ame_pharmacy", 6.0, 5.5, 1, {'-Y': [(0, 0.3, 1.3, 2.2, "door"), (-1.9, 1.1, 1.4, 1.0, "win_b"), (1.9, 1.1, 1.4, 1.0, "win_b")]}, hood=(0, 1.8))
    V.board(G, P, V.fr('-Y', 0, y0, 0), 0, 2.95, 1.4, 0.4, "kusuri", m=P["c2"]) if False else None
    Dr.jar_shelf(G, P, Dr.Tf(-3.6, 0.0, 0.25), w=1.4)
    Dr.herb_rack(G, P, Dr.Tf(3.6, 0.1, -0.25), w=1.6, z=2.0)
    G.box(P["c2"], (0, y0 - 0.95, 3.4), (1.4, 0.06, 0.42))
    G.box(P["c3"], (0, y0 - 0.99, 3.4), (0.12, 0.02, 0.32)); G.box(P["c3"], (0, y0 - 0.99, 3.4), (0.32, 0.02, 0.12))
    V.finish(root, G, close=((2.0, -4.0, 1.8), (0, 0.4, 1.6)))


def inn():
    root, G = V.begin(VIL, "ame_inn")
    P = V.pal(VIL)
    x0, x1, y0, y1 = -5.0, 5.0, 0.6, 8.6
    wins = {'-Y': [(0, 0.3, 2.0, 2.5, "door")] + [(u, 1.0 + f * 3.2, 1.2, 1.0, "win_b") for f in (1, 2, 3) for u in (-3.4, -1.2, 1.2, 3.4)],
            '-X': [(u, 1.0 + f * 3.2, 1.2, 1.0, "win_b") for f in (1, 2, 3) for u in (-2.0, 2.0)],
            '+X': [(u, 1.0 + f * 3.2, 1.2, 1.0, "win_b") for f in (1, 2, 3) for u in (-2.0, 2.0)]}
    top = tower_body(G, P, x0, x1, y0, y1, 4, open_=wins, pipes=(('+X', 4, 1.0, 7.0), ('-X', 3, 5.0), ('-Y', 3, 0.4, 9.6)))
    door_hood(G, P, 0, y0, 3.0, w=2.8, d=1.2)
    V.board(G, P, V.fr('-Y', 2.6, y0, 0), 0, 1.0, 0.6, 1.8, "yado", vertical=True)
    for s in (-1, 1):
        V.lantern(root, P, "lamp%d" % (s + 1), (s * 1.8, y0 - 0.5, 2.75), h=0.48, r=0.16, phase=s, paper=P["glow"])
        G.seg_box(P["iron"], (s * 1.8, y0, 2.8), (s * 1.8, y0 - 0.5, 2.8), 0.04, 0.04)
    antenna(G, P, 3.0, 6.0, top, 4.0)
    V.finish(root, G, close=((3.0, -5.5, 2.5), (0, 0.5, 2.2)))


def gamble():
    root, G, P, x0, x1, y0, y1, top = _shop("ame_gamble", 8.0, 6.5, 1, {'-Y': [(0, 0.3, 1.8, 2.4, "door")], '-X': [(0, 2.0, 2.0, 0.5, "win_b")], '+X': [(0, 2.0, 2.0, 0.5, "win_b")]}, hood=None)
    V.noren("noren", (0, y0 - 0.12, 2.75), 1.9, 1.2, [P["c3"]], axis='X', panels=3)
    G.box(P["iron"], (0, y0 - 0.12, 2.78), (2.1, 0.06, 0.06))
    Dr.dice_sign(G, P, Dr.Tf(0, y0 - 0.25, 0.0), z=3.6) if False else None
    Dr.dice_sign(G, P, Dr.Tf(0, y0 - 0.3, 0.0), z=3.65)
    for s in (-1, 1):
        G.cyl(P["iron"], (s * 3.8, -0.8, 1.6), 0.06, 3.2, segs=8, col=True)
    V.A.sag_rope(root, "rope", (-3.8, -0.8, 3.15), (3.8, -0.8, 3.15), 0.35, 0.015, P["rope"])
    for k in range(5):
        t = (k + 1) / 6
        V.lantern(root, P, "lamp%d" % k, (-3.8 + 7.6 * t, -0.8, 3.13 - 0.35 * 4 * t * (1 - t)), h=0.45, r=0.16, phase=k,
                  paper=V.K.mat("M_lantern_paper_red", (0.95, 0.35, 0.25), emit=(1.0, 0.3, 0.15)))
    V.board(G, P, V.fr('-Y', 0, y0, 0), 2.6, 2.4, 1.8, 0.42, "chohan", m=P["band"])
    V.finish(root, G, close=((2.0, -4.0, 2.2), (0, 0.4, 2.0)))


def mission_office():
    root, G, P, x0, x1, y0, y1, top = _shop("ame_mission_office", 10.0, 8.0, 3, {'-Y': [(0, 0.3, 2.2, 2.8, "door"), (-3.2, 1.2, 1.6, 1.0, "win_b"), (3.2, 1.2, 1.6, 1.0, "win_b"),
                                                                                    (0, 4.4, 7.0, 1.0, "win_b"), (0, 7.6, 7.0, 1.0, "win_b")],
                                                                             '-X': [(0, 4.4, 4.0, 1.0, "win_b")], '+X': [(0, 4.4, 4.0, 1.0, "win_b")]},
                                                   pipes=(('+X', 4, 0.6, 5.0), ('-X', 4, 3.0), ('+Y', 3, 1.0)), hood=(0, 3.0))
    Mk = V.fr('-Y', 0, y0 - 0.02, 0)
    V.emblem(G, P["ink"], Mk, VIL, 0, 3.75, 0.42) if False else None
    S.olathe(G, P["band"], S.pframe((0, y0 - 0.05, 3.75), V.FACES['-Y']), [(0, -0.05), (0.5, -0.05), (0.53, 0.05), (0, 0.07)], 16)
    V.emblem(G, P["c2"], S.pframe((0, y0 - 0.05, 3.75), V.FACES['-Y']), VIL, 0, 0, 0.4, d=0.07)
    Dr.notice_board(G, P, Dr.Tf(-3.6, -1.2, 0.12), w=2.4, roof=P["roof"])
    Dr.notice_board(G, P, Dr.Tf(3.6, -1.2, -0.12), w=2.4, roof=P["roof"])
    antenna(G, P, -3.0, 6.0, top, 5.0); antenna(G, P, 3.5, 3.0, top, 3.5)
    V.finish(root, G, close=((2.6, -6.0, 2.3), (0, 0, 2.2)))


def library():
    root, G, P, x0, x1, y0, y1, top = _shop("ame_library", 8.0, 7.0, 2, {'-Y': [(0, 0.3, 1.8, 2.5, "door")] + [(u, 1.0, 0.6, 1.8, "win_b") for u in (-3.0, -2.0, 2.0, 3.0)] + [(0, 4.2, 6.0, 1.2, "win_b")]},
                                            hood=(0, 2.4))
    for s in (-1, 1):
        Dr.scroll_rack(G, P, Dr.Tf(s * 2.6, -0.4, -s * 0.3), w=1.4, h=1.8, rows=4, cols=4)
    V.board(G, P, V.fr('-Y', 0, y0, 0), 0, 3.6, 1.2, 0.42, "hon", m=P["band"])
    V.finish(root, G, close=((2.6, -4.0, 2.2), (0, 0.6, 1.8)))


def police():
    root, G, P, x0, x1, y0, y1, top = _shop("ame_police", 7.0, 6.0, 1, {'-Y': [(-1.2, 0.3, 1.3, 2.3, "door_m"), (1.8, 1.2, 1.4, 1.0, "win_b")]}, hood=(-1.2, 1.8))
    # gözetleme kafesi (plan YENİ): dört ayaklı çelik kule + ızgara kabin
    cx, cy = 2.2, y1 - 1.8
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.seg_box(P["iron"], (cx + sx * 1.3, cy + sy * 1.3, top), (cx + sx * 0.9, cy + sy * 0.9, top + 6.0), 0.12, 0.12, col=True)
    V.slab(G, P["step"], cx - 1.2, cx + 1.2, cy - 1.2, cy + 1.2, top + 5.9, top + 6.05)
    for sx in (-1, 1):
        G.box(P["lat"], (cx + sx * 1.15, cy, top + 7.0), (0.06, 2.3, 2.0))
    G.box(P["lat"], (cx, cy + 1.15, top + 7.0), (2.3, 0.06, 2.0))
    G.box(P["lat"], (cx, cy - 1.15, top + 6.4), (2.3, 0.06, 0.9))
    G.roof(P["band"], P["roof"], cx, cy, top + 8.0, 2.6, 2.6, 0.5, ov=0.2, kind='hip', thick=0.1, rib=0.3)
    G.seg_box(P["iron"], (cx - 0.9, cy - 1.0, top), (cx - 0.9, cy - 1.0, top + 5.9), 0.5, 0.05)   # dik merdiven
    V.board(G, P, V.fr('-Y', -3.0, y0, 0), 0, 1.0, 0.5, 1.6, "ban", vertical=True)
    Dr.notice_board(G, P, Dr.Tf(-2.6, -1.3, 0.0), w=1.6, h=1.0, roof=P["roof"])
    V.finish(root, G, close=((2.0, -5.0, 2.0), (-1.0, 0, 1.6)), door=(-1.2, 0, 0), extra_note="gözetleme kafesi damda (kabin kot %.1f)" % (top + 6))


def training_ground():
    """Islak beton antrenman platformu: göle taşan kazıklı güverte, su birikintili zemin, hedefler, kukla, boru engeller."""
    root, G = V.begin(VIL, "ame_training_ground")
    P = V.pal(VIL)
    W_, D_ = 22.0, 18.0
    V.slab(G, P["pave"], -W_ / 2, W_ / 2, 0.0, D_, -0.3, 0.1)
    for k, (x, y, r) in enumerate(((-5, 6, 1.6), (4, 10, 2.2), (-2, 14, 1.2))):
        G.cyl(V.K.mat("M_puddle_ame", (0.22, 0.25, 0.28), rough=0.05), (x, y, 0.11), r, 0.01, segs=14)
    railing_rect(G, P, -W_ / 2, W_ / 2, 0.0, D_, 0.1, skip=(0,))
    V.rail_line(G, P["iron"], (-W_ / 2, 0.0, 0.1), (-2.0, 0.0, 0.1), h=1.0); V.rail_line(G, P["iron"], (2.0, 0.0, 0.1), (W_ / 2, 0.0, 0.1), h=1.0)
    for k in range(3):
        Dr.target_round(G, P, Dr.Tf(-4.0 + k * 3.0, D_ - 1.5, 0.0, z=0.1))
    for k in range(2):
        Dr.dummy(G, P, Dr.Tf(4.0 + k * 2.4, 4.0, 0.0, z=0.1))
    for k in range(4):   # boru engeller (sıçrama / koşu)
        G.cyl(P["pipe"], (-7.0 + k * 1.6, 11.0, 0.6 + 0.3 * k), 0.35, 3.0, segs=10, axis='Y', col=True)
    G.box(P["band"], (7.5, 14.0, 1.0), (2.0, 2.0, 2.0), col=True)
    G.box(P["band"], (7.5, 11.4, 0.5), (2.0, 2.0, 1.0), col=True)
    V.finish(root, G, close=((-5.0, 2.0, 3.0), (0, 9.0, 1.0)))


def cemetery():
    root, G = V.begin(VIL, "ame_cemetery")
    P = V.pal(VIL)
    W_, D_ = 16.0, 12.0
    V.slab(G, P["pave"], -W_ / 2, W_ / 2, 0.0, D_, -0.05, 0.08)
    railing_rect(G, P, -W_ / 2, W_ / 2, 0.0, D_, 0.08, skip=(0,))
    V.rail_line(G, P["iron"], (-W_ / 2, 0, 0.08), (-1.4, 0, 0.08)); V.rail_line(G, P["iron"], (1.4, 0, 0.08), (W_ / 2, 0, 0.08))
    for row in range(3):
        for k in range(5):
            if row == 0 and k == 2:
                continue
            Dr.grave(G, P, Dr.Tf(-5.6 + k * 2.8, 3.5 + row * 2.8, 0.0, z=0.08), style="ame", m=P["wall"])
    G.box(P["wall"], (0, 10.8, 1.6), (1.2, 0.6, 3.2), col=True)
    G.box(P["band"], (0, 10.8, 3.3), (1.6, 0.9, 0.2))
    V.emblem(G, P["ink"], V.fr('-Y', 0, 10.48, 0), VIL, 0, 2.2, 0.35)
    for s in (-1, 1):
        G.cyl(P["iron"], (s * 1.6, 10.6, 1.1), 0.04, 2.2, segs=6, col=True)
        V.lantern(root, P, "lamp%d" % (s + 1), (s * 1.6, 10.6, 2.18), h=0.4, r=0.14, phase=s, paper=P["glow"])
    V.finish(root, G, close=((3.0, 1.0, 2.5), (0, 8.0, 1.2)))


def _stall(name, kind, cm, phase):
    """Yağmur oluklu tenteli pazar tezgâhı (plan YENİ)."""
    root, G = V.begin(VIL, name)
    P = V.pal(VIL)
    Dr.stall(G, P, Dr.Tf(0, 0.7, 0.0), kind=kind, w=2.8, d=1.6)
    for s in (-1, 1):
        for y in (-0.2, 1.5):
            G.cyl(P["iron"], (s * 1.6, y, 1.25), 0.04, 2.5, segs=6, col=True)
    G.roof(P["band"], P["roof"], 0, 0.65, 2.5, 3.4, 2.0, 0.35, ov=0.1, kind='shed', shed_dir='-Y', thick=0.06, rib=0.25)
    gutter(G, P, -1.75, 1.75, -0.4, 2.48, down_x=1.7)
    V.q("hang", "flap", (0, -0.36, 2.45), 3.2, 0.35, [cm(P)], axis='X', ncol=6, nb=2, amp=6.0, phase=phase)
    V.crate(G, P, 1.9, 0.5 + 1.0, 0.0, s=0.5)
    V.finish(root, G, close=((1.5, -3.0, 1.8), (0, 0.6, 1.1)))


def stall_a():
    _stall("ame_stall_fish", "fish", lambda P: P["c1"], 0.3)


def stall_b():
    _stall("ame_stall_tools", "tools", lambda P: P["c2"], 1.0)


def stall_c():
    _stall("ame_stall_cloth", "cloth", lambda P: P["c3"], 2.0)


# =================================================================== GEÇİŞ
def metal_stair():
    """Izgara metal merdiven (sahanlıklı), 6 m; altında boru dikmeler."""
    root, G = V.begin(VIL, "ame_metal_stair")
    P = V.pal(VIL)
    tp, R, n = V.stair(G, root, P, (0, 0, 0), (0, 1, 0), 1.6, 6.0, tag="stair", m=P["step"], solid=False, rails=(True, True), rail_m=P["iron"])
    G.box(P["step"], (0, tp.y + 1.0, 5.95), (1.8, 2.0, 0.1), col=True)
    for k in range(1, 5):
        yy = tp.y * k / 5
        for s in (-1, 1):
            G.cyl(P["pipe"], (s * 0.75, yy, 6.0 * k / 5 / 2), 0.08, 6.0 * k / 5, segs=8, col=True)
    for s in (-1, 1):
        G.cyl(P["pipe"], (s * 0.8, tp.y + 1.8, 3.0), 0.09, 6.0, segs=8, col=True)
    V.finish(root, G, close=((4.0, -3.0, 2.5), (0, 3.0, 2.0)), extra_note="dip (0,0,0); üst sahanlık kot 6.0, Godot z=-%.1f..-%.1f" % (tp.y, tp.y + 2.0))


def terrace_wall():
    """Kanal / göl kıyısı beton istinat duvarı (plan YENİ: kıyı seti): 8 m modül, 3 m kot, oluk ağzı, yosun, demir korkuluk."""
    root, G = V.begin(VIL, "ame_terrace_wall")
    P = V.pal(VIL)
    Wd, H = 8.0, 3.0
    G.xprism(P["wall"], [(0, 0), (0.3, H), (2.5, H), (2.5, 0)], -Wd / 2, Wd / 2, col=True)
    G.xprism(P["band"], [(-0.1, H - 0.2), (-0.1, H), (0.4, H), (0.4, H - 0.2)], -Wd / 2, Wd / 2)
    for x in (-2.5, 1.5):
        G.cyl(P["pipe"], (x, 0.2, 1.2), 0.3, 0.6, segs=10, axis='Y')
        G.cyl(P["dark"], (x, -0.05, 1.2), 0.24, 0.05, segs=10, axis='Y')
    G.xprism(P["moss"], [(-0.02, 0), (-0.02, 0.7), (0.1, 0.7), (0.1, 0)], -Wd / 2, Wd / 2)
    V.rail_line(G, P["iron"], (-Wd / 2, 0.5, H), (Wd / 2, 0.5, H), h=1.0, post=1.2)
    V.finish(root, G, close=((3.0, -5.0, 2.0), (0, 1.0, 1.5)), extra_note="modül 8 m; ön yüz y=0, üst kot 3.0 (Godot z -0.3..-2.5)")


def pipe_bridge():
    """Boru köprü (plan YENİ): iki dev boru üstünde ızgara yürüyüş yolu, 16 m, korkuluk, ortada askı fener."""
    root, G = V.begin(VIL, "ame_pipe_bridge")
    P = V.pal(VIL)
    L_, W = 16.0, 2.0
    for s in (-1, 1):
        G.cyl(P["pipe"], (s * 0.7, L_ / 2, -0.55), 0.5, L_ + 2.0, segs=14, axis='Y', col=True)
        for y in (0.0, L_ / 2, L_):
            G.cyl(P["metal"], (s * 0.7, y, -0.55), 0.56, 0.18, segs=14, axis='Y')
    V.slab(G, P["step"], -W / 2, W / 2, -1.0, L_ + 1.0, -0.06, 0.04)
    for k in range(int(L_ / 0.5) + 1):
        G.box(P["lat"], (0, -1.0 + k * 0.5 * (L_ + 2) / L_, 0.045), (W, 0.04, 0.01))
    for s in (-1, 1):
        V.rail_line(G, P["iron"], (s * W / 2, -1.0, 0.04), (s * W / 2, L_ + 1.0, 0.04), h=1.0, post=1.5)
    G.seg_box(P["iron"], (W / 2, L_ / 2, 1.0), (W / 2 + 0.4, L_ / 2, 1.6), 0.04, 0.04)
    V.lantern(root, P, "lamp", (W / 2 + 0.4, L_ / 2, 1.58), h=0.4, r=0.14, paper=P["glow"])
    V.finish(root, G, close=((4.0, -3.0, 2.0), (0, L_ / 2, 0.0)), extra_note="yürüme kot 0.04, uçlar y=-1..%.0f (Godot z +1..-%.0f), genişlik 2" % (L_ + 1, L_ + 1))


# =================================================================== SOKAK EŞYASI
def lamp():
    root, G = V.begin(VIL, "ame_lamp")
    P = V.pal(VIL)
    G.cyl(P["band"], (0, 0, 0.15), 0.25, 0.3, segs=8, col=True)
    G.cyl(P["pipe"], (0, 0, 1.8), 0.07, 3.3, segs=8, col=True)
    G.tube(P["pipe"], [(0, 0, 3.4), (0, -0.2, 3.65), (0, -0.7, 3.7)], 0.06, segs=8)
    G.lathe(P["roof"], 0, -0.75, [(0, 3.75), (0.35, 3.55), (0.32, 3.5), (0, 3.6)], 12)
    G.cyl(P["glow"], (0, -0.75, 3.45), 0.14, 0.18, segs=10)
    V.finish(root, G, close=((1.6, -2.0, 2.5), (0, 0, 2.5)))


def signpost():
    root, G = V.begin(VIL, "ame_signpost")
    P = V.pal(VIL)
    G.cyl(P["band"], (0, 0, 0.15), 0.3, 0.3, segs=8, col=True)
    G.cyl(P["pipe"], (0, 0, 1.4), 0.06, 2.5, segs=8, col=True)
    import big_kit as BK
    for k, (z, a) in enumerate(((2.4, 15), (2.1, -45), (1.8, 160))):
        R = BK.rotm((0, 0, D(a)))
        c = Vector((0, 0, z)) + R @ Vector((0.5, 0, 0))
        G.box(P["metal"], tuple(c), (0.9, 0.04, 0.22), rot=(0, 0, D(a)))
        G.box(P["c2"], tuple(c + R @ Vector((0, -0.025, 0))), (0.55, 0.01, 0.05), rot=(0, 0, D(a)))
    V.finish(root, G, close=((1.8, -2.0, 2.0), (0, 0, 2.0)))


def water_tank():
    """Yağmur suyu deposu: çelik dikmeler üstünde silindir, damdan gelen boru, taşma borusu."""
    root, G = V.begin(VIL, "ame_water_tank")
    P = V.pal(VIL)
    G.cyl(P["band"], (0, 0, 0.15), 1.3, 0.3, segs=16, col=True)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        G.cyl(P["iron"], (0.85 * math.cos(a), 0.85 * math.sin(a), 1.2), 0.08, 1.8, segs=6, col=True)
    G.cyl(P["metal"], (0, 0, 3.1), 1.15, 2.2, segs=18, col=True)
    for z in (2.4, 3.1, 3.8):
        G.cyl(P["iron"], (0, 0, z), 1.18, 0.08, segs=18)
    G.lathe(P["roof"], 0, 0, [(0, 4.2), (1.2, 4.2), (0, 4.6)], 18)
    G.tube(P["pipe"], [(0.4, 0, 4.4), (0.4, 0, 5.2), (1.6, 0, 5.2)], 0.1, segs=8)
    G.tube(P["pipe"], [(0, -1.15, 2.3), (0, -1.4, 2.1), (0, -1.4, 0.4)], 0.08, segs=8)
    V.finish(root, G, close=((2.5, -3.0, 2.5), (0, 0, 2.5)))


def bench():
    root, G = V.begin(VIL, "ame_bench")
    P = V.pal(VIL)
    for s in (-1, 1):
        G.box(P["band"], (s * 0.75, 0, 0.22), (0.2, 0.5, 0.44), col=True)
    G.box(P["wood"], (0, 0, 0.48), (2.0, 0.5, 0.08), col=True)
    G.box(P["wood"], (0, 0.22, 0.8), (2.0, 0.06, 0.3))
    for s in (-1, 1):
        G.cyl(P["iron"], (s * 0.9, 0.35, 1.3), 0.03, 2.6, segs=6)
    G.roof(P["band"], P["roof"], 0, 0.0, 2.6, 2.4, 1.2, 0.15, ov=0.05, kind='shed', shed_dir='-Y', thick=0.05, rib=0.25)
    V.finish(root, G, close=((1.5, -1.8, 1.2), (0, 0, 0.8)), extra_note="saçaklı bank (yağmur)")


def planter():
    root, G = V.begin(VIL, "ame_planter")
    P = V.pal(VIL)
    G.box(P["wall"], (0, 0, 0.35), (1.6, 0.8, 0.7), col=True)
    G.box(P["soil"], (0, 0, 0.71), (1.45, 0.65, 0.04))
    G.box(P["moss"], (0, -0.41, 0.15), (1.6, 0.02, 0.3))
    # ölü ağaç fidanı + yosunlu eğrelti yaprak kartları (kaynak: yeşil yok denecek kadar)
    G.tube(P["wood_dk"], [(0.3, 0, 0.7), (0.35, 0.05, 1.4), (0.1, 0.0, 2.0)], [0.06, 0.04, 0.02], segs=6)
    G.tube(P["wood_dk"], [(0.35, 0.05, 1.3), (0.7, 0.1, 1.7)], [0.03, 0.015], segs=5)
    for j in range(7):
        a = j * 0.9
        G.seg_box(P["moss"], (-0.35, 0, 0.72), (-0.35 + 0.45 * math.cos(a), 0.3 * math.sin(a), 1.0), 0.14, 0.02)
    V.finish(root, G, close=((1.8, -2.0, 1.4), (0, 0, 0.9)))


ASSETS = {k: globals()[k] for k in (
    "player_home", "house_stilt", "house_narrow", "eatery", "weapon_shop", "tailor", "pharmacy", "inn", "gamble",
    "mission_office", "library", "police", "training_ground", "cemetery", "stall_a", "stall_b", "stall_c",
    "metal_stair", "terrace_wall", "pipe_bridge", "lamp", "signpost", "water_tank", "bench", "planter")}

if __name__ == "__main__":
    arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for a in arg:
        ASSETS[a]()
