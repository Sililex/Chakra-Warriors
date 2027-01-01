"""B-A1+ Lider Kulesi (Ame'nin en yüksek kulesi, jenerik; kanon kişi / kanon heykel yok): kare 3 kademe, 112 m gövde +
çatıda org borusu gibi dikey boru demeti + iğne tacı ≈ 140 m. Üst kademenin göle bakan cephesinde soyut bir YÜZ: kalın kaş
saçağı, iki mercek biçimli göz penceresi (içte soğuk ışık), duvardan çıkan kama burun, ve ağız gibi okunan pencere dizisi
(üst / alt dudak saçağı arasında dişe benzeyen beton ayaklar, aralarında ışıklı dar pencereler), yanlarda çene çizgisi boruları.
Kaynak: refs/ame/Pain_s_Tower.png (en yüksek kule: morumsu beton, pas lekeli org boruları, tepede kutu + anten; kanondaki yüz
heykelleri ALINMADI, yerine plandaki "ağız benzeri pencere dizisi" jenerik yüz), Amegakure.png (kademe saçakları, boru
demetleri), Jiraiya_infiltrates.png. Plan §7 K3/K4. K1 (6 m) / K2 (14 m) kapı + balkon. Hareket: kafes lambalar, tepe
kabloları, saçak borusundan göle akan su. Orijin = eksen, göl z=0."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import _pass_helpers as PH
import _kiri_kit as KK
import _ame_kit as AK
from mathutils import Vector

NAME = "ame_leader_tower"
K.reset()
root = K.root(NAME)
p = AK.pal()
an = KK.Anim(root, NAME)
B, D = p["conc_lead"], p["conc_lead_dk"]
spec = dict(shape="sq", secs=[(9.0, 40.0), (7.5, 80.0), (6.0, 112.0)], body=B, pier=D,
            doors=[(3, 6.0), (3, 14.0)], blank=[(2, 3)],
            pipes=[(0, 0.0, 0.6, 2, 3), (1, -3.0, 0.45, 2, 2), (2, 3.0, 0.5, 2, 3), (3, 6.0, 0.35, 1, 2), (2, -6.0, 0.3, 1),
                   (1, 6.0, 0.7, 1)],
            organ=[(0, -7.5, 7.5, 15.0, 0.5), (2, -6.5, 1.0, 12.0, 0.45)],
            annex=[(1, 3.5, 54.0, 61.0, 3.0, 2.0), (2, -3.0, 30.0, 36.0, 2.6, 1.8)],
            spout=(3, -6.0), crown=dict(h=22.0, rods=5))
info = AK.tower(root, p, an, spec, seed=71)
rnd = random.Random(5)
F = AK.sq_faces(0, 0, 6.0, 6.0)[3]          # göle bakan ön cephe (-Y), üst kademe


def fprism(name, pts_az, d0, d1, mat, a0=0.0, z0=0.0):
    """Ön cephe düzleminde (a, z) çokgen, duvardan d0..d1 dışarı."""
    bm = bmesh.new()
    f0 = [bm.verts.new(F.at(a0 + a, d0, z0 + z)) for a, z in pts_az]
    f1 = [bm.verts.new(F.at(a0 + a, d1, z0 + z)) for a, z in pts_az]
    n = len(pts_az)
    bm.faces.new(f0); bm.faces.new(f1[::-1])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([f0[i], f0[j], f1[j], f1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K.mesh_obj(root, name, bm, mat)


face = []
lit = []
# kaş saçağı (ortada hafif çentikli, iki yana düşen) + göz çukuru gölge paneli
face.append(fprism("brow_l", [(-4.6, -0.5), (-0.4, 0.15), (-0.4, 0.75), (-4.8, 0.1)], 0.0, 1.3, D, z0=103.4))
face.append(fprism("brow_r", [(0.4, 0.15), (4.6, -0.5), (4.8, 0.1), (0.4, 0.75)], 0.0, 1.3, D, z0=103.4))
face.append(fprism("socket", [(-4.4, -1.0), (4.4, -1.0), (4.7, 1.9), (0.0, 2.3), (-4.7, 1.9)], 0.0, 0.06, D, z0=101.2))
# gözler: mercek biçimli koyu cam + içte soğuk ışık yarığı + üst kapak saçağı
lens = [(-1.5, 0.0), (-0.8, 0.5), (0.8, 0.55), (1.5, 0.1), (0.8, -0.42), (-0.8, -0.45)]
for s in (-1, 1):
    L = [(a * s, z) for a, z in lens]
    if s < 0:
        L = L[::-1]
    face.append(fprism("eye%d" % s, L, -0.05, 0.14, p["win_dark"], a0=s * 2.4, z0=101.0))
    lit.append(fprism("eyel%d" % s, [(a * 0.45, z * 0.35) for a, z in L], 0.1, 0.2, p["win_cold"], a0=s * 2.4 + s * 0.1, z0=101.0))
    face.append(fprism("lid%d" % s, [(a * s, z) for a, z in ((-1.7, 0.1), (-0.85, 0.62), (0.85, 0.68), (1.75, 0.15), (1.6, 0.45), (0.8, 0.95), (-0.8, 0.9), (-1.6, 0.4))][::(1 if s > 0 else -1)],
                        0.0, 0.55, D, a0=s * 2.4, z0=101.0))
    for k in range(3):   # gözün altında yağmur gözyaşı lekesi
        face.append(F.box(root, "tear%d_%d" % (s, k), s * 2.4 + rnd.uniform(-0.8, 0.8), 0.012, 99.0 - k * 0.3, rnd.uniform(0.25, 0.45), 0.02, rnd.uniform(1.2, 2.4), p["stain"]))
# kama burun (tabanı duvarda üçgen, ucu dışarıda) + iki burun deliği
bm = bmesh.new()
v = [bm.verts.new(F.at(0, 0.0, 101.6)), bm.verts.new(F.at(-1.0, 0.0, 95.4)), bm.verts.new(F.at(1.0, 0.0, 95.4)),
     bm.verts.new(F.at(0, 1.15, 95.7)), bm.verts.new(F.at(0, 0.3, 100.8))]
for f in ((0, 2, 1), (1, 2, 3), (0, 1, 4), (1, 3, 4), (2, 0, 4), (3, 2, 4)):
    bm.faces.new([v[i] for i in f])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
face.append(K.mesh_obj(root, "nose", bm, B))
for s in (-1, 1):
    face.append(F.box(root, "nostril%d" % s, s * 0.45, 0.35, 95.55, 0.4, 0.3, 0.2, p["win_dark"]))
# ağız: üst / alt dudak saçağı, köşeler aşağı kıvrık; arada dişe benzeyen ayaklar + ışıklı dar pencereler
face.append(fprism("lip_u", [(-4.6, -0.3), (-2.0, 0.15), (0.0, 0.25), (2.0, 0.15), (4.6, -0.3), (4.6, 0.3), (2.0, 0.75), (0.0, 0.85), (-2.0, 0.75), (-4.6, 0.3)],
                   0.0, 1.0, D, z0=93.6))
face.append(fprism("lip_d", [(-4.2, 0.3), (-2.0, -0.05), (0.0, -0.15), (2.0, -0.05), (4.2, 0.3), (4.2, -0.3), (2.0, -0.7), (0.0, -0.8), (-2.0, -0.7), (-4.2, -0.3)],
                   0.0, 1.1, D, z0=89.1))
face.append(F.box(root, "mouth_back", 0.0, 0.02, 91.4, 8.6, 0.06, 4.2, p["win_dark"]))
NT = 9
for k in range(NT + 1):
    a = -4.0 + 8.0 * k / NT
    zt = 93.8 - 0.25 * (abs(a) / 4.0) ** 2
    face.append(F.box(root, "tooth%d" % k, a, 0.3, (zt + 89.4) / 2, 0.34, 0.55, zt - 89.4, B))
    face.append(fprism("tip%d" % k, [(-0.17, 0.0), (0.17, 0.0), (0.0, -0.45)], 0.05, 0.55, B, a0=a, z0=89.45))
    if k < NT:
        am = a + 4.0 / NT
        if rnd.random() < 0.75:
            lit.append(F.box(root, "mwin%d" % k, am, 0.08, 91.5, 8.0 / NT - 0.42, 0.04, 3.2, p["win_cold"]))
        face.append(F.box(root, "mbar%d" % k, am, 0.12, 91.5, 0.05, 0.05, 3.8, p["grate"]))
# çene çizgisi boruları (ağzın iki yanından yukarı, göz hizasında duvara girer)
for s in (-1, 1):
    pts = [F.at(s * 5.2, 0.0, 86.5), F.at(s * 5.2, 0.5, 86.5), F.at(s * 5.2, 0.5, 92.0), F.at(s * 5.5, 0.5, 97.0), F.at(s * 5.5, 0.0, 97.0)]
    AK.elbow(root, "jaw%d" % s, pts, 0.32, p, mat=p["apipe_gray"], bend=0.6, segs=8)
KK.merge(root, "face", face)
KK.merge(root, "face_lit", lit)
# çatıda org borusu demeti (arka ve yanlarda; ön yüz açık kalır), kubbe başlıklı, pas lekeli
org = []
rust = []
ZR = 112.0
slots = []
for k in range(9):
    slots.append((-4.4 + 8.8 * k / 8, 5.0))          # arka sıra
for k in range(5):
    slots.append((-5.0, -2.8 + 6.4 * k / 4 + 0.6))      # sol
    slots.append((5.0, -2.8 + 6.4 * k / 4 + 0.6))       # sağ
for i, (x, y) in enumerate(slots):
    r = 0.42 + 0.12 * ((i * 7) % 3) / 2
    hh = 5.0 + 11.0 * (0.5 + 0.5 * math.sin(i * 1.7)) * (1.0 if abs(x) < 4.6 else 0.7)
    org.append(PH.pipe(root, "op%d" % i, (x, y, ZR), (x, y, ZR + hh), r, p["apipe_gray"] if i % 3 else p["apipe"], segs=10))
    org.append(K.cyl(root, "opc%d" % i, (x, y, ZR + hh + r * 0.3), r, r * 0.6, p["apipe_gray"], segs=10, r2=r * 0.3))
    org.append(PH.pipe(root, "opb%d" % i, (x, y, ZR + hh * 0.45 - 0.08), (x, y, ZR + hh * 0.45 + 0.08), r + 0.05, p["iron"], segs=10))
    rust.append(((x, y, ZR + hh * 0.6), r, (0, 0, 1)))
AK.rust_spots(root, "orust", rust, p, rnd, org, n=36)
KK.merge(root, "roof_organ", org)
AK.lake_ctx(NAME, half=45)
AK.tower_finish(root, NAME, an, info, close_aim=(0, -10.0, 8.0))
