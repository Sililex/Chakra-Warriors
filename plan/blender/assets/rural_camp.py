"""Kırsal kit: CAMP (yol kenarı kamp) — kit.csv: kotlar 0 / 0,45 / 2,0; "Çadırlar arkada çift, ön ateş alanı r4 boş. Üstte küçük
erzak sekisi, altta kuru çakıl." Model: "3,4x4,2x2,6 eğik bez çatı, arka çapraz gergi, üç yamalı dokuma."
Kot noktaları (kirsal_nokta, yerel çerçeve): L0 (5,1, -5,0, 0) çakıl; L1 (0, 0, 0,45) kamp sekisi; L2 (-6,0, 5,0, 2,0) erzak sekisi.
Düzen: L0 çakıldan 3 rıhtlı (0,15) taş basamak sekiye; seki üstünde ateş (çevresi r4 boş, yalnız üç oturma kütüğü r2,3'te),
arkada iki A çatılı çadır (önleri ateşe bakar, arkada çapraz gergi + gergi ipleri), solda 10 rıhtlı (0,155) taş merdivenle
erzak sekisi (sandık, su küpü, kuruyan bez, korkuluk 1,05). Ateş: yalnız kor + yanık odun + kül + taş halka (alev / duman kartı yok).
Hareket: çadır bezleri rüzgârla şişer, kapı perdeleri dalgalanır, ateş üstündeki sacayağında asılı kazan sallanır, kuruyan bez dalgalanır.
Varyant: orman (temel) / kaya (taş rüzgâr siperi, bez eteği taşlarla bastırılmış) / kar (kar kalıbı siper, kar yığınları).
Çalıştır: blender -b --python rural_camp.py -- [orman|kaya|kar]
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

V = RK.variant('orman')
NAME = RK.asset_name("camp", V, 'orman')
K.reset()
root = K.root(NAME)
P = RK.pal(V)
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

Z1, Z2 = 0.45, 2.0
# ---------------------------------------------------------------- seki (L1) + erzak sekisi (L2) + çakıl (L0)
TX0, TX1, TY0, TY1 = -8.4, 4.6, -5.6, 8.6
LX0, LX1, LY0, LY1 = -8.4, -4.4, 2.8, 8.6
RK.block(root, "terr_a", TX0, TX1, TY0, LY0, 0.0, Z1, P['soil'])
RK.block(root, "terr_b", LX1, TX1, LY0, TY1, 0.0, Z1, P['soil'])
RK.block(root, "ledge", LX0, LX1, LY0, LY1, 0.0, Z2, P['soil'])
m_face, m_face2 = P['stone'], P['stone_dk']
RK.stone_face(root, "sf_front", (TX0, TY0), (TX1, TY0), 0.0, Z1, m_face, m_face2, out=(0, -1), seed=1, bh=0.45)
RK.stone_face(root, "sf_right_a", (TX1, TY0), (TX1, -5.05), 0.0, Z1, m_face, m_face2, out=(1, 0), seed=2, bh=0.45)
RK.stone_face(root, "sf_right_b", (TX1, -2.55), (TX1, TY1), 0.0, Z1, m_face, m_face2, out=(1, 0), seed=3, bh=0.45)
RK.stone_face(root, "sf_back", (LX1, TY1), (TX1, TY1), 0.0, Z1, m_face, m_face2, out=(0, 1), seed=4, bh=0.45)
RK.stone_face(root, "sf_left", (TX0, TY0), (TX0, LY0), 0.0, Z1, m_face, m_face2, out=(-1, 0), seed=5, bh=0.45)
for nm, a, b, o, sd in (("lf_front", (LX0, LY0), (LX1, LY0), (0, -1), 6), ("lf_right", (LX1, LY0), (LX1, LY1), (1, 0), 7)):
    RK.stone_face(root, nm, a, b, Z1, Z2, m_face, m_face2, out=o, seed=sd, bw=0.9, bh=0.52)
for nm, a, b, o, sd in (("lf_left", (LX0, LY0), (LX0, LY1), (-1, 0), 8), ("lf_back", (LX0, LY1), (LX1, LY1), (0, 1), 9)):
    RK.stone_face(root, nm, a, b, 0.0, Z2, m_face, m_face2, out=o, seed=sd, bw=1.0, bh=0.5)
# çakıl düzlüğü (L0)
RK.block(root, "gravel", TX1, 9.4, -7.8, -0.8, 0.0, 0.04, P['gravel'])
rnd = random.Random(7)
for i in range(16):
    RK.rock(root, "peb%d" % i, (rnd.uniform(TX1 + 0.6, 9.1), rnd.uniform(-7.5, -1.1), 0.04), rnd.uniform(0.08, 0.2), P['stone_dk'], seed=i, col=False)
# L0 -> L1: 3 rıht, -X yönünde (yaw 90)
RK.stairs(root, "st_in", (TX1 + 3 * 0.15 / 0.15 * 0.34, -3.8), 90, 2.4, 0.0, Z1, P, kind='stone', rails=(False, False))
# L1 -> L2: 10 rıht, +Y yönünde
st2 = RK.stairs(root, "st_up", (-6.4, LY0 - 10 * 0.34), 0, 1.4, Z1, Z2, P, kind='stone', fill=0.0)
# erzak sekisi korkulukları (merdiven ağzı açık)
RK.rail(root, "lr_f1", [(LX0 + 0.08, LY0 + 0.08, Z2), (-7.15, LY0 + 0.08, Z2)], P)
RK.rail(root, "lr_f2", [(-5.65, LY0 + 0.08, Z2), (LX1 - 0.08, LY0 + 0.08, Z2), (LX1 - 0.08, LY1 - 0.08, Z2), (LX0 + 0.08, LY1 - 0.08, Z2),
                        (LX0 + 0.08, LY0 + 0.08, Z2)], P)

# ---------------------------------------------------------------- ateş: taş halka, kül, yanık odun, kor (alev yok)
F = Vector((-0.5, -1.4, Z1))
K.cyl(root, "ash", (F.x, F.y, Z1 + 0.015), 0.62, 0.03, P['ash'], segs=16)
for i in range(9):
    a = 2 * math.pi * i / 9
    RK.rock(root, "ring%d" % i, (F.x + 0.78 * math.cos(a), F.y + 0.78 * math.sin(a), Z1), 0.2, P['stone_dk'], seed=20 + i, flat=0.7)
for i in range(4):
    a = 2 * math.pi * i / 4 + 0.4
    p0 = F + Vector((0.55 * math.cos(a), 0.55 * math.sin(a), 0.06)); p1 = F + Vector((0.08 * math.cos(a), 0.08 * math.sin(a), 0.2))
    RK.log(root, "brand%d" % i, p0, p1, 0.055, P['char'], col=False, segs=6)
    q = F + Vector((0.18 * math.cos(a + 0.4), 0.18 * math.sin(a + 0.4), 0.06))
    RK.rock(root, "ember%d" % i, tuple(q), 0.09, P['ember'], seed=40 + i, flat=0.5, col=False)
RK.rock(root, "ember_c", (F.x, F.y, Z1 + 0.04), 0.16, P['ember'], seed=44, flat=0.45, col=False)
RK.colonly_box(root, "fire_c", (F.x, F.y, Z1 + 0.12), (1.9, 1.9, 0.24))
# sacayağı + asılı kazan (sallanır)
top = F + Vector((0, 0, 1.75))
for i in range(3):
    a = 2 * math.pi * i / 3 + 0.3
    PH.pipe(root, "tripod%d" % i, F + Vector((1.05 * math.cos(a), 1.05 * math.sin(a), 0.0)), top + Vector((0, 0, 0.12)), 0.035, P['wood_dk'], segs=6)
K.cyl(root, "tripod_tie", tuple(top + Vector((0, 0, 0.05))), 0.07, 0.12, P['rope'], segs=8)
chain = PH.pipe(root, "pot_chain", top, top - Vector((0, 0, 0.75)), 0.012, P['iron'], segs=4)
pot = A.lathe(root, "pot", [(0.16, 0.0), (0.24, 0.06), (0.26, 0.2), (0.24, 0.3), (0.25, 0.32)], P['iron'], segs=12,
              center=(top.x, top.y, top.z - 1.12))
bail = PH.pipe(root, "pot_bail", top - Vector((0.25, 0, 0.8)), top - Vector((-0.25, 0, 0.8)), 0.01, P['iron'], segs=4)
an.sway("pot", top, [chain, pot, bail], amp=(3.0, 2.5), k=(1, 1), phase=(0.0, 1.2), length=0.6)

# ---------------------------------------------------------------- oturma kütükleri (r 2,3; ateşe dönük)
for i, ang in enumerate((210, 330, 92)):
    a = math.radians(ang)
    c = F + Vector((2.3 * math.cos(a), 2.3 * math.sin(a), 0))
    t = Vector((-math.sin(a), math.cos(a), 0)) * 0.85
    RK.log(root, "seat%d" % i, c - t + Vector((0, 0, 0.21)), c + t + Vector((0, 0, 0.21)), 0.21, P['wood'], col=True, end_m=P['wood_lt'])
    for s in (-1, 1):   # takoz (yuvarlanmasın)
        K.box(root, "chock%d_%d" % (i, s), tuple(c + t * 0.7 * s + Vector((0, 0, 0.05)) + Vector((math.cos(a), math.sin(a), 0)) * 0.22), (0.12, 0.12, 0.1), P['wood_dk'],
              rot=(0, 0, a))

# ---------------------------------------------------------------- çadırlar (A çatı, 3,4 x 4,2 x 2,6; ön -Y ateşe bakar)
W, D, H, EAVE = 3.4, 4.2, 2.6, 0.18
NU, NV = 12, 8
patches = [(0.12, 0.26, 0.25, 0.42, 1), (0.66, 0.80, 0.55, 0.72, 2), (0.30, 0.40, 0.72, 0.90, 1)]   # üç yamalı dokuma


def tent(tag, cx_, cy_, seed):
    y0, y1 = cy_ - D / 2, cy_ + D / 2
    bm = bmesh.new()
    vs = [[None] * (NU + 1) for _ in range(NV + 1)]
    for j in range(NV + 1):
        for i in range(NU + 1):
            u = i / NU; v = j / NV
            x = cx_ - W / 2 + W * u
            z = Z1 + EAVE + (H - EAVE) * (1 - abs(2 * u - 1))
            sag = 0.05 * math.sin(math.pi * (2 * u if u < 0.5 else 2 * u - 1)) * (1.0 if 0 < j < NV else 0.4)
            vs[j][i] = bm.verts.new((x + (sag if u < 0.5 else -sag) * 0.6, y0 + D * v, z - sag))
    for j in range(NV):
        for i in range(NU):
            f = bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
            uu, vv = (i + 0.5) / NU, (j + 0.5) / NV
            f.material_index = next((mi for a, b, c_, d_, mi in patches if a <= uu <= b and c_ <= vv <= d_), 0)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.012)
    canvas = K.mesh_obj(root, "tent%s_canvas" % tag, bm, P['cloth_a'])
    canvas.data.materials.append(P['cloth_c'])
    canvas.data.materials.append(P['cloth_b'])
    # arka üçgen bez (direklere bağlı, sabit)
    PH.front_prism(root, "tent%s_back" % tag, [(cx_ - W / 2, Z1 + EAVE), (cx_ + W / 2, Z1 + EAVE), (cx_, Z1 + H)], y1 - 0.01, y1 + 0.01, P['cloth_a'])
    # çarpışma: iki eğik yan + arka (ön açık, içine girilebilir)
    ang = math.atan2(H - EAVE, W / 2); L = math.hypot(W / 2, H - EAVE)
    for s in (-1, 1):
        RK.colonly_box(root, "tent%s_c%d" % (tag, s), (cx_ + s * W / 4, cy_, Z1 + (EAVE + H) / 2), (L, D, 0.06), rot=(0, s * ang, 0))
    RK.colonly_box(root, "tent%s_cb" % tag, (cx_, y1, Z1 + H / 2), (W * 0.9, 0.06, H))
    # direkler: ön dikme + mahya + arkada çapraz gergi (iki çapraz direk) + gergi ipleri / kazıklar
    K.box(root, "tent%s_pole_f" % tag, (cx_, y0 - 0.02, Z1 + H / 2), (0.08, 0.08, H + 0.1), P['wood_dk'], col=True)
    PH.beam(root, "tent%s_ridge" % tag, (cx_, y0 - 0.1, Z1 + H + 0.02), (cx_, y1 + 0.1, Z1 + H + 0.02), 0.07, 0.07, P['wood_dk'])
    for s in (-1, 1):
        PH.pipe(root, "tent%s_x%d" % (tag, s), (cx_ + s * (W / 2 - 0.1), y1 + 0.12, Z1), (cx_ - s * 0.35, y1 + 0.12, Z1 + H + 0.25), 0.04, P['wood_dk'], segs=6)
    K.cyl(root, "tent%s_xtie" % tag, (cx_, y1 + 0.12, Z1 + H - 0.05), 0.06, 0.12, P['rope'], segs=6)
    stakes = [(cx_ - W / 2 - 0.6, y0 + 0.4), (cx_ + W / 2 + 0.6, y0 + 0.4), (cx_ - W / 2 - 0.6, y1 - 0.4), (cx_ + W / 2 + 0.6, y1 - 0.4)]
    for k, (sx, sy) in enumerate(stakes):
        K.box(root, "tent%s_stk%d" % (tag, k), (sx, sy, Z1 + 0.12), (0.05, 0.05, 0.3), P['wood_dk'], rot=(0.3 if sy > cy_ else -0.3, 0, 0))
        ex = cx_ - W / 2 + 0.2 if sx < cx_ else cx_ + W / 2 - 0.2
        ez = Z1 + EAVE + (H - EAVE) * (0.2 / (W / 2)) + 0.05
        A.sag_rope(root, "tent%s_guy%d" % (tag, k), (ex, sy, ez), (sx, sy, Z1 + 0.22), 0.02, 0.01, P['rope'], n=4, segs=4)
    # bez kenarı kazıkları (etek)
    for k in range(5):
        for s in (-1, 1):
            K.box(root, "tent%s_peg%d_%d" % (tag, k, s), (cx_ + s * (W / 2 + 0.05), y0 + 0.3 + (D - 0.6) * k / 4, Z1 + 0.08), (0.04, 0.04, 0.16), P['wood_dk'])
    # kapı: toplanmış ön bez rulosu + ortada asılı perde (dalgalanır)
    PH.pipe(root, "tent%s_roll" % tag, (cx_ - W / 2 + 0.3, y0 - 0.05, Z1 + 0.5), (cx_ - 0.25, y0 - 0.05, Z1 + H - 0.4), 0.09, P['cloth_a'], segs=8)
    PH.beam(root, "tent%s_bar" % tag, (cx_ - 0.75, y0 + 0.04, Z1 + 1.95), (cx_ + 0.75, y0 + 0.04, Z1 + 1.95), 0.04, 0.04, P['wood_dk'])
    cur = A.cloth(root, "tent%s_cur" % tag, 1.3, 1.55, 6, 6, [P['cloth_b']], origin=(cx_, y0 + 0.07, Z1 + 1.92), thick=0.008)
    an.sheet("cur%s" % tag, cur, (cx_ - 0.65, y0 + 0.07, Z1 + 1.92), (cx_ + 0.65, y0 + 0.07, Z1 + 1.92), 1.55, cols=3, nseg=3, amp=6.0, k=1, lag=0.6)
    # bez şişmesi: her eğimde iki kemik
    def edge(p, cx_=cx_, y0=y0):
        u = (p.x - (cx_ - W / 2)) / W; v = (p.y - y0) / D
        su = abs(2 * u - 1)
        return max(0.0, math.sin(math.pi * max(0.0, min(1.0, v)))) * max(0.0, math.sin(math.pi * max(0.0, min(1.0, su))))
    cents = []
    for s in (-1, 1):
        for vv in (0.33, 0.7):
            cents.append((Vector((cx_ + s * W / 4, y0 + D * vv, Z1 + (EAVE + H) / 2)), Vector((s * (H - EAVE), 0, W / 2))))
    RK.billow(an, "bil%s_l" % tag, canvas, [c for c, n in cents[:2]], cents[0][1], 1.2, amp=0.07, phase=seed * 1.3, edge_fn=edge)
    RK.billow(an, "bil%s_r" % tag, canvas, [c for c, n in cents[2:]], cents[2][1], 1.2, amp=0.07, phase=seed * 1.3 + 2.1, edge_fn=edge)
    return canvas


TENTS = [(-2.0, 5.6), (2.0, 5.6)]
# iki ayrı billow çağrısı aynı nesneye ağırlık ekler; tek nesneye tek bağ olsun diye çadırı iki yarıya bölmek yerine
# kemikleri tek billow'da topla
_orig_billow = RK.billow


def billow_once(an_, name, obj, centers, normal, radius, amp=0.06, k=1, phase=0.0, edge_fn=None):
    reg = billow_once.reg.setdefault(obj.name, [])
    reg.append((name, centers, normal, phase))
    if len(reg) < 2:
        return
    fx = RK.fixed_bone(an_)
    bones = []
    for nm, cs, nrm, ph0 in reg:
        nrm = Vector(nrm).normalized()
        for i, c in enumerate(cs):
            bn = "%s_%d" % (nm, i)
            an_.bone(bn, Vector(c), Vector(c) + nrm * 0.3, roll=(0, 0, 1))
            bones.append((bn, Vector(c), ph0 + i * 1.7))

    def fn(p):
        e = edge_fn(p) if edge_fn else 1.0
        ws = {}; tot = 0.0
        for bn, c, _ in bones:
            w = e * math.exp(-((p - c).length / radius) ** 2)
            ws[bn] = w; tot += w
        if tot > 1.0:
            for b_ in ws:
                ws[b_] /= tot
            tot = 1.0
        ws[fx] = 1.0 - tot
        return ws
    an_.weights(obj, fn)

    def pose(f, ph, out):
        for bn, c, ph0 in bones:
            out[bn] = {'loc': (0.0, amp * (0.6 * math.sin(k * ph + ph0) + 0.4 * math.sin(2 * k * ph + ph0 * 0.5)), 0.0)}
    an_.pose(pose)


billow_once.reg = {}
RK.billow = billow_once
for k, (tx, ty) in enumerate(TENTS):
    tent(str(k), tx, ty, k + 1)
RK.billow = _orig_billow
# çadır içi: hasır serili yatak rulosu
for k, (tx, ty) in enumerate(TENTS):
    for s in (-1, 1):
        K.box(root, "mat%d_%d" % (k, s), (tx + s * 0.7, ty + 0.3, Z1 + 0.03), (0.8, 2.0, 0.05), P['thatch'])
        K.cyl(root, "bedroll%d_%d" % (k, s), (tx + s * 0.7, ty + 1.15, Z1 + 0.14), 0.12, 0.75, P['cloth_b'] if s > 0 else P['cloth_c'], segs=8, axis='X')

# ---------------------------------------------------------------- odun yığını (r4 dışında)
for i in range(3):
    for j in range(3 - i):
        x = -4.9 + (j + i * 0.5) * 0.26
        RK.log(root, "wood%d_%d" % (i, j), (x, -3.6, Z1 + 0.12 + i * 0.22), (x, -2.6, Z1 + 0.12 + i * 0.22), 0.11, P['wood'], col=False, segs=6, end_m=P['wood_lt'])
RK.colonly_box(root, "woodpile_c", (-4.65, -3.1, Z1 + 0.35), (0.85, 1.05, 0.7))

# ---------------------------------------------------------------- erzak sekisi (L2): sandıklar, su küpleri, kuruyan bez
RK.import_prop(root, NAME, "f_trunk", (-7.5, 7.7, Z2), rot_z=0.0)
RK.import_prop(root, NAME, "f_trunk", (-7.6, 6.3, Z2), rot_z=math.radians(90))
RK.import_prop(root, NAME, "f_crock", (-5.0, 7.9, Z2))
RK.import_prop(root, NAME, "f_crock", (-5.5, 8.0, Z2))
for s in (-1, 1):
    K.box(root, "dry_post%d" % s, (-6.4 + s * 1.3, 5.2, Z2 + 0.95), (0.08, 0.08, 1.9), P['wood_dk'], col=True)
PH.beam(root, "dry_bar", (-7.75, 5.2, Z2 + 1.85), (-5.05, 5.2, Z2 + 1.85), 0.05, 0.05, P['wood_dk'])
for i, (x, mm) in enumerate(((-7.0, P['cloth_a']), (-5.9, P['cloth_b']))):
    c = A.cloth(root, "dry%d" % i, 0.8, 0.9, 4, 4, [mm], origin=(x, 5.2, Z2 + 1.82), thick=0.006)
    an.sheet("dry%d" % i, c, (x - 0.4, 5.2, Z2 + 1.82), (x + 0.4, 5.2, Z2 + 1.82), 0.9, cols=2, nseg=3, amp=9.0, k=1, lag=0.7, col_lag=0.4 + i)

# ---------------------------------------------------------------- iklim siluet / malzeme farkı
if V == 'kaya':
    # taş rüzgâr siperi (çadırların arkasında, kuru taş örgü) + bez etekleri taşlarla bastırılmış
    for i in range(14):
        x = -3.9 + i * 0.6
        RK.rock(root, "wind%d" % i, (x, TY1 - 0.45, Z1), 0.42, P['stone'] if i % 3 else P['stone_dk'], seed=60 + i, flat=0.9)
        RK.rock(root, "windt%d" % i, (x + 0.3, TY1 - 0.45, Z1 + 0.5), 0.33, P['stone_dk'] if i % 2 else P['stone'], seed=80 + i, flat=0.9)
    for k, (tx, ty) in enumerate(TENTS):
        for j in range(5):
            for s in (-1, 1):
                RK.rock(root, "skirt%d_%d_%d" % (k, j, s), (tx + s * (W / 2 + 0.12), ty - D / 2 + 0.35 + (D - 0.7) * j / 4, Z1), 0.16, P['stone_dk'], seed=100 + j * 3 + k + s, col=False)
    for i in range(5):
        RK.rock(root, "boulder%d" % i, (6.5 + i * 0.6, 0.5 + (i % 2) * 0.8, 0.0), 0.5 + 0.1 * i, P['stone'], seed=120 + i, flat=0.7)
elif V == 'kar':
    m_sn = P['snow']
    # seki kenarlarında ve sekinin üstünde kar yığınları (yürüyüş yolu açık)
    rnd2 = random.Random(3)
    for i in range(12):
        x = rnd2.uniform(TX0 + 0.5, TX1 - 0.5); y = rnd2.choice((TY0 + 0.4, TY1 - 0.4))
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.7)
        for v_ in bm.verts:
            v_.co.z = max(v_.co.z, -0.05) * 0.45
        bmesh.ops.translate(bm, vec=(x, y, Z1), verts=bm.verts)
        K.mesh_obj(root, "drift%d" % i, bm, m_sn)
    K.box(root, "ledge_snow", ((LX0 + LX1) / 2, (LY0 + LY1) / 2 + 0.3, Z2 + 0.04), (LX1 - LX0 - 0.4, LY1 - LY0 - 1.2, 0.08), m_sn)
    # kar kalıbı rüzgâr siperi (çadırların arkasında, kuzey)
    for r_ in range(3):
        for i in range(10 - r_):
            x = -3.9 + i * 0.8 + r_ * 0.4
            K.box(root, "sblk%d_%d" % (r_, i), (x, TY1 - 0.5, Z1 + 0.22 + r_ * 0.42), (0.76, 0.5, 0.4), m_sn, col=True)
    # odun yığını ve kütüklerin üstünde kar
    K.box(root, "wood_snow", (-4.65, -3.1, Z1 + 0.76), (0.8, 1.0, 0.06), m_sn)
    for i, ang in enumerate((210, 330, 92)):
        a = math.radians(ang)
        c = F + Vector((2.3 * math.cos(a), 2.3 * math.sin(a), 0.45))
        K.box(root, "seat_snow%d" % i, tuple(c), (0.3, 1.2, 0.05), m_sn, rot=(0, 0, a))

# ---------------------------------------------------------------- bağlam: ölçek figürleri (glb'ye girmez)
RK.figure(cx, "fig_l0", 6.4, -4.6, 0.0)
RK.figure(cx, "fig_fire", F.x + 1.2, F.y - 1.6, Z1)
RK.figure(cx, "fig_tent", -2.0, 3.0, Z1)
RK.figure(cx, "fig_l2", -6.4, 4.0, Z2)

RK.finish(root, NAME, an, view=(30, 24), zoom=0.8, details=(
    ("detail_stair", (6.5, -10.5, 4.2), (-2.5, 1.5, 1.2), 30),
    ("detail_ledge", (1.5, -3.0, 4.5), (-6.4, 4.5, 2.2), 32),
))
