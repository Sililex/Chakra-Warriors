"""A-M4 Ame sarmal çelik merdiven (K0 -> K1, 6,4 m): orta direk çevresinde dönen ızgara basamaklar.
Kaynak: plan A-M4 (Kumo/Ame: silindir gövde dışında dönen, metal korkuluklu, 1,2 m+ genişlik), refs/ame/Amegakure.png
(kulelere eklenmiş çelik yapılar). Ölçü: rıht 0,16, basış 0,34 (yürüme çizgisi r = 1,2 m'de), 12 rıhtta bir 2,4 m'lik yay
sahanlık, 40 rıht; kat arası boş yükseklik ≥ 2,1 m (her turda 2,2 m yükselir). Üstte 2,4 x 2,4 çıkış sahanlığı +X'e açılır
(K1 balkonu / ızgara yola bağlanır), altta beton taban. Çarpışma: basamak çizgisini izleyen eğik sarmal rampa (-colonly),
sahanlıklar düz. Hareket: tepe direğinde kafes lamba salınır, basamak dış kenarından iki damla düşer. Orijin: direk dibi z=0."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _ame_kit as AK
from mathutils import Vector

NAME = "ame_spiral_stair_metal"
K.reset()
root = K.root(NAME)
p = AK.pal()
an = KK.Anim(root, NAME)
RI, RO, RW = 0.28, 2.0, 1.2
RISE, TREAD = 0.16, 0.34
DA = TREAD / RW
LA = 2.4 / RW
seq = []          # (tip, açı0, açı1, z)  tip 't' basamak (z = basış kotu), 'l' sahanlık
plan_ = [12, 'L', 12, 'L', 12, 'L', 4]
a = 0.0; z = 0.0
for item in plan_:
    if item == 'L':
        seq.append(('l', a, a + LA, z)); a += LA
    else:
        for k in range(item):
            z += RISE
            seq.append(('t', a, a + DA, z)); a += DA
ZTOP = z
rot0 = -a                      # son basamak +X ekseninde bitsin
seq = [(t, a0 + rot0, a1 + rot0, zz) for (t, a0, a1, zz) in seq]
objs = []


def sector(name, a0, a1, z, r0, r1, th, mat, n=None):
    n = n or max(2, int((a1 - a0) / 0.12))
    bm = bmesh.new()
    pts = [(r0 * math.cos(a0 + (a1 - a0) * i / n), r0 * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    pts += [(r1 * math.cos(a1 - (a1 - a0) * i / n), r1 * math.sin(a1 - (a1 - a0) * i / n)) for i in range(n + 1)]
    return K.poly_prism(root, name, pts, z - th, z, mat)


for i, (t, a0, a1, zz) in enumerate(seq):
    if t == 't':
        objs.append(sector("tr%d" % i, a0, a1 + 0.02, zz, RI, RO, 0.05, p["grate"], n=2))
        # basamak altı taşıyıcı kol (direkten dışa) + ön kenar lama
        am = (a0 + a1) / 2
        objs.append(PH.beam(root, "arm%d" % i, (RI * math.cos(am), RI * math.sin(am), zz - 0.1), (RO * math.cos(am), RO * math.sin(am), zz - 0.1), 0.05, 0.08, p["iron"]))
        objs.append(PH.beam(root, "nose%d" % i, (RI * math.cos(a0), RI * math.sin(a0), zz - 0.03), (RO * math.cos(a0), RO * math.sin(a0), zz - 0.03), 0.03, 0.06, p["steel"]))
    else:
        objs.append(sector("ld%d" % i, a0, a1, zz, RI, RO, 0.06, p["grate"]))
        for k in range(3):
            am = a0 + (a1 - a0) * (k + 0.5) / 3
            objs.append(PH.beam(root, "larm%d_%d" % (i, k), (RI * math.cos(am), RI * math.sin(am), zz - 0.12), (RO * math.cos(am), RO * math.sin(am), zz - 0.12), 0.05, 0.1, p["iron"]))
# orta direk + taban
objs.append(K.cyl(root, "pole", (0, 0, ZTOP / 2 + 1.3), RI, ZTOP + 2.6, p["steel"], segs=16))
K.cyl(root, "base", (0, 0, -0.15), RO + 0.4, 0.3, p["conc"], segs=24, col=True)
# dış korkuluk: el tutamağı sarmal boru + dikmeler (yürüme yüzü + 1,1)
hp = []
for i, (t, a0, a1, zz) in enumerate(seq):
    n = 1 if t == 't' else 6
    for k in range(n):
        aa = a0 + (a1 - a0) * k / n
        hp.append(Vector(((RO - 0.06) * math.cos(aa), (RO - 0.06) * math.sin(aa), zz + 1.1)))
    if t == 't' and i % 2 == 0 or t == 'l':
        objs.append(PH.pipe(root, "post%d" % i, ((RO - 0.06) * math.cos(a0), (RO - 0.06) * math.sin(a0), zz), ((RO - 0.06) * math.cos(a0), (RO - 0.06) * math.sin(a0), zz + 1.1), 0.025, p["iron"], segs=5))
hp.append(Vector(((RO - 0.06) * math.cos(seq[-1][2]), (RO - 0.06) * math.sin(seq[-1][2]), ZTOP + 1.1)))
A.tube(root, "handrail", hp, 0.035, p["iron"], segs=6)
mid = [q - Vector((0, 0, 0.55)) for q in hp]
A.tube(root, "midrail", mid, 0.025, p["iron"], segs=5)
# korkuluk çarpışması: dış kenar boyunca ince duvar parçaları
for i in range(0, len(hp) - 1, 2):
    q0 = hp[i]; q1 = hp[min(i + 2, len(hp) - 1)]
    PH.rail_col(root, "rc%d" % i, [q0 - Vector((0, 0, 1.1)), q1 - Vector((0, 0, 1.1))], h=1.1)
# çarpışma rampası: sarmal bant (basamak boyunca eğimli, sahanlıkta düz)
bm = bmesh.new()
rows = []
zc = 0.0
pts = [(seq[0][1], 0.0)]
for (t, a0, a1, zz) in seq:
    if t == 't':
        pts.append((a1, zz))
    else:
        pts.append((a0, zz)); pts.append((a1, zz))
for (aa, zz) in pts:
    rows.append([bm.verts.new((r * math.cos(aa), r * math.sin(aa), zz + dz)) for r, dz in ((RI, 0.0), (RO, 0.0), (RO, -0.25), (RI, -0.25))])
for i in range(len(rows) - 1):
    for q in range(4):
        bm.faces.new([rows[i][q], rows[i][(q + 1) % 4], rows[i + 1][(q + 1) % 4], rows[i + 1][q]])
bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
me = bpy.data.meshes.new("helix_ramp"); bm.to_mesh(me); bm.free()
o = bpy.data.objects.new("helix_ramp-colonly", me); K._link(o, root)
# üst çıkış sahanlığı (+X yönünde, son basamaktan sonra)
AK.grate_deck(root, "top", (RO / 2 + 1.0, 1.2 - 0.0, ZTOP), 2.4 + RO / 2, 2.4, 0.0, p) if False else None
cx = 0.9 + 1.2
AK.grate_deck(root, "top", (cx, 1.0, ZTOP), 2.4, 2.4, 0.0, p)
for (x, y) in ((cx - 1.15, 2.15), (cx + 1.15, 2.15), (cx + 1.15, -0.15)):
    objs.append(K.box(root, "tcol%d%d" % (int(x * 10), int(y * 10)), (x, y, ZTOP / 2 - 0.1), (0.14, 0.14, ZTOP - 0.2), p["steel"]))
# giriş: son basamaktan +Y yönünde (y=-0,2 kenarının x<RO kısmı açık); çıkış: +X kenarı açık
AK.rails_path(root, "trail", [(cx - 1.2, 0.1, ZTOP), (cx - 1.2, 2.2, ZTOP), (cx + 1.2, 2.2, ZTOP)], p)
AK.rails_path(root, "trail2", [(RO + 0.02, -0.2, ZTOP), (cx + 1.2, -0.2, ZTOP)], p)
# tepe lamba
hook = PH.bracket(root, "lbr", (RI * 0.0 + 0.2, 0.0, ZTOP + 2.4), (1, 0, 0), p["iron"], reach=0.6)
AK.cage_lamp(an, root, "lamp", hook, p, cord=0.25)
# damlalar: iki basamağın dış kenarından zemine
dr = KK.Drips(an, p)
for j, idx in enumerate((6, 30)):
    t, a0, a1, zz = [s_ for s_ in seq if s_[0] == 't'][idx]
    am = (a0 + a1) / 2
    dr.add(((RO - 0.05) * math.cos(am), (RO - 0.05) * math.sin(am), zz - 0.06), 0.0, n=2, k=1, phase=j * 0.5, r=0.028)
KK.merge(root, "frame", objs)
c = PH.ctx_root(NAME)
K.box(c, "_ctx_k1", (cx + 2.4, 1.0, ZTOP - 0.1), (2.4, 2.4, 0.2), p["conc"])
print("SPIRAL", "risers=%d" % sum(1 for s_ in seq if s_[0] == 't'), "turn_rise=%.2f" % (2 * math.pi * 1.92 / (12 * DA + LA)), "ztop=%.2f" % ZTOP)
an.build()
KK.finish(root, NAME, an, check_frames=(0, 60, 120, 180), view=(30, 20), zoom=0.7)
