"""GECE 2026-12-16 Iwagakure eksik yapıları. Kullanım: blender -b --python vx_iwa.py -- <asset>
Kaynak: refs/iwa/Iwagakure_no_Sato.png (gri taş silindir kuleler + yatay kat silmeli BASAMAKLI KONİ damlar, tepede küçük
mor / turuncu / mavi sivri başlık, küçük kare delik pencereler, kayaya oyulmuş / kayadan yükselen gövdeler, kuleler arası
direkli halat / kablolar, sağ altta taş korkuluklu teras), Iwagakure_no_Sato.webp, iwa_ref.jpg, Tsuchikage__guards.png.
Kapı -Y; orijin = ana kapı önü zemin.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vx_kit as V
import _vx_dress as Dr
import _suna_kit as S
from mathutils import Vector

D = math.radians
VIL = "iwa"


def courses(G, P, cx, cy, r, z0, z1, step=1.3):
    z = z0 + step
    while z < z1 - 0.3:
        G.lathe(P["band"], cx, cy, [(r - 0.05, z - 0.08), (r + 0.07, z - 0.08), (r + 0.07, z + 0.08), (r - 0.05, z + 0.08)], 32)
        z += step


def stone_drum(G, P, cx, cy, r, h, holes=(), step=1.3, m=None):
    G.lathe(P["stone"], cx, cy, [(r - 0.2, 0), (r + 0.2, 0), (r + 0.12, 0.5), (r - 0.2, 0.5)], 32, col=True)
    V.drum_open(G, P, cx, cy, r, 0.0, h, holes=holes, m=m, segs=32)
    courses(G, P, cx, cy, r, 0.4, h, step)


def stepped_cone(G, m, cx, cy, r, z, h, steps=6, over=0.35, col=True):
    """Basamaklı koni dam (kaynaktaki yatay halkalı külahlar)."""
    prof = [(0, z), (r + over, z)]
    dh = h / steps
    for i in range(steps):
        ri = (r + over) * (1 - i / steps * 0.88)
        rn = (r + over) * (1 - (i + 1) / steps * 0.88)
        prof += [(ri, z + i * dh + dh * 0.35), (ri - 0.08, z + i * dh + dh * 0.5), (rn + 0.05, z + (i + 1) * dh)]
    prof.append((0, z + h))
    G.lathe(m, cx, cy, prof, 32, col=col)
    return z + h


def cap(G, m, cx, cy, r, z, h, finial=True, P=None):
    G.lathe(m, cx, cy, [(0, z), (r, z), (r * 0.95, z + 0.12), (0, z + h)], 16, col=True)
    if finial and P:
        G.cyl(P["iron"], (cx, cy, z + h + 0.35), 0.03, 0.8, segs=6)
        G.sphere(P["iron"], (cx, cy, z + h + 0.1), 0.06, segs=6, rings=4)


def rock(G, P, cx, cy, sx, sy, h, seed=1, n=3, m=None):
    """Düzensiz granit kaya kütlesi: üst üste kaydırılmış dışbükey kabuklar (köşeli, yatay katmanlı)."""
    rnd = random.Random(seed)
    m = m or P["stone"]
    z = 0.0
    for k in range(n):
        hh = h / n * rnd.uniform(0.85, 1.15)
        sc = 1.0 - 0.22 * k
        ox, oy = rnd.uniform(-0.3, 0.3) * sx * 0.3, rnd.uniform(-0.3, 0.3) * sy * 0.3
        pts = []
        for j in range(9):
            a = 2 * math.pi * j / 9 + rnd.uniform(-0.2, 0.2)
            rr = rnd.uniform(0.8, 1.05)
            for zz, s2 in ((z, 1.0), (z + hh, rnd.uniform(0.8, 0.95))):
                pts.append((cx + ox + math.cos(a) * sx / 2 * sc * rr * s2, cy + oy + math.sin(a) * sy / 2 * sc * rr * s2,
                            zz + rnd.uniform(-0.15, 0.15)))
        G.hull(m, pts, col=True)
        z += hh * 0.92
    return z


def balustrade(G, P, p0, p1, h=1.0):
    """Taş korkuluk (kaynak sağ alt): alt kaide, baba dikmeleri, üst küpeşte."""
    p0 = Vector(p0); p1 = Vector(p1)
    L_ = (p1 - p0).length
    G.seg_box(P["band"], p0 + Vector((0, 0, 0.12)), p1 + Vector((0, 0, 0.12)), 0.35, 0.24, col=True)
    G.seg_box(P["band"], p0 + Vector((0, 0, h - 0.06)), p1 + Vector((0, 0, h - 0.06)), 0.32, 0.14, col=True)
    n = max(2, int(L_ / 0.5))
    for i in range(n + 1):
        p = p0.lerp(p1, i / n)
        G.cyl(P["wall"], (p.x, p.y, h / 2), 0.09 if i % 4 else 0.15, h - 0.2, segs=6)


def cable_pole(G, P, x, y, h=4.5):
    G.cyl(P["wood_dk"], (x, y, h / 2), 0.09, h, segs=6, col=True)
    G.seg_box(P["wood_dk"], (x - 0.4, y, h - 0.25), (x + 0.4, y, h - 0.25), 0.07, 0.07)


def stone_box(G, P, x0, x1, y0, y1, h, open_=None, parapet=True, gaps=()):
    V.shell(G, P, x0, x1, y0, y1, 0.0, h, t=0.4, open_=open_)
    V.slab(G, P["stone"], x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, 0.0, 0.5)
    V.slab(G, P["band"], x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.3, h - 0.3, h, col=True)
    z = 1.3
    while z < h - 0.3:
        V.band_rect(G, P["band"], x0, x1, y0, y1, z, h=0.14, out=0.06)
        z += 1.3
    if parapet:
        V.parapet(G, P["wall"], x0, x1, y0, y1, h, h=0.7, t=0.35, gaps=gaps, cap=P["band"])


# =================================================================== OYUNCU EVİ
def player_home():
    """Basamaklı koni damlı taş ev + mor başlıklı yan kule + arka kaya, önde taş korkuluklu avlu (taş fener, çalı, halat
    direği ve fener), yan kanatın düz damı korkuluklu teras (avludan taş merdiven)."""
    root, G = V.begin(VIL, "iwa_player_home")
    P = V.pal(VIL)
    cx, cy, r, h = -1.0, 7.6, 4.0, 4.2
    stone_drum(G, P, cx, cy, r, h, holes=[(-90, 1.3, 0.5, 2.3, "door"), (-50, 0.7, 1.6, 0.8, "win_s"), (-130, 0.7, 1.6, 0.8, "win_s"),
                                            (180, 0.6, 1.8, 0.6, "hole"), (150, 0.6, 1.8, 0.6, "hole")])
    zt = stepped_cone(G, P["band"], cx, cy, r, h, 3.6, steps=5)
    cap(G, P["roof"], cx, cy, 0.75, zt - 0.3, 1.3, P=P)
    # yan kule (turuncu başlık)
    tx, ty, tr = 3.4, 9.2, 2.0
    stone_drum(G, P, tx, ty, tr, 8.0, holes=[(a, 0.45, z, 0.55, "hole") for a in (-60, 60, 180) for z in (2.0, 4.6, 6.6)] + [(-120, 1.0, 4.0, 2.1, "door")])
    G.lathe(P["band"], tx, ty, [(1.9, 8.0), (2.35, 8.0), (2.35, 8.3), (0, 8.3)], 24, col=True)
    cap(G, P["roof2"], tx, ty, 2.4, 8.3, 2.0, P=P)
    # yan kanat (düz damlı teras, kuleye kapı) + arkadaki kaya
    stone_box(G, P, 1.4, 5.6, 4.2, 8.0, 4.0, open_={'-Y': [(0.0, 1.4, 0.8, 0.9, "win_s")], '+X': [(0.0, 1.4, 0.7, 0.8, "hole")]},
              gaps=[('-X', 0.0, 3.8)])
    rock(G, P, -2.0, 12.6, 9.0, 4.2, 9.0, seed=4)
    # avlu: taş korkuluk (önde kapı aralığı), taş döşeme, taş fener, çalı, halat direği
    V.slab(G, P["pave"], -5.6, 5.6, 0.0, 4.2, 0.0, 0.08)
    for (a, b) in (((-5.6, 0.0), (-1.1, 0.0)), ((1.1, 0.0), (5.6, 0.0)), ((-5.6, 0.0), (-5.6, 6.0)), ((5.6, 0.0), (5.6, 4.2))):
        balustrade(G, P, (a[0], a[1], 0.0), (b[0], b[1], 0.0))
    for s in (-1, 1):
        G.box(P["wall"], (s * 1.25, 0.0, 0.8), (0.45, 0.45, 1.6), col=True)
        cap(G, P["roof"], s * 1.25, 0.0, 0.32, 1.6, 0.45)
    tor(G, P, -3.8, 2.2)
    V.shrub(G, P, 4.2, 2.6, 0.08, r=0.8, h=1.0); V.shrub(G, P, -4.6, 4.8, 0.08, r=0.7, h=0.9)
    # dış merdiven: avludan yan kanat damına (doğu, kuzeye çıkar)
    top, R, n = V.stair(G, root, P, (0.65, 0.6, 0.08), (0, 1, 0), 1.2, 4.0, tag="stair", rails=(False, False))
    G.xprism(P["wall"], [(0.6, 0.0), (0.6, 1.1), (top.y, 4.0 + 1.0), (top.y, 0.0)], 0.0, 0.25, col=True)
    G.box(P["step"], (0.65, top.y + 0.4, 2.0), (1.2, 0.8, 4.0), col=True)
    V.ramp_strip(root, "land", [Vector((0.65, top.y + 0.4, 4.0)), Vector((2.4, top.y + 0.4, 4.0))], (0, 1, 0), 0.8)
    cable_pole(G, P, 5.2, 1.0)
    V.A.sag_rope(root, "cable", (5.2, 1.0, 4.25), (tx, ty - 1.9, 7.0), 0.5, 0.015, P["rope"])
    V.lantern(root, P, "lamp", (4.9, 1.0, 4.2), h=0.45, r=0.16)
    G.seg_box(P["iron"], (5.2, 1.0, 4.25), (4.9, 1.0, 4.25), 0.04, 0.04)
    V.board(G, P, S.wframe(cx, cy, r + 0.04, D(-70), 1.6), 0, 0, 0.32, 0.6, None, m=P["wood"])
    V.finish(root, G, close=((2.5, -4.5, 2.0), (-1.0, 2.5, 1.8)), door=(0, 0, 0),
             extra_note="avlu girişi (0,0,0); ev kapısı Godot (-1.0,0,-3.6); avludan yan kanat damına taş merdiven (kot 4.0)")


def tor(G, P, x, y, s=1.0):
    """Taş fener (tōrō) — taş fener ailesinin küçüğü."""
    G.cyl(P["stone"], (x, y, 0.15 * s), 0.35 * s, 0.3 * s, segs=8, col=True)
    G.cyl(P["wall"], (x, y, 0.65 * s), 0.12 * s, 0.7 * s, segs=8, col=True)
    G.box(P["wall"], (x, y, 1.08 * s), (0.5 * s, 0.5 * s, 0.14 * s))
    G.box(P["wall"], (x, y, 1.35 * s), (0.36 * s, 0.36 * s, 0.4 * s))
    G.box(V.K.mat("M_lamp_glow_iwa", (1.0, 0.8, 0.5), emit=(1.0, 0.65, 0.3)), (x, y, 1.35 * s), (0.38 * s, 0.2 * s, 0.22 * s))
    G.lathe(P["wall"], x, y, [(0, 1.55 * s), (0.45 * s, 1.55 * s), (0.42 * s, 1.65 * s), (0, 1.95 * s)], 8)


# =================================================================== EVLER
def house_cone():
    """Konik damlı taş ev (plan YENİ: kule tepesi): geniş basamaklı koni, alçak tambur, mavi başlık."""
    root, G = V.begin(VIL, "iwa_house_cone")
    P = V.pal(VIL)
    cx, cy, r = 0.0, 4.6, 4.2
    stone_drum(G, P, cx, cy, r, 3.0, holes=[(-90, 1.2, 0.5, 2.2, "door"), (-40, 0.6, 1.5, 0.6, "hole"), (-140, 0.6, 1.5, 0.6, "hole"), (60, 0.6, 1.5, 0.6, "hole")])
    zt = stepped_cone(G, P["band"], cx, cy, r, 3.0, 4.6, steps=7, over=0.5)
    cap(G, V.K.mat("M_roof_iwa_blue", (0.38, 0.45, 0.66)), cx, cy, 0.6, zt - 0.3, 1.0, P=P)
    for a in (-60, 30, 160):   # dam pencereleri (koni basamağında küçük çatı penceresi)
        M = S.wframe(cx, cy, r * 0.75, D(a), 4.4)
        S.lbox(G, P["wall"], M, (0, 0.3, 0.3), (0.8, 0.9, 0.7), col=True)
        S.lbox(G, P["dark"], M, (0, 0.35, 0.66), (0.45, 0.5, 0.04))
    V.finish(root, G, close=((2.5, -4.0, 2.0), (0, 0.5, 1.8)))


def house_tower():
    root, G = V.begin(VIL, "iwa_house_tower")
    P = V.pal(VIL)
    cx, cy, r = 0.0, 2.8, 2.6
    holes = [(-90, 1.1, 0.5, 2.2, "door")] + [(a, 0.5, z, 0.6, "hole") for a in (-30, 90, 210) for z in (3.0, 5.6, 8.2, 10.8)] + \
            [(-150, 0.9, z, 1.0, "win_s") for z in (4.0, 9.0)]
    stone_drum(G, P, cx, cy, r, 12.5, holes=holes)
    G.lathe(P["band"], cx, cy, [(2.5, 12.5), (2.95, 12.5), (2.95, 12.85), (0, 12.85)], 24, col=True)
    cap(G, P["roof2"], cx, cy, 3.0, 12.85, 2.4, P=P)
    rock(G, P, 1.8, 4.8, 5.0, 4.0, 4.0, seed=7)
    V.finish(root, G, close=((2.0, -3.5, 2.0), (0, 0.4, 1.8)))


def house_rockpair():
    """Kayadan yükselen ikiz ev: ortak granit kaya, iki taş gövde (biri basamaklı koni, biri mor başlıklı kule), oyma basamaklar."""
    root, G = V.begin(VIL, "iwa_house_rockpair")
    P = V.pal(VIL)
    top = rock(G, P, 0.0, 6.0, 12.0, 8.0, 3.0, seed=11, n=2)
    stone_drum(G, P, -3.0, 6.0, 2.6, 3.2 + 2.6, holes=[(-90, 1.1, 2.9, 2.2, "door"), (180, 0.5, 3.8, 0.6, "hole")])
    zt = stepped_cone(G, P["band"], -3.0, 6.0, 2.6, 5.8, 2.6, steps=4)
    cap(G, P["roof"], -3.0, 6.0, 0.5, zt - 0.2, 0.9, P=P)
    stone_drum(G, P, 3.0, 6.5, 2.0, 9.0, holes=[(-90, 1.0, 2.9, 2.2, "door")] + [(a, 0.45, z, 0.55, "hole") for a in (-30, 60) for z in (5.0, 7.2)])
    G.lathe(P["band"], 3.0, 6.5, [(1.9, 9.0), (2.3, 9.0), (2.3, 9.3), (0, 9.3)], 24, col=True)
    cap(G, P["roof"], 3.0, 6.5, 2.35, 9.3, 1.8, P=P)
    # kayaya oyulmuş basamaklar (önden ortadan kaya üstüne)
    t2, R, n = V.stair(G, root, P, (0.0, -0.6, 0.0), (0, 1, 0), 1.6, 2.9, tag="stair", rails=(False, False))
    G.box(P["step"], (0, t2.y + 0.8, 1.45), (5.5, 1.6, 2.9), col=True)
    V.ramp_strip(root, "land", [Vector((-2.8, t2.y + 0.8, 2.9)), Vector((2.8, t2.y + 0.8, 2.9))], (0, 1, 0), 1.4)
    balustrade(G, P, (-2.8, t2.y + 0.05 - 0.0, 2.9), (-0.9, t2.y + 0.05, 2.9))
    balustrade(G, P, (0.9, t2.y + 0.05, 2.9), (2.8, t2.y + 0.05, 2.9))
    V.finish(root, G, close=((3.0, -4.0, 3.5), (0, 3.0, 2.8)), extra_note="kaya üstü kot 2.9; iki kapı x=-3.0 ve x=3.0 (kaya üstünde)")


# =================================================================== HİZMET
def _round_shop(name, r, holes, h=3.6, cone=True, capm="roof"):
    root, G = V.begin(VIL, name)
    P = V.pal(VIL)
    cx, cy = 0.0, r + 0.2
    stone_drum(G, P, cx, cy, r, h, holes=holes)
    if cone:
        zt = stepped_cone(G, P["band"], cx, cy, r, h, r * 0.85, steps=5)
        cap(G, P[capm], cx, cy, 0.55, zt - 0.25, 1.0, P=P)
    return root, G, P, cx, cy, h


def eatery():
    root, G, P, cx, cy, h = _round_shop("iwa_eatery", 4.2, [(-90, 4.2, 0.95, 1.6, "gap"), (-35, 1.1, 0.5, 2.2, "door"), (160, 0.6, 1.6, 0.6, "hole")])
    G.lathe(P["dark"], cx, cy, [(0, 0.5), (3.7, 0.5), (3.7, 2.9), (0, 2.9)], 24)
    Dr.counter(G, P, Dr.Tf(0, cy - 4.35, 0.0), w=3.8, d=0.55, h=1.0, stools=5)
    V.noren("noren", (0, cy - 4.32, 2.5), 4.0, 0.6, [P["c1"]], axis='X', panels=5)
    G.box(P["wood_dk"], (0, cy - 4.32, 2.53), (4.2, 0.06, 0.06))
    for s in (-1, 1):
        G.seg_box(P["wood_dk"], (s * 2.3, cy - 4.1, 3.1), (s * 2.3, cy - 5.9, 2.7), 0.08, 0.08)
        G.cyl(P["wood_dk"], (s * 2.3, cy - 5.9, 1.35), 0.07, 2.7, segs=6, col=True)
    G.roof(P["wood_dk"], P["roof2"], 0.0, cy - 5.0, 2.75, 4.6, 1.8, 0.35, ov=0.2, kind='shed', shed_dir='-Y', thick=0.12, rib=0.35)
    Dr.menu_board(G, P, Dr.Tf(0, cy - 4.3, 0.0), w=2.6, h=0.55, z=3.3, key="ramen")
    G.cyl(P["wall"], (1.8, cy + 1.2, h + 2.6), 0.35, 2.6, segs=10)
    V.finish(root, G, close=((2.0, -4.0, 1.8), (0, 0.5, 1.5)), door=(2.4, 0, 0.9))


def weapon_shop():
    """Silah dükkânı + demirci ocağı: taş kutu, yan tarafta açık ocak sundurması, tırpan/kılıç rafı, örs."""
    root, G = V.begin(VIL, "iwa_weapon_shop")
    P = V.pal(VIL)
    stone_box(G, P, -3.5, 3.5, 0.0, 6.5, 4.0, open_={'-Y': [(-1.0, 0.5, 1.3, 2.3, "door_m"), (1.8, 1.4, 1.0, 1.0, "win_b")], '+X': [(0, 1.4, 0.6, 0.6, "hole")]})
    G.lathe(P["band"], 2.2, 4.6, [(0, 4.0), (1.0, 4.0), (1.0, 5.8), (0.6, 6.4), (0, 6.4)], 12, col=True)   # ocak bacası
    for (x, y) in ((4.0, 0.2), (6.6, 0.2), (4.0, 4.0), (6.6, 4.0)):
        G.cyl(P["wood_dk"], (x, y, 1.4), 0.1, 2.8, segs=8, col=True)
    G.roof(P["wood_dk"], P["roof2"], 5.3, 2.1, 2.8, 2.8, 4.0, 0.5, ov=0.3, kind='shed', shed_dir='+X', axis='X', thick=0.12, rib=0.35) if False else \
        G.roof(P["wood_dk"], P["roof2"], 5.3, 2.1, 2.8, 2.8, 4.0, 0.6, ov=0.3, kind='hip', axis='X', thick=0.12, rib=0.35)
    G.box(P["wall"], (5.3, 3.2, 0.5), (1.6, 1.0, 1.0), col=True)
    G.box(V.K.mat("M_forge_glow", (1.0, 0.45, 0.15), emit=(1.0, 0.4, 0.1)), (5.3, 3.2, 1.02), (1.0, 0.6, 0.05))
    G.box(P["iron"], (5.0, 1.3, 0.35), (0.35, 0.3, 0.7), col=True)
    G.box(P["iron"], (5.0, 1.3, 0.78), (0.8, 0.3, 0.16))
    Dr.weapon_rack(G, P, Dr.Tf(-2.2, -1.4, 0.1), w=1.8)
    V.board(G, P, V.fr('-Y', 0, 0, 0), -1.0, 3.3, 1.6, 0.45, "buki")
    G.seg_box(P["iron"], (1.0, -0.05, 3.2), (1.0, -0.8, 3.2), 0.04, 0.04)
    V.swing_sign(root, P, "sign", (1.0, -0.75, 3.18), 0.6, 0.45, "buki", axis='X')
    V.finish(root, G, close=((3.0, -4.5, 2.0), (0.5, 0.5, 1.5)), door=(-1.0, 0, 0))


def tailor():
    root, G, P, cx, cy, h = _round_shop("iwa_tailor", 3.4, [(-90, 1.5, 0.5, 2.3, "door"), (-45, 1.2, 1.0, 1.3, "win"), (-135, 1.2, 1.0, 1.3, "win"),
                                                            (180, 0.5, 1.6, 0.6, "hole")], h=6.0, capm="roof")
    G.box(P["wood_dk"], (0, cy - 4.0, 3.0), (3.6, 0.07, 0.07))
    for s in (-1, 1):
        G.seg_box(P["wood_dk"], (s * 1.8, cy - 3.2, 3.2), (s * 1.8, cy - 4.0, 3.0), 0.06, 0.06)
    for i, (x, m) in enumerate(((-1.3, P["c1"]), (-0.45, P["c3"]), (0.45, P["c2"]), (1.3, P["c1"]))):
        V.q("hang", "fabric%d" % i, (x, cy - 4.0, 2.98), 0.75, 1.7, [m], axis='X', ncol=2, nb=4, amp=6.0, phase=i)
    Dr.bolts_rack(G, P, Dr.Tf(2.8, 0.1, -0.5))
    Dr.mannequin(G, P, Dr.Tf(-2.8, 0.0, 0.4), m=P["c3"])
    G.seg_box(P["iron"], (-2.0, 1.2, 3.5), (-2.5, 0.3, 3.5), 0.04, 0.04)
    V.swing_sign(root, P, "sign", (-2.5, 0.3, 3.48), 0.55, 0.5, "fuku", axis='X')
    V.finish(root, G, close=((1.8, -4.0, 2.0), (0, 0.4, 1.8)))


def pharmacy():
    root, G, P, cx, cy, h = _round_shop("iwa_pharmacy", 3.4, [(-90, 1.2, 0.5, 2.2, "door"), (-40, 0.9, 1.4, 0.9, "win_s"), (-140, 0.9, 1.4, 0.9, "win_s")], capm="roof2")
    V.board(G, P, S.wframe(cx, cy, 3.45, D(-90), 2.95), 0, 0, 1.4, 0.42, "kusuri", m=P["c3"])
    Dr.jar_shelf(G, P, Dr.Tf(2.5, 0.2, D(-35)), w=1.4)
    Dr.herb_rack(G, P, Dr.Tf(-2.6, 0.4, D(30)), w=1.8, z=2.0)
    rock(G, P, 0.5, 8.2, 6.0, 3.0, 3.0, seed=3, n=2)
    V.finish(root, G, close=((2.0, -4.0, 1.8), (0, 0.4, 1.6)))


def inn():
    """Han: üç katlı taş blok + köşede iki koni damlı kule, kemerli giriş, fenerler."""
    root, G = V.begin(VIL, "iwa_inn")
    P = V.pal(VIL)
    wins = [(u, z, 0.9, 1.1, "win_s") for u in (-3.6, -1.4, 1.4, 3.6) for z in (3.8, 6.6)] + [(u, 1.4, 0.9, 1.0, "win_s") for u in (-3.6, 3.6)]
    stone_box(G, P, -5.5, 5.5, 0.0, 9.0, 8.8, open_={'-Y': wins + [(0, 0.5, 2.0, 2.6, "door")],
                                                       '-X': [(u, z, 0.6, 0.7, "hole") for u in (-2, 2) for z in (4.0, 6.8)],
                                                       '+X': [(u, z, 0.6, 0.7, "hole") for u in (-2, 2) for z in (4.0, 6.8)]})
    for s in (-1, 1):
        stone_drum(G, P, s * 5.5, 0.4, 1.6, 10.2, holes=[(a, 0.4, z, 0.5, "hole") for a in (-90, s * 0 + (0 if s > 0 else 180)) for z in (3.0, 6.0, 8.6)])
        G.lathe(P["band"], s * 5.5, 0.4, [(1.5, 10.2), (1.9, 10.2), (1.9, 10.5), (0, 10.5)], 20, col=True)
        cap(G, P["roof"] if s < 0 else P["roof2"], s * 5.5, 0.4, 1.95, 10.5, 1.8, P=P)
    G.roof(P["wood_dk"], P["roof"], 0.0, -0.6, 3.2, 3.4, 1.2, 0.4, ov=0.2, kind='shed', shed_dir='-Y', thick=0.12, rib=0.3)
    V.board(G, P, V.fr('-Y', 2.6, 0, 0), 0, 2.3, 0.7, 2.2, "yado", vertical=True)
    for s in (-1, 1):
        V.lantern(root, P, "lamp%d" % (s + 1), (s * 1.6, -0.4, 2.95), h=0.5, r=0.17, phase=s)
        G.seg_box(P["iron"], (s * 1.6, 0.0, 3.0), (s * 1.6, -0.4, 3.0), 0.04, 0.04)
    V.finish(root, G, close=((3.0, -5.5, 2.5), (0, 0.5, 2.2)))


def gamble():
    root, G, P, cx, cy, h = _round_shop("iwa_gamble", 4.6, [(-90, 1.8, 0.5, 2.4, "door")] + [(a, 0.5, 2.2, 0.6, "hole") for a in (-45, -135, 0, 180, 90)], h=4.4)
    V.noren("noren", (0, cy - 4.7, 2.95), 1.9, 1.2, [P["red"]], axis='X', panels=3)
    G.box(P["wood_dk"], (0, cy - 4.7, 2.98), (2.1, 0.06, 0.06))
    Dr.dice_sign(G, P, Dr.Tf(0, cy - 4.9, 0.0), z=3.75)
    for s in (-1, 1):
        cable_pole(G, P, s * 3.8, -0.9, h=3.4)
    V.A.sag_rope(root, "rope", (-3.8, -0.9, 3.15), (3.8, -0.9, 3.15), 0.35, 0.015, P["rope"])
    for k in range(5):
        t = (k + 1) / 6
        V.lantern(root, P, "lamp%d" % k, (-3.8 + 7.6 * t, -0.9, 3.13 - 0.35 * 4 * t * (1 - t)), h=0.45, r=0.16, phase=k,
                  paper=V.K.mat("M_lantern_paper_red", (0.95, 0.35, 0.25), emit=(1.0, 0.3, 0.15)))
    V.board(G, P, S.wframe(cx, cy, 4.65, D(-90), 4.0), 0, 0, 2.0, 0.42, "chohan", m=P["wood_dk"])
    V.finish(root, G, close=((2.0, -4.0, 2.2), (0, 0.4, 2.0)))


def mission_office():
    root, G = V.begin(VIL, "iwa_mission_office")
    P = V.pal(VIL)
    stone_box(G, P, -5.5, 5.5, 0.0, 8.0, 5.0, open_={'-Y': [(0, 0.5, 2.2, 2.8, "door"), (-3.4, 1.5, 1.0, 1.1, "win_s"), (3.4, 1.5, 1.0, 1.1, "win_s")],
                                                       '-X': [(0, 1.5, 0.6, 0.7, "hole")], '+X': [(0, 1.5, 0.6, 0.7, "hole")]})
    stone_drum(G, P, 0, 4.5, 2.6, 9.0, holes=[(a, 0.5, z, 0.6, "hole") for a in (-60, 60, 180) for z in (6.0, 7.6)])
    zt = stepped_cone(G, P["band"], 0, 4.5, 2.6, 9.0, 2.6, steps=4)
    cap(G, P["roof"], 0, 4.5, 0.5, zt - 0.2, 0.9, P=P)
    Mk = S.wframe(0, 4.5, 2.65, D(-90), 7.0)
    S.olathe(G, P["band"], Mk, [(0, -0.05), (0.55, -0.05), (0.58, 0.05), (0, 0.07)], 16)
    V.emblem(G, P["c1"], Mk, VIL, 0, 0, 0.42, d=0.07)
    Dr.notice_board(G, P, Dr.Tf(-3.4, -1.6, 0.12), w=2.4, roof=P["roof"])
    Dr.notice_board(G, P, Dr.Tf(3.4, -1.6, -0.12), w=2.4, roof=P["roof"])
    V.board(G, P, V.fr('-Y', 0, 0, 0), 0, 3.85, 1.4, 0.5, "nin")
    G.cyl(P["wood_dk"], (2.2, 4.5, 10.5), 0.05, 3.0, segs=8, col=True)
    V.flag("flag", (2.2, 4.5, 11.9), 1.4, 0.85, [P["c1"]])
    V.finish(root, G, close=((2.6, -6.0, 2.3), (0, 0, 2.2)))


def library():
    root, G, P, cx, cy, h = _round_shop("iwa_library", 5.4, [(-90, 2.0, 0.5, 2.8, "door")] + [(a, 0.45, 3.0, 2.6, "hole") for a in range(-150, 210, 30) if a != -90],
                                        h=7.0, cone=False)
    zt = stepped_cone(G, P["band"], cx, cy, 5.4, 7.0, 5.0, steps=8, over=0.5)
    cap(G, P["roof"], cx, cy, 0.7, zt - 0.3, 1.2, P=P)
    for s in (-1, 1):
        Dr.scroll_rack(G, P, Dr.Tf(s * 2.6, 0.2, -s * 0.4), w=1.6, h=2.0, rows=4, cols=5)
    G.roof(P["wood_dk"], P["roof"], 0, -0.4, 3.4, 3.0, 1.4, 0.4, ov=0.2, kind='shed', shed_dir='-Y', thick=0.12, rib=0.3)
    V.board(G, P, S.wframe(cx, cy, 5.45, D(-90), 3.7), 0, 0.3, 1.2, 0.45, "hon")
    V.finish(root, G, close=((3.0, -4.0, 2.2), (0, 1.0, 1.8)))


def police():
    root, G = V.begin(VIL, "iwa_police")
    P = V.pal(VIL)
    stone_box(G, P, -4.0, 4.0, 0.0, 7.0, 4.2, open_={'-Y': [(-1.2, 0.5, 1.3, 2.4, "door_m"), (2.0, 1.5, 1.0, 0.9, "win_b")], '-X': [(0, 1.5, 0.6, 0.6, "hole")]})
    stone_drum(G, P, 3.6, 6.2, 1.9, 11.0, holes=[(200, 1.0, 4.2, 2.0, "door")] + [(a, 0.4, z, 0.5, "hole") for a in (-60, 60) for z in (6.5, 8.6)])
    G.lathe(P["band"], 3.6, 6.2, [(1.8, 11.0), (2.5, 11.0), (2.5, 11.3), (0, 11.3)], 24, col=True)
    for k in range(8):
        a = k * math.pi / 4
        G.box(P["wall"], (3.6 + 2.3 * math.cos(a), 6.2 + 2.3 * math.sin(a), 11.75), (0.45, 0.45, 0.9), rot=(0, 0, a), col=True)
    V.board(G, P, V.fr('-Y', -3.0, 0, 0), 0, 1.6, 0.55, 1.8, "ban", vertical=True)
    Dr.notice_board(G, P, Dr.Tf(-3.0, -1.5, 0.0), w=1.6, h=1.0, roof=P["roof"])
    tor(G, P, 1.0, -1.2)
    V.finish(root, G, close=((2.0, -5.0, 2.0), (-1.0, 0, 1.6)), door=(-1.2, 0, 0))


def training_ground():
    """Taş antrenman sahası: granit kayalar (toprak jutsu taşları), taş bordür, hedefler, kukla, taş fenerler."""
    root, G = V.begin(VIL, "iwa_training_ground")
    P = V.pal(VIL)
    W_, D_ = 26.0, 20.0
    V.slab(G, V.K.mat("M_ground_dirt_iwa", (0.55, 0.48, 0.42)), -W_ / 2, W_ / 2, 0.0, D_, -0.05, 0.02)
    for (a, b) in (((-W_ / 2, 0), (-2.0, 0)), ((2.0, 0), (W_ / 2, 0)), ((-W_ / 2, D_), (W_ / 2, D_)), ((-W_ / 2, 0), (-W_ / 2, D_)), ((W_ / 2, 0), (W_ / 2, D_))):
        G.seg_box(P["band"], (a[0], a[1], 0.25), (b[0], b[1], 0.25), 0.5, 0.5, col=True)
    for k, (x, y, s) in enumerate(((-7, 12, 3.0), (-2, 15, 4.5), (5, 13, 2.4), (8, 7, 3.4), (-9, 5, 2.0))):
        rock(G, P, x, y, s, s * 0.8, s * 0.9, seed=20 + k, n=2)
    for k in range(3):
        Dr.target_round(G, P, Dr.Tf(-4.0 + k * 3.0, 18.5, 0.0))
    for k in range(2):
        Dr.dummy(G, P, Dr.Tf(3.0 + k * 2.4, 4.0, 0.0))
    Dr.weapon_rack(G, P, Dr.Tf(11.5, 15.0, D(-90)), w=1.6)
    for s in (-1, 1):
        tor(G, P, s * 2.6, 0.8, 1.2)
    V.finish(root, G, close=((-5.0, 2.0, 3.0), (0, 11.0, 1.0)))


def cemetery():
    root, G = V.begin(VIL, "iwa_cemetery")
    P = V.pal(VIL)
    W_, D_ = 18.0, 14.0
    V.slab(G, V.K.mat("M_ground_dirt_iwa", (0.55, 0.48, 0.42)), -W_ / 2, W_ / 2, 0.0, D_, -0.05, 0.02)
    for (a, b) in (((-W_ / 2, 0), (-1.4, 0)), ((1.4, 0), (W_ / 2, 0)), ((-W_ / 2, D_), (W_ / 2, D_)), ((-W_ / 2, 0), (-W_ / 2, D_)), ((W_ / 2, 0), (W_ / 2, D_))):
        balustrade(G, P, (a[0], a[1], 0), (b[0], b[1], 0), h=0.9)
    for row in range(3):
        for k in range(5):
            if row == 0 and k == 2:
                continue
            Dr.grave(G, P, Dr.Tf(-6.0 + k * 3.0, 4.0 + row * 3.0, 0.2 * k), style="cairn", m=P["stone"])
    top = rock(G, P, 0, 12.0, 3.6, 2.0, 1.2, seed=31, n=1)
    G.hull(P["wall"], [(-0.7, 11.7, top), (0.7, 11.7, top), (-0.7, 12.2, top), (0.7, 12.2, top), (-0.5, 11.8, top + 3.0), (0.5, 11.8, top + 3.0), (0, 11.9, top + 3.6)], col=True)
    V.emblem(G, P["ink"], V.fr('-Y', 0, 11.65, top), VIL, 0, 1.6, 0.4)
    for s in (-1, 1):
        tor(G, P, s * 1.8, 10.6)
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
    _stall("iwa_stall_tools", "tools", lambda P: P["c1"], 0.3)


def stall_b():
    _stall("iwa_stall_spice", "spice", lambda P: P["c3"], 1.0)


def stall_c():
    _stall("iwa_stall_fruit", "fruit", lambda P: P["c2"], 2.0)


# =================================================================== GEÇİŞ
def stone_stair():
    """Taş merdiven (kayadan kesme yanaklı, taş korkuluklu), 6 m kot, sahanlıklı."""
    root, G = V.begin(VIL, "iwa_stone_stair")
    P = V.pal(VIL)
    wd = 2.4
    top, R, n = V.stair(G, root, P, (0, 0, 0), (0, 1, 0), wd, 6.0, tag="stair", rails=(False, False))
    L_ = top.y
    for s in (-1, 1):
        x = s * (wd / 2 + 0.3)
        G.xprism(P["stone"], [(0, 0), (0, R + 0.5), (L_, 6.5), (L_ + 2.5, 6.5), (L_ + 2.5, 0)], x - 0.3, x + 0.3, col=True)
        balustrade(G, P, (x, 0.3, R + 0.5), (x, L_, 6.5), h=0.9)
        balustrade(G, P, (x, L_, 6.5), (x, L_ + 2.4, 6.5), h=0.9)
    G.box(P["step"], (0, L_ + 1.25, 3.0), (wd, 2.5, 6.0), col=True)
    tor(G, P, wd / 2 + 0.3, -0.6)
    V.finish(root, G, close=((4.0, -3.0, 2.5), (0, 3.0, 2.0)), extra_note="dip (0,0,0); üst düzlük kot 6.0, Godot z=-%.1f..-%.1f" % (L_, L_ + 2.5))


def terrace_wall():
    root, G = V.begin(VIL, "iwa_terrace_wall")
    P = V.pal(VIL)
    Wd, H = 8.0, 5.0
    G.xprism(P["stone"], [(0, 0), (0.6, H), (2.5, H), (2.5, 0)], -Wd / 2, Wd / 2, col=True)
    for z in (1.2, 2.4, 3.6):
        G.xprism(P["band"], [(0.6 * z / H - 0.06, z - 0.08), (0.6 * z / H - 0.06, z + 0.08), (0.6, z + 0.08), (0.6, z - 0.08)], -Wd / 2, Wd / 2)
    balustrade(G, P, (-Wd / 2, 0.8, H), (Wd / 2, 0.8, H), h=0.9)
    V.shrub(G, P, -2.5, 0.0, 0.0, r=0.6, h=0.6, n=10)
    V.finish(root, G, close=((3.0, -5.0, 2.5), (0, 1.0, 2.5)), extra_note="modül 8 m; ön yüz y=0, üst kot 5.0 (Godot z -0.6..-2.5)")


def stone_bridge():
    """Taş kemer köprü (plan YENİ): 14 m açıklık, tek kemer, taş korkuluk, ortada taş fener."""
    root, G = V.begin(VIL, "iwa_stone_bridge")
    P = V.pal(VIL)
    span, W, Z = 14.0, 3.0, 4.0
    n = 16
    # kemer gövdesi: XZ profil, Y = köprü boyu (x genişlik)
    prof = []
    for k in range(n + 1):
        t = k / n
        y = -span / 2 + span * t
        zz = Z - 0.6 - 2.6 * (1 - (2 * t - 1) ** 2) * 0 + 0.0
        prof.append((y, (Z - 3.6) + 3.0 * math.sqrt(max(0.0, 1 - (2 * t - 1) ** 2))))
    for k in range(n):
        (y0, z0), (y1, z1) = prof[k], prof[k + 1]
        G.xprism(P["wall"], [(y0, z0), (y1, z1), (y1, Z), (y0, Z)], -W / 2, W / 2, col=True)
    for y in (-span / 2 - 1.5, span / 2 + 1.5):
        G.box(P["stone"], (0, y, Z / 2), (W + 0.6, 3.0, Z), col=True)
    G.box(P["pave"], (0, 0, Z + 0.04), (W, span + 6.0, 0.08), col=True)
    for s in (-1, 1):
        balustrade(G, P, (s * (W / 2 - 0.15), -span / 2 - 3.0, Z), (s * (W / 2 - 0.15), span / 2 + 3.0, Z), h=1.0)
    for k in range(n):
        (y0, z0), (y1, z1) = prof[k], prof[k + 1]
        for s in (-1, 1):
            G.seg_box(P["band"], (s * (W / 2 + 0.05), y0, z0 - 0.15), (s * (W / 2 + 0.05), y1, z1 - 0.15), 0.12, 0.35)
    tor(G, P, W / 2 - 0.25, 0.0, 0.8) if False else None
    V.finish(root, G, close=((6.0, -6.0, 3.0), (0, 0, 2.5)), door=(0, -span / 2 - 3.0, Z),
             extra_note="döşeme kot 4.0, uçlar y=±10 (Godot z ±10), genişlik 3; kemer altı 3 m serbest yükseklik")


# =================================================================== SOKAK EŞYASI
def lamp():
    root, G = V.begin(VIL, "iwa_lamp")
    P = V.pal(VIL)
    tor(G, P, 0, 0, 1.4)
    V.finish(root, G, close=((1.6, -2.0, 2.0), (0, 0, 1.8)), extra_note="taş fener (tōrō) büyük")


def signpost():
    root, G = V.begin(VIL, "iwa_signpost")
    P = V.pal(VIL)
    rock(G, P, 0, 0, 0.9, 0.7, 0.6, seed=5, n=1)
    G.cyl(P["wood_dk"], (0, 0, 1.5), 0.07, 2.2, segs=8, col=True)
    import big_kit as BK
    for k, (z, a) in enumerate(((2.4, 20), (2.1, -40), (1.8, 150))):
        R = BK.rotm((0, 0, D(a)))
        c = Vector((0, 0, z)) + R @ Vector((0.5, 0, 0))
        G.box(P["wood"], tuple(c), (0.9, 0.05, 0.22), rot=(0, 0, D(a)))
        G.box(P["ink"], tuple(c + R @ Vector((0, -0.03, 0))), (0.55, 0.01, 0.05), rot=(0, 0, D(a)))
    V.finish(root, G, close=((1.8, -2.0, 2.0), (0, 0, 2.0)))


def water_tank():
    """Taş sarnıç: yuvarlak taş havuz, ahşap kapak, kova makarası."""
    root, G = V.begin(VIL, "iwa_water_tank")
    P = V.pal(VIL)
    G.lathe(P["wall"], 0, 0, [(0, 0), (1.3, 0), (1.3, 1.1), (1.0, 1.1), (1.0, 0.3), (0, 0.3)], 20, col=True)
    G.cyl(V.K.mat("M_water_cistern", (0.25, 0.38, 0.42), rough=0.1), (0, 0, 0.9), 1.0, 0.04, segs=20)
    courses(G, P, 0, 0, 1.3, 0.0, 1.2, step=0.5)
    for s in (-1, 1):
        G.box(P["wood_dk"], (s * 1.15, 0, 1.9), (0.14, 0.14, 1.6), col=True)
    G.cyl(P["wood"], (0, 0, 2.6), 0.15, 2.5, segs=8, axis='X')
    G.lathe(P["band"], 0, 0, [(0.45, 0.0), (0.48, 0.0), (0, 0.0)], 4) if False else None
    G.seg_box(P["rope"], (0.2, 0, 2.6), (0.2, 0, 1.6), 0.02, 0.02)
    G.lathe(P["wood"], 0.2, 0, [(0, 1.3), (0.15, 1.3), (0.18, 1.6), (0, 1.6)], 10)
    V.finish(root, G, close=((2.5, -3.0, 2.0), (0, 0, 1.2)))


def bench():
    root, G = V.begin(VIL, "iwa_bench")
    P = V.pal(VIL)
    G.hull(P["stone"], [(-1.0, -0.3, 0), (1.0, -0.3, 0), (-1.0, 0.3, 0), (1.0, 0.3, 0), (-0.95, -0.25, 0.48), (0.95, -0.28, 0.46),
                        (-0.95, 0.28, 0.47), (0.95, 0.25, 0.48)], col=True)
    V.finish(root, G, close=((1.5, -1.8, 1.2), (0, 0, 0.4)))


def planter():
    root, G = V.begin(VIL, "iwa_planter")
    P = V.pal(VIL)
    G.lathe(P["wall"], 0, 0, [(0, 0), (0.8, 0), (0.95, 0.6), (0.85, 0.65), (0, 0.6)], 14, col=True)
    G.cyl(P["soil"], (0, 0, 0.62), 0.8, 0.06, segs=14)
    G.tube(P["wood_dk"], [(0, 0, 0.6), (0.2, 0.05, 1.3), (-0.1, 0.0, 1.9), (0.1, 0.0, 2.4)], [0.08, 0.06, 0.05, 0.03], segs=6)
    for k in range(5):
        z = 1.4 + k * 0.22
        for j in range(5):
            a = j * 1.26 + k * 0.7
            G.seg_box(V.K.mat("M_leaf_pine", (0.28, 0.42, 0.30)), (0.05, 0.0, z), (0.05 + (0.7 - k * 0.1) * math.cos(a), (0.7 - k * 0.1) * math.sin(a), z - 0.1), 0.22, 0.02)
    V.finish(root, G, close=((1.8, -2.0, 1.6), (0, 0, 1.2)))


ASSETS = {k: globals()[k] for k in (
    "player_home", "house_cone", "house_tower", "house_rockpair", "eatery", "weapon_shop", "tailor", "pharmacy", "inn", "gamble",
    "mission_office", "library", "police", "training_ground", "cemetery", "stall_a", "stall_b", "stall_c",
    "stone_stair", "terrace_wall", "stone_bridge", "lamp", "signpost", "water_tank", "bench", "planter")}

if __name__ == "__main__":
    arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for a in arg:
        ASSETS[a]()
