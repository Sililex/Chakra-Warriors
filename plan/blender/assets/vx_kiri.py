"""GECE 2026-12-16 Kirigakure eksik yapıları. Kullanım: blender -b --python vx_kiri.py -- <asset>
Kaynak: refs/kiri/Current_Kirigakure.png + Kirivillage.png (soluk gri-pembe tuğla silindir kuleler, sıra sıra yatay yarık
pencere, gümüş perçinli kat bandı, dışa taşan mavi / mor / pembe kiremit taç ve içinde çatı bahçesi; alçak yuvarlak evlerde
açık bahçeli taç; tuğla duvarlar, kemerli tüneller, duvara yaslı çapraz merdivenler, beyaz çit), Kirigakure_Academy.png,
Memorial_Park.png (taş anıt + çimen). Kapı -Y; orijin = ana kapı önü zemin.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vx_kit as V
import _vx_dress as Dr
import _suna_kit as S
from mathutils import Vector

D = math.radians
VIL = "kiri"


def plinth_ring(G, P, cx, cy, r, h=0.45):
    G.lathe(P["stone"], cx, cy, [(r - 0.2, 0), (r + 0.12, 0), (r + 0.12, h), (r - 0.2, h)], 40, col=True)


def bands(G, P, cx, cy, r, zs, rivets=True):
    for z in zs:
        G.lathe(P["band"], cx, cy, [(r - 0.05, z - 0.15), (r + 0.08, z - 0.15), (r + 0.08, z + 0.15), (r - 0.05, z + 0.15)], 40)
        if rivets:
            for k in range(16):
                a = k * math.pi / 8
                G.sphere(P["iron"], (cx + (r + 0.1) * math.cos(a), cy + (r + 0.1) * math.sin(a), z), 0.05, segs=6, rings=4)


def tower(G, P, cx, cy, r, h, roofm, holes=(), garden=True, dz=1.6, z_start=1.0, skip=None, n_slit=None):
    plinth_ring(G, P, cx, cy, r)
    V.drum_open(G, P, cx, cy, r, 0.0, h, holes=holes)
    ns = n_slit or max(6, int(2 * math.pi * r / 1.4))
    z0 = z_start + 0.9 + (1.6 if any(hh[2] < 1.0 for hh in holes) else 0.0)
    rows = max(1, int((h - 1.2 - z0) / dz) + 1)

    def sk(a, z):
        for (ad, w, vb, hh, kind) in holes:
            da = (math.degrees(a) - ad + 180) % 360 - 180
            if abs(math.radians(da)) * r < w / 2 + 0.6 and vb - 0.4 < z < vb + hh + 0.4:
                return True
        return bool(skip and skip(a, z))
    V.slit_rows(G, P, cx, cy, r, z0, dz, rows, ns, skip=sk)
    bands(G, P, cx, cy, r, [h - 0.9])
    V.crown(G, roofm, cx, cy, r, h)
    G.cyl(P["band"], (cx, cy, h + 0.05), r - 0.3, 0.1, segs=32, col=True)
    if garden:
        V.roof_garden(G, P, cx, cy, r - 0.5, h, n=3 if r < 3 else 5)
    return h


def brick_block(G, P, x0, x1, y0, y1, h, open_=None, coping=None, parapet_h=0.8, gaps=()):
    V.shell(G, P, x0, x1, y0, y1, 0.0, h, t=0.35, open_=open_)
    V.slab(G, P["stone"], x0 - 0.12, x1 + 0.12, y0 - 0.12, y1 + 0.12, 0.0, 0.45)
    V.slab(G, P["band"], x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.3, h - 0.3, h, col=True)
    V.band_rect(G, P["band"], x0, x1, y0, y1, h - 0.6, h=0.22, out=0.1)
    if parapet_h > 0:
        V.parapet(G, P["wall"], x0, x1, y0, y1, h, h=parapet_h, t=0.3, gaps=gaps, cap=coping or P["roof"])


def arch_portal(G, P, M, u, w=2.0, hs=1.9, t=0.6, depth=0.0):
    """Kaynaktaki kemerli tuğla açıklığın taş sövesi (yarım daire voussoir halkası)."""
    rr = w / 2
    n = 11
    for k in range(n):
        a0 = math.pi * k / n; a1 = math.pi * (k + 1) / n
        pts = [(u + rr * math.cos(a0), hs + rr * math.sin(a0)), (u + (rr + 0.35) * math.cos(a0), hs + (rr + 0.35) * math.sin(a0)),
               (u + (rr + 0.35) * math.cos(a1), hs + (rr + 0.35) * math.sin(a1)), (u + rr * math.cos(a1), hs + rr * math.sin(a1))]
        S.oprism(G, P["stone"], M, pts, -0.05, 0.1)
    for s in (-1, 1):
        S.lbox(G, P["stone"], M, (u + s * (rr + 0.17), hs / 2, 0.02), (0.36, hs, 0.16))


def fence(G, P, p0, p1, h=0.9):
    """Beyaz ahşap çit (kaynak: Current_Kirigakure sağ alt)."""
    p0 = Vector(p0); p1 = Vector(p1)
    L_ = (p1 - p0).length
    n = max(2, int(L_ / 0.35))
    for i in range(n + 1):
        p = p0.lerp(p1, i / n)
        G.box(P["c2"], (p.x, p.y, h / 2), (0.07, 0.07, h), col=False)
    for z in (0.35, h - 0.12):
        G.seg_box(P["c2"], p0 + Vector((0, 0, z)), p1 + Vector((0, 0, z)), 0.05, 0.08, col=True)


def lamp_post(root, G, P, name, x, y, h=2.8, phase=0.0):
    G.cyl(P["stone"], (x, y, 0.2), 0.22, 0.4, segs=8, col=True)
    G.cyl(P["metal"], (x, y, h / 2), 0.06, h, segs=8, col=True)
    G.seg_box(P["metal"], (x, y, h - 0.1), (x + 0.6, y, h - 0.1), 0.05, 0.05)
    V.lantern(root, P, name, (x + 0.58, y, h - 0.12), h=0.42, r=0.15, phase=phase)


# =================================================================== OYUNCU EVİ
def player_home():
    """Alçak yuvarlak ev (kaynak sağ alt: kalkık kiremit taçlı açık bahçe) + bitişik iki katlı tuğla oda kulesi +
    beyaz çitli ön bahçe (taş yol, küçük gölet, çamaşır)."""
    root, G = V.begin(VIL, "kiri_player_home")
    P = V.pal(VIL)
    cx, cy, r, h = 0.0, 7.0, 4.4, 3.4
    plinth_ring(G, P, cx, cy, r)
    V.drum_open(G, P, cx, cy, r, 0.0, h, holes=[(-90, 1.25, 0.45, 2.25, "door"), (-55, 1.1, 1.3, 1.0, "win"), (-125, 1.1, 1.3, 1.0, "win"),
                                                  (75, 1.1, 1.3, 1.0, "win_s")])
    bands(G, P, cx, cy, r, [h - 0.5])
    V.crown(G, P["roof3"], cx, cy, r, h)
    # dam bahçesi: yürünebilir çim halka + ortada çalı, helezon merdiven batıdan
    G.cyl(V.K.mat("M_grass_roof_kiri", (0.42, 0.56, 0.34)), (cx, cy, h + 0.3), r - 0.4, 0.6, segs=32, col=True)
    V.shrub(G, P, cx + 1.2, cy + 1.0, h + 0.6, r=1.1, h=1.0)
    V.shrub(G, P, cx - 1.4, cy + 1.6, h + 0.6, r=0.8, h=0.8)
    G.box(P["wood"], (cx - 0.8, cy - 1.2, h + 0.85), (1.6, 0.45, 0.07), col=True)   # bank
    a_s = D(100)
    a_end, R, n = S.helix_stair(G, root, P, cx, cy, r + 0.55, 1.0, a_s, h + 0.8, tag="stair", sign=1)
    # oda kulesi (mavi taç)
    tx, ty, tr = 4.6, 9.6, 2.3
    tower(G, P, tx, ty, tr, 7.4, P["roof4"], holes=[(-30, 1.0, 3.9, 1.6, "win_s")], dz=1.6, z_start=0.6)
    G.box(P["wall"], (2.9, 8.3, 1.7), (1.4, 2.0, 3.4), col=True)
    # kapı saçağı (kiremit) + isim levhası + fener
    Mf = S.wframe(cx, cy, r, D(-90))
    for s in (-1, 1):
        G.seg_box(P["wood_dk"], (s * 0.85, cy - r + 0.05, 2.9), (s * 0.85, cy - r - 1.0, 2.75), 0.08, 0.08)
    G.roof(P["band"], P["roof3"], 0.0, cy - r - 0.5, 2.85, 1.8, 0.9, 0.35, ov=0.2, kind='shed', shed_dir='-Y', thick=0.12, rib=0.3)
    V.board(G, P, S.wframe(cx, cy, r + 0.04, D(-72), 1.5), 0, 0, 0.3, 0.6, None, m=P["wood"])
    G.seg_box(P["iron"], (1.15, cy - r - 0.05, 2.5), (1.15, cy - r - 0.6, 2.5), 0.04, 0.04)
    V.lantern(root, P, "lamp", (1.15, cy - r - 0.6, 2.48), h=0.45, r=0.16)
    # ön bahçe: beyaz çit (önde kapı aralığı), taş yol, gölet, çamaşır ipi
    for (a, b) in (((-5.2, 0.0), (-0.9, 0.0)), ((0.9, 0.0), (5.2, 0.0)), ((-5.2, 0.0), (-5.2, 6.0)), ((5.2, 0.0), (5.2, 6.5))):
        fence(G, P, (a[0], a[1], 0), (b[0], b[1], 0))
    for s in (-1, 1):
        G.box(P["c2"], (s * 0.95, 0.0, 0.6), (0.14, 0.14, 1.2), col=True)
    for i, y in enumerate((0.4, 1.2, 1.9, 2.6)):
        G.cyl(P["step"], (0.08 * (-1) ** i, y, 0.04), 0.32, 0.08, segs=10)
    G.lathe(P["stone"], -3.0, 2.6, [(1.0, 0.0), (1.35, 0.0), (1.35, 0.3), (1.0, 0.3)], 20, col=True)
    G.cyl(V.K.mat("M_water_pond_kiri", (0.30, 0.48, 0.52), rough=0.1), (-3.0, 2.6, 0.18), 1.02, 0.1, segs=20)
    for k in range(3):
        G.sphere(P["stone"], (-3.9 + k * 0.4, 1.5 + 0.2 * k, 0.15), 0.25, segs=8, rings=5, scale=(1.2, 1.0, 0.6))
    V.shrub(G, P, 3.8, 1.6, 0.0, r=0.8, h=1.0); V.shrub(G, P, -4.4, 5.0, 0.0, r=0.7, h=0.9)
    for x in (2.2, 4.6):
        G.cyl(P["wood_dk"], (x, 4.2, 1.0), 0.05, 2.0, segs=6, col=True)
    G.seg_box(P["rope"], (2.2, 4.2, 1.95), (4.6, 4.2, 1.95), 0.012, 0.012)
    for i, (x, m) in enumerate(((2.7, P["c2"]), (3.4, P["c1"]), (4.1, P["c3"]))):
        V.q("hang", "wash%d" % i, (x, 4.2, 1.93), 0.5, 0.65, [m], axis='X', ncol=2, nb=3, amp=8.0, phase=i)
    V.finish(root, G, close=((2.6, -3.5, 2.0), (0.0, 2.5, 1.5)), door=(0, 0, 0),
             extra_note="bahçe kapısı (0,0,0); ev kapısı Godot (0,0,-2.6); dam bahçesine helezon merdiven (kuzeybatıdan başlar, batıdan çıkar)")


# =================================================================== EVLER
def house_tower_a():
    root, G = V.begin(VIL, "kiri_house_tower_a")
    P = V.pal(VIL)
    tower(G, P, 0.0, 3.4, 3.2, 15.0, P["roof4"], holes=[(-90, 1.2, 0.45, 2.3, "door")], dz=1.5)
    V.finish(root, G, close=((2.0, -4.0, 2.2), (0, 0.5, 2.0)))


def house_tower_b():
    """Orta boy kule + metal balkonlar + iniş borusu + su tankı."""
    root, G = V.begin(VIL, "kiri_house_tower_b")
    P = V.pal(VIL)
    cx, cy, r = 0.0, 4.2, 4.0
    tower(G, P, cx, cy, r, 10.5, P["roof"], holes=[(-90, 1.3, 0.45, 2.3, "door"), (-50, 1.1, 3.6, 2.1, "door"), (-50, 1.1, 6.8, 2.1, "door")],
          dz=1.6, skip=lambda a, z: abs(math.degrees(a) % 360 - 310) < 18)
    for z in (3.6, 6.8):
        a = D(-50)
        bx, by = cx + (r + 0.6) * math.cos(a), cy + (r + 0.6) * math.sin(a)
        G.box(P["metal"], (bx, by, z - 0.06), (1.8, 1.2, 0.1), rot=(0, 0, a + D(90)), col=True)
        nrm = Vector((math.cos(a), math.sin(a), 0)); tg = Vector((-math.sin(a), math.cos(a), 0))
        c = Vector((bx, by, z)) + nrm * 0.55
        V.rail_line(G, P["metal"], c - tg * 0.9, c + tg * 0.9, h=1.0, post=0.6, r=0.025)
        for s in (-1, 1):
            V.rail_line(G, P["metal"], c + tg * 0.9 * s, c + tg * 0.9 * s - nrm * 1.1, h=1.0, post=0.6, r=0.025)
        G.seg_box(P["metal"], tuple(Vector((cx, cy, z - 0.9)) + nrm * r), tuple(Vector((bx, by, z - 0.1)) + nrm * 0.5), 0.06, 0.06)
    G.tube(P["metal"], [(cx - r - 0.15, cy, 10.2), (cx - r - 0.15, cy, 0.4), (cx - r - 0.5, cy, 0.2)], 0.09, segs=8)
    V.finish(root, G, close=((3.5, -3.0, 4.0), (0.8, 1.0, 3.5)))


def house_round():
    """Alçak yuvarlak aile evi (kaynak: Kirivillage ön plan) — kahverengi taç, çim damlı."""
    root, G = V.begin(VIL, "kiri_house_round")
    P = V.pal(VIL)
    cx, cy, r, h = 0.0, 5.2, 5.0, 3.2
    plinth_ring(G, P, cx, cy, r)
    V.drum_open(G, P, cx, cy, r, 0.0, h, holes=[(-90, 1.2, 0.45, 2.2, "door")] + [(a, 1.3, 1.2, 0.9, "win") for a in (-50, -130, 160, 20, 90)])
    V.crown(G, P["roof2"], cx, cy, r, h, over=0.7, rise=0.9)
    G.cyl(V.K.mat("M_grass_roof_kiri", (0.42, 0.56, 0.34)), (cx, cy, h + 0.2), r - 0.4, 0.4, segs=32, col=True)
    V.shrub(G, P, cx - 1.5, cy + 0.5, h + 0.4, r=1.3, h=1.2); V.shrub(G, P, cx + 1.8, cy + 1.6, h + 0.4, r=1.0, h=1.0)
    V.finish(root, G, close=((2.5, -4.0, 2.0), (0, 0.5, 1.5)))


def house_twin():
    """İkiz kule: iki farklı boy kule üst katta yaya köprüsüyle bağlı (plan: kuleler arası köprü)."""
    root, G = V.begin(VIL, "kiri_house_twin")
    P = V.pal(VIL)
    tower(G, P, -3.6, 3.2, 2.7, 12.0, P["roof3"], holes=[(-90, 1.1, 0.45, 2.2, "door"), (0, 1.1, 7.2, 2.1, "door")], dz=1.5)
    tower(G, P, 3.8, 4.0, 3.0, 9.0, P["roof4"], holes=[(-90, 1.1, 0.45, 2.2, "door"), (180, 1.1, 7.2, 1.8, "door")], dz=1.5)
    z = 7.2
    G.box(P["metal"], (0.1, 3.6, z - 0.1), (5.4, 1.4, 0.15), col=True)
    for s in (-1, 1):
        V.rail_line(G, P["metal"], (-2.6, 3.6 + s * 0.65, z), (2.8, 3.6 + s * 0.65, z), h=1.05, post=0.9, r=0.03)
    for s in (-1, 1):
        G.seg_box(P["metal"], (-2.6, 3.6 + s * 0.65, z - 0.15), (0.1, 3.6 + s * 0.65, z - 1.2), 0.08, 0.08)
        G.seg_box(P["metal"], (2.8, 3.6 + s * 0.65, z - 0.15), (0.1, 3.6 + s * 0.65, z - 1.2), 0.08, 0.08)
    V.finish(root, G, close=((0.0, -4.0, 7.5), (0.0, 3.6, 6.5)), door=(-3.6, 0, 0.5), extra_note="iki kapı: x=-3.6 ve x=3.8")


# =================================================================== HİZMET
def eatery():
    root, G = V.begin(VIL, "kiri_eatery")
    P = V.pal(VIL)
    cx, cy, r, h = 0.0, 4.6, 4.2, 3.6
    plinth_ring(G, P, cx, cy, r)
    V.drum_open(G, P, cx, cy, r, 0.0, h, holes=[(-90, 4.4, 0.95, 1.6, "gap"), (-38, 1.1, 0.45, 2.2, "door"), (170, 1.1, 1.3, 1.0, "win")])
    V.crown(G, P["roof3"], cx, cy, r, h)
    V.roof_garden(G, P, cx, cy, r - 0.6, h, n=3)
    Dr.counter(G, P, Dr.Tf(0, cy - r - 0.15, 0.0), w=4.0, d=0.55, h=1.0, stools=5)
    G.lathe(P["dark"], cx, cy, [(0, 0.5), (r - 0.4, 0.5), (r - 0.4, 3.0), (0, 3.0)], 24)
    V.noren("noren", (0, cy - r - 0.12, 2.5), 4.2, 0.65, [P["c1"]], axis='X', panels=5)
    G.box(P["wood_dk"], (0, cy - r - 0.12, 2.53), (4.4, 0.06, 0.06))
    Dr.menu_board(G, P, Dr.Tf(0, cy - r - 0.15, 0.0), w=2.6, h=0.6, z=3.05, key="ramen")
    for s in (-1, 1):
        V.lantern(root, P, "lamp%d" % (s + 1), (s * 2.6, cy - r - 0.45, 2.85), h=0.5, r=0.18, phase=s,
                  paper=V.K.mat("M_lantern_paper_red", (0.95, 0.35, 0.25), emit=(1.0, 0.3, 0.15)))
        G.seg_box(P["iron"], (s * 2.6, cy - r + 0.25, 2.9), (s * 2.6, cy - r - 0.45, 2.9), 0.04, 0.04)
    G.cyl(P["metal"], (2.2, cy + 1.5, h + 1.4), 0.2, 2.8, segs=10)
    V.finish(root, G, close=((2.0, -4.0, 1.8), (0.0, 0.5, 1.6)), door=(2.6, 0, 1.2), extra_note="tezgâh önde ortada; kapı sağda")


def weapon_shop():
    """Demirci + silah dükkânı (plan YENİ: demirci): tuğla atölye, açık ocak cephesi, örs, su teknesi, kılıç sergisi."""
    root, G = V.begin(VIL, "kiri_weapon_shop")
    P = V.pal(VIL)
    op = {'-Y': [(-1.6, 0.45, 1.3, 2.3, "door_m"), (2.0, 0.45, 3.0, 2.6, "gap")], '-X': [(0, 1.5, 1.0, 1.0, "win_b")]}
    brick_block(G, P, -4.0, 4.0, 0.0, 7.0, 4.6, open_=op, coping=P["roof4"])
    M = V.fr('-Y', 0, 0, 0)
    arch_portal(G, P, M, 2.0, w=3.0, hs=1.6)
    G.box(P["dark"], (2.0, 1.0, 1.8), (3.0, 0.1, 2.6))
    # ocak (tuğla küp + kızıl kor) + baca
    G.box(P["wall"], (2.6, 1.6, 0.6), (1.4, 1.2, 1.2), col=True)
    G.box(V.K.mat("M_forge_glow", (1.0, 0.45, 0.15), emit=(1.0, 0.4, 0.1)), (2.6, 1.6, 1.22), (0.9, 0.7, 0.06))
    G.box(P["wall"], (3.0, 5.5, 6.3), (1.2, 1.2, 3.4), col=True)
    G.cyl(P["metal"], (3.0, 5.5, 8.2), 0.4, 0.4, segs=10)
    # örs + su teknesi + kılıç sergisi (yedi kılıç anısına uzun kılıçlar)
    G.box(P["iron"], (0.6, -0.9, 0.35), (0.35, 0.3, 0.7), col=True)
    G.box(P["iron"], (0.6, -0.9, 0.78), (0.8, 0.32, 0.16))
    G.box(P["wood"], (-0.6, -1.1, 0.3), (1.0, 0.5, 0.6), col=True)
    G.box(V.K.mat("M_water_trough", (0.25, 0.40, 0.45), rough=0.1), (-0.6, -1.1, 0.58), (0.9, 0.4, 0.03))
    Dr.weapon_rack(G, P, Dr.Tf(-3.0, -1.3, 0.2), w=1.8, n=5)
    V.board(G, P, M, -1.6, 3.4, 1.6, 0.5, "buki")
    G.seg_box(P["iron"], (-3.7, -0.05, 3.1), (-3.7, -0.8, 3.1), 0.04, 0.04)
    V.swing_sign(root, P, "sign", (-3.7, -0.75, 3.08), 0.6, 0.45, "buki", axis='X')
    V.finish(root, G, close=((2.0, -4.5, 2.0), (0.5, 0.5, 1.4)), door=(-1.6, 0, 0))


def tailor():
    root, G = V.begin(VIL, "kiri_tailor")
    P = V.pal(VIL)
    cx, cy, r = 0.0, 3.4, 3.0
    tower(G, P, cx, cy, r, 8.0, P["roof3"], holes=[(-90, 1.6, 0.45, 2.3, "door"), (-125, 1.2, 0.9, 1.4, "win"), (-55, 1.2, 0.9, 1.4, "win")],
          dz=1.5)
    G.box(P["wood_dk"], (0, cy - r - 0.6, 2.95), (3.6, 0.08, 0.08))
    for s in (-1, 1):
        G.seg_box(P["wood_dk"], (s * 1.8, cy - r + 0.25, 3.2), (s * 1.8, cy - r - 0.6, 2.95), 0.06, 0.06)
    for i, (x, m) in enumerate(((-1.3, P["c1"]), (-0.45, P["c3"]), (0.45, P["c2"]), (1.3, P["roof4"]))):
        V.q("hang", "fabric%d" % i, (x, cy - r - 0.6, 2.93), 0.75, 1.4 if i % 2 else 1.8, [m], axis='X', ncol=2, nb=4, amp=6.0, phase=i)
    Dr.bolts_rack(G, P, Dr.Tf(2.6, -0.4, -0.4))
    Dr.mannequin(G, P, Dr.Tf(-2.5, -0.4, 0.3), m=P["c1"])
    G.seg_box(P["iron"], (-1.9, 0.6, 3.6), (-2.3, -0.2, 3.6), 0.04, 0.04)
    V.swing_sign(root, P, "sign", (-2.3, -0.2, 3.58), 0.55, 0.5, "fuku", axis='X')
    V.finish(root, G, close=((1.8, -4.0, 2.0), (0, 0.3, 1.8)))


def pharmacy():
    root, G = V.begin(VIL, "kiri_pharmacy")
    P = V.pal(VIL)
    cx, cy, r, h = 0.0, 3.8, 3.4, 3.4
    plinth_ring(G, P, cx, cy, r)
    V.drum_open(G, P, cx, cy, r, 0.0, h, holes=[(-90, 1.2, 0.45, 2.2, "door"), (-45, 1.1, 1.2, 1.0, "win"), (-135, 1.1, 1.2, 1.0, "win")])
    V.crown(G, P["roof2"], cx, cy, r, h)
    G.cyl(P["soil"], (cx, cy, h + 0.25), r - 0.4, 0.5, segs=28, col=True)
    Dr.herb_rack(G, P, Dr.Tf(cx, cy + 0.5, 0.0, z=h + 0.5), w=3.0, z=1.6)
    for k in range(6):
        a = k * 1.05
        V.shrub(G, P, cx + 1.8 * math.cos(a), cy + 1.8 * math.sin(a), h + 0.5, r=0.45, h=0.5, n=10, m=P["succ"] if k % 2 else P["leaf"])
    V.board(G, P, S.wframe(cx, cy, r + 0.04, D(-90), 2.85), 0, 0.0, 1.4, 0.42, "kusuri", m=P["roof2"])
    Dr.jar_shelf(G, P, Dr.Tf(2.4, 0.4, D(-35)), w=1.4)
    Dr.jar_shelf(G, P, Dr.Tf(-2.4, 0.4, D(35)), w=1.4)
    V.finish(root, G, close=((2.2, -3.5, 1.8), (0, 0.5, 1.6)))


def inn():
    """Meyhane / han (plan YENİ: meyhane binası): üç katlı tuğla blok, kemerli giriş, fener sırası, dikey levha."""
    root, G = V.begin(VIL, "kiri_inn")
    P = V.pal(VIL)
    wins = [(u, z, 1.0, 1.2, "win_s") for u in (-4.0, -1.6, 1.6, 4.0) for z in (3.6, 6.6)] + [(u, 1.2, 1.0, 1.1, "win") for u in (-4.0, 4.0)]
    op = {'-Y': wins + [(0, 0.45, 2.0, 2.6, "door")], '-X': [(u, z, 1.0, 1.1, "win") for u in (-2.5, 2.5) for z in (3.6, 6.6)],
          '+X': [(u, z, 1.0, 1.1, "win") for u in (-2.5, 2.5) for z in (3.6, 6.6)]}
    brick_block(G, P, -6.0, 6.0, 0.0, 9.0, 9.0, open_=op, coping=P["roof"])
    M = V.fr('-Y', 0, 0, 0)
    arch_portal(G, P, M, 0.0, w=2.0, hs=2.05)
    for z in (3.0, 6.0):
        V.band_rect(G, P["band"], -6.0, 6.0, 0.0, 9.0, z, h=0.2, out=0.1)
    V.board(G, P, V.fr('-Y', 2.6, 0, 0), 0, 2.2, 0.7, 2.4, "yado", vertical=True)
    G.roof(P["band"], P["roof"], 0.0, -0.6, 3.1, 4.0, 1.2, 0.4, ov=0.2, kind='shed', shed_dir='-Y', thick=0.12, rib=0.3)
    V.A.sag_rope(root, "rope", (-5.8, -0.1, 3.5), (5.8, -0.1, 3.5), 0.4, 0.015, P["rope"])
    for k in range(6):
        t = (k + 0.5) / 6
        x = -5.8 + 11.6 * t
        if abs(x) < 2.2:
            continue
        V.lantern(root, P, "lamp%d" % k, (x, -0.1, 3.5 - 0.4 * 4 * t * (1 - t) - 0.02), h=0.45, r=0.16, phase=k)
    V.roof_garden(G, P, 2.5, 5.5, 1.8, 9.0, n=2)
    G.cyl(P["metal"], (-3.5, 6.0, 9.0 + 1.2), 0.9, 2.0, segs=14, col=True)   # su deposu
    V.finish(root, G, close=((3.0, -5.0, 2.5), (0, 0.5, 2.2)))


def gamble():
    root, G = V.begin(VIL, "kiri_gamble")
    P = V.pal(VIL)
    cx, cy, r, h = 0.0, 5.4, 5.0, 4.4
    plinth_ring(G, P, cx, cy, r)
    V.drum_open(G, P, cx, cy, r, 0.0, h, holes=[(-90, 1.8, 0.45, 2.4, "door")] + [(a, 0.9, 2.3, 0.6, "win_b") for a in (-60, -120, 0, 180)])
    bands(G, P, cx, cy, r, [h - 0.6, 1.6])
    V.crown(G, P["roof"], cx, cy, r, h)
    S.drum(G, P["wall"], cx, cy, 3.2, h, h + 1.4)
    V.crown(G, P["roof3"], cx, cy, 3.2, h + 1.4, over=0.4, rise=0.6)
    G.cyl(P["band"], (cx, cy, h + 1.5), 2.9, 0.1, segs=24, col=True)
    V.noren("noren", (0, cy - r - 0.1, 2.85), 1.9, 1.2, [P["red"]], axis='X', panels=3)
    G.box(P["wood_dk"], (0, cy - r - 0.1, 2.88), (2.1, 0.06, 0.06))
    Dr.dice_sign(G, P, Dr.Tf(0, cy - r - 0.35, 0.0), z=3.6)
    for s in (-1, 1):
        G.cyl(P["wood_dk"], (s * 3.8, -0.8, 1.6), 0.07, 3.2, segs=8, col=True)
    V.A.sag_rope(root, "rope", (-3.8, -0.8, 3.15), (3.8, -0.8, 3.15), 0.35, 0.015, P["rope"])
    for k in range(5):
        t = (k + 1) / 6
        V.lantern(root, P, "lamp%d" % k, (-3.8 + 7.6 * t, -0.8, 3.13 - 0.35 * 4 * t * (1 - t)), h=0.45, r=0.16, phase=k,
                  paper=V.K.mat("M_lantern_paper_red", (0.95, 0.35, 0.25), emit=(1.0, 0.3, 0.15)))
    V.board(G, P, S.wframe(cx, cy, r + 0.05, D(-90), 3.9), 0, 0, 2.0, 0.42, "chohan", m=P["wood_dk"])
    V.finish(root, G, close=((2.0, -4.0, 2.2), (0, 0.4, 2.0)))


def mission_office():
    root, G = V.begin(VIL, "kiri_mission_office")
    P = V.pal(VIL)
    op = {'-Y': [(0, 0.45, 2.2, 2.8, "door"), (-3.4, 1.5, 1.2, 1.2, "win"), (3.4, 1.5, 1.2, 1.2, "win")],
          '-X': [(0, 1.5, 1.2, 1.2, "win")], '+X': [(0, 1.5, 1.2, 1.2, "win")]}
    brick_block(G, P, -5.5, 5.5, 0.0, 8.0, 5.0, open_=op, coping=P["roof4"])
    M = V.fr('-Y', 0, 0, 0)
    arch_portal(G, P, M, 0.0, w=2.2, hs=2.15)
    tower(G, P, 0.0, 4.5, 2.4, 9.5, P["roof4"], dz=1.5, z_start=5.0, garden=False)
    Mk = S.wframe(0, 4.5, 2.45, D(-90), 8.0)
    S.olathe(G, P["band"], Mk, [(0, -0.05), (0.6, -0.05), (0.62, 0.05), (0, 0.07)], 16)
    V.emblem(G, P["roof4"], Mk, VIL, 0, 0, 0.45, d=0.07)
    G.cyl(P["metal"], (1.6, 4.5, 11.2), 0.05, 3.0, segs=8, col=True)
    V.flag("flag", (1.6, 4.5, 12.6), 1.4, 0.85, [P["roof4"]])
    Dr.notice_board(G, P, Dr.Tf(-3.4, -1.6, 0.12), w=2.4, roof=P["roof4"])
    Dr.notice_board(G, P, Dr.Tf(3.4, -1.6, -0.12), w=2.4, roof=P["roof4"])
    V.board(G, P, M, 0, 3.9, 1.4, 0.5, "nin")
    V.finish(root, G, close=((2.6, -6.0, 2.3), (0, 0, 2.2)))


def library():
    root, G = V.begin(VIL, "kiri_library")
    P = V.pal(VIL)
    cx, cy, r = 0.0, 6.6, 5.2
    plinth_ring(G, P, cx, cy, r)
    V.drum_open(G, P, cx, cy, r, 0.0, 9.0, holes=[(-90, 2.0, 0.45, 2.8, "door")] + [(a, 0.5, 2.6, 4.6, "win") for a in range(-150, 210, 30) if a != -90])
    bands(G, P, cx, cy, r, [2.2, 8.2])
    V.crown(G, P["roof4"], cx, cy, r, 9.0)
    V.roof_garden(G, P, cx, cy, r - 0.6, 9.0, n=4)
    M = S.wframe(cx, cy, r, D(-90))
    arch_portal(G, P, M, 0.0, w=2.0, hs=2.25)
    for s in (-1, 1):
        Dr.scroll_rack(G, P, Dr.Tf(s * 2.4, 0.6, -s * 0.3), w=1.6, h=2.0, rows=4, cols=5)
        G.box(P["roof4"], (s * 2.4, 0.5, 2.25), (2.0, 0.9, 0.08))
    V.board(G, P, S.wframe(cx, cy, r + 0.04, D(-90), 3.85), 0, 0, 1.2, 0.45, "hon")
    V.finish(root, G, close=((2.6, -4.0, 2.0), (0, 1.0, 1.8)))


def police():
    root, G = V.begin(VIL, "kiri_police")
    P = V.pal(VIL)
    op = {'-Y': [(-1.2, 0.45, 1.3, 2.4, "door_m"), (2.0, 1.5, 1.2, 1.0, "win_b")], '-X': [(0, 1.5, 1.0, 1.0, "win_b")]}
    brick_block(G, P, -4.2, 4.2, 0.0, 7.0, 4.4, open_=op, coping=P["roof2"])
    tower(G, P, 3.8, 6.4, 2.0, 11.0, P["roof2"], holes=[(200, 1.0, 4.4, 2.0, "door")], dz=1.6, z_start=4.6, garden=False)
    S.parapet_ring(G, P["band"], 3.8, 6.4, 1.7, 11.2, h=1.0)
    V.board(G, P, V.fr('-Y', -3.0, 0, 0), 0, 1.6, 0.55, 1.8, "ban", vertical=True)
    Dr.notice_board(G, P, Dr.Tf(-3.0, -1.5, 0.0), w=1.6, h=1.0, roof=P["roof2"])
    lamp_post(root, G, P, "lamp", 0.6, -1.2)
    V.finish(root, G, close=((2.0, -5.0, 2.0), (-1.0, 0, 1.6)), door=(-1.2, 0, 0))


def training_ground():
    """Göletli antrenman alanı (plan: antrenman göletleri, su üstünde yürüme): taş kenarlı havuz + su üstü kazıklar + hedefler."""
    root, G = V.begin(VIL, "kiri_training_ground")
    P = V.pal(VIL)
    W_, D_ = 26.0, 20.0
    grass = V.K.mat("M_grass_kiri", (0.44, 0.56, 0.38))
    V.slab(G, grass, -W_ / 2, W_ / 2, 0.0, D_, -0.1, 0.0)
    pool = V.rrect(14.0, 10.0, 3.0, n=6, cx=1.5, cy=11.0, seg=1.0)
    V.ring(G, P["stone"], V.offset_in(pool, -0.5), pool, 0.0, 0.9)
    G.prism(P["stone"], pool, 0.0, 0.15, col=True)
    G.prism(V.K.mat("M_water_pool_kiri", (0.32, 0.52, 0.58), rough=0.08), V.offset_in(pool, 0.02), 0.7, 0.75)
    for k in range(7):
        x = -4.0 + k * 1.8; y = 11.0 + 2.0 * math.sin(k * 1.3)
        G.cyl(P["wood_dk"], (x, y, 0.8 + 0.1 * (k % 3)), 0.18, 1.6 + 0.2 * (k % 3), segs=10, col=True)
    for k in range(3):
        Dr.target_round(G, P, Dr.Tf(-9.5, 6.0 + k * 3.5, D(90)))
    for k in range(2):
        Dr.dummy(G, P, Dr.Tf(10.5, 4.0 + k * 3.0, 0.0))
    Dr.weapon_rack(G, P, Dr.Tf(10.5, 15.0, D(-90)), w=1.6)
    for k in range(2):
        V.bench(G, P, -3.0 + k * 3.0, 2.2, rot=0.0, m=P["stone"])
    for (a, b) in (((-W_ / 2, 0), (-2.0, 0)), ((2.0, 0), (W_ / 2, 0))):
        fence(G, P, (a[0], a[1], 0), (b[0], b[1], 0))
    lamp_post(root, G, P, "lamp", -2.6, 0.6)
    V.finish(root, G, close=((-6.0, 3.0, 3.0), (0.0, 11.0, 0.0)), extra_note="havuz zeminden yükseltilmiş: kenar 0.9, su yüzeyi 0.75 (çarpışmasız, havuz dibi 0.15 katı); giriş ön ortada")


def cemetery():
    """Anıt bahçesi + Bıçak Ormanı (kılıç mezarları): kare sütun taşlar, toprağa saplı kılıçlar, anıt taşı (Memorial_Park)."""
    root, G = V.begin(VIL, "kiri_cemetery")
    P = V.pal(VIL)
    W_, D_ = 20.0, 16.0
    V.slab(G, V.K.mat("M_grass_kiri", (0.44, 0.56, 0.38)), -W_ / 2, W_ / 2, 0.0, D_, -0.1, 0.0)
    V.parapet(G, P["wall"], -W_ / 2, W_ / 2, 0.0, D_, 0.0, h=1.0, t=0.4, gaps=[('-Y', 0, 2.4)], cap=P["roof"])
    for row in range(3):
        for k in range(6):
            if row == 0 and k in (2, 3):
                continue
            Dr.grave(G, P, Dr.Tf(-7.0 + k * 2.8, 4.0 + row * 3.0, 0.0), style="pillar", m=P["stone"])
    for k in range(9):   # kılıç mezarları
        x = -7.5 + k * 1.9; y = 13.6 + 0.4 * math.sin(k)
        lean = 0.15 * math.sin(k * 2.1)
        G.seg_box(P["iron"], (x, y, -0.1), (x + lean, y, 1.3), 0.08, 0.012)
        G.box(P["iron"], (x + lean * 0.95, y, 1.25), (0.3, 0.05, 0.04))
        G.seg_box(P["wood_dk"], (x + lean * 0.95, y, 1.27), (x + lean * 1.2, y, 1.6), 0.04, 0.04)
        V.shrub(G, P, x + 0.4, y + 0.6, 0.0, r=0.4, h=0.4, n=8)
    G.box(P["stone"], (0, 10.5, 0.2), (3.0, 1.6, 0.4), col=True)
    G.hull(P["stone"], [(-1.0, 10.2, 0.4), (1.0, 10.2, 0.4), (-1.0, 10.8, 0.4), (1.0, 10.8, 0.4), (-0.6, 10.4, 3.4), (0.6, 10.4, 3.0), (0.0, 10.6, 3.6)], col=True)
    V.emblem(G, P["ink"], V.fr('-Y', 0, 10.2, 0), VIL, 0, 1.8, 0.45)
    V.finish(root, G, close=((4.0, 2.0, 2.5), (0, 10.0, 1.2)))


def _stall(name, kind, cm, phase):
    root, G = V.begin(VIL, name)
    P = V.pal(VIL)
    Dr.stall(G, P, Dr.Tf(0, 0.7, 0.0), kind=kind, w=2.8, d=1.6)
    G.roof(P["band"], cm(P), 0.0, 0.7, 2.45, 3.0, 1.8, 0.45, ov=0.3, kind='gable', axis='X', thick=0.1, rib=0.3)
    V.crate(G, P, 1.9, 0.5, 0.0, s=0.5); V.crate(G, P, 2.0, 1.2, 0.0, s=0.5, rot=0.3)
    V.lantern(root, P, "lamp", (-1.45, -0.25, 2.3), h=0.4, r=0.14, phase=phase)
    V.finish(root, G, close=((1.5, -3.0, 1.8), (0, 0.6, 1.1)))


def stall_a():
    _stall("kiri_stall_fish", "fish", lambda P: P["roof4"], 0.3)


def stall_b():
    _stall("kiri_stall_fruit", "fruit", lambda P: P["roof3"], 1.0)


def stall_c():
    _stall("kiri_stall_tools", "tools", lambda P: P["roof2"], 2.0)


# =================================================================== GEÇİŞ
def stair_wall():
    """Duvara yaslı çapraz merdiven (kaynak: Current_Kirigakure sağ — tuğla setin yüzünde yükselen merdiven) 6 m."""
    root, G = V.begin(VIL, "kiri_stair_wall")
    P = V.pal(VIL)
    top, R, n = V.stair(G, root, P, (0, 0, 0), (0, 1, 0), 2.0, 6.0, tag="stair", rails=(False, False))
    L_ = top.y
    G.xprism(P["wall"], [(-0.5, 0), (-0.5, 7.0), (L_ + 3.0, 7.0), (L_ + 3.0, 0)], 1.0, 1.8, col=True)   # set duvarı (sağ)
    G.box(P["wall"], (0, L_ + 1.5, 3.0), (2.0, 3.0, 6.0), col=True)
    bm_pts = [(0, R + 0.9), (L_, 6.0 + 0.9), (L_ + 3.0, 6.9), (L_ + 3.0, 0), (0, 0)]
    G.xprism(P["wall"], bm_pts, -1.3, -1.0, col=True)
    G.xprism(P["band"], [(0, R + 0.9), (L_, 6.9), (L_ + 3.0, 6.9), (L_ + 3.0, 7.05), (L_, 7.05), (0, R + 1.05)], -1.36, -0.94)
    G.xprism(P["band"], [(-0.5, 7.0), (L_ + 3.0, 7.0), (L_ + 3.0, 7.15), (-0.5, 7.15)], 0.95, 1.85)
    lamp_post(root, G, P, "lamp", -0.6, L_ + 2.4, h=2.6)
    V.finish(root, G, close=((-4.0, -2.0, 3.0), (0, 5.0, 2.5)), extra_note="dip (0,0,0); üst düzlük kot 6.0, Godot z=-%.1f..-%.1f" % (L_, L_ + 3.0))


def terrace_wall():
    root, G = V.begin(VIL, "kiri_terrace_wall")
    P = V.pal(VIL)
    Wd, H = 8.0, 5.0
    G.xprism(P["wall"], [(0, 0), (0.3, H), (2.5, H), (2.5, 0)], -Wd / 2, Wd / 2, col=True)
    G.xprism(P["roof"], [(0.25, H), (0.25, H + 0.15), (2.5, H + 0.15), (2.5, H)], -Wd / 2 - 0.05, Wd / 2 + 0.05)
    for z in (1.2, 3.0):
        G.xprism(P["band"], [(0.3 * z / H - 0.08, z - 0.12), (0.3 * z / H - 0.08, z + 0.12), (0.5, z + 0.12), (0.5, z - 0.12)], -Wd / 2, Wd / 2)
    moss = V.K.mat("M_moss_kiri", (0.36, 0.48, 0.30))
    for k in range(6):
        x = -3.5 + k * 1.4
        G.sphere(moss, (x, 0.05, 0.25 + 0.1 * (k % 2)), 0.4, segs=8, rings=4, scale=(1.4, 0.25, 0.7))
    V.shrub(G, P, -2.0, 1.6, H + 0.15, r=0.7, h=0.6, n=12); V.shrub(G, P, 2.5, 1.8, H + 0.15, r=0.6, h=0.5, n=10)
    V.finish(root, G, close=((3.0, -5.0, 2.5), (0, 1.0, 2.5)), extra_note="modül 8 m; ön yüz y=0, üst kot 5.0 (Godot z -0.3..-2.5)")


def arch_tunnel():
    """Kemerli tuğla tünel geçit (plan YENİ: kaya bandını delen kemerli tünel; kaynak: Current_Kirigakure sol kemer) 8 m."""
    root, G = V.begin(VIL, "kiri_arch_tunnel")
    P = V.pal(VIL)
    Wd, H, L_ = 10.0, 7.0, 8.0
    w, hs = 4.0, 2.6
    for y in (0.0, L_):
        M = V.fr('-Y' if y == 0 else '+Y', 0, y, 0)
        S.arch_wall(G, P["wall"], M, -Wd / 2, Wd / 2, 0.0, H, w, hs, -0.6, 0.0, col=True)
        arch_portal(G, P, M, 0.0, w=w, hs=hs)
    for s in (-1, 1):
        G.box(P["wall"], (s * (w / 2 + 0.3), L_ / 2, H / 2), (0.6, L_ - 1.2, H), col=True)
    # tonoz (yarım silindir kabuk) + üst yürüyüş düzlüğü + korkuluk
    n = 10
    for k in range(n):
        a0 = math.pi * k / n; a1 = math.pi * (k + 1) / n
        pts = [((w / 2) * math.cos(a0), hs + (w / 2) * math.sin(a0)), ((w / 2 + 0.6) * math.cos(a0), hs + (w / 2 + 0.6) * math.sin(a0)),
               ((w / 2 + 0.6) * math.cos(a1), hs + (w / 2 + 0.6) * math.sin(a1)), ((w / 2) * math.cos(a1), hs + (w / 2) * math.sin(a1))]
        G.yprism(P["wall"], pts, 0.6, L_ - 0.6, col=True)
    G.box(P["wall"], (0, L_ / 2, (hs + w / 2 + 0.6 + H) / 2), (w + 1.2, L_ - 1.2, H - hs - w / 2 - 0.6), col=True)
    G.box(P["pave"], (0, L_ / 2, 0.03), (w, L_, 0.06), col=True)
    V.parapet(G, P["wall"], -Wd / 2, Wd / 2, 0.0, L_, H, h=0.9, t=0.3, gaps=[('-X', L_ / 2, L_), ('+X', L_ / 2, L_)], cap=P["roof"])
    for s in (-1, 1):
        V.lantern(root, P, "lamp%d" % (s + 1), (s * 1.6, -0.3, hs + 1.0), h=0.45, r=0.16, phase=s)
        G.seg_box(P["iron"], (s * 1.6, 0.0, hs + 1.05), (s * 1.6, -0.3, hs + 1.05), 0.04, 0.04)
    V.finish(root, G, close=((2.5, -6.0, 2.0), (0, 3.0, 2.0)), extra_note="tünel 4 m geniş, tavan kemer 4.6 m; üstü kot 7.0 yürünür, yanlara set bağlanır")


# =================================================================== SOKAK EŞYASI
def lamp():
    root, G = V.begin(VIL, "kiri_lamp")
    P = V.pal(VIL)
    lamp_post(root, G, P, "lamp", 0.0, 0.0, h=3.0)
    V.finish(root, G, close=((2.0, -2.5, 2.2), (0.3, 0, 2.2)))


def signpost():
    root, G = V.begin(VIL, "kiri_signpost")
    P = V.pal(VIL)
    G.box(P["stone"], (0, 0, 0.6), (0.4, 0.4, 1.2), col=True)
    G.box(P["roof4"], (0, 0, 1.25), (0.55, 0.55, 0.1))
    G.cyl(P["metal"], (0, 0, 2.0), 0.05, 1.6, segs=8)
    import big_kit as BK
    for k, (z, a) in enumerate(((2.5, 25), (2.2, -40), (1.9, 150))):
        R = BK.rotm((0, 0, D(a)))
        c = Vector((0, 0, z)) + R @ Vector((0.5, 0, 0))
        G.box(P["band"], tuple(c), (0.9, 0.04, 0.22), rot=(0, 0, D(a)))
        G.box(P["ink"], tuple(c + R @ Vector((0, -0.025, 0))), (0.55, 0.01, 0.05), rot=(0, 0, D(a)))
    V.finish(root, G, close=((1.8, -2.0, 2.0), (0, 0, 2.0)))


def water_tank():
    root, G = V.begin(VIL, "kiri_water_tank")
    P = V.pal(VIL)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.seg_box(P["metal"], (sx * 1.1, sy * 1.1, 0), (sx * 0.8, sy * 0.8, 3.0), 0.12, 0.12, col=True)
    for z in (1.0, 2.0):
        for (a, b) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            k = 1.1 - 0.1 * z
            G.seg_box(P["metal"], (a[0] * k, a[1] * k, z), (b[0] * k, b[1] * k, z), 0.06, 0.06)
    G.lathe(P["metal"], 0, 0, [(0, 3.0), (1.3, 3.0), (1.3, 5.0), (1.1, 5.5), (0, 5.7)], 20, col=True)
    for z in (3.5, 4.3):
        G.lathe(P["band"], 0, 0, [(1.3, z - 0.05), (1.36, z - 0.05), (1.36, z + 0.05), (1.3, z + 0.05)], 20)
    G.tube(P["metal"], [(0, -1.2, 3.2), (0, -1.5, 3.0), (0, -1.5, 0.2)], 0.1, segs=8)
    V.finish(root, G, close=((3.0, -3.5, 3.0), (0, 0, 3.0)))


def bench():
    root, G = V.begin(VIL, "kiri_bench")
    P = V.pal(VIL)
    for s in (-1, 1):
        G.box(P["stone"], (s * 0.75, 0, 0.22), (0.3, 0.45, 0.44), col=True)
    G.box(P["stone"], (0, 0, 0.48), (2.0, 0.5, 0.1), col=True)
    V.shrub(G, P, 1.5, 0.3, 0.0, r=0.4, h=0.5, n=10)
    V.finish(root, G, close=((1.5, -1.8, 1.2), (0, 0, 0.4)))


def planter():
    root, G = V.begin(VIL, "kiri_planter")
    P = V.pal(VIL)
    G.lathe(P["wall"], 0, 0, [(0.0, 0.0), (0.9, 0.0), (0.9, 0.7), (0.0, 0.7)], 20, col=True)
    V.crown(G, P["roof3"], 0, 0, 0.9, 0.7, over=0.25, rise=0.3, t=0.15, ribs=False)
    G.cyl(P["soil"], (0, 0, 0.75), 0.8, 0.1, segs=16)
    V.shrub(G, P, 0, 0, 0.75, r=0.8, h=1.0, n=22)
    V.finish(root, G, close=((1.8, -2.0, 1.5), (0, 0, 0.8)))


ASSETS = {k: v for k, v in globals().items() if callable(v) and k in (
    "player_home", "house_tower_a", "house_tower_b", "house_round", "house_twin", "eatery", "weapon_shop", "tailor", "pharmacy",
    "inn", "gamble", "mission_office", "library", "police", "training_ground", "cemetery", "stall_a", "stall_b", "stall_c",
    "stair_wall", "terrace_wall", "arch_tunnel", "lamp", "signpost", "water_tank", "bench", "planter")}

if __name__ == "__main__":
    arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for a in arg:
        ASSETS[a]()
