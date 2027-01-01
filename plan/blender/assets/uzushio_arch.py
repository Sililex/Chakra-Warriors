"""UZUSHIO — çökmüş kemer (cities2.txt uzushio: "7 çökmüş kemer"; kanon Uzushio.png kırık sütunlarda girdap oymaları).
Düzen: anıtsal geçit kemeri, iki taş ayak 2,2×3,0 (koyu çekirdek + kireç kaplama), açıklık 5,0, üzengi 4,2, yarım daire kemer.
Sol ayak tam boy (6,6) + kemerin sol yarısından üç kemer taşı hâlâ yerinde (harçla tutunan konsol, ~60°'ye kadar), sağ ayak
3,4'te kırık; kemerin geri kalanı (kemer taşları + girdap oymalı kilit taşı) yolun önüne düşmüş, yerde yatar. Ayakların
yüzünde kırmızı girdap kabartması (yalnız sol ayakta sağlam). Yol (döşeme) kemerin altından geçer; düşen taşlar yolun
kenarına yığılmış, yol açık. Sarmaşıklar kemer kırığından ve ayaklardan sarkar.
Hareket: sarmaşıklar ve kırıkta asılı kalmış eski kırmızı ip (shimenawa kalıntısı) rüzgârda sallanır.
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

NAME = "uzushio_arch"
root, P, an, cx = S.setup(NAME, 'kiyi')
S.village(P, 'uzushio')
rnd = random.Random(2)
SPAN, ZS, D = 5.0, 4.2, 3.0
RA = SPAN / 2
PW = 2.2
pave = K.mat("M_uzu_pave", (0.62, 0.57, 0.50))
# ---------------------------------------------------------------- yol döşemesi (kemer altından geçer, +Y yönünde)
for j in range(14):
    for i in range(4):
        if rnd.random() < 0.1:
            continue
        K.box(root, "pv%d_%d" % (i, j), (-1.5 + i * 1.0, -7.0 + j * 1.0 + 0.5, 0.03), (0.95, 0.95, 0.06), pave, rot=(0, 0, rnd.uniform(-0.04, 0.04)))
S.colonly(root, "road_c", (0, 0, -0.1), (4.0, 14.0, 0.2))
# ---------------------------------------------------------------- ayaklar
for sd, zt in ((-1, 6.6), (1, 3.4)):
    x0, x1 = (-RA - PW, -RA) if sd < 0 else (RA, RA + PW)
    if sd < 0:
        RK.block(root, "pier_l", x0, x1, -D / 2, D / 2, 0.0, zt, P['core'])
    else:
        S.ruin_wall(root, "pier_r", (x0, 0), (x1, 0), 0.0, [(0, ZS), (0.95, ZS), (1.4, 4.6), (PW, 3.7)], D, P, seed=5, coat_sides=(1, -1))
    for fy in (-1, 1):   # kireç kaplama (ön/arka yüz) — sol ayakta yüksek, sağda kırık
        h = zt - 0.4 if sd < 0 else 2.2
        K.box(root, "coat%d_%d" % (sd, fy), ((x0 + x1) / 2, fy * (D / 2 + 0.03), 0.3 + h / 2), (PW - 0.1, 0.06, h), P['lime'] if fy > 0 else P['lime2'])
    K.box(root, "base%d" % sd, ((x0 + x1) / 2, 0, 0.3), (PW + 0.3, D + 0.3, 0.6), P['core2'], col=True)
    if sd < 0:
        K.box(root, "impost", ((x0 + x1) / 2, 0, ZS - 0.1), (PW + 0.2, D + 0.2, 0.25), P['core2'])
# sol ayak yüzünde girdap kabartması
for fy in (-1, 1):
    S.spiral(root, "pier_sp%d" % fy, (-RA - PW / 2, fy * (D / 2 + 0.06), 2.4), (fy, 0, 0), (0, 0, 1), (0, fy, 0), 0.75, 2.6, 0.12, 0.05, P['red'])
# sağ ayakta kırık girdap (yarısı kalmış)
S.spiral(root, "pier_sp_r", (RA + PW / 2, -D / 2 - 0.06, 1.6), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.6, 1.2, 0.12, 0.05, P['red_dk'])
# ---------------------------------------------------------------- kemerin kalan sol yarısı: 3 kemer taşı (sol ayağa harçlı)
NV = 13
th_v = math.pi / NV
RE = RA + 0.85            # sırt yarıçapı
JG = 0.035                # derz (taşlar arası açıklık, açı)


def voussoir(a0, a1, tag, m, extra=None):
    """Kama taşı: iç yarıçap RA, dış RE, y boyunca D; açıları derz kadar daraltılmış (derz okunur)."""
    bm = bmesh.new()
    ring = []
    for a in (a0 - JG / 2, a1 + JG / 2):
        ca, sa = math.cos(a), math.sin(a)
        ring.append([bm.verts.new((RA * ca, y, ZS + RA * sa)) for y in (-D / 2 - 0.06, D / 2 + 0.06)] +
                    [bm.verts.new((RE * ca, y, ZS + RE * sa)) for y in (D / 2 + 0.06, -D / 2 - 0.06)])
    a_, b_ = ring
    for k in range(4):
        bm.faces.new([a_[k], a_[(k + 1) % 4], b_[(k + 1) % 4], b_[k]])
    bm.faces.new(a_[::-1]); bm.faces.new(b_)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if extra is not None:
        bmesh.ops.transform(bm, matrix=extra, verts=bm.verts)
    return S.obj_from_bm(root, tag, bm, m, col=True)


KEEP = 6                  # sol ayaktan yükselen, hâlâ yerinde duran kama taşı sayısı (180° -> ~97°)
for q in range(KEEP):
    a0 = math.pi - q * th_v
    voussoir(a0, a0 - th_v, "vous%d" % q, P['lime'] if q % 2 == 0 else P['lime2'])
# sağ ayak üstünde kalan tek üzengi taşı (0° -> 14°)
voussoir(th_v, 0.0, "vous_r", P['lime'])
a_tip = math.pi - KEEP * th_v
# kemer üstü dolgu (sol ayak üstü + kemer sırtı), kama taşlarından 0,06 geride; tepe kırık, kırık uca doğru basamaklı düşer
ext = [((RE + 0.02) * math.cos(math.pi - th_v * k * 0.5), ZS + (RE + 0.02) * math.sin(math.pi - th_v * k * 0.5)) for k in range(0, 2 * KEEP + 1)]
tipx, tipz = ext[-1]
pts = [(-RA - PW, ZS)] + ext + [(tipx - 0.25, tipz + 0.45), (tipx - 0.9, tipz + 0.5), (tipx - 1.3, 6.3), (-RA - 0.6, 6.4), (-RA - PW, 6.6)]
bm = bmesh.new()
vs0 = [bm.verts.new((x, -D / 2, z)) for x, z in pts]
vs1 = [bm.verts.new((x, D / 2, z)) for x, z in pts]
bm.faces.new(vs0[::-1]); bm.faces.new(vs1)
for i in range(len(pts)):
    j = (i + 1) % len(pts)
    bm.faces.new([vs0[i], vs0[j], vs1[j], vs1[i]])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
S.obj_from_bm(root, "spandrel", bm, P['core'], col=True)
for fy in (-1, 1):   # dolgu yüzünde kireç sıva kalıntısı (alt yarı)
    K.box(root, "sp_coat%d" % fy, (-RA - PW / 2 + 0.2, fy * (D / 2 + 0.03), ZS + 0.9), (PW - 0.3, 0.05, 1.6), P['lime2'])
# ---------------------------------------------------------------- düşen kama taşları (yolun iki kenarında, yolu kapatmaz)
falls = [(3.8, -3.6, 0.4, 0.2), (4.6, -1.0, 1.6, 1.4), (3.4, 3.4, -0.6, 2.6), (-3.9, -4.4, 0.9, 0.7), (4.5, 4.8, 2.2, 1.9), (-4.4, 3.8, -1.1, 2.9)]
for i, (x, y, yaw, roll) in enumerate(falls):
    a0 = math.pi / 2 + th_v / 2
    M = Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(roll, 4, 'Y') @ Matrix.Translation(Vector((0, 0, -ZS - (RA + RE) / 2)))
    o = voussoir(a0, a0 - th_v, "fvous%d" % i, P['lime'] if i % 2 else P['lime2'], extra=M)
    zmin = min(v.co.z for v in o.data.vertices)
    o.data.transform(Matrix.Translation(Vector((x, y, -zmin))))
    if i == 0:   # kilit taşı: girdap oyması üstte
        zt = max(v.co.z for v in o.data.vertices)
        S.spiral(root, "key_sp", (x, y, zt), (math.cos(yaw), math.sin(yaw), 0), (-math.sin(yaw), math.cos(yaw), 0), (0, 0, 1), 0.4, 2.2, 0.08, 0.04, P['red'])
# ---------------------------------------------------------------- düşen kemer taşları (yolun kenarında yerde) + kilit taşı
S.rubble(root, "rub_r", (3.8, 0.0), (1.4, 4.0), 24, 7, [P['core'], P['core2'], P['lime']], shards=[P['tile']], nshard=8, size=(0.2, 0.55))
S.rubble(root, "rub_l", (-3.8, -1.0), (1.0, 3.0), 10, 8, [P['core'], P['lime2']], size=(0.15, 0.4))
# ---------------------------------------------------------------- sarmaşıklar + asılı kırmızı ip kalıntısı
tip = Vector(((RA + 0.45) * math.cos(a_tip), 0, ZS + (RA + 0.45) * math.sin(a_tip)))
for i, y in enumerate((-1.0, 0.2, 1.1)):
    S.ivy(root, an, "ivy_tip%d" % i, (tip.x + 0.1, y, tip.z - 0.45), P, n=6 - i, drop=0.5, out=(1, 0), phase=i * 1.3)
for i, y in enumerate((-0.8, 0.9)):
    S.ivy(root, an, "ivy_pl%d" % i, (-RA - PW - 0.06, y, 6.5), P, n=8, drop=0.55, out=(-1, 0), phase=2 + i)
rope_pts = [Vector((tip.x - 0.1, -D / 2 - 0.05, tip.z - 0.2))]
for k in range(1, 7):
    rope_pts.append(rope_pts[0] + Vector((0.05 * math.sin(k), -0.02 * k, -0.42 * k)))
rp = A.tube(root, "red_rope", rope_pts, 0.06, P['red'], segs=6)
an.strand("red_rope_", rp, rope_pts, nb=3, amp=7.0, k=1, lag=0.7, phase=0.4)
K.box(cx, "ground", (0, 0, -0.1), (40, 40, 0.2), K.mat("_ctx_uzu_ground", (0.55, 0.52, 0.40)))
RK.figure(cx, "fig_road", 0.3, 0.0, 0.06)
RK.figure(cx, "fig_far", 0.5, -6.0, 0.06)
RK.finish(root, NAME, an, view=(-25, 12), zoom=0.85, details=(
    ("detail_tip", (3.0, -12.0, 4.0), (0.0, 0.0, 4.6), 30),
))
