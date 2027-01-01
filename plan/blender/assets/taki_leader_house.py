"""TAKI yönetim / lider evi (jenerik; kanon kişi yok) — cities2: "4 kök altı lider evi". Kaynak: refs/villages_small/taki/
Takigakure_Head_Residence.png (iki katlı ahşap konak, çok dik gül-pembe kiremit çatılar, öne bakan sivri yüksek alınlar,
ikinci katı saran ahşap balkon, alın tepesinde köy levhası, saçaklarda sarkık yeşil halat, önünde taş merdiven).
Düzen: dev kök kemeri (kendi süpürme gövdesi, dev kökün kabuk malzemesiyle; ayaklar evin iki yanında x=±11, tepe ~15 m) evin üstünden geçer: ev kökün ALTINDA. Taş kaide
0,6 (4 rıht 0,15), 12 x 9 iki katlı ahşap gövde (kat 3,0), ikinci katı saran 1,4 m balkon (1,1 m korkuluk, ayrı yürüme
çarpışması), ana çatı 50° gül kiremit beşik (mahya X), önde iki sivri alın (62°), ortada köy levhası. Saçaklarda yeşil halat.
Hareket: 3 yeşil halat kolu, 2 fener, kapı perdesi.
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
import _small_kit as S

NAME = "taki_leader_house"
K.reset()
root = K.root(NAME)
P = S.pal('taki')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)

# ---------------------------------------------------------------- kök kemeri (evin üstünden)
M_BARK = K.mat_tex("M_bark_root_tex", "bark_broadleaf", rough=0.95)                       # ağaçların kabuk dokusu + normal
M_MOSS = K.mat_tex("M_moss_root_tex", "bark_broadleaf", rough=1.0, tint=(0.42, 0.66, 0.30))  # yosun: yeşil boyalı kabuk


def root_tube(name, pts, radii, segs=12, seed=1, col=True, knots=(), ridges=0.09, moss_z=None):
    """Kıvrımlı kök: halka süpürme + silindirik UV (U = çevre, V = uzunluk) + boyuna sırt/oluk (açıya bağlı yarıçap,
    boy boyunca sabit) + düğüm şişkinlikleri (knots = [(i, açı, güç)]) + isteğe bağlı yosun kabuğu (yukarı bakan yüzler, z < moss_z)."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rings, uvs = [], []
    prev_n = None
    s_len = 0.0
    nr = len(pts)
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    for i, (p, r) in enumerate(zip(pts, radii)):
        p = Vector(p)
        if i:
            s_len += (p - Vector(pts[i - 1])).length
        a = Vector(pts[max(i - 1, 0)]); b = Vector(pts[min(i + 1, nr - 1)])
        t = (b - a).normalized()
        n = (prev_n - t * prev_n.dot(t)).normalized() if prev_n is not None else t.orthogonal().normalized()
        prev_n = n
        bnv = t.cross(n)
        ring = []
        for k in range(segs + 1):                       # son sütun = ilk sütunun UV dikişi kopyası
            kk = k % segs
            ang = 2 * math.pi * kk / segs
            rr = 1.0 + ridges * (math.sin(7 * ang + ph[0] + 0.05 * i) * 0.6 + math.sin(11 * ang + ph[1]) * 0.4) \
                 + 0.05 * math.sin(3 * ang + i * 0.5 + ph[2])
            for (ik, ka, kp) in knots:
                rr += kp * math.exp(-((i - ik) / 1.3) ** 2) * max(0.0, math.cos(ang - ka)) ** 2
            if k == segs:
                ring.append(ring[0]); continue
            ring.append(bm.verts.new(p + (n * math.cos(ang) + bnv * math.sin(ang)) * r * rr))
        rings.append(ring)
        uvs.append(s_len / (2 * math.pi * 0.9))
    faces = []
    for i in range(nr - 1):
        for k in range(segs):
            f = bm.faces.new([rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]])
            for lp, (u, v) in zip(f.loops, ((k / segs, uvs[i]), ((k + 1) / segs, uvs[i]), ((k + 1) / segs, uvs[i + 1]), (k / segs, uvs[i + 1]))):
                lp[uvl].uv = (u * 2.0, v)
            faces.append(f)
    for cap in (rings[0][:segs][::-1], rings[-1][:segs]):
        f = bm.faces.new(cap)
        for lp in f.loops:
            lp[uvl].uv = (0.5, 0.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    moss = None
    if moss_z is not None:
        mb = bmesh.new(); muv = mb.loops.layers.uv.new("UVMap")
        bm.normal_update()
        vm = {}
        for f in faces:
            c = f.calc_center_median()
            if f.normal.z > 0.35 and c.z < moss_z + 0.6 * math.sin(c.x * 1.7 + c.y):
                nv = []
                for lp in f.loops:
                    v = lp.vert
                    if v not in vm:
                        vm[v] = mb.verts.new(v.co + v.normal * 0.035)
                    nv.append(vm[v])
                try:
                    nf = mb.faces.new(nv)
                    for l2, l1 in zip(nf.loops, f.loops):
                        l2[muv].uv = l1[uvl].uv
                except ValueError:
                    pass
        if mb.faces:
            moss = K.mesh_obj(root, name + "_moss", mb, M_MOSS, col=False, smooth=True)
    return K.mesh_obj(root, name, bm, M_BARK, col=col, smooth=True)


# ana kemer: iki ayak evin iki YANINDA (x = ±11) toprağa girer, tepe ev üstünde ~15,5 m; ayaklarda kalın, tepede ince
AY = 6.5
N_ = 46
apts, arad = [], []
for i in range(N_ + 1):
    t = math.pi * i / N_
    x = -11.0 * math.cos(t) + 0.35 * math.sin(3 * t)
    z = 16.2 * math.sin(t) ** 0.8 - 0.8 + 0.3 * math.sin(5 * t)
    y = AY + 0.9 * math.cos(t) + 0.4 * math.sin(2 * t)
    apts.append((x, y, z))
    arad.append(0.85 + 1.25 * (1.0 - math.sin(t)) ** 1.4)
ARCH = root_tube("root_arch", apts, arad, segs=18, seed=3, knots=((9, 1.2, 0.28), (25, 2.6, 0.22), (37, 0.4, 0.3)), moss_z=4.0)
# ayak dibinde toprağa yayılan kök kolları (her ayakta 3)
for s, (lx, ly) in ((-1, (apts[0][0], apts[0][1])), (1, (apts[-1][0], apts[-1][1]))):
    for j, ang in enumerate((-0.9, 0.0, 0.9)):
        d = Vector((s * math.cos(ang), math.sin(ang), 0.0))
        base = Vector((lx, ly, 1.6))
        pts = [base, base + d * 1.4 + Vector((0, 0, -0.9)), base + d * 2.8 + Vector((0, 0, -1.5)), base + d * 3.8 + Vector((0, 0, -2.0))]
        root_tube("flare%d_%d" % (s, j), [tuple(q) for q in pts], [0.95, 0.7, 0.42, 0.2], segs=10, seed=10 + j + (s > 0) * 5, moss_z=0.3)
# kemerden inen ince yan kökler (yalnız ev dışında kalan kollardan, x > 7,5; önü / girişi kapatmaz)
for s in (-1, 1):
    for j, tt in enumerate((0.16, 0.24, 0.31)):
        i0 = int(tt * N_) if s < 0 else N_ - int(tt * N_)
        top = Vector(apts[i0]) + Vector((0, 0, -arad[i0] * 0.8))
        hang = [top, top + Vector((s * 0.25, 0.15, -top.z * 0.35)), top + Vector((s * 0.15, -0.1, -top.z * 0.7)), Vector((top.x + s * 0.4, top.y, -0.3))]
        root_tube("aerial%d_%d" % (s, j), [tuple(q) for q in hang], [0.14, 0.11, 0.09, 0.12], segs=6, seed=20 + j + (s > 0) * 7, col=(j == 0))
# ---------------------------------------------------------------- kaide + merdiven
ZP = 0.6
X0, X1, Y0, Y1 = -6.0, 6.0, 2.0, 11.0
RK.block(root, "plinth", X0 - 1.6, X1 + 1.6, Y0 - 1.6, Y1 + 0.4, 0.0, ZP, P['stone'])
RK.stone_face(root, "pf", (X0 - 1.6, Y0 - 1.6), (X1 + 1.6, Y0 - 1.6), 0.0, ZP, P['stone'], P['stone_dk'], out=(0, -1), seed=3, bw=1.0, bh=0.3)
for i in range(3):
    K.box(root, "fst%d" % i, (0.0, Y0 - 1.6 - 0.17 - i * 0.34, (ZP - 0.15 * (i + 1)) / 2), (4.0 + i * 0.4, 0.36, ZP - 0.15 * (i + 1)), P['stone'], col=True)
# ---------------------------------------------------------------- gövde (iki kat)
FL = 3.0
Z1, Z2 = ZP, ZP + FL
ZW = ZP + 2 * FL
T = 0.2
door = (-1.0, 1.0, Z1, Z1 + 2.3)
gw = [(-4.8, -3.2, Z1 + 0.9, Z1 + 2.1), (-2.6, -1.6, Z1 + 0.9, Z1 + 2.1), (1.6, 2.6, Z1 + 0.9, Z1 + 2.1), (3.2, 4.8, Z1 + 0.9, Z1 + 2.1)]
uw = [(-4.8, -2.8, Z2 + 0.2, Z2 + 2.3), (-0.8, 0.8, Z2 + 0.2, Z2 + 2.3), (2.8, 4.8, Z2 + 0.2, Z2 + 2.3)]
RK.wall(root, "wf1", X0, X1, Y0 - T / 2, Y0 + T / 2, Z1, Z2, P['wood'], holes=[door] + gw)
RK.wall(root, "wf2", X0, X1, Y0 - T / 2, Y0 + T / 2, Z2, ZW, P['wood_lt'], holes=uw)
RK.wall(root, "wb", X0, X1, Y1 - T / 2, Y1 + T / 2, Z1, ZW, P['wood'], holes=[(-1.0, 1.0, Z2 + 0.8, Z2 + 2.0)])
for s, xx in ((-1, X0), (1, X1)):
    RK.wall(root, "ws%d" % s, xx - T / 2, xx + T / 2, Y0, Y1, Z1, ZW, P['wood'], holes=[(4.0, 6.0, Z1 + 0.9, Z1 + 2.1), (4.0, 6.0, Z2 + 0.8, Z2 + 2.1)])
    S.window(root, "wsg%d" % s, 'Y', 5.0, xx, Z1 + 0.9, 2.0, 1.2, P, out=s, bars=3, hbars=1)
    S.window(root, "wsu%d" % s, 'Y', 5.0, xx, Z2 + 0.8, 2.0, 1.3, P, out=s, bars=3, hbars=1)
for i, (a, b, c_, d_) in enumerate(gw):
    S.window(root, "gw%d" % i, 'X', (a + b) / 2, Y0 - T / 2, c_, b - a, d_ - c_, P, bars=2 if b - a > 1.2 else 1, hbars=1)
for i, (a, b, c_, d_) in enumerate(uw):     # ikinci kat: balkona açılan sürgü kapılar
    S.window(root, "uw%d" % i, 'X', (a + b) / 2, Y0 - T / 2, c_, b - a, d_ - c_, P, bars=3, hbars=2)
S.window(root, "wb0", 'X', 0.0, Y1 + T / 2, Z2 + 0.8, 2.0, 1.2, P, out=1, bars=3)
for i, x in enumerate((X0, -3.0, 0.0, 3.0, X1)):
    K.box(root, "col%d" % i, (x, Y0 - 0.15, (Z1 + ZW) / 2), (0.26, 0.2, ZW - Z1), P['wood_dk'])
PH.beam(root, "belt", (X0, Y0 - 0.2, Z2), (X1, Y0 - 0.2, Z2), 0.16, 0.22, P['wood_dk'])
RK.door_frame(root, "df", 0.0, Y0, Z1, 2.0, 2.3, P)
for s in (-1, 1):
    K.box(root, "door%d" % s, (s * 0.5, Y0 - 0.04, Z1 + 1.15), (0.98, 0.06, 2.28), P['wood_dk'])
S.threshold(root, "thr", 0.0, Y0 - T / 2 - 0.14, Z1, 2.0, P, ground=Z1)
# ---------------------------------------------------------------- 2. kat balkonu (saran, önde ve yanlarda)
BD = 1.4
segs = [("f", X0 - BD, X1 + BD, Y0 - BD, Y0), ("l", X0 - BD, X0, Y0, Y1 - 1.0), ("r", X1, X1 + BD, Y0, Y1 - 1.0)]
for nm, a0, a1, b0, b1 in segs:
    RK.block(root, "balc_" + nm, a0, a1, b0, b1, Z2 - 0.18, Z2, P['wood'], col=True)
    S.walk_col(root, "balc_" + nm, a0, a1, b0, b1, Z2)
for i, (x, y) in enumerate(((X0 - BD + 0.12, Y0 - BD + 0.12), (X1 + BD - 0.12, Y0 - BD + 0.12), (-3.0, Y0 - BD + 0.12), (3.0, Y0 - BD + 0.12),
                            (X0 - BD + 0.12, Y1 - 1.1), (X1 + BD - 0.12, Y1 - 1.1))):
    K.box(root, "bpost%d" % i, (x, y, (Z1 + Z2) / 2 - 0.1), (0.2, 0.2, Z2 - Z1), P['wood_dk'], col=True)
RK.rail(root, "brl", [(X0 - 0.05, Y1 - 1.05, Z2), (X0 - BD + 0.06, Y1 - 1.05, Z2), (X0 - BD + 0.06, Y0 - BD + 0.06, Z2), (X1 + BD - 0.06, Y0 - BD + 0.06, Z2),
                     (X1 + BD - 0.06, Y1 - 1.05, Z2), (X1 + 0.05, Y1 - 1.05, Z2)], P, h=1.1)
# balkon damı (birinci kat saçağı gibi, kat arası)
K.box(root, "eave1", (0.0, Y0 - BD - 0.2, Z2 - 0.4), (X1 - X0 + 2 * BD + 0.6, 0.9, 0.14), P['roof'], rot=(math.radians(-25), 0, 0))
# ---------------------------------------------------------------- çatılar: ana beşik 50° + iki sivri ön alın 62°
PM = 45
zr = RK.roof(root, "roof", X0, X1, Y0, Y1, ZW, P, axis='X', pitch=PM, ov=0.8)
rise = ((Y1 - Y0) / 2) * math.tan(math.radians(PM))
for xx in (X0, X1):
    RK.gable_wall(root, "gab%d" % int(xx), Y0, Y1, xx, ZW, rise, P['wood_lt'], t=0.2, axis='Y')
    S.window(root, "gabw%d" % int(xx), 'Y', (Y0 + Y1) / 2, xx, ZW + 0.6, 1.0, 1.0, P, out=1 if xx > 0 else -1, bars=1)
for i, gx in enumerate((-3.4, 3.4)):
    gx0, gx1 = gx - 1.5, gx + 1.5
    gy0, gy1 = Y0 - 0.3, Y0 + 3.6
    zgr = RK.roof(root, "spire%d" % i, gx0, gx1, gy0, gy1, ZW, P, axis='Y', pitch=62, ov=0.45)
    rr = 1.5 * math.tan(math.radians(62))
    RK.gable_wall(root, "sgab%d" % i, gx0, gx1, gy0, ZW, rr, P['wood_lt'], t=0.2, axis='X')
    K.box(root, "stri%d" % i, (gx, gy0 - 0.12, ZW + rr * 0.35), (0.5, 0.04, 0.5), P['paper'], rot=(0, math.radians(45), 0))
    K.cyl(root, "sfin%d" % i, (gx, gy0 - 0.35, zgr + 0.35), 0.06, 0.8, P['wood_dk'], segs=6)
# köy levhası (iki sivri alın arasında, saçak üstü)
K.box(root, "sign", (0.0, Y0 - 0.45, ZW + 0.55), (1.7, 0.1, 0.9), P['wood_lt'])
K.box(root, "sign_f", (0.0, Y0 - 0.42, ZW + 0.55), (1.95, 0.08, 1.12), P['bronze'])
for i, (dx, dz, w_, h_) in enumerate(((-0.35, 0.0, 0.08, 0.6), (-0.15, 0.15, 0.4, 0.07), (0.1, -0.05, 0.07, 0.55), (0.32, 0.0, 0.07, 0.5))):
    K.box(root, "sign_g%d" % i, (dx, Y0 - 0.52, ZW + 0.55 + dz), (w_, 0.03, h_), P['black'])
# ---------------------------------------------------------------- yeşil halatlar (saçak boyunca sarkık), fenerler, perde
tm = math.tan(math.radians(PM))
ze = ZW - 0.8 * tm - 0.08
for i, (a, b) in enumerate((((X0 - 0.8, Y0 - 0.8, ze), (-4.9, Y0 - 0.8, ze)), ((-1.9, Y0 - 0.8, ze), (1.9, Y0 - 0.8, ze)), ((4.9, Y0 - 0.8, ze), (X1 + 0.8, Y0 - 0.8, ze)))):
    rope, pts = A.sag_rope(root, "grope%d" % i, a, b, 0.5, 0.07, P['rope_g'], n=12, segs=6)
    an.strand("grope%d" % i, rope, pts, nb=3, amp=3.5, k=1, lag=0.6, phase=i * 1.1, axis_mix=0.3)
for i, x in enumerate((-1.6, 1.6)):
    KK.hang_lantern(an, root, "lan%d" % i, (x, Y0 - 0.7, Z2 - 0.65), P, r=0.17, h=0.45, phase=i * 1.9)
cur = A.cloth(root, "noren", 2.0, 0.7, 6, 2, [P['cloth_b']], origin=(0.0, Y0 - T / 2 - 0.1, Z1 + 2.28), thick=0.006)
an.sheet("nor", cur, (-1.0, Y0 - T / 2 - 0.1, Z1 + 2.28), (1.0, Y0 - T / 2 - 0.1, Z1 + 2.28), 0.7, cols=3, nseg=2, amp=7.0, k=1, lag=0.5)
S.plant(root, NAME, "flora_egrelti_A", (-6.5, -1.0, 0.0), scale=1.0)
S.plant(root, NAME, "flora_egrelti_B", (6.8, -0.5, 0.0), scale=1.0)
bpy.context.view_layer.update()
zr_root = [(x_, S.ray_up([ARCH], x_, AY)) for x_ in (-6.6, -3.0, 0.0, 3.0, 6.6)]
print("ROOT_TOP_OVER_HOUSE", zr_root, "roof_ridge", zr)

RK.figure(cx, "fig_door", 1.6, -1.5, 0.0)
RK.figure(cx, "fig_balc", -4.0, Y0 - 0.7, Z2)
RK.finish(root, NAME, an, view=(8, 14), zoom=0.85, details=(
    ("detail_front", (-4.0, -13.0, 3.5), (0.0, 2.0, 5.0), 30),
    ("detail_root", (16.0, -2.0, 3.0), (10.0, 6.0, 3.5), 32),
))
