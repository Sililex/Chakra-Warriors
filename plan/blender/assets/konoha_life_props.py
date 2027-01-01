"""Konoha ev yaşamı ayrıntı propları (2026-12-15, "binalarda boşluk kalmasın, küçük ayrıntı"): konoha_life_<ad>.glb
Her biri 300-1500 üçgen, dokulu + yıpranmış (_tex_map v2 + _bld_weather: BLDWX=1 ile kurulur), bitkiler kartlı
(_flora_species / _flora_cards; küre / topak yok), sallanan parçalar '<ad>_loop'.
Yerleşim kuralı (Blender ekseni; glTF'de Blender -Y = Godot +Z):
  duvar eşyası (W): duvar düzlemi y=0, eşya -Y yönüne (Godot +Z) uzanır; orijin = eşyanın alt-arka ortası (z=0 eşyanın dibi)
  duvar dibi eşyası (G): arka yüz y=0, -Y yönüne; orijin = zemin, arka orta
  çatı (R) / sokak (S): orijin = zemin, taban ortası
Kullanım: blender -b --python konoha_life_props.py -- <ad> [<ad> ...] | all"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, HERE)
os.environ.setdefault("BLDWX", "1")
os.environ.setdefault("ASSET_NOVIDEO", "1")
import bpy, bmesh
from mathutils import Vector, Matrix
import asset_kit as K
import big_kit as BK
import konoha_shop_parts as P
import _konoha_new_kit as KN
import _prop_anim as A
import _flora_cards as FC
import _flora_species as FS

FS.SPECIES["pot_shrub"] = dict(FS.SPECIES["shrub_wild"], n_main=3, n2=1, n3=2, per_tip=3, card=0.55)
FS.SPECIES["bonsai"] = dict(FS.SPECIES["pine_coast"], tex="leaf_pine", n_main=3, n2=1, n3=1, per_tip=2, roots=0, card=1.7,
                            tints=[(0.70, 0.84, 0.66), (0.58, 0.72, 0.56), (0.80, 0.92, 0.74)])
REG = {}
KIND = {}


def reg(kind):
    def d(fn):
        REG[fn.__name__] = fn; KIND[fn.__name__] = kind
        return fn
    return d


class C:
    pass


def mk(name):
    c = C()
    c.ctx = KN.Ctx("konoha_life_" + name, "orange")
    c.name = c.ctx.name; c.G = c.ctx.G; c.p = c.ctx.p; c.root = c.ctx.root
    c.rnd = random.Random(sum(map(ord, name)))
    c.anim = False
    c.tris_extra = 0
    c.subs = []
    FC._M.clear()          # önceki asset'in silinmiş kart malzemeleri
    return c


def M(c, key, rgb, **kw):
    return c.ctx.mat(key, "M_" + key, rgb, **kw)


def subgeo(c, name, loc):
    e = BK.pivot(c.root, c.name + "_" + name, loc)
    g = BK.Geo(e)
    c.subs.append(g)
    return e, g


def plant(c, name, base, h, kind="pot_shrub", seed=1, amp=0.03):
    FS.tree2(c.root, c.name + "_" + name, kind, seed, base=base, h=h, col=False, max_groups=1, amp=amp)
    c.anim = True


def flowers(c, name, center, rx, ry, colors, h=0.3, n_herb=None, n_fl=None):
    FC.flower_clump(c.root, c.name + "_" + name, center, rx, ry, colors, c.rnd.randint(1, 999), h=h, n_herb=n_herb, n_fl=n_fl)
    c.anim = True


def pot(c, m, x, y, z, r, h, segs=10, rim=True):
    prof = [(0.0, 0.0), (r * 0.72, 0.0), (r, h * 0.92)] + ([(r * 1.1, h * 0.92), (r * 1.1, h), (r * 0.94, h)] if rim else [(r, h)]) + \
           [(r * 0.9, h * 0.86), (0.0, h * 0.86)]
    c.G.lathe(m, x, y, prof, segs=segs, cz=z)


def jitter(vs, rnd, a):
    for v in vs:
        v.co += Vector((rnd.uniform(-a, a), rnd.uniform(-a, a), rnd.uniform(-a, a) * 0.5))


# ================================================================== DUVAR (W)
@reg("W")
def ac_unit(c):
    G, p = c.G, c.p
    body = M(c, "metal_ac_white", (0.86, 0.86, 0.82), rough=0.5)
    dk = M(c, "metal_ac_grille", (0.20, 0.20, 0.21))
    G.box(p["metal"], (0, -0.22, 0.02), (0.9, 0.44, 0.04))                          # duvar konsolu
    for sx in (-0.35, 0.35):
        G.seg_box(p["metal"], (sx, -0.02, 0.0), (sx, -0.42, 0.0), 0.04, 0.04)
        G.seg_box(p["metal"], (sx, -0.02, -0.22), (sx, -0.4, 0.0), 0.03, 0.03)
    G.box(body, (0, -0.2, 0.33), (0.8, 0.3, 0.58))
    G.cyl(dk, (0.08, -0.355, 0.33), 0.21, 0.02, segs=16, axis='Y')
    for k in range(6):
        G.box(body, (0.08, -0.37, 0.18 + k * 0.06), (0.46, 0.012, 0.012))
    G.box(dk, (-0.3, -0.352, 0.33), (0.14, 0.01, 0.48))
    hose = M(c, "hose_pipe_insul", (0.88, 0.86, 0.78))
    G.tube(hose, [(0.4, -0.15, 0.2), (0.52, -0.12, 0.2), (0.56, -0.06, 0.4), (0.56, -0.05, 0.9)], [0.035] * 4, segs=6)
    G.box(hose, (0.56, -0.05, 1.05), (0.12, 0.08, 0.35))                              # kanal kapağı
    G.tube(p["metal"], [(-0.38, -0.3, 0.05), (-0.38, -0.32, -0.15), (-0.36, -0.34, -0.5)], [0.008] * 3, segs=4)  # damlama hortumu


@reg("W")
def meter_box(c):
    G, p = c.G, c.p
    m = M(c, "metal_meter_grey", (0.62, 0.64, 0.62))
    G.box(m, (0, -0.08, 0.25), (0.34, 0.16, 0.5))
    G.yprism(m, [(-0.19, 0.5), (0.19, 0.5), (0.19, 0.53), (-0.19, 0.56)], -0.2, 0.0)  # yağmurluk
    G.cyl(p["glass"], (0, -0.165, 0.32), 0.09, 0.02, segs=12, axis='Y')
    G.cyl(p["metal"], (0, -0.17, 0.32), 0.1, 0.012, segs=12, axis='Y')
    G.box(p["paper"], (0, -0.162, 0.12), (0.16, 0.004, 0.08))
    for x in (-0.08, 0.08):
        G.cyl(p["metal"], (x, -0.08, -0.25), 0.022, 0.5, segs=6)
    G.cyl(p["metal"], (0.0, -0.08, 0.75), 0.022, 0.5, segs=6)


@reg("G")
def gas_bottles(c):
    G, p = c.G, c.p
    m = M(c, "metal_gas_grey", (0.66, 0.68, 0.66), rough=0.45)
    for k, x in enumerate((-0.22, 0.22)):
        G.lathe(m, x, -0.24, [(0, 0), (0.17, 0), (0.18, 0.04), (0.18, 0.92), (0.14, 1.04), (0.05, 1.08), (0, 1.08)], segs=12)
        G.cyl(p["metal"], (x, -0.24, 1.14), 0.035, 0.12, segs=6)
        G.box(p["metal"], (x, -0.24, 1.2), (0.12, 0.03, 0.03))
        G.box(M(c, "paper_label_gas", (0.92, 0.80, 0.30)), (x, -0.42, 0.62), (0.14, 0.006, 0.1))
    G.box(p["concrete"], (0, -0.24, 0.03), (0.9, 0.5, 0.06))
    for z in (0.5, 0.85):                                                             # zincir: basit halka şeridi
        G.tube(p["metal"], [(-0.45, -0.02, z), (-0.22, -0.43, z), (0.22, -0.43, z), (0.45, -0.02, z)], [0.008] * 4, segs=4)
    G.tube(p["metal"], [(-0.22, -0.24, 1.2), (-0.1, -0.12, 1.3), (0.0, -0.04, 1.35), (0.0, -0.04, 1.9)], [0.012] * 4, segs=5)
    c.root["wx_ground"] = 0.0


@reg("W")
def mailbox(c):
    G, p = c.G, c.p
    m = M(c, "metal_mailbox_red", (0.68, 0.16, 0.12), rough=0.5)
    G.box(m, (0, -0.1, 0.18), (0.32, 0.2, 0.36))
    G.yprism(m, [(-0.17, 0.36), (0.17, 0.36), (0.17, 0.39), (-0.17, 0.43)], -0.22, 0.0)
    G.box(p["metal"], (0, -0.205, 0.28), (0.2, 0.01, 0.025))                         # ağız
    plate = M(c, "wood_nameplate", (0.82, 0.70, 0.52))
    G.box(plate, (0, -0.012, 0.62), (0.12, 0.024, 0.34))
    G.flush()
    KN.text(c.root, c.name + "_name", "山中", (0, -0.025, 0.62), 0.11, c.ctx.m["ink"], vertical=True)


@reg("W")
def wall_lantern(c):
    G, p = c.G, c.p
    G.box(p["metal"], (0, -0.02, 0.35), (0.1, 0.04, 0.22))
    G.tube(p["metal"], [(0, -0.04, 0.42), (0, -0.22, 0.45), (0, -0.3, 0.38)], [0.015] * 3, segs=5)
    G.box(p["wood_dk"], (0, -0.3, 0.33), (0.22, 0.22, 0.03))
    G.box(p["lantern_w"], (0, -0.3, 0.16), (0.18, 0.18, 0.3))
    for sx in (-0.1, 0.1):
        for sy in (-0.2, -0.4):
            G.box(p["wood_dk"], (sx, sy, 0.16), (0.022, 0.022, 0.32))
    G.box(p["wood_dk"], (0, -0.3, 0.0), (0.22, 0.22, 0.03))
    G.cyl(p["roof_tile_dark"] if "roof_tile_dark" in p else p["metal"], (0, -0.3, 0.38), 0.19, 0.08, segs=4, r2=0.02,
          rot=(0, 0, math.pi / 4))


@reg("W")
def hanging_plants(c):
    G, p = c.G, c.p
    G.box(p["metal"], (0, -0.02, 1.0), (0.06, 0.04, 0.16))
    G.tube(p["metal"], [(0, -0.04, 1.02), (0, -0.4, 1.02), (0, -0.42, 0.98)], [0.012] * 3, segs=5)
    e, g = subgeo(c, "pot", (0, -0.42, 0.98))
    tc = M(c, "terracotta_pot", (0.70, 0.40, 0.26))
    for a in range(3):
        an = a * 2.094
        g.seg_box(p["metal"], (0, 0, 0), (math.cos(an) * 0.13, math.sin(an) * 0.13, -0.42), 0.006, 0.006)
    g.lathe(tc, 0, 0, [(0, 0), (0.09, 0), (0.14, 0.14), (0.155, 0.16), (0.13, 0.16), (0, 0.14)], segs=10, cz=-0.6)
    FC.strands(c.root, c.name + "_ivy", Vector((0, -0.42, 0.98)),
               [[Vector((math.cos(a) * 0.12, -0.42 + math.sin(a) * 0.12, 0.42 - 0.04)),
                 Vector((math.cos(a) * 0.2, -0.42 + math.sin(a) * 0.2, 0.25)),
                 Vector((math.cos(a) * 0.22, -0.42 + math.sin(a) * 0.22, 0.0 - 0.1 * (k % 2)))] for k, a in enumerate((0.3, 1.5, 2.8, 4.0, 5.2))],
               c.rnd.randint(1, 99), tex="fc_vine", card=0.11, per_m=16)
    flowers(c, "fl", (0, -0.42, 0.98 - 0.6 + 0.14), 0.11, 0.11, ["pink"], h=0.2, n_herb=8, n_fl=6)
    P.swing(e, ax=0.025, ay=0.02, phase=0.4)
    c.anim = True


@reg("W")
def laundry_pole(c):
    G, p = c.G, c.p
    bam = M(c, "bamboo_pole", (0.78, 0.70, 0.46))
    for x in (-1.1, 1.1):
        G.box(p["metal"], (x, -0.03, 0.0), (0.05, 0.06, 0.25))
        G.tube(p["metal"], [(x, -0.04, 0.1), (x, -0.45, 0.32), (x - 0.06, -0.5, 0.42)], [0.014] * 3, segs=5)
        G.tube(p["metal"], [(x, -0.45, 0.32), (x + 0.06, -0.5, 0.42)], [0.014] * 2, segs=5)
    G.cyl(bam, (0, -0.5, 0.36), 0.025, 2.6, segs=8, axis='X')
    cols = [M(c, "cloth_laundry_white", (0.92, 0.92, 0.88)), M(c, "cloth_laundry_blue", (0.30, 0.42, 0.62)),
            M(c, "cloth_laundry_stripe", (0.80, 0.62, 0.40)), M(c, "cloth_laundry_green", (0.42, 0.56, 0.40))]
    xs = [(-0.85, 0.45, 0.55), (-0.3, 0.5, 0.75), (0.25, 0.4, 0.6), (0.72, 0.36, 0.9)]
    for k, (x, w, h) in enumerate(xs):
        e = BK.pivot(c.root, "%s_cl%d" % (c.name, k), (x, -0.5, 0.36))
        A.cloth(e, "%s_cloth%d" % (c.name, k), w, h, 3, 4, [cols[k % 4]], origin=(0, 0, 0))
        G.box(M(c, "wood_clothespin", (0.75, 0.62, 0.42)), (x - w * 0.35, -0.5, 0.38), (0.02, 0.03, 0.06))
        G.box(c.ctx.m.get("pin") or M(c, "wood_clothespin", (0.75, 0.62, 0.42)), (x + w * 0.35, -0.5, 0.38), (0.02, 0.03, 0.06))
        P.swing(e, ax=0.10 + 0.03 * k, ay=0.02, phase=k * 0.9)
    c.anim = True


@reg("W")
def furin(c):
    G, p = c.G, c.p
    G.box(p["wood"], (0, -0.03, 0.0), (0.05, 0.06, 0.05))
    G.tube(p["metal"], [(0, -0.05, 0.0), (0, -0.18, 0.02)], [0.006] * 2, segs=4)
    e, g = subgeo(c, "bell", (0, -0.18, 0.0))
    g.seg_box(c.ctx.m["ink"], (0, 0, 0), (0, 0, -0.1), 0.003, 0.003)
    glass = M(c, "glass_furin", (0.82, 0.90, 0.95), rough=0.15)
    g.lathe(glass, 0, 0, [(0, -0.1), (0.02, -0.1), (0.045, -0.13), (0.055, -0.18), (0.05, -0.18), (0.0, -0.17)], segs=12)
    g.seg_box(c.ctx.m["ink"], (0, 0, -0.17), (0, 0, -0.26), 0.002, 0.002)
    G.flush()
    tz = BK.pivot(e, c.name + "_tanzaku", (0, 0, -0.26))
    A.cloth(tz, c.name + "_paper", 0.05, 0.16, 1, 3, [M(c, "paper_tanzaku", (0.78, 0.25, 0.20))], origin=(0, 0, 0))
    P.swing(e, ax=0.12, ay=0.08, phase=0.2)
    P.swing(tz, ax=0.35, ay=0.15, phase=1.3, harm=2)
    c.anim = True


def _sudare(c, lowered):
    G, p = c.G, c.p
    reed = M(c, "reed_sudare", (0.80, 0.68, 0.44))
    W = 1.6
    for x in (-W / 2 - 0.02, W / 2 + 0.02):
        G.box(p["metal"], (x, -0.03, 0.0), (0.03, 0.06, 0.06))
    G.cyl(p["wood_dk"], (0, -0.06, -0.02), 0.015, W + 0.1, segs=6, axis='X')
    if lowered:
        e, g = subgeo(c, "blind", (0, -0.07, -0.02))
        g.box(reed, (0, 0, -0.75), (W, 0.012, 1.46))
        for k in range(6):
            g.box(p["wood_dk"], (0, -0.008, -0.1 - k * 0.27), (W, 0.006, 0.012))
        g.cyl(p["wood_dk"], (0, 0, -1.48), 0.012, W, segs=5, axis='X')
        P.swing(e, ax=0.035, phase=0.5)
        c.anim = True
    else:
        G.cyl(reed, (0, -0.08, -0.12), 0.07, W, segs=10, axis='X')
        for x in (-0.5, 0.5):
            G.tube(M(c, "rope_sudare", (0.85, 0.80, 0.70)), [(x, -0.06, -0.01), (x, -0.16, -0.12), (x, -0.1, -0.22), (x, -0.02, -0.15)],
                   [0.006] * 4, segs=4)
    c.root["wx_ground"] = -2.0


@reg("W")
def sudare_rolled(c):
    _sudare(c, False)


@reg("W")
def sudare_lowered(c):
    _sudare(c, True)


@reg("W")
def noren_back(c):
    cloth = M(c, "cloth_noren_indigo", (0.20, 0.26, 0.42)); mark = M(c, "cloth_noren_mark", (0.92, 0.90, 0.84))
    P.noren_strips(c.root, c.name + "_n", -0.5, 0.5, 0.0, 0.75, -0.06, 2, [cloth, mark, c.p["wood_dk"]], gap=0.04, mark='disc', amp=0.08)
    for x in (-0.55, 0.55):
        c.G.box(c.p["metal"], (x, -0.03, 0.02), (0.03, 0.06, 0.05))
    c.anim = True
    c.root["wx_ground"] = -2.0


# ================================================================== DUVAR DİBİ (G)
def _pots(c, n, seed):
    G = c.G
    rnd = random.Random(seed)
    tc = M(c, "terracotta_pot", (0.70, 0.40, 0.26)); tc2 = M(c, "terracotta_pot_old", (0.60, 0.42, 0.32))
    gl = M(c, "ceramic_pot_glaze", (0.26, 0.36, 0.42))
    x = -0.5 * (n - 1) * 0.42
    for k in range(n):
        r = rnd.uniform(0.12, 0.2); h = r * rnd.uniform(1.0, 1.3)
        y = -0.25 - rnd.uniform(0, 0.25)
        m = [tc, tc2][k % 2]
        if k == 1 and n > 2:                                  # boş kap yığını (ters)
            for j in range(3):
                G.lathe(tc2, x, y, [(0, h), (r * 0.72, h), (r, 0.0), (r * 0.9, 0.0), (0.0, h * 0.9)], segs=10, cz=j * h * 0.32)
        else:
            pot(c, m, x, y, 0, r, h)
            if rnd.random() < 0.5:
                flowers(c, "fl%d" % k, (x, y, h * 0.86), r * 0.8, r * 0.8, [rnd.choice(["red", "yellow", "white", "pink", "purple"])],
                        h=0.3, n_herb=10, n_fl=8)
            else:
                plant(c, "sh%d" % k, (x, y, h * 0.86), rnd.uniform(0.35, 0.6), "pot_shrub", seed + k)
        x += 0.42
    G.box(M(c, "wood_plank_board", (0.55, 0.40, 0.26)), (0.0, -0.3, -0.02), (n * 0.42 + 0.1, 0.5, 0.04))


@reg("G")
def pots_a(c):
    _pots(c, 3, 11)


@reg("G")
def pots_b(c):
    _pots(c, 4, 23)


@reg("G")
def pots_c(c):
    G = c.G
    _pots(c, 2, 37)
    G.box(c.p["wood"], (0.9, -0.2, 0.25), (0.5, 0.35, 0.5))                        # yanında kasa üstünde tek saksı
    pot(c, M(c, "terracotta_pot", (0.7, 0.4, 0.26)), 0.9, -0.2, 0.5, 0.14, 0.18)
    flowers(c, "fl_top", (0.9, -0.2, 0.66), 0.12, 0.12, ["red"], h=0.28, n_herb=8, n_fl=8)


@reg("G")
def bonsai_shelf(c):
    G, p = c.G, c.p
    for k, (z, y) in enumerate(((0.35, -0.45), (0.7, -0.22))):
        G.box(p["wood"], (0, y, z), (1.5, 0.26, 0.04))
        for x in (-0.6, 0.6):
            G.box(p["concrete"], (x, y, z / 2), (0.18, 0.2, z - 0.02))
    gl = M(c, "ceramic_bonsai_tray", (0.36, 0.30, 0.26))
    for k, (x, y, z) in enumerate(((-0.35, -0.45, 0.37), (0.1, -0.22, 0.72))):
        G.box(gl, (x, y, z + 0.04), (0.3, 0.18, 0.08))
        plant(c, "bon%d" % k, (x, y, z + 0.07), 0.42 + 0.08 * k, "bonsai", 70 + k, amp=0.01)


@reg("G")
def crates_sacks(c):
    G, p = c.G, c.p
    w = M(c, "wood_crate", (0.62, 0.48, 0.32))
    for (x, y, z, s) in ((-0.35, -0.3, 0, 0.55), (0.25, -0.32, 0, 0.5), (-0.3, -0.3, 0.55, 0.45)):
        for k in range(3):
            G.box(w, (x, y - s / 2, z + s * (0.17 + k * 0.33)), (s, 0.02, s * 0.28))
            G.box(w, (x, y + s / 2, z + s * (0.17 + k * 0.33)), (s, 0.02, s * 0.28))
        for sx in (-1, 1):
            G.box(w, (x + sx * s / 2, y, z + s / 2), (0.02, s, s))
        G.box(w, (x, y, z + 0.01), (s, s, 0.02))
    sack = M(c, "sack_rice", (0.82, 0.76, 0.60))
    for k, (x, y) in enumerate(((0.75, -0.3), (0.95, -0.42))):
        vs = G.sphere(sack, (x, y, 0.28), 0.25, segs=8, rings=6, scale=(0.9, 0.75, 1.15))
        for v in vs:
            if v.co.z < 0.02:
                v.co.z = 0.0
        jitter(vs, c.rnd, 0.02)
        G.cyl(M(c, "rope_tie", (0.70, 0.62, 0.45)), (x, y, 0.54), 0.06, 0.05, segs=6)


@reg("G")
def rain_barrel(c):
    G, p = c.G, c.p
    w = M(c, "wood_barrel", (0.52, 0.38, 0.24))
    G.lathe(w, 0, -0.38, [(0, 0), (0.3, 0), (0.34, 0.4), (0.3, 0.8), (0, 0.8)], segs=14)
    for z in (0.12, 0.68):
        G.lathe(p["metal"], 0, -0.38, [(0.33, z - 0.025), (0.335, z + 0.025)], segs=14)
    G.cyl(M(c, "water_barrel_surface", (0.20, 0.26, 0.28), rough=0.1), (0, -0.38, 0.76), 0.28, 0.01, segs=14)
    m = M(c, "metal_downspout", (0.48, 0.46, 0.42))
    G.cyl(m, (0.0, -0.07, 1.6), 0.045, 1.6, segs=8)
    G.tube(m, [(0, -0.07, 0.8), (0, -0.12, 0.92), (0, -0.3, 0.9)], [0.045] * 3, segs=8)
    for z in (1.2, 2.0):
        G.box(p["metal"], (0, -0.04, z), (0.12, 0.06, 0.03))


@reg("G")
def umbrella_stand(c):
    G, p = c.G, c.p
    pot_m = M(c, "ceramic_umbrella_pot", (0.22, 0.30, 0.42))
    G.lathe(pot_m, 0, -0.2, [(0, 0), (0.14, 0), (0.15, 0.05), (0.14, 0.5), (0.155, 0.52), (0.12, 0.52), (0.11, 0.06), (0, 0.06)], segs=12)
    pap = [M(c, "paper_wagasa_red", (0.70, 0.18, 0.14)), M(c, "paper_wagasa_blue", (0.24, 0.34, 0.52))]
    bam = M(c, "bamboo_handle", (0.74, 0.62, 0.40))
    for k, (dx, dy, lean) in enumerate(((0.04, 0.02, 0.12), (-0.05, -0.03, -0.1))):
        b = Vector((dx, -0.2 + dy, 0.08)); t = b + Vector((lean, 0.06 * k, 0.95))
        G.tube(bam, [b, t + Vector((0, 0, 0.12))], [0.012, 0.012], segs=5)
        d = (t - b).normalized()
        mid = b + d * 0.55
        G.cyl(pap[k], tuple(mid), 0.055, 0.6, segs=8, r2=0.03, rot=(-math.atan2(d.y, d.z), math.atan2(d.x, d.z), 0))
    c.root["wx_ground"] = 0.0


@reg("G")
def geta_shoes(c):
    G, p = c.G, c.p
    w = M(c, "wood_geta", (0.72, 0.56, 0.36)); th = M(c, "cloth_geta_strap", (0.62, 0.14, 0.12))
    G.box(c.p["stone"], (0, -0.35, 0.08), (1.1, 0.5, 0.16))                        # kapı basamağı (kutsuzuri-ishi)
    for k, (x, a) in enumerate(((-0.35, 0.1), (-0.2, -0.05))):
        G.box(w, (x, -0.35, 0.185), (0.1, 0.22, 0.025), rot=(0, 0, a))
        for yy in (-0.06, 0.06):
            G.box(w, (x, -0.35 + yy, 0.16), (0.09, 0.02, 0.03), rot=(0, 0, a))
        G.tube(th, [(x - 0.04, -0.4, 0.2), (x, -0.43, 0.235), (x + 0.04, -0.4, 0.2)], [0.008] * 3, segs=4)
    sh = M(c, "cloth_shoe_canvas", (0.30, 0.32, 0.36)); sole = M(c, "concrete_rubber_sole", (0.85, 0.83, 0.78))
    for k, x in enumerate((0.15, 0.3)):
        vs = G.box(sh, (x, -0.36, 0.215), (0.1, 0.26, 0.07))
        for v in vs:
            if v.co.y < -0.4 and v.co.z > 0.22:
                v.co.z -= 0.03
        G.box(sole, (x, -0.36, 0.17), (0.105, 0.27, 0.02))
    G.box(w, (0.45, -0.45, 0.02), (0.1, 0.24, 0.04), rot=(0, 0, 0.6))              # basamaktan düşmüş tek geta
    c.root["wx_ground"] = 0.0


@reg("G")
def bicycle(c):
    G, p = c.G, c.p
    fr = M(c, "metal_bike_frame", (0.22, 0.42, 0.36), rough=0.45)
    tire = M(c, "metal_tire_rubber", (0.12, 0.12, 0.12), rough=0.8)
    lean = 0.18                                                       # duvara yaslı: üst kısım +Y'ye (duvara) yatık
    def P3(x, z, y=0.0):
        return Vector((x, -0.35 + y + z * lean, z))
    R = 0.33
    for cx in (-0.55, 0.55):
        pts = [P3(cx + R * math.cos(a), R + R * math.sin(a)) for a in [i * 2 * math.pi / 18 for i in range(19)]]
        G.tube(tire, pts, [0.022] * len(pts), segs=4)
        for k in range(6):
            a = k * math.pi / 3
            G.seg_box(p["metal_lt"], P3(cx, R), P3(cx + R * math.cos(a) * 0.95, R + R * math.sin(a) * 0.95), 0.004, 0.004)
        G.cyl(p["metal_lt"], tuple(P3(cx, R)), 0.03, 0.08, segs=6, axis='Y')
    bb = P3(-0.05, 0.3); seat = P3(-0.2, 0.85); head = P3(0.4, 0.82)
    for a, b in ((P3(-0.55, R), bb), (bb, seat), (seat, P3(-0.55, R)), (bb, head), (seat + Vector((0, 0, -0.08)), head), (head, P3(0.55, R))):
        G.seg_box(fr, a, b, 0.03, 0.03)
    G.box(M(c, "cloth_bike_saddle", (0.16, 0.14, 0.12)), tuple(seat + Vector((0, 0, 0.04))), (0.24, 0.1, 0.05))
    G.seg_box(fr, head, head + Vector((0, 0, 0.18)), 0.025, 0.025)
    G.seg_box(p["metal_lt"], head + Vector((0, -0.25, 0.2)), head + Vector((0, 0.25, 0.2)), 0.022, 0.022)
    G.box(M(c, "metal_basket_wire", (0.55, 0.56, 0.54)), tuple(head + Vector((0.18, 0, 0.12))), (0.26, 0.3, 0.2))
    G.cyl(p["metal"], tuple(bb), 0.09, 0.02, segs=10, axis='Y')
    c.root["wx_ground"] = 0.0


@reg("G")
def trash_bins(c):
    G, p = c.G, c.p
    cols = [M(c, "metal_bin_green", (0.30, 0.46, 0.34)), M(c, "metal_bin_blue", (0.28, 0.38, 0.54))]
    for k, x in enumerate((-0.3, 0.3)):
        G.lathe(cols[k], x, -0.3, [(0, 0), (0.22, 0), (0.26, 0.7), (0.0, 0.7)], segs=12)
        G.lathe(cols[k], x, -0.3, [(0, 0.7), (0.28, 0.7), (0.28, 0.74), (0.18, 0.78), (0, 0.78)], segs=12) if k else \
            G.cyl(cols[k], (x + 0.1, -0.3, 0.86), 0.28, 0.04, segs=12, rot=(0, 0.6, 0))
        for z in (0.2, 0.5):
            G.lathe(cols[k], x, -0.3, [(0.236 + 0.04 * z / 0.7 * 1.0, z), (0.25 + 0.04 * z / 0.7, z + 0.03)], segs=12)
    bag = M(c, "cloth_trash_bag", (0.16, 0.17, 0.18), rough=0.35)
    vs = G.sphere(bag, (-0.3, -0.3, 0.78), 0.2, segs=8, rings=6, scale=(1.0, 1.0, 0.8))
    jitter(vs, c.rnd, 0.04)
    vs = G.sphere(bag, (0.75, -0.3, 0.18), 0.2, segs=8, rings=6, scale=(1.1, 0.9, 0.95))
    for v in vs:
        v.co.z = max(0.0, v.co.z)
    jitter(vs, c.rnd, 0.04)
    G.cyl(bag, (0.75, -0.3, 0.42), 0.05, 0.1, segs=6, r2=0.02)


@reg("G")
def firewood(c):
    G, p = c.G, c.p
    lg = M(c, "log_firewood", (0.50, 0.38, 0.26))
    rnd = c.rnd
    for row in range(4):
        n = 5 - (row % 2)
        for k in range(n):
            x = -0.6 + k * 0.28 + (0.14 if row % 2 else 0)
            G.cyl(lg, (x, -0.28, 0.11 + row * 0.2), 0.1 + rnd.uniform(-0.015, 0.015), 0.55 + rnd.uniform(-0.05, 0.05), segs=7, axis='Y',
                  rot=(0, 0, rnd.uniform(-0.05, 0.05)))
    for x in (-0.78, 0.78):
        G.box(p["wood_dk"], (x, -0.28, 0.45), (0.06, 0.06, 0.9))
    G.box(p["wood_dk"], (0, -0.28, 0.0), (1.6, 0.5, 0.04))
    G.yprism(M(c, "roof_tile_firewood", (0.42, 0.36, 0.30)), [(-0.9, 0.95), (0.9, 0.95), (0.9, 1.0), (-0.9, 1.0)], -0.65, 0.0)
    G.box(p["metal"], (0.3, -0.55, 0.92), (0.02, 0.02, 0.06))
    G.box(M(c, "wood_axe_handle", (0.62, 0.48, 0.30)), (0.85, -0.6, 0.3), (0.03, 0.03, 0.6), rot=(0, -0.3, 0))
    G.box(p["metal"], (0.94, -0.6, 0.56), (0.12, 0.02, 0.07), rot=(0, -0.3, 0))


@reg("G")
def broom_bucket(c):
    G, p = c.G, c.p
    h = M(c, "bamboo_broom_handle", (0.74, 0.64, 0.42)); st = M(c, "straw_broom", (0.70, 0.58, 0.36))
    G.seg_box(h, (-0.2, -0.3, 0.3), (-0.12, -0.04, 1.45), 0.03, 0.03)
    G.cyl(st, (-0.21, -0.32, 0.16), 0.03, 0.36, segs=8, r2=0.14, rot=(0.22, 0, 0))
    G.cyl(M(c, "rope_broom", (0.62, 0.20, 0.16)), (-0.2, -0.31, 0.32), 0.04, 0.04, segs=8, rot=(0.22, 0, 0))
    b = M(c, "metal_bucket_zinc", (0.66, 0.68, 0.66), rough=0.45)
    G.lathe(b, 0.25, -0.3, [(0, 0), (0.13, 0), (0.17, 0.3), (0.16, 0.3), (0.12, 0.02), (0, 0.02)], segs=12)
    G.tube(p["metal"], [(0.09, -0.3, 0.29), (0.25, -0.3, 0.42), (0.41, -0.3, 0.29)], [0.006] * 3, segs=4)
    G.box(M(c, "cloth_rag", (0.82, 0.80, 0.72)), (0.38, -0.32, 0.29), (0.12, 0.1, 0.02), rot=(0.2, 0.4, 0))


@reg("G")
def hose_reel(c):
    G, p = c.G, c.p
    fr = M(c, "metal_reel_green", (0.30, 0.48, 0.34))
    for x in (-0.2, 0.2):
        G.cyl(fr, (x, -0.25, 0.32), 0.28, 0.02, segs=14, axis='X')
    G.cyl(fr, (0, -0.25, 0.32), 0.09, 0.4, segs=10, axis='X')
    G.seg_box(fr, (-0.2, -0.25, 0.02), (-0.2, -0.25, 0.3), 0.03, 0.03); G.seg_box(fr, (0.2, -0.25, 0.02), (0.2, -0.25, 0.3), 0.03, 0.03)
    G.box(fr, (0, -0.25, 0.02), (0.5, 0.36, 0.03))
    hose = M(c, "hose_pipe_garden", (0.36, 0.56, 0.30), rough=0.5)
    pts = []
    for i in range(46):
        a = i * 0.55; x = -0.16 + 0.32 * i / 45; r = 0.13 + 0.07 * (i % 9) / 9
        pts.append((x, -0.25 + r * math.cos(a), 0.32 + r * math.sin(a)))
    pts += [(0.18, -0.4, 0.2), (0.3, -0.6, 0.02), (0.6, -0.75, 0.02), (0.7, -0.5, 0.02)]
    G.tube(hose, pts, [0.016] * len(pts), segs=5)
    G.cyl(p["metal_lt"], (0.7, -0.5, 0.02), 0.022, 0.1, segs=6, axis='Y')
    G.cyl(p["metal"], (0.32, -0.04, 0.45), 0.02, 0.08, segs=6, axis='Y')                # musluk
    c.root["wx_ground"] = 0.0


@reg("G")
def drying_rack(c):
    G, p = c.G, c.p
    w = M(c, "bamboo_rack", (0.74, 0.64, 0.42))
    for x in (-0.6, 0.6):
        G.seg_box(w, (x, -0.1, 0), (x, -0.5, 1.6), 0.04, 0.04)
        G.seg_box(w, (x, -0.1, 0), (x, -0.05, 1.6), 0.04, 0.04)
    for z in (1.5, 1.0):
        G.cyl(w, (0, -0.48 + (1.5 - z) * 0.1 - 0.02, z), 0.02, 1.3, segs=6, axis='X')
    kaki = M(c, "fruit_kaki", (0.92, 0.46, 0.12), rough=0.5)
    rope = M(c, "rope_kaki", (0.80, 0.72, 0.56))
    for k in range(5):
        x = -0.45 + k * 0.22
        e, g = subgeo(c, "kaki%d" % k, (x, -0.47, 1.5))
        g.seg_box(rope, (0, 0, 0), (0, 0, -0.62), 0.006, 0.006)
        for j in range(5):
            g.sphere(kaki, (0, 0, -0.08 - j * 0.12), 0.042, segs=7, rings=4, scale=(1, 1, 0.8))
        P.swing(e, ax=0.05, phase=k * 0.7)
    fish = M(c, "fish_dried", (0.66, 0.60, 0.50))
    for k in range(4):
        x = -0.4 + k * 0.27
        e, g = subgeo(c, "fish%d" % k, (x, -0.42, 1.0))
        g.seg_box(rope, (0, 0, 0), (0, 0, -0.08), 0.004, 0.004)
        g.yprism(fish, [(0, -0.08), (0.05, -0.16), (0.03, -0.34), (0.06, -0.4), (-0.06, -0.4), (-0.03, -0.34), (-0.05, -0.16)], -0.012, 0.012)
        P.swing(e, ax=0.08, ay=0.04, phase=k * 1.1 + 0.3)
    c.anim = True


@reg("G")
def veg_box(c):
    G, p = c.G, c.p
    w = M(c, "wood_planter_old", (0.50, 0.38, 0.26))
    for s in (-1, 1):
        G.box(w, (0, -0.4 + s * 0.38, 0.17), (1.6, 0.05, 0.34))
        G.box(w, (s * 0.78, -0.4, 0.17), (0.05, 0.8, 0.34))
    G.box(M(c, "soil_planter", (0.36, 0.27, 0.20)), (0, -0.4, 0.28), (1.5, 0.72, 0.04))
    for k in range(3):
        flowers(c, "veg%d" % k, (-0.5 + k * 0.5, -0.4, 0.3), 0.2, 0.28, ["white"] if k == 1 else ["yellow"], h=0.32, n_herb=16, n_fl=3)
    for k in range(4):
        G.seg_box(M(c, "bamboo_stake", (0.74, 0.64, 0.42)), (0.55 - k * 0.04, -0.25 - k * 0.1, 0.3), (0.55 - k * 0.04, -0.3 - k * 0.1, 1.0), 0.015, 0.015)
    G.box(M(c, "wood_name_tag", (0.82, 0.74, 0.58)), (-0.7, -0.75, 0.42), (0.08, 0.01, 0.12))


@reg("G")
def stepping_stones(c):
    G = c.G
    st = M(c, "stone_step", (0.58, 0.56, 0.52))
    rnd = c.rnd
    for k in range(5):
        x = rnd.uniform(-0.12, 0.12); y = -0.35 - k * 0.62
        vs = G.cyl(st, (x, y, 0.035), rnd.uniform(0.24, 0.3), 0.08, segs=9)
        for v in vs:
            d = Vector((v.co.x - x, v.co.y - y, 0))
            v.co.x += d.x * rnd.uniform(-0.18, 0.12); v.co.y += d.y * rnd.uniform(-0.18, 0.12)
            if v.co.z > 0.06:
                v.co.z += rnd.uniform(-0.01, 0.015)
    for k in range(4):
        flowers(c, "moss%d" % k, (rnd.uniform(-0.3, 0.3), -0.65 - k * 0.62, 0.0), 0.12, 0.08, ["white"], h=0.08, n_herb=5, n_fl=1)
    c.root["wx_ground"] = -0.5


@reg("S")
def stone_lantern(c):
    G = c.G
    st = M(c, "stone_lantern_granite", (0.60, 0.58, 0.54))
    G.cyl(st, (0, 0, 0.06), 0.24, 0.12, segs=6)
    G.cyl(st, (0, 0, 0.32), 0.09, 0.42, segs=8, r2=0.08)
    G.cyl(st, (0, 0, 0.57), 0.2, 0.08, segs=6, r2=0.16)
    G.box(st, (0, 0, 0.73), (0.24, 0.24, 0.24))
    G.box(c.ctx.m["dark"], (0, 0, 0.74), (0.26, 0.14, 0.14))
    G.box(c.ctx.m["dark"], (0, 0, 0.74), (0.14, 0.26, 0.14))
    G.cyl(st, (0, 0, 0.92), 0.3, 0.14, segs=6, r2=0.06)
    G.cyl(st, (0, 0, 1.02), 0.05, 0.08, segs=6, r2=0.0)
    flowers(c, "moss", (0.15, -0.12, 0.0), 0.2, 0.15, ["white"], h=0.1, n_herb=6, n_fl=1)


@reg("G")
def potted_bamboo(c):
    G = c.G
    pot_m = M(c, "ceramic_pot_bamboo", (0.30, 0.28, 0.26))
    G.lathe(pot_m, 0, -0.35, [(0, 0), (0.24, 0), (0.3, 0.5), (0.32, 0.52), (0.27, 0.52), (0, 0.48)], segs=12)
    bam = M(c, "bamboo_stalk_green", (0.52, 0.62, 0.34))
    paths = []
    rnd = c.rnd
    for k in range(6):
        a = k * 1.05; r = 0.1
        b = Vector((math.cos(a) * r, -0.35 + math.sin(a) * r, 0.48)); hh = rnd.uniform(1.4, 2.0)
        t = b + Vector((math.cos(a) * 0.15, math.sin(a) * 0.12, hh))
        G.tube(bam, [b, b.lerp(t, 0.5), t], [0.018, 0.016, 0.012], segs=5)
        for j in range(4):
            G.cyl(bam, tuple(b.lerp(t, 0.2 + j * 0.2)), 0.021, 0.02, segs=5)
        paths.append([b.lerp(t, 0.55), b.lerp(t, 0.8) + Vector((math.cos(a) * 0.15, math.sin(a) * 0.15, 0)), t + Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, -0.1))])
    FC.strands(c.root, c.name + "_leaves", Vector((0, -0.35, 1.2)), paths, 5, tex="flora_leaf_willow", card=0.22, per_m=14,
               tints=[(0.62, 0.80, 0.44), (0.52, 0.70, 0.38), (0.70, 0.86, 0.50)])
    c.anim = True


# ================================================================== ÇATI (R)
@reg("R")
def tank_b(c):
    KN.water_tank(c.G, c.p, 0, 0, 0, r=0.6, h=1.3, legs=0.9, stand=True)


@reg("R")
def tank_c(c):
    G, p = c.G, c.p
    t = M(c, "metal_tank_blue_box", (0.36, 0.50, 0.62), rough=0.5)
    G.box(p["concrete"], (0, 0, 0.07), (1.6, 1.0, 0.14))
    for x in (-0.6, 0.6):
        G.box(p["metal"], (x, 0, 0.24), (0.08, 0.9, 0.2))
    G.cyl(t, (0, 0, 0.75), 0.45, 1.5, segs=14, axis='X')
    for x in (-0.5, 0.0, 0.5):
        G.cyl(p["metal"], (x, 0, 0.75), 0.465, 0.05, segs=14, axis='X', cap=False)
    G.cyl(t, (0.2, 0, 1.22), 0.14, 0.08, segs=10)
    G.tube(p["metal"], [(0.75, 0, 0.6), (0.9, 0, 0.6), (0.9, 0, 0.1)], [0.035] * 3, segs=6)


@reg("R")
def antenna(c):
    G, p = c.G, c.p
    m = p["metal_lt"]
    G.box(p["concrete"], (0, 0, 0.1), (0.5, 0.5, 0.2))
    G.cyl(m, (0, 0, 1.6), 0.025, 2.8, segs=6)
    for z, w in ((2.6, 1.4), (2.95, 1.1)):
        G.seg_box(m, (-w / 2, 0, z), (w / 2, 0, z), 0.02, 0.02)
        for k in range(7):
            x = -w / 2 + 0.05 + k * (w - 0.1) / 6
            G.seg_box(m, (x, -0.28, z), (x, 0.28, z), 0.01, 0.01)
    for a in (0.5, 2.6, 4.7):
        G.seg_box(m, (0, 0, 2.0), (math.cos(a) * 1.4, math.sin(a) * 1.4, 0.02), 0.006, 0.006)
    G.tube(M(c, "cable_antenna", (0.12, 0.12, 0.12)), [(0.03, 0, 2.5), (0.05, 0.0, 0.3), (0.3, -0.3, 0.02), (0.8, -0.6, 0.02)], [0.008] * 4, segs=4)


@reg("R")
def roof_garden(c):
    G, p = c.G, c.p
    w = M(c, "wood_planter_old", (0.50, 0.38, 0.26))
    G.box(w, (0, 0, 0.2), (1.8, 0.45, 0.4))
    G.box(M(c, "soil_planter", (0.36, 0.27, 0.20)), (0, 0, 0.405), (1.7, 0.38, 0.02))
    flowers(c, "fl0", (-0.5, 0, 0.41), 0.35, 0.16, ["red", "yellow"], h=0.35, n_herb=14, n_fl=10)
    plant(c, "sh0", (0.45, 0, 0.41), 0.55, "pot_shrub", 5)
    tc = M(c, "terracotta_pot", (0.70, 0.40, 0.26))
    for k, x in enumerate((-0.7, 0.0, 0.7)):
        pot(c, tc, x, -0.55, 0, 0.13, 0.16)
        if k != 1:
            flowers(c, "pf%d" % k, (x, -0.55, 0.14), 0.11, 0.11, ["purple" if k else "white"], h=0.25, n_herb=8, n_fl=6)
    can = M(c, "metal_watering_can", (0.52, 0.60, 0.56))
    G.cyl(can, (1.1, -0.4, 0.13), 0.1, 0.26, segs=10)
    G.seg_box(can, (1.18, -0.4, 0.1), (1.42, -0.4, 0.3), 0.02, 0.02)


@reg("R")
def futon_rail(c):
    G, p = c.G, c.p
    for x in (-1.0, 0.0, 1.0):
        G.box(p["metal"], (x, 0, 0.5), (0.05, 0.05, 1.0))
    G.cyl(p["metal"], (0, 0, 1.0), 0.03, 2.1, segs=8, axis='X')
    G.cyl(p["metal"], (0, 0, 0.5), 0.02, 2.1, segs=6, axis='X')
    e = BK.pivot(c.root, c.name + "_futon", (0, 0, 1.03))
    fm = M(c, "cloth_futon_floral", (0.78, 0.52, 0.48)); fm2 = M(c, "cloth_futon_white", (0.90, 0.88, 0.82))
    bm = bmesh.new()
    nu, nv = 6, 10
    W, L = 1.4, 2.0
    vs = []
    for j in range(nv + 1):
        s = (j / nv - 0.5) * L
        if abs(s) < 0.12:
            y = s; z = 0.06 * math.cos(s / 0.12 * math.pi / 2)
        else:
            y = 0.12 * (1 if s > 0 else -1) + 0.04 * (s - 0.12 * (1 if s > 0 else -1)); z = -(abs(s) - 0.12)
        vs.append([bm.verts.new((-W / 2 + W * i / nu, y, z)) for i in range(nu + 1)])
    for j in range(nv):
        for i in range(nu):
            f = bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
            f.material_index = 0 if j < nv // 2 else 1
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.07)
    o = K.mesh_obj(e, c.name + "_futon_mesh", bm, fm)
    o.data.materials.append(fm2)
    P.swing(e, ax=0.03, ay=0.015, phase=0.3)
    c.anim = True


# ================================================================== SOKAK (S)
@reg("S")
def bench(c):
    G, p = c.G, c.p
    w = M(c, "wood_bench_slat", (0.58, 0.42, 0.26)); st = p["stone"]
    for x in (-0.7, 0.7):
        G.box(st, (x, 0, 0.2), (0.14, 0.42, 0.4))
    for k in range(4):
        G.box(w, (0, -0.15 + k * 0.1, 0.43), (1.8, 0.085, 0.05))
    G.box(w, (0, 0.2, 0.72), (1.8, 0.04, 0.22))
    for x in (-0.7, 0.7):
        G.box(p["wood_dk"], (x, 0.2, 0.58), (0.06, 0.05, 0.32))


@reg("S")
def signpost(c):
    G, p = c.G, c.p
    G.box(p["wood_dk"], (0, 0, 1.2), (0.12, 0.12, 2.4))
    G.box(p["concrete"], (0, 0, 0.08), (0.3, 0.3, 0.16))
    bd = M(c, "wood_signboard", (0.82, 0.72, 0.54))
    G.flush()
    for k, (z, txt, d) in enumerate(((2.05, "火影岩", 1), (1.65, "一楽", -1))):
        x0 = 0.08 * d
        G.box(bd, (x0 + d * 0.42, 0, z), (0.84, 0.05, 0.24))
        G.yprism(bd, [(x0 + d * 0.84, z - 0.12), (x0 + d * 0.98, z), (x0 + d * 0.84, z + 0.12)], -0.025, 0.025)
        G.flush()
        KN.text(c.root, "%s_t%d" % (c.name, k), txt, (x0 + d * 0.45, -0.026, z), 0.15, c.ctx.m["ink"])
    G.yprism(p["wood_dk"], [(-0.12, 2.4), (0.12, 2.4), (0, 2.5)], -0.1, 0.1)


@reg("S")
def vending_machine(c):
    G, p = c.G, c.p
    body = M(c, "metal_vend_red", (0.72, 0.16, 0.14), rough=0.45)
    G.box(body, (0, 0, 0.92), (0.95, 0.7, 1.84))
    G.box(p["glass"], (0, -0.355, 1.3), (0.8, 0.01, 0.7))
    cans = [M(c, "metal_can_blue", (0.24, 0.40, 0.70)), M(c, "metal_can_green", (0.30, 0.60, 0.36)),
            M(c, "metal_can_yellow", (0.90, 0.76, 0.24)), M(c, "metal_can_white", (0.90, 0.90, 0.88))]
    for r in range(3):
        G.box(M(c, "metal_shelf_vend", (0.80, 0.80, 0.78)), (0, -0.32, 1.02 + r * 0.22), (0.78, 0.06, 0.015))
        for k in range(8):
            G.cyl(cans[(k + r) % 4], (-0.34 + k * 0.097, -0.32, 1.09 + r * 0.22), 0.03, 0.12, segs=6)
            G.box(c.ctx.m["dark"], (-0.34 + k * 0.097, -0.358, 0.99 + r * 0.22), (0.04, 0.006, 0.02))
    G.box(c.ctx.m["dark"], (0, -0.355, 0.28), (0.6, 0.02, 0.2))
    G.box(p["metal_lt"], (0.3, -0.355, 0.75), (0.1, 0.02, 0.22))
    glow = M(c, "vend_glow_panel", (0.95, 0.95, 0.85), emit=(1.0, 0.95, 0.8))
    G.box(glow, (0, -0.355, 1.74), (0.85, 0.01, 0.12))
    G.box(p["concrete"], (0, 0, 0.03), (1.05, 0.8, 0.06))
    G.box(M(c, "metal_bin_green", (0.30, 0.46, 0.34)), (0.65, -0.1, 0.35), (0.3, 0.3, 0.7))


@reg("S")
def bike_rack(c):
    G, p = c.G, c.p
    m = M(c, "metal_rack_galv", (0.62, 0.64, 0.62))
    for k in range(5):
        x = -1.0 + k * 0.5
        pts = [(x, -0.25, 0.0), (x, -0.25, 0.6)] + [(x, -0.25 + 0.25 - 0.25 * math.cos(a), 0.6 + 0.2 * math.sin(a)) for a in
                                                     [i * math.pi / 6 for i in range(1, 6)]] + [(x, 0.25, 0.6), (x, 0.25, 0.0)]
        G.tube(m, pts, [0.022] * len(pts), segs=6)
    G.box(p["concrete"], (0, 0, 0.02), (2.4, 0.7, 0.04))


@reg("S")
def notice_board(c):
    G, p = c.G, c.p
    for x in (-0.75, 0.75):
        G.box(p["wood_dk"], (x, 0, 0.9), (0.1, 0.1, 1.8))
    G.box(M(c, "wood_cork_board", (0.62, 0.48, 0.32)), (0, 0, 1.25), (1.4, 0.05, 0.9))
    G.yprism(p["wood_dk"], [(-0.9, 1.72), (0.9, 1.72), (0.8, 1.84), (-0.8, 1.84)], -0.15, 0.15)
    pap = [M(c, "paper_notice_white", (0.94, 0.92, 0.86)), M(c, "paper_notice_yellow", (0.92, 0.84, 0.58)),
           M(c, "paper_notice_pink", (0.92, 0.74, 0.72))]
    rnd = c.rnd
    for k, (x, z, w, h) in enumerate(((-0.45, 1.6, 0.3, 0.4), (-0.05, 1.62, 0.28, 0.3), (0.38, 1.6, 0.36, 0.25),
                                      (0.25, 1.25, 0.3, 0.42), (-0.35, 1.08, 0.4, 0.3))):
        e = BK.pivot(c.root, "%s_pp%d" % (c.name, k), (x, -0.03, z))
        A.cloth(e, "%s_paper%d" % (c.name, k), w, h, 2, 3, [pap[k % 3]], origin=(0, 0, 0), thick=0.003)
        G.box(M(c, "metal_pin_red", (0.80, 0.18, 0.14)), (x, -0.035, z - 0.02), (0.02, 0.01, 0.02))
        e.rotation_euler = (0, rnd.uniform(-0.05, 0.05), 0)
        P.swing(e, ax=0.06, phase=k * 0.8, harm=2)
    c.anim = True


@reg("S")
def fire_buckets(c):
    G, p = c.G, c.p
    G.box(p["wood_dk"], (0, 0, 0.25), (0.8, 0.45, 0.04))
    for x in (-0.35, 0.35):
        G.box(p["wood_dk"], (x, 0, 0.12), (0.05, 0.4, 0.24))
    red = M(c, "metal_fire_bucket_red", (0.76, 0.16, 0.12), rough=0.5)
    pos = [(-0.22, 0.27), (0.0, 0.27), (0.22, 0.27), (-0.11, 0.52), (0.11, 0.52), (0.0, 0.77)]
    for (x, z) in pos:
        G.lathe(red, x, 0, [(0, 0.0), (0.08, 0.0), (0.11, 0.25), (0.0, 0.25)], segs=10, cz=z)
    G.box(bd := M(c, "wood_signboard", (0.82, 0.72, 0.54)), (0, 0.18, 1.0), (0.3, 0.03, 0.4))
    G.flush()
    KN.text(c.root, c.name + "_t", "防火", (0, 0.16, 1.0), 0.13, M(c, "ink_fire_red", (0.70, 0.10, 0.08)), vertical=True)


@reg("S")
def manhole(c):
    G = c.G
    m = M(c, "metal_manhole_iron", (0.30, 0.30, 0.30), rough=0.6)
    G.cyl(m, (0, 0, 0.01), 0.36, 0.02, segs=24)
    G.cyl(M(c, "concrete_manhole_ring", (0.62, 0.60, 0.56)), (0, 0, 0.005), 0.45, 0.01, segs=24)
    for r in (0.12, 0.24, 0.33):
        G.lathe(m, 0, 0, [(r - 0.012, 0.02), (r + 0.012, 0.02), (r + 0.012, 0.03), (r - 0.012, 0.03)], segs=24)
    for k in range(8):
        a = k * math.pi / 4
        G.seg_box(m, (math.cos(a) * 0.12, math.sin(a) * 0.12, 0.025), (math.cos(a) * 0.33, math.sin(a) * 0.33, 0.025), 0.02, 0.01)
    c.root["wx_ground"] = -1.0


@reg("S")
def drain_grate(c):
    G = c.G
    m = M(c, "metal_grate_iron", (0.32, 0.32, 0.32), rough=0.6)
    G.box(M(c, "concrete_gutter", (0.62, 0.60, 0.56)), (0, 0, 0.01), (1.2, 0.42, 0.02))
    G.box(c.ctx.m["dark"], (0, 0, 0.012), (1.0, 0.3, 0.02))
    for k in range(13):
        G.box(m, (-0.48 + k * 0.08, 0, 0.025), (0.025, 0.3, 0.02))
    for y in (-0.15, 0.15):
        G.box(m, (0, y, 0.025), (1.0, 0.03, 0.022))
    flowers(c, "weed", (0.58, 0.18, 0.0), 0.08, 0.06, ["yellow"], h=0.12, n_herb=5, n_fl=2)
    c.root["wx_ground"] = -1.0


@reg("S")
def puddle(c):
    rnd = c.rnd
    bm = bmesh.new()
    n = 24
    cen = bm.verts.new((0, 0, 0.004))
    ring = []
    for k in range(n):
        a = k * 2 * math.pi / n
        r = 0.9 + 0.35 * math.sin(a * 2 + 0.6) + rnd.uniform(-0.1, 0.1)
        ring.append(bm.verts.new((math.cos(a) * r * 1.3, math.sin(a) * r, 0.004)))
    for k in range(n):
        bm.faces.new([cen, ring[k], ring[(k + 1) % n]])
    o = K.mesh_obj(c.root, c.name + "_water", bm, M(c, "water_puddle", (0.30, 0.36, 0.40), rough=0.05))
    bm = bmesh.new()
    inner = []; outer = []
    for k in range(n):
        a = k * 2 * math.pi / n
        r = 0.9 + 0.35 * math.sin(a * 2 + 0.6)
        inner.append(bm.verts.new((math.cos(a) * r * 1.3, math.sin(a) * r, 0.003)))
        outer.append(bm.verts.new((math.cos(a) * (r + 0.25) * 1.3, math.sin(a) * (r + 0.25), 0.002)))
    for k in range(n):
        bm.faces.new([inner[k], outer[k], outer[(k + 1) % n], inner[(k + 1) % n]])
    K.mesh_obj(c.root, c.name + "_mud", bm, M(c, "mud_wet_rim", (0.42, 0.34, 0.26)))
    c.root["wx_ground"] = -1.0


# ================================================================== kurulum
def build(name):
    c = mk(name)
    REG[name](c)
    for g in c.subs:
        g.flush()
    c.G.flush()
    # orijin = eşyanın dibi: en alt nokta z=0 olacak şekilde tüm parçaları kaydır (asılı eşyalar dahil)
    zmin = min((o.matrix_world @ Vector(v)).z for o in c.root.children_recursive if o.type == 'MESH' for v in o.bound_box)
    if abs(zmin) > 1e-4:
        for o in c.root.children:
            o.location.z -= zmin
        bpy.context.view_layer.update()
    if KIND[name] == "W" and "wx_ground" not in c.root:
        c.root["wx_ground"] = -1.5
    KN.finish(c.ctx, anim=c.anim)
    print("LIFE_OK", c.name, KIND[name])


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
names = list(REG) if (not argv or argv[0] == "all") else argv
for n in names:
    try:
        build(n)
    except Exception as ex:
        import traceback; traceback.print_exc()
        print("LIFE_FAIL", n, ex)
