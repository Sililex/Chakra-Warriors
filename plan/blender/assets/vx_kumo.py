"""GECE 2026-12-16 Kumogakure eksik yapıları. Kullanım: blender -b --python vx_kumo.py -- <asset>
Kaynak: refs/kumo/Kumogakure.png (kaya iğneleri arasında kadeh / çanak biçimli zeytin-gri yapılar: daralan gövde, dikey
nervürler, üstte korkuluklu düz güverte; Raikage kulesi mavi şişkin gövde altın bantlı), Kumo_Infinite_Tsukuyomi.png;
mevcut kumo_house_cyl_* dili (beyaz sıva silindir, mavi kat bandı, mavi kubbeli merdiven başı, dam korkuluk halkası).
Kapı -Y; orijin = ana kapı önü zemin.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vx_kit as V
import _vx_dress as Dr
import _suna_kit as S
from mathutils import Vector

D = math.radians
VIL = "kumo"


def ring_rail(G, P, cx, cy, r, z, gaps=(), h=1.05):
    """Dairesel metal korkuluk: dikmeler + üst + ara halka; gaps [(a0,a1) derece]."""
    n = max(12, int(2 * math.pi * r / 1.0))
    def gap(a):
        d = math.degrees(a) % 360
        return any((g0 % 360) <= d <= (g1 % 360) if (g0 % 360) <= (g1 % 360) else (d >= g0 % 360 or d <= g1 % 360) for g0, g1 in gaps)
    pts = []
    for k in range(n + 1):
        a = 2 * math.pi * k / n
        pts.append((a, Vector((cx + r * math.cos(a), cy + r * math.sin(a), z))))
    for i in range(n):
        a0, p0 = pts[i]; a1, p1 = pts[i + 1]
        if gap((a0 + a1) / 2):
            continue
        G.box(P["metal"], (p0.x, p0.y, z + h / 2), (0.05, 0.05, h), col=True)
        for hz, w in ((h, 0.06), (h * 0.5, 0.035)):
            G.seg_box(P["metal"], p0 + Vector((0, 0, hz)), p1 + Vector((0, 0, hz)), w, w, col=hz == h)


def cyl_house(G, P, cx, cy, r, floors, fh=3.0, holes=(), hut=True, hut_a=60, rail=True):
    h = floors * fh
    G.lathe(P["roof2"], cx, cy, [(r - 0.2, 0), (r + 0.15, 0), (r + 0.15, 0.4), (r - 0.2, 0.4)], 40, col=True)
    V.drum_open(G, P, cx, cy, r, 0.0, h, holes=holes)
    for f in range(1, floors + 1):
        z = f * fh
        G.lathe(P["band"], cx, cy, [(r - 0.05, z - 0.45), (r + 0.1, z - 0.45), (r + 0.1, z - 0.05), (r - 0.05, z - 0.05)], 40)
    G.lathe(P["band"], cx, cy, [(r - 0.05, h - 0.05), (r + 0.2, h - 0.05), (r + 0.2, h + 0.25), (r - 0.05, h + 0.25)], 40, col=True)
    G.cyl(P["roof2"], (cx, cy, h + 0.1), r - 0.04, 0.3, segs=36, col=True)
    if rail:
        ring_rail(G, P, cx, cy, r + 0.05, h + 0.25)
    if hut:
        hx, hy = cx + (r - 1.4) * math.cos(D(hut_a)), cy + (r - 1.4) * math.sin(D(hut_a))
        S.drum(G, P["wall"], hx, hy, 0.95, h + 0.25, h + 2.6)
        G.lathe(P["band"], hx, hy, [(0.9, h + 2.3), (1.02, h + 2.3), (1.02, h + 2.6), (0.9, h + 2.6)], 20)
        zt = S.dome(G, P["roof"], hx, hy, 1.0, h + 2.6, 0.8)
        M = S.wframe(hx, hy, 0.95, D(hut_a + 180) + 0.0, h + 0.25)
        S.lbox(G, P["trim"], M, (0, 1.05, 0.02), (0.75, 2.0, 0.06), col=True)
    return h


def cup(G, P, cx, cy, r_top, z_top, r_stem, z0=0.0, ribs=24, m=None, deck=True, rail_gaps=()):
    """Kadeh / çanak yapı (kaynak: Kumogakure ön plan): daralan gövde, dikey nervürler, kalın dudak, güverte + korkuluk."""
    m = m or P["olive"]
    H = z_top - z0
    prof = [(0, z0), (r_stem * 1.25, z0), (r_stem, z0 + 0.4), (r_stem, z0 + H * 0.25)]
    for k in range(1, 9):
        t = k / 8
        prof.append((r_stem + (r_top - r_stem) * (t ** 1.6), z0 + H * 0.25 + H * 0.7 * t))
    prof += [(r_top + 0.2, z_top - 0.1), (r_top + 0.2, z_top + 0.2), (0, z_top + 0.2)]
    G.lathe(m, cx, cy, prof, 40, col=True)
    for k in range(ribs):
        a = 2 * math.pi * k / ribs
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for j in range(9):
            t = j / 8
            rr = r_stem + (r_top - r_stem) * (t ** 1.6) + 0.06
            pts.append((cx + rr * ca, cy + rr * sa, z0 + H * 0.25 + H * 0.7 * t))
        G.tube(P["olive_dk"], pts, 0.07, segs=5, cap=False)
    G.lathe(P["olive_dk"], cx, cy, [(r_stem - 0.05, z0 + H * 0.2), (r_stem + 0.12, z0 + H * 0.2), (r_stem + 0.12, z0 + H * 0.27), (r_stem - 0.05, z0 + H * 0.27)], 32)
    if deck:
        G.cyl(P["deck"], (cx, cy, z_top + 0.23), r_top + 0.1, 0.06, segs=40, col=True)
        ring_rail(G, P, cx, cy, r_top + 0.1, z_top + 0.26, gaps=rail_gaps)


def ext_stair(G, root, P, p0, dirv, z_top, width=1.2, tag="st"):
    """Metal dış merdiven: açık basamak, iki yanda korkuluk, altta dikmeler."""
    top, R, n = V.stair(G, root, P, p0, dirv, width, z_top, tag=tag, m=P["metal"], solid=False, rails=(True, True), rail_m=P["metal"])
    d = Vector(dirv).normalized(); side = Vector((-d.y, d.x, 0))
    L_ = (Vector((top.x, top.y, 0)) - Vector((p0[0], p0[1], 0))).length
    k = max(1, int(L_ / 2.5))
    for i in range(1, k + 1):
        q = Vector((p0[0], p0[1], 0)) + d * (L_ * i / (k + 0.3))
        zz = z_top * i / (k + 0.3)
        for s in (-1, 1):
            c = q + side * s * (width / 2 - 0.05)
            G.box(P["metal"], (c.x, c.y, zz / 2), (0.1, 0.1, zz), col=True)
    return top


# =================================================================== OYUNCU EVİ
def player_home():
    """İki katlı beyaz silindir ev + yanında kadeh biçimli bahçe güvertesi (kaynak ön plan çanakları), üst kat kapısından
    güverteye köprü, önde mavi saçaklı kapı + posta kutusu, güvertede saksılar ve çamaşır ipi."""
    root, G = V.begin(VIL, "kumo_player_home")
    P = V.pal(VIL)
    cx, cy, r = 0.0, 4.6, 4.0
    holes = [(-90, 1.3, 0.4, 2.3, "door"), (-50, 1.1, 1.2, 1.1, "win"), (-130, 1.1, 1.2, 1.1, "win"), (180, 1.1, 1.2, 1.1, "win"),
             (-90, 1.2, 3.9, 1.1, "win"), (-140, 1.1, 3.9, 1.1, "win"), (0, 1.1, 3.0, 2.2, "door"), (140, 1.1, 3.9, 1.1, "win")]
    h = cyl_house(G, P, cx, cy, r, 2, holes=holes, hut_a=120)
    # güverte kadehi (doğu) + köprü (üst kat kapısından)
    gx, gy = 8.2, 5.0
    cup(G, P, gx, gy, 3.2, 2.8, 1.2, rail_gaps=[(165, 195), (-5, 22)])
    G.box(P["deck"], ((cx + r + gx - 3.2) / 2, cy, 2.98), (gx - 3.2 - r + 0.4, 1.4, 0.12), col=True)
    for s in (-1, 1):
        V.rail_line(G, P["metal"], (cx + r + 0.1, cy + s * 0.68, 3.04), (gx - 3.1, cy + s * 0.68, 3.04), h=1.0, post=0.9, r=0.025)
    V.ramp_strip(root, "bridge", [Vector((cx + r - 0.2, cy, 3.04)), Vector((gx - 2.8, cy, 3.04))], (0, 1, 0), 1.3)
    # güverteye yerden metal merdiven (güneyden)
    ext_stair(G, root, P, (gx, gy - 3.4 - 6.3, 0.0), (0, 1, 0), 3.03, width=1.1, tag="deckstair") if False else None
    top = ext_stair(G, root, P, (gx + 3.9, gy - 7.6, 0.0), (0, 1, 0), 3.03, width=1.1, tag="deckstair")
    G.box(P["metal"], (gx + 3.9, top.y + 0.5, 2.98), (1.1, 1.0, 0.1), col=True)
    G.box(P["metal"], (gx + 3.35, top.y + 0.5, 2.98), (0.6, 1.0, 0.1), col=True)
    V.ramp_strip(root, "deckland", [Vector((gx + 3.9, top.y + 0.5, 3.04)), Vector((gx + 2.6, top.y + 0.5, 3.04))], (0, 1, 0), 1.0)
    # güverte: saksılar, bank, çamaşır
    for (px, py) in ((gx - 1.5, gy + 1.8), (gx + 1.2, gy + 2.0), (gx + 2.2, gy - 0.8)):
        V.pot(G, P, px, py, r=0.3, h=0.5, plant="bonsai" if px > gx else "leaf", m=P["roof2"]) if False else None
    for k, (px, py, kind) in enumerate(((gx - 1.5, gy + 1.8, "bonsai"), (gx + 1.2, gy + 2.1, "leaf"), (gx + 2.2, gy - 1.0, "leaf"))):
        G.lathe(P["roof2"], px, py, [(0, 3.03), (0.26, 3.03), (0.32, 3.5), (0, 3.45)], 12, col=True)
        V.shrub(G, P, px, py, 3.45, r=0.4, h=0.6, n=10)
    G.box(P["deck"], (gx - 0.3, gy - 1.9, 3.5), (1.6, 0.45, 0.07), col=True)
    for x in (gx - 1.8, gx + 1.4):
        G.cyl(P["metal"], (x, gy + 0.6, 4.05), 0.04, 2.0, segs=6, col=True)
    G.seg_box(P["rope"], (gx - 1.8, gy + 0.6, 5.0), (gx + 1.4, gy + 0.6, 5.0), 0.012, 0.012)
    for i, (x, m) in enumerate(((gx - 1.1, P["c2"]), (gx - 0.3, P["c1"]), (gx + 0.5, P["c3"]))):
        V.q("hang", "wash%d" % i, (x, gy + 0.6, 4.98), 0.55, 0.7, [m], axis='X', ncol=2, nb=3, amp=8.0, phase=i)
    # kapı saçağı (mavi) + isim levhası + posta kutusu + fener
    for s in (-1, 1):
        G.seg_box(P["metal"], (s * 0.9, cy - r + 0.05, 2.95), (s * 0.9, cy - r - 1.0, 2.8), 0.06, 0.06)
    G.roof(P["roof2"], P["roof"], 0.0, cy - r - 0.5, 2.9, 2.0, 0.9, 0.3, ov=0.2, kind='shed', shed_dir='-Y', thick=0.1, rib=0.3)
    V.board(G, P, S.wframe(cx, cy, r + 0.04, D(-72), 1.5), 0, 0, 0.3, 0.6, None, m=P["deck"])
    G.cyl(P["metal"], (1.6, -0.6, 0.55), 0.05, 1.1, segs=6, col=True)
    G.box(P["band"], (1.6, -0.6, 1.2), (0.4, 0.3, 0.32), col=True)
    G.seg_box(P["iron"], (-1.2, cy - r + 0.1, 2.5), (-1.2, cy - r - 0.5, 2.5), 0.04, 0.04)
    V.lantern(root, P, "lamp", (-1.2, cy - r - 0.5, 2.48), h=0.45, r=0.16)
    V.flag("flag", (cx - 1.5, cy + 1.5, h + 3.6), 1.2, 0.75, [P["c1"]])
    G.cyl(P["metal"], (cx - 1.5, cy + 1.5, h + 1.9), 0.04, 3.4, segs=6, col=True)
    V.finish(root, G, close=((2.5, -4.5, 2.0), (0, 0.4, 1.6)), extra_note="ev kapısı Godot (0,0,-0.6); doğuda kadeh güverte (kot 3.0) yerden metal merdiven + üst kat köprüsü")


# =================================================================== EVLER
def house_dome():
    """Kubbe ev (plan YENİ): alçak beyaz tambur + büyük mavi kubbe + kubbe penceresi."""
    root, G = V.begin(VIL, "kumo_house_dome")
    P = V.pal(VIL)
    cx, cy, r = 0.0, 5.0, 4.6
    G.lathe(P["roof2"], cx, cy, [(r - 0.2, 0), (r + 0.15, 0), (r + 0.15, 0.4), (r - 0.2, 0.4)], 40, col=True)
    V.drum_open(G, P, cx, cy, r, 0.0, 2.8, holes=[(-90, 1.2, 0.4, 2.2, "door"), (-40, 1.1, 1.1, 1.0, "win"), (-140, 1.1, 1.1, 1.0, "win"), (90, 1.1, 1.1, 1.0, "win")])
    G.lathe(P["band"], cx, cy, [(r - 0.05, 2.5), (r + 0.25, 2.5), (r + 0.25, 2.85), (r - 0.05, 2.85)], 40, col=True)
    zt = S.dome(G, P["roof"], cx, cy, r + 0.1, 2.85, 3.2, top_r=0.5)
    S.vent(G, P, cx, cy, zt, r=0.4)
    for a in (-90, 30, 150):
        M = S.wframe(cx, cy, (r + 0.1) * 0.78, D(a), 4.6)
        S.lbox(G, P["band"], M, (0, 0, 0.4), (1.2, 1.0, 0.3))
        S.lbox(G, P["dark"], M, (0, 0, 0.52), (0.85, 0.65, 0.1))
    V.finish(root, G, close=((2.5, -4.0, 2.0), (0, 0.5, 1.8)))


def house_wood():
    """Eski ahşap ev (plan YENİ: vadi): taş temel, koyu ahşap duvar, arduvaz beşik çatı, sundurma, odun yığını."""
    root, G = V.begin(VIL, "kumo_house_wood")
    P = V.pal(VIL)
    P2 = dict(P); P2["wall"] = V.K.mat("M_wood_wall_kumo", (0.45, 0.34, 0.24)); P2["trim"] = P["wood_dk"]
    V.slab(G, P["stone"], -4.3, 4.3, -0.3, 6.3, 0.0, 0.5)
    op = {'-Y': [(-1.5, 0.5, 1.1, 2.1, "door"), (1.6, 1.3, 1.4, 1.0, "win_s")], '-X': [(0, 1.3, 1.2, 1.0, "win_s")],
          '+X': [(0, 1.3, 1.2, 1.0, "win_s")], '+Y': [(0, 1.3, 1.2, 1.0, "win")]}
    V.shell(G, P2, -4.0, 4.0, 0.0, 6.0, 0.5, 3.6, t=0.2, open_=op)
    for x in (-4.0, -1.3, 1.3, 4.0):
        G.box(P["wood_dk"], (x, -0.02, 2.05), (0.18, 0.18, 3.1))
    G.box(P["wood_dk"], (0, -0.02, 3.55), (8.2, 0.2, 0.2))
    G.roof(P["wood_dk"], P["tile"], 0.0, 3.0, 3.6, 8.0, 6.0, 2.2, ov=0.7, kind='gable', axis='X', thick=0.2, rib=0.4)
    # sundurma
    for x in (-3.6, 0.6):
        G.cyl(P["wood_dk"], (x, -1.6, 1.4), 0.09, 2.8, segs=8, col=True)
    G.roof(P["wood_dk"], P["tile"], -1.5, -0.9, 2.8, 4.4, 1.4, 0.4, ov=0.15, kind='shed', shed_dir='-Y', thick=0.12, rib=0.35)
    G.box(P["deck"], (-1.5, -0.8, 0.45), (4.6, 1.6, 0.1), col=True)
    for k in range(4):
        for j in range(3 - k % 2):
            G.cyl(P["wood"], (4.6, 1.0 + j * 0.42 + 0.2 * (k % 2), 0.2 + k * 0.38), 0.19, 1.2, segs=8, axis='X')
    G.box(P["stone"], (2.8, 4.5, 6.3), (0.8, 0.8, 2.0), col=True)
    V.finish(root, G, close=((2.0, -5.0, 2.0), (-1.0, 0, 1.6)), door=(-1.5, 0, 0))


def house_cup():
    """Kadeh ev (kaynak ön plan): zeytin-gri çanak kaide üstünde güverteli iki katlı yapı, kaideye spiral merdiven."""
    root, G = V.begin(VIL, "kumo_house_cup")
    P = V.pal(VIL)
    cx, cy = 0.0, 4.0
    cup(G, P, cx, cy, 4.0, 4.0, 1.8, rail_gaps=[(250, 290)])
    V.drum_open(G, P, cx, cy, 2.6, 0.0, 4.0, holes=[(-90, 1.2, 0.2, 2.2, "door")], m=P["olive_dk"])   # kaide içi kapı (alt kat)
    P2 = dict(P); P2["wall"] = P["olive"]
    V.drum_open(G, P2, cx, cy, 2.8, 4.25, 8.0, holes=[(-90, 1.2, 0.0, 2.2, "door"), (0, 1.0, 1.0, 1.0, "win"), (180, 1.0, 1.0, 1.0, "win"),
                                                    (-150, 1.0, 1.0, 1.0, "win"), (-30, 1.0, 1.0, 1.0, "win")])
    G.lathe(P["olive_dk"], cx, cy, [(2.7, 7.8), (3.2, 7.95), (3.25, 8.2), (0, 8.4)], 32, col=True)
    for z in (5.0, 7.0):
        G.lathe(P["band"], cx, cy, [(2.75, z), (2.9, z), (2.9, z + 0.18), (2.75, z + 0.18)], 32)
    ext_stair(G, root, P, (-1.0, cy - 15.6, 0.0), (0, 1, 0), 4.22, width=1.2, tag="st")
    V.finish(root, G, close=((4.0, -5.0, 4.0), (0, 1.0, 3.5)), door=(0, 0, 1.4),
             extra_note="alt kapı Godot z=-1.4 (kaide), üst kapı güvertede (kot 4.2); güverteye önden metal merdiven önde (Godot z +11.6..+0.6)")


# =================================================================== HİZMET
def _cyl_shop(name, floors, r, holes, dome=False):
    root, G = V.begin(VIL, name)
    P = V.pal(VIL)
    cx, cy = 0.0, r + 0.2
    h = cyl_house(G, P, cx, cy, r, floors, holes=holes, hut=not dome, rail=not dome)
    if dome:
        zt = S.dome(G, P["roof"], cx, cy, r + 0.1, h + 0.25, r * 0.6, top_r=0.4)
        S.vent(G, P, cx, cy, zt)
    return root, G, P, cx, cy, h


def eatery():
    root, G, P, cx, cy, h = _cyl_shop("kumo_eatery", 1, 4.2, [(-90, 4.4, 0.95, 1.6, "gap"), (-35, 1.1, 0.4, 2.2, "door"), (150, 1.1, 1.2, 1.0, "win")])
    G.lathe(P["dark"], cx, cy, [(0, 0.5), (3.8, 0.5), (3.8, 2.8), (0, 2.8)], 24)
    Dr.counter(G, P, Dr.Tf(0, cy - 4.35, 0.0), w=4.0, d=0.55, h=1.0, stools=5, top=P["deck"])
    V.noren("noren", (0, cy - 4.32, 2.5), 4.2, 0.6, [P["c1"]], axis='X', panels=5)
    G.box(P["metal"], (0, cy - 4.32, 2.53), (4.4, 0.06, 0.06))
    for s in (-1, 1):
        G.seg_box(P["metal"], (s * 2.3, cy - 4.1, 2.9), (s * 2.3, cy - 6.0, 2.7), 0.06, 0.06)
        G.cyl(P["metal"], (s * 2.3, cy - 6.0, 1.35), 0.05, 2.7, segs=6, col=True)
    V.cloth_awning("awn", -2.3, 2.3, cy - 6.0, cy - 4.2, 2.7, 0.15, [P["c1"]], z_end=2.9)
    Dr.menu_board(G, P, Dr.Tf(0, cy - 4.3, 0.0), w=2.4, h=0.55, z=3.25, key="shoku")
    # dam: ızgara bacası (BBQ dumanlığı)
    G.cyl(P["metal"], (1.5, cy + 1.0, h + 1.2), 0.3, 2.0, segs=10)
    G.lathe(P["metal"], 1.5, cy + 1.0, [(0, h + 2.2), (0.55, h + 2.2), (0, h + 2.6)], 10)
    V.finish(root, G, close=((2.0, -4.0, 1.8), (0, 0.5, 1.5)), door=(2.4, 0, 0.9))


def weapon_shop():
    root, G, P, cx, cy, h = _cyl_shop("kumo_weapon_shop", 1, 3.6, [(-90, 1.4, 0.4, 2.3, "door_m"), (-40, 1.1, 1.2, 1.0, "win_b"), (-140, 1.1, 1.2, 1.0, "win_b")], dome=True)
    for s in (-1, 1):
        Dr.weapon_rack(G, P, Dr.Tf(s * 3.6, 0.0, s * 0.4), w=1.6, n=5)
    V.board(G, P, S.wframe(cx, cy, 3.64, D(-90), 2.85), 0, 0, 1.6, 0.42, "buki", m=P["band"])
    G.seg_box(P["metal"], (1.6, 0.6, 2.8), (2.0, -0.3, 2.8), 0.05, 0.05)
    V.swing_sign(root, P, "sign", (2.0, -0.3, 2.78), 0.6, 0.45, "buki", axis='X')
    # yıldırım çubuğu (Kumo kılıç ustası simgesi)
    G.cyl(P["metal"], (cx, cy, h + 3.4), 0.05, 2.0, segs=6)
    V.finish(root, G, close=((2.0, -4.5, 1.8), (0, 0.2, 1.5)))


def tailor():
    root, G, P, cx, cy, h = _cyl_shop("kumo_tailor", 2, 3.4, [(-90, 1.5, 0.4, 2.3, "door"), (-45, 1.2, 0.9, 1.4, "win"), (-135, 1.2, 0.9, 1.4, "win"),
                                                              (-90, 1.2, 3.9, 1.1, "win"), (-30, 1.1, 3.9, 1.1, "win")])
    G.box(P["metal"], (0, cy - 3.4 - 0.6, 2.95), (3.4, 0.06, 0.06))
    for s in (-1, 1):
        G.seg_box(P["metal"], (s * 1.7, cy - 3.2, 3.1), (s * 1.7, cy - 4.0, 2.95), 0.05, 0.05)
    for i, (x, m) in enumerate(((-1.2, P["c1"]), (-0.4, P["c3"]), (0.4, P["c2"]), (1.2, P["band"]))):
        V.q("hang", "fabric%d" % i, (x, cy - 4.0, 2.93), 0.7, 1.6, [m], axis='X', ncol=2, nb=4, amp=6.0, phase=i)
    Dr.bolts_rack(G, P, Dr.Tf(2.8, 0.2, -0.5))
    Dr.mannequin(G, P, Dr.Tf(-2.7, 0.0, 0.4), m=P["c3"])
    G.seg_box(P["metal"], (-2.0, 1.0, 3.4), (-2.5, 0.2, 3.4), 0.04, 0.04)
    V.swing_sign(root, P, "sign", (-2.5, 0.2, 3.38), 0.55, 0.5, "fuku", axis='X')
    V.finish(root, G, close=((1.8, -4.0, 2.0), (0, 0.4, 1.8)))


def pharmacy():
    root, G, P, cx, cy, h = _cyl_shop("kumo_pharmacy", 1, 3.4, [(-90, 1.2, 0.4, 2.2, "door"), (-40, 1.1, 1.2, 1.0, "win"), (-140, 1.1, 1.2, 1.0, "win")])
    V.board(G, P, S.wframe(cx, cy, 3.44, D(-90), 2.85), 0, 0, 1.4, 0.42, "kusuri", m=P["c3"])
    Dr.jar_shelf(G, P, Dr.Tf(2.5, 0.2, D(-35)), w=1.4)
    Dr.herb_rack(G, P, Dr.Tf(-2.6, 0.4, D(30)), w=1.8, z=2.0)
    for k in range(4):
        a = D(200 + k * 30)
        G.lathe(P["roof2"], cx + 2.2 * math.cos(a), cy + 2.2 * math.sin(a), [(0, h + 0.25), (0.3, h + 0.25), (0.35, h + 0.7), (0, h + 0.65)], 10)
        V.shrub(G, P, cx + 2.2 * math.cos(a), cy + 2.2 * math.sin(a), h + 0.65, r=0.35, h=0.4, n=8, m=P["succ"])
    V.finish(root, G, close=((2.0, -4.0, 1.8), (0, 0.4, 1.6)))


def inn():
    """Han: büyük kadeh güverte üstünde silindir oda kulesi + zemin lobisi (kaynak: büyük çanak yapılar)."""
    root, G = V.begin(VIL, "kumo_inn")
    P = V.pal(VIL)
    cx, cy = 0.0, 6.4
    V.drum_open(G, P, cx, cy, 4.0, 0.0, 4.0, holes=[(-90, 2.0, 0.3, 2.5, "door"), (-50, 1.3, 1.2, 1.2, "win"), (-130, 1.3, 1.2, 1.2, "win")], m=P["olive_dk"])
    cup(G, P, cx, cy, 6.0, 4.0, 4.0, deck=True, rail_gaps=[(315, 345)])
    h0 = 4.25
    P2 = dict(P)
    holes = [(a, 1.2, 0.9, 1.2, "win_s") for a in range(-150, 210, 40)] + [(a, 1.2, 3.9, 1.2, "win_s") for a in range(-130, 230, 40)]
    holes = [hh for hh in holes if abs(hh[0] + 90) > 15] + [(-90, 1.3, 0.0, 2.2, "door")]
    V.drum_open(G, P2, cx, cy, 4.2, h0, h0 + 6.0, holes=holes)
    G.lathe(P["band"], cx, cy, [(4.15, h0 + 2.8), (4.35, h0 + 2.8), (4.35, h0 + 3.1), (4.15, h0 + 3.1)], 40)
    G.lathe(P["band"], cx, cy, [(4.0, h0 + 6.0), (4.6, h0 + 6.0), (4.6, h0 + 6.3), (4.0, h0 + 6.3)], 40, col=True)
    zt = S.dome(G, P["roof"], cx, cy, 4.3, h0 + 6.3, 2.0, top_r=0.4); S.vent(G, P, cx, cy, zt)
    V.board(G, P, S.wframe(cx, cy, 4.25, D(-60), h0 + 0.8), 0, 1.0, 0.7, 2.2, "yado", vertical=True)
    ext_stair(G, root, P, (5.2, cy - 6.0 - 8.2, 0.0), (0, 1, 0), 4.24, width=1.4, tag="st")
    for s in (-1, 1):
        V.lantern(root, P, "lamp%d" % (s + 1), (s * 1.4, cy - 4.3, 2.95), h=0.5, r=0.17, phase=s)
        G.seg_box(P["iron"], (s * 1.4, cy - 3.95, 3.0), (s * 1.4, cy - 4.3, 3.0), 0.04, 0.04)
    V.finish(root, G, close=((3.0, -5.5, 3.0), (0, 1.5, 2.5)), door=(0, 0, 2.4),
             extra_note="lobi kapısı Godot z=-2.4; güverte kot 4.25, oda kapısı güvertede; doğudan metal merdiven")


def gamble():
    root, G, P, cx, cy, h = _cyl_shop("kumo_gamble", 1, 4.6, [(-90, 1.8, 0.4, 2.4, "door")] + [(a, 0.9, 2.0, 0.6, "win_b") for a in (-45, -135, 0, 180)], dome=True)
    V.noren("noren", (0, cy - 4.7, 2.85), 1.9, 1.2, [P["red"]], axis='X', panels=3)
    G.box(P["metal"], (0, cy - 4.7, 2.88), (2.1, 0.06, 0.06))
    Dr.dice_sign(G, P, Dr.Tf(0, cy - 4.9, 0.0), z=3.6)
    for s in (-1, 1):
        G.cyl(P["metal"], (s * 3.6, -0.9, 1.6), 0.06, 3.2, segs=8, col=True)
    V.A.sag_rope(root, "rope", (-3.6, -0.9, 3.15), (3.6, -0.9, 3.15), 0.35, 0.015, P["rope"])
    for k in range(5):
        t = (k + 1) / 6
        V.lantern(root, P, "lamp%d" % k, (-3.6 + 7.2 * t, -0.9, 3.13 - 0.35 * 4 * t * (1 - t)), h=0.45, r=0.16, phase=k,
                  paper=V.K.mat("M_lantern_paper_red", (0.95, 0.35, 0.25), emit=(1.0, 0.3, 0.15)))
    V.board(G, P, S.wframe(cx, cy, 4.65, D(-90), 3.9), 0, 0, 2.0, 0.42, "chohan", m=P["trim"])
    V.finish(root, G, close=((2.0, -4.0, 2.2), (0, 0.4, 2.0)))


def mission_office():
    root, G, P, cx, cy, h = _cyl_shop("kumo_mission_office", 2, 5.0, [(-90, 2.2, 0.4, 2.6, "door"), (-50, 1.3, 1.2, 1.2, "win"), (-130, 1.3, 1.2, 1.2, "win"),
                                                                      (-90, 1.4, 3.9, 1.2, "win"), (-60, 1.2, 3.9, 1.2, "win"), (-120, 1.2, 3.9, 1.2, "win")])
    Mk = S.wframe(cx, cy, 5.06, D(-90), 3.15)
    S.olathe(G, P["band"], Mk, [(0, -0.05), (0.55, -0.05), (0.58, 0.05), (0, 0.07)], 16)
    V.emblem(G, P["c2"], Mk, VIL, 0, 0, 0.42, d=0.07)
    Dr.notice_board(G, P, Dr.Tf(-3.4, -1.0, 0.25), w=2.2, roof=P["roof"])
    Dr.notice_board(G, P, Dr.Tf(3.4, -1.0, -0.25), w=2.2, roof=P["roof"])
    V.board(G, P, S.wframe(cx, cy, 5.06, D(-75), 2.0), 0, 0, 0.55, 1.6, "nin", vertical=True, m=P["deck"])
    G.cyl(P["metal"], (cx - 2.0, cy - 1.0, h + 2.0), 0.05, 3.6, segs=8, col=True)
    V.flag("flag", (cx - 2.0, cy - 1.0, h + 3.7), 1.4, 0.85, [P["c1"]])
    V.finish(root, G, close=((3.0, -5.5, 2.4), (0, 0.4, 2.2)))


def library():
    root, G = V.begin(VIL, "kumo_library")
    P = V.pal(VIL)
    cx, cy = 0.0, 6.0
    cup(G, P, cx, cy, 5.6, 7.0, 3.4, deck=False, ribs=30)
    V.drum_open(G, P, cx, cy, 3.6, 0.0, 3.0, holes=[(-90, 2.0, 0.2, 2.6, "door")], m=P["olive_dk"])
    G.lathe(P["roof"], cx, cy, [(0, 7.15), (5.85, 7.15), (5.5, 7.6), (3.0, 8.6), (0, 8.9)], 40, col=True)
    for a in range(0, 360, 30):
        M = S.wframe(cx, cy, 5.25, D(a), 5.6)
        S.lbox(G, P["dark"], M, (0, 0, 0.05), (0.5, 1.6, 0.1))
        S.lbox(G, P["band"], M, (0, -0.85, 0.12), (0.7, 0.08, 0.15))
    for s in (-1, 1):
        Dr.scroll_rack(G, P, Dr.Tf(s * 2.6, 2.0, -s * 0.5), w=1.6, h=2.0, rows=4, cols=5)
    G.roof(P["roof2"], P["roof"], 0, 1.8, 2.5, 7.0, 2.2, 0.4, ov=0.3, kind='shed', shed_dir='-Y', thick=0.12, rib=0.4)
    for x in (-3.4, 3.4):
        G.cyl(P["metal"], (x, 0.8, 1.25), 0.07, 2.5, segs=8, col=True)
    V.board(G, P, S.wframe(cx, cy, 3.66, D(-90), 2.9), 0, 0, 1.2, 0.45, "hon", m=P["deck"])
    V.finish(root, G, close=((3.0, -4.0, 2.2), (0, 2.0, 1.8)), door=(0, 0, 2.4))


def police():
    root, G, P, cx, cy, h = _cyl_shop("kumo_police", 1, 3.8, [(-90, 1.3, 0.4, 2.3, "door_m"), (-40, 1.1, 1.2, 1.0, "win_b"), (-140, 1.1, 1.2, 1.0, "win_b")])
    tx, ty = cx + 3.6, cy + 2.4
    V.drum_open(G, P, tx, ty, 1.6, 0.0, 9.0, holes=[(-60, 0.9, 3.0, 2.0, "door")])
    G.lathe(P["band"], tx, ty, [(1.5, 8.8), (2.4, 8.8), (2.4, 9.1), (0, 9.1)], 24, col=True)
    ring_rail(G, P, tx, ty, 2.35, 9.1)
    G.cyl(P["metal"], (tx, ty, 11.0), 0.05, 3.8, segs=6)
    for z in (4.0, 6.5):
        G.lathe(P["band"], tx, ty, [(1.55, z), (1.7, z), (1.7, z + 0.3), (1.55, z + 0.3)], 24)
    V.board(G, P, S.wframe(cx, cy, 3.84, D(-115), 1.0), 0, 0.8, 0.55, 1.6, "ban", vertical=True, m=P["deck"])
    Dr.notice_board(G, P, Dr.Tf(-2.8, -1.0, 0.3), w=1.6, h=1.0, roof=P["roof"])
    V.finish(root, G, close=((2.0, -4.5, 2.0), (0, 0.4, 1.6)), extra_note="nöbet kulesi kapısı damdan (kot 3.0)")


def training_ground():
    """Kadeh antrenman güvertesi (iğne tepesi): geniş çanak + yıldırım direkleri + hedefler + ağırlık taşları."""
    root, G = V.begin(VIL, "kumo_training_ground")
    P = V.pal(VIL)
    cx, cy = 0.0, 11.0
    cup(G, P, cx, cy, 10.5, 2.0, 7.0, ribs=40, rail_gaps=[(255, 285)])
    G.cyl(P["pave"], (cx, cy, 2.27), 10.3, 0.04, segs=48)
    ext_stair(G, root, P, (0.0, cy - 16.4, 0.0), (0, 1, 0), 2.24, width=2.0, tag="st")
    for k in range(5):
        a = D(30 + k * 30)
        x, y = cx + 8.5 * math.cos(a), cy + 8.5 * math.sin(a)
        G.cyl(P["metal"], (x, y, 2.25 + 2.0), 0.08, 4.0, segs=8, col=True)
        G.sphere(P["c3"], (x, y, 6.35), 0.18, segs=8, rings=5)
    for k in range(3):
        Dr.target_round(G, P, Dr.Tf(-6.0 + k * 2.6, cy + 6.0, 0.0, z=2.25))
    for k in range(2):
        Dr.dummy(G, P, Dr.Tf(5.0 + k * 2.0, cy - 3.0, 0.0, z=2.25))
    for k in range(4):
        G.cyl(P["stone"], (-5.0 + k * 0.9, cy - 4.0, 2.25 + 0.25 + 0.1 * k), 0.3 + 0.05 * k, 0.5 + 0.2 * k, segs=10, col=True)
    V.finish(root, G, close=((-6.0, 1.0, 5.0), (0, cy, 2.2)), extra_note="güverte kot 2.25, 21 m çap; önden 2 m geniş metal merdiven")


def cemetery():
    root, G = V.begin(VIL, "kumo_cemetery")
    P = V.pal(VIL)
    W_, D_ = 18.0, 14.0
    V.slab(G, P["pave"], -W_ / 2, W_ / 2, 0.0, D_, 0.0, 0.1)
    for (a, b) in (((-W_ / 2, 0.2), (-1.4, 0.2)), ((1.4, 0.2), (W_ / 2, 0.2)), ((-W_ / 2, D_), (W_ / 2, D_)), ((-W_ / 2, 0.2), (-W_ / 2, D_)), ((W_ / 2, 0.2), (W_ / 2, D_))):
        V.rail_line(G, P["metal"], (a[0], a[1], 0.1), (b[0], b[1], 0.1), h=1.0, post=1.2)
    for row in range(3):
        for k in range(5):
            if row == 0 and k == 2:
                continue
            Dr.grave(G, P, Dr.Tf(-6.0 + k * 3.0, 4.0 + row * 3.0, 0.0, z=0.1), style="pillar", m=P["roof2"])
    G.cyl(P["stone"], (0, 11.8, 0.4), 1.6, 0.6, segs=20, col=True)
    G.hull(P["stone"], [(-0.8, 11.5, 0.7), (0.8, 11.5, 0.7), (-0.8, 12.2, 0.7), (0.8, 12.2, 0.7), (-0.3, 11.8, 4.2), (0.3, 11.9, 4.0)], col=True)
    V.emblem(G, P["trim"], V.fr('-Y', 0, 11.6, 0), VIL, 0, 2.4, 0.4)
    V.finish(root, G, close=((3.0, 1.0, 2.5), (0, 9.0, 1.2)))


def _stall(name, kind, cm, phase):
    root, G = V.begin(VIL, name)
    P = V.pal(VIL)
    Dr.stall(G, P, Dr.Tf(0, 0.7, 0.0), kind=kind, w=2.8, d=1.6)
    V.cloth_awning("awn", -1.55, 1.55, -0.1, 1.5, 2.3, 0.12, [cm(P)], z_end=2.6, phase=phase)
    for s in (-1, 1):
        G.box(P["wood_dk"], (s * 1.35, 0.7, 2.35), (0.08, 1.7, 0.08))
    V.crate(G, P, 1.9, 0.5, 0.0, s=0.5)
    V.finish(root, G, close=((1.5, -3.0, 1.8), (0, 0.6, 1.1)))


def stall_a():
    _stall("kumo_stall_meat", "spice", lambda P: P["c1"], 0.3)


def stall_b():
    _stall("kumo_stall_fruit", "fruit", lambda P: P["c3"], 1.0)


def stall_c():
    _stall("kumo_stall_cloth", "cloth", lambda P: P["c2"], 2.0)


# =================================================================== GEÇİŞ
def _red_bridge(name, span):
    """Kırmızı çelik kafes köprü (plan YENİ): iki uçta beton ayak, kafes kirişler, ızgara döşeme."""
    root, G = V.begin(VIL, name)
    P = V.pal(VIL)
    red = V.K.mat("M_steel_red_kumo", (0.70, 0.18, 0.14), rough=0.5, metal=0.4)
    W = 2.6; Z = 0.0
    for y in (-1.0, span + 1.0):
        G.box(P["roof2"], (0, y, -1.5), (W + 1.0, 2.0, 3.0), col=True)
    G.box(P["metal"], (0, span / 2, -0.06), (W, span + 4.0, 0.12), col=True)
    n = max(4, int(span / 2.0))
    for s in (-1, 1):
        x = s * (W / 2 + 0.1)
        G.seg_box(red, (x, -1.0, 1.3), (x, span + 1.0, 1.3), 0.18, 0.18, col=True)
        G.seg_box(red, (x, -1.0, -0.05), (x, span + 1.0, -0.05), 0.2, 0.2)
        for i in range(n + 1):
            y = -1.0 + (span + 2.0) * i / n
            G.box(red, (x, y, 0.65), (0.14, 0.14, 1.3), col=True)
            if i < n:
                y2 = -1.0 + (span + 2.0) * (i + 1) / n
                G.seg_box(red, (x, y, 0.0) if i % 2 else (x, y, 1.3), (x, y2, 1.3) if i % 2 else (x, y2, 0.0), 0.1, 0.1)
        if span > 14:
            for i in range(0, n + 1, 2):
                y = -1.0 + (span + 2.0) * i / n
                G.seg_box(red, (x, y, -0.1), (x * 0.6, y, -1.2), 0.12, 0.12)
    for i in range(n + 1):
        y = -1.0 + (span + 2.0) * i / n
        G.box(red, (0, y, -0.18), (W + 0.4, 0.12, 0.16))
    V.lantern(root, P, "lampA", (W / 2 + 0.1, span / 2, 1.25), h=0.4, r=0.14) if span > 14 else None
    V.finish(root, G, close=((4.0, -3.0, 2.0), (0, span / 2, 0.5)), extra_note="döşeme kot 0, açıklık %.0f m (ayaklar dahil %.0f), genişlik 2.6" % (span, span + 4))


def red_bridge_s():
    _red_bridge("kumo_red_bridge_12", 12.0)


def red_bridge_l():
    _red_bridge("kumo_red_bridge_24", 24.0)


def cliff_stair():
    """İğne yüzü dış merdiveni (plan YENİ): kayaya ankrajlı metal zikzak merdiven, 2 kol, sahanlıklı; 6 m kot."""
    root, G = V.begin(VIL, "kumo_cliff_stair")
    P = V.pal(VIL)
    G.box(P["stone"], (0, 2.0, 4.0), (10.0, 1.6, 8.0), col=True)   # kaya yüzü örneği (önizleme + çarpışma)
    t1 = ext_stair(G, root, P, (-3.6, 0.6, 0.0), (1, 0, 0), 3.0, width=1.1, tag="st1")
    G.box(P["metal"], (t1.x + 0.6, 0.6, 2.96), (1.4, 1.2, 0.1), col=True)
    t2 = ext_stair(G, root, P, (t1.x + 0.6, -0.7, 3.0), (-1, 0, 0), 6.0, width=1.1, tag="st2")
    G.box(P["metal"], (t2.x - 0.5, -0.1, 5.96), (1.4, 2.5, 0.1), col=True)
    for (x, y, z) in ((t1.x + 0.6, 0.6, 2.9), (t2.x - 0.5, -0.1, 5.9)):
        G.seg_box(P["metal"], (x, y - 0.6, z), (x, 1.2, z - 1.4), 0.08, 0.08)
    V.finish(root, G, close=((6.0, -6.0, 4.0), (0, 0, 3.0)), extra_note="kaya yüzü y=1.2 (Godot z=-1.2) önizleme kutusu dahil; merdiven 0→3→6 m")


def ledge_rail():
    """Raf kenarı korkuluk seti (plan YENİ): 6 m modül, beton bordür + metal korkuluk + mavi bant."""
    root, G = V.begin(VIL, "kumo_ledge_rail")
    P = V.pal(VIL)
    G.box(P["roof2"], (0, 0, 0.15), (6.0, 0.4, 0.3), col=True)
    G.box(P["band"], (0, -0.21, 0.15), (6.0, 0.02, 0.12))
    V.rail_line(G, P["metal"], (-3.0, 0, 0.3), (3.0, 0, 0.3), h=1.0, post=1.0, r=0.03)
    V.finish(root, G, close=((2.0, -2.0, 1.2), (0, 0, 0.6)), extra_note="6 m modül, x ekseninde dizilir")


# =================================================================== SOKAK EŞYASI
def lamp():
    root, G = V.begin(VIL, "kumo_lamp")
    P = V.pal(VIL)
    G.cyl(P["roof2"], (0, 0, 0.2), 0.25, 0.4, segs=10, col=True)
    G.cyl(P["metal"], (0, 0, 1.7), 0.06, 3.0, segs=8, col=True)
    G.lathe(P["band"], 0, 0, [(0, 3.1), (0.35, 3.1), (0.12, 3.4), (0, 3.45)], 12)
    G.cyl(V.K.mat("M_lamp_glow_kumo", (1.0, 0.95, 0.8), emit=(1.0, 0.9, 0.7)), (0, 0, 2.95), 0.16, 0.3, segs=10)
    V.finish(root, G, close=((1.6, -2.0, 2.5), (0, 0, 2.5)))


def signpost():
    root, G = V.begin(VIL, "kumo_signpost")
    P = V.pal(VIL)
    G.cyl(P["roof2"], (0, 0, 0.15), 0.3, 0.3, segs=10, col=True)
    G.cyl(P["metal"], (0, 0, 1.4), 0.05, 2.5, segs=8, col=True)
    import big_kit as BK
    for k, (z, a) in enumerate(((2.4, 15), (2.1, -45), (1.8, 160))):
        R = BK.rotm((0, 0, D(a)))
        c = Vector((0, 0, z)) + R @ Vector((0.5, 0, 0))
        G.box(P["band"], tuple(c), (0.9, 0.04, 0.22), rot=(0, 0, D(a)))
        G.box(P["c2"], tuple(c + R @ Vector((0, -0.025, 0))), (0.55, 0.01, 0.05), rot=(0, 0, D(a)))
    V.finish(root, G, close=((1.8, -2.0, 2.0), (0, 0, 2.0)))


def water_tank():
    root, G = V.begin(VIL, "kumo_water_tank")
    P = V.pal(VIL)
    G.cyl(P["roof2"], (0, 0, 0.25), 1.2, 0.5, segs=20, col=True)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        G.cyl(P["metal"], (0.8 * math.cos(a), 0.8 * math.sin(a), 1.25), 0.07, 1.5, segs=6, col=True)
    G.lathe(P["wall"], 0, 0, [(0, 2.0), (1.0, 2.0), (1.05, 2.2), (1.05, 3.6), (0.9, 3.9), (0, 4.0)], 20, col=True)
    for z in (2.5, 3.2):
        G.lathe(P["band"], 0, 0, [(1.04, z), (1.1, z), (1.1, z + 0.15), (1.04, z + 0.15)], 20)
    G.tube(P["metal"], [(0, -1.0, 2.2), (0, -1.3, 2.0), (0, -1.3, 0.5)], 0.08, segs=8)
    V.finish(root, G, close=((2.5, -3.0, 2.5), (0, 0, 2.5)))


def bench():
    root, G = V.begin(VIL, "kumo_bench")
    P = V.pal(VIL)
    for s in (-1, 1):
        G.box(P["roof2"], (s * 0.75, 0, 0.22), (0.25, 0.5, 0.44), col=True)
    G.box(P["deck"], (0, 0, 0.48), (2.0, 0.5, 0.08), col=True)
    G.box(P["deck"], (0, 0.22, 0.8), (2.0, 0.06, 0.3))
    G.box(P["band"], (0, -0.26, 0.3), (1.3, 0.02, 0.1))
    V.finish(root, G, close=((1.5, -1.8, 1.2), (0, 0, 0.4)))


def planter():
    root, G = V.begin(VIL, "kumo_planter")
    P = V.pal(VIL)
    cup(G, P, 0, 0, 0.9, 0.8, 0.45, ribs=12, deck=False)
    G.cyl(P["soil"], (0, 0, 1.02), 0.85, 0.06, segs=16)
    # yamaç çamı fidanı (dal + iğne yaprak kartları)
    G.tube(P["wood_dk"], [(0, 0, 1.0), (0.1, 0.05, 1.6), (0.05, 0.0, 2.3)], [0.07, 0.05, 0.03], segs=6)
    for k in range(5):
        z = 1.5 + k * 0.18
        rr = 0.7 - k * 0.12
        for j in range(5):
            a = j * 1.26 + k * 0.6
            G.seg_box(V.K.mat("M_leaf_pine", (0.28, 0.42, 0.30)), (0.06, 0.02, z), (0.06 + rr * math.cos(a), 0.02 + rr * math.sin(a), z - 0.12), 0.22, 0.02)
    V.finish(root, G, close=((1.8, -2.0, 1.6), (0, 0, 1.2)))


ASSETS = {k: globals()[k] for k in (
    "player_home", "house_dome", "house_wood", "house_cup", "eatery", "weapon_shop", "tailor", "pharmacy", "inn", "gamble",
    "mission_office", "library", "police", "training_ground", "cemetery", "stall_a", "stall_b", "stall_c",
    "red_bridge_s", "red_bridge_l", "cliff_stair", "ledge_rail", "lamp", "signpost", "water_tank", "bench", "planter")}

if __name__ == "__main__":
    arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for a in arg:
        ASSETS[a]()
