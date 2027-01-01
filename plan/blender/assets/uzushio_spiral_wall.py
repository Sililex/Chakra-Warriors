"""UZUSHIO — girdap (helezon) sur dilimi (cities2.txt uzushio: "Dıştan içe tek helezon"; CW04 imza: "12×4×5 spiral duvar dilimi";
tarif: kırmızı örgü, iç taş katman, açık kemer, kırık ucun ardında sahanlık). Kanon: Uzushio.png kırık sütun girdap oymaları;
Uzumaki tapınağı kırmızı girdap amblemi.
Düzen: plan arşimet sarmalı üstünde (merkez (0,-20), yarıçap 20 -> 17,6) 12 m uzunluk, 4 m kalınlık, 5 m yükseklik. Çekirdek koyu
taş; dış (dışbükey) yüz kireç sıvalı panel panel (bazıları düşmüş), iç (içbükey) yüz ayrı renkte iç taş katmanı (kesme blok
sıraları). Dış yüzde 3,9 kotunda kalın kırmızı örgü (iki sarmal halat) + sarkan püsküller. u 3,0..5,4 arası 2,4 m geniş açık
kemer (tonozlu geçit, 4 m duvarın içinden). Duvar üstü 4 m yürüme yolu (5,0), iki yanda alçak korkuluk duvarı; u 9'dan sonra
kırık: tepe kırıklı biçimde 2,4'e iner, kırık yüz kapalı, dipte moloz. Kırık ucun ardında taş sahanlık (2,4) ve yerden ona
çıkan taş merdiven (15 rıht, 12'den sonra 2,4 m sahanlık). Sahanlıktan yürüme yoluna kırık duvarın taşlarından yığılmış moloz rampası (~37°, yürünür, çarpışmalı).
Hareket: örgü püskülleri ve yürüme yolu direğindeki yırtık sancak dalgalanır, sarmaşıklar salınır.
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

NAME = "uzushio_spiral_wall"
root, P, an, cx = S.setup(NAME, 'kiyi')
S.village(P, 'uzushio')
C = Vector((0, -20.0, 0))
L, W, H = 12.0, 4.0, 5.0
R0, R1 = 20.0, 17.6
rnd = random.Random(4)
inner_m = K.mat("M_uzu_inner_stone", (0.55, 0.50, 0.46))


def th_of(u):           # u (0..L) -> açı (yaklaşık yay boyu, ortalama yarıçap)
    return math.pi / 2 + 0.3 - u / ((R0 + R1) / 2)


def rad_of(u):
    return R0 + (R1 - R0) * u / L


def frame(u):
    th = th_of(u); r = rad_of(u)
    n = Vector((math.cos(th), math.sin(th), 0))
    return C + n * r, n


def top_of(u):
    if u <= 9.0:
        return H
    t = (u - 9.0) / 3.0
    return H - 2.6 * min(1.0, t * 1.6) + (0.35 * math.sin(u * 7.3) if 0.05 < t < 0.95 else 0.0)


ARCH = (3.0, 5.4, 2.0, 1.2)   # u0, u1, üzengi, yarıçap


def bot_of(u):
    a0, a1, zs, ra = ARCH
    if a0 < u < a1:
        x = (u - (a0 + a1) / 2) / ra
        return zs + ra * math.sqrt(max(0.0, 1 - x * x))
    return 0.0


# ---------------------------------------------------------------- çekirdek: kesit dikdörtgen loft (kemer = alt kot yükselir)
us = [i * 0.4 for i in range(31)]
us += [ARCH[0] - 1e-3, ARCH[0] + 1e-3, ARCH[1] - 1e-3, ARCH[1] + 1e-3] + [ARCH[0] + (ARCH[1] - ARCH[0]) * k / 8 for k in range(1, 8)]
us = sorted(set(round(u, 4) for u in us))
bm = bmesh.new()
rings = []
for u in us:
    p, n = frame(u)
    zb, zt = bot_of(u), top_of(u)
    if abs(u - ARCH[0] - 1e-3) < 1e-6 or abs(u - ARCH[1] + 1e-3) < 1e-6:
        zb = ARCH[2]
    ro = p + n * W / 2; ri = p - n * W / 2
    rings.append([bm.verts.new((ri.x, ri.y, zb)), bm.verts.new((ro.x, ro.y, zb)), bm.verts.new((ro.x, ro.y, zt)), bm.verts.new((ri.x, ri.y, zt))])
for i in range(len(rings) - 1):
    a, b = rings[i], rings[i + 1]
    for k in range(4):
        bm.faces.new([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]])
bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
core = S.obj_from_bm(root, "core", bm, P['core'], col=True)

# ---------------------------------------------------------------- dış yüz kireç sıva panelleri + iç yüz taş katmanı
def face_panel(name, u0, u1, z0, z1, side, d, m):
    bm = bmesh.new()
    n_ = max(2, int((u1 - u0) / 0.4) + 1)
    row = []
    for k in range(n_):
        u = u0 + (u1 - u0) * k / (n_ - 1)
        p, n = frame(u)
        q0 = p + n * side * (W / 2); q1 = p + n * side * (W / 2 + d)
        zt = min(z1, top_of(u) - 0.05)
        zb = max(z0, bot_of(u) + 0.05) if ARCH[0] - 0.05 < u < ARCH[1] + 0.05 else z0
        row.append([bm.verts.new((q0.x, q0.y, zb)), bm.verts.new((q1.x, q1.y, zb)), bm.verts.new((q1.x, q1.y, zt)), bm.verts.new((q0.x, q0.y, zt))])
    for i in range(len(row) - 1):
        a, b = row[i], row[i + 1]
        for k in range(4):
            bm.faces.new([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]])
    bm.faces.new(row[0][::-1]); bm.faces.new(row[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return S.obj_from_bm(root, name, bm, m)


u = 0.0; k = 0
while u < L - 0.6:
    w = rnd.uniform(1.4, 2.6)
    u1 = min(L - 0.3, u + w)
    if ARCH[0] - 0.2 < (u + u1) / 2 < ARCH[1] + 0.2 or rnd.random() > 0.25:
        ztop = rnd.uniform(3.6, 4.6) if u > 8 else rnd.uniform(4.3, 4.9)
        face_panel("lime%d" % k, u + 0.03, u1 - 0.03, rnd.uniform(0.1, 0.5), ztop, 1, 0.07, P['lime'] if k % 3 else P['lime2'])
    u = u1; k += 1
# iç taş katmanı: kesme blok sıraları (iç yüz, sıra sıra kaydırmalı)
for r_ in range(7):
    z0 = 0.05 + r_ * 0.62
    u = rnd.uniform(-0.3, 0.0) + (0.35 if r_ % 2 else 0.0)
    j = 0
    while u < L - 0.4:
        u1 = min(L - 0.3, u + rnd.uniform(0.9, 1.3))
        if u > 0.1 and (z0 + 0.58 < top_of(u1) - 0.1) and not (ARCH[0] - 0.1 < u1 and u < ARCH[1] + 0.1 and z0 + 0.6 > 0):
            face_panel("in%d_%d" % (r_, j), u + 0.02, u1 - 0.02, z0, z0 + 0.58, -1, 0.1, inner_m if (r_ + j) % 4 else P['core2'])
        u = u1; j += 1
# kemer çerçevesi: iki yüzde taş kemer halkası (voussoir)
for side in (1, -1):
    for q in range(9):
        a = math.pi * (q + 0.5) / 9
        uq = (ARCH[0] + ARCH[1]) / 2 - math.cos(a) * (ARCH[3] + 0.18)
        zq = ARCH[2] + math.sin(a) * (ARCH[3] + 0.18)
        p, n = frame(uq)
        c_ = p + n * side * (W / 2 + 0.06)
        t_ = Vector((-n.y, n.x, 0))
        K.box(root, "vous%d_%d" % (side, q), (c_.x, c_.y, zq), (0.18, 0.36, 0.42), P['core2'], rot=(0, 0, math.atan2(n.y, n.x)))
# ---------------------------------------------------------------- yürüme yolu: korkuluk duvarları + çarpışma parçaları
for side in (1, -1):
    for i in range(22):
        ua, ub = i * 0.41, (i + 1) * 0.41
        if ub > 9.0:
            break
        pa, na = frame(ua); pb, nb = frame(ub)
        qa = pa + na * side * (W / 2 - 0.2); qb = pb + nb * side * (W / 2 - 0.2)
        PH.beam(root, "para%d_%d" % (side, i), (qa.x, qa.y, H + 0.45), (qb.x, qb.y, H + 0.45), 0.4, 0.9 if i % 3 else 0.6, P['core2'], col=True)
for i in range(6):
    ua, ub = i * 1.5, (i + 1) * 1.5
    pa, na = frame(ua); pb, nb = frame(ub)
    m_ = (pa + pb) / 2
    S.colonly(root, "walk_c%d" % i, (m_.x, m_.y, top_of((ua + ub) / 2) - 0.1), (W, (pb - pa).length + 0.05, 0.2), rot=(0, 0, math.atan2(na.y, na.x)))
# yürüme yolu döşeme taşları
for i in range(12):
    ua = i * 0.75 + 0.1
    if ua > 8.6:
        break
    p, n = frame(ua + 0.35)
    K.box(root, "wp%d" % i, (p.x, p.y, H + 0.02), (3.5, 0.7, 0.05), P['core2'] if i % 2 else inner_m, rot=(0, 0, math.atan2(n.y, n.x)))
# ---------------------------------------------------------------- kırmızı örgü (iki sarmal halat) + püsküller
for strand in range(2):
    pts = []
    for i in range(61):
        u = 0.2 + (9.6 - 0.2) * i / 60
        p, n = frame(u)
        ph = u * 5.2 + strand * math.pi
        pts.append(p + n * (W / 2 + 0.16 + 0.07 * math.cos(ph)) + Vector((0, 0, 3.9 + 0.07 * math.sin(ph))))
    A.tube(root, "braid%d" % strand, pts, 0.07, P['red'] if strand == 0 else P['red_dk'], segs=6)
for i, u in enumerate((1.2, 6.6, 8.6)):
    p, n = frame(u)
    top = p + n * (W / 2 + 0.2) + Vector((0, 0, 3.82))
    obs = [K.cyl(root, "tas_knot%d" % i, tuple(top - Vector((0, 0, 0.1))), 0.07, 0.16, P['red_dk'], segs=8),
           K.cyl(root, "tas%d" % i, tuple(top - Vector((0, 0, 0.55))), 0.05, 0.75, P['red'], segs=8, r2=0.09)]
    an.sway("tas%d" % i, tuple(top), obs, amp=(8.0, 6.0), k=(1, 1), phase=(i * 1.1, i * 0.7), length=0.9)
# ---------------------------------------------------------------- kırık uç: moloz + sahanlık + merdiven
pe, ne = frame(L)
S.rubble(root, "rub_end", (pe.x + 0.0, pe.y - 1.0), (2.4, 2.0), 22, 6, [P['core'], P['core2'], P['lime']], shards=[P['tile']], nshard=10)
S.rubble(root, "rub_face", (frame(6.0)[0] + frame(6.0)[1] * 3.0).to_2d().to_tuple(), (3.0, 1.0), 12, 7, [P['core2'], P['lime2']])
# sahanlık (kırık ucun ardında, duvar ekseni devamında)
t_ = Vector((-ne.y, ne.x, 0)) * -1
lc = pe + t_ * 1.5
yaw = math.degrees(math.atan2(t_.y, t_.x))
land = K.box(root, "landing", (lc.x, lc.y, 1.2), (2.6, 3.0, 2.4), inner_m, col=True, rot=(0, 0, math.atan2(t_.y, t_.x)))
S.colonly(root, "landing_walk", (lc.x, lc.y, 2.3), (2.6, 3.0, 0.2), rot=(0, 0, math.atan2(t_.y, t_.x)))
# merdiven: yerden sahanlığa (duvar ekseni devamında, sahanlığa doğru çıkar)
far = lc + t_ * (1.3 + 15 * 0.34 + 2.4)
s = RK.stairs(root, "st", (far.x, far.y), math.degrees(math.atan2(t_.x, -t_.y)), 1.8, 0.0, 2.4, P, kind='stone', rails=(True, True), fill=0.0, m=inner_m, m_side=P['core'])
print("STAIR_END", s['end'], "landing", lc)
# kırık uçta moloz rampası: sahanlık kotundan (2,45, u 12) duvar üstü yoluna (5,0, u 8,6); yıkılan duvar taşlarının yığını,
# ~37° (yürünür), görsel = çarpışma
RU0, RU1 = 8.6, 12.0
bm = bmesh.new()
rows = []
for k in range(13):
    u = RU1 - (RU1 - RU0) * k / 12
    p_, n_ = frame(u)
    z = 2.45 + (H - 2.45) * k / 12
    a_ = p_ - n_ * (W / 2 - 0.15); b_ = p_ + n_ * (W / 2 - 0.15)
    rows.append([bm.verts.new((a_.x, a_.y, 0.2)), bm.verts.new((b_.x, b_.y, 0.2)), bm.verts.new((b_.x, b_.y, z)), bm.verts.new((a_.x, a_.y, z))])
for i in range(len(rows) - 1):
    a2, b2 = rows[i], rows[i + 1]
    for k in range(4):
        bm.faces.new([a2[k], a2[(k + 1) % 4], b2[(k + 1) % 4], b2[k]])
bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
S.obj_from_bm(root, "rubble_ramp", bm, P['core2'], col=True)
rr = random.Random(12)
bm = bmesh.new()
for k in range(26):
    u = rr.uniform(RU0 + 0.2, RU1 - 0.1)
    p_, n_ = frame(u)
    z = 2.45 + (H - 2.45) * (RU1 - u) / (RU1 - RU0)
    off = rr.uniform(-W / 2 + 0.5, W / 2 - 0.5)
    c_ = p_ + n_ * off
    sz = rr.uniform(0.25, 0.55)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((c_.x, c_.y, z + sz * 0.15))) @ Matrix.Rotation(rr.uniform(0, 3), 4, 'Z') @
                          Matrix.Rotation(rr.uniform(-0.4, 0.4), 4, 'X') @ Matrix.Diagonal(Vector((sz * 1.4, sz, sz * 0.6, 1))))
S.obj_from_bm(root, "ramp_stones", bm, P['core'])
# yürüme yolu sancağı
pp, pn = frame(7.4)
pole = pp + pn * (W / 2 - 0.5)
K.cyl(root, "pole", (pole.x, pole.y, H + 1.7), 0.06, 3.4, P['wood_dk'], segs=8, col=True)
bn = S.torn_cloth(root, "banner", 0.8, 1.6, 4, 6, P['cloth_t'], origin=(pole.x, pole.y + 0.0, H + 3.3), seed=3)
an.sheet("banner", bn, (pole.x - 0.4, pole.y, H + 3.3), (pole.x + 0.4, pole.y, H + 3.3), 1.6, cols=2, nseg=4, amp=16.0, k=1, lag=0.8, col_lag=0.5)
for i, u in enumerate((0.8, 4.2, 7.8)):
    p, n = frame(u)
    S.ivy(root, an, "ivy%d" % i, tuple(p - n * (W / 2 + 0.12) + Vector((0, 0, H - 0.1))), P, n=6, drop=0.55, out=(0, -1), phase=i)
paving_m = K.mat("_ctx_uzu_ground", (0.55, 0.52, 0.40))
K.box(cx, "ground", (0, 0, -0.1), (40, 40, 0.2), paving_m)
pm, nm = frame(4.2)
RK.figure(cx, "fig_arch", pm.x, pm.y, 0.0)
pw, nw = frame(2.0)
RK.figure(cx, "fig_walk", pw.x, pw.y, H)
RK.figure(cx, "fig_land", lc.x, lc.y, 2.4)
RK.finish(root, NAME, an, view=(-25, 18), zoom=0.85, details=(
    ("detail_arch", tuple(pm + nm * 9.0 + Vector((0, 0, 2.5))), tuple(pm + Vector((0, 0, 2.4))), 32),
    ("detail_end", tuple(pe + Vector((6.0, 2.0, 5.0))), tuple(pe + Vector((0, 0, 2.0))), 32),
))
