"""Su çarkı (mizuguruma): ahşap çark (2 jant, 6 kol, 12 kanat) + taş kanal + ahşap oluk (kakehi); sürekli döner.
Çark 6 katlı simetrik: 4 sn'de 60 derece döner -> döngü sonu görsel olarak birebir ilk kare (24 sn'de bir tur, ağır köy çarkı).
Kaynak: Konoha çevresi dere / tarla kenarı (refs/konoha Third_Training_Ground dere yatağı, refs/konoha_kat tarla kuşağı);
koyu ahşap + gri taş. Orijin = çark altı kanal tabanı ortası (zemin). Çark ekseni X.
Çarpışma: dayanaklar, kanal duvarları, oluk ayakları (-col) + çark hacmi silindir (-colonly). Su yüzeyi düz, hareketsiz.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
from mathutils import Vector, Matrix

NAME = "water_wheel"
N = 240
K.reset()
root = K.root(NAME)
m_wood = K.mat("M_wood_dark", (0.36, 0.24, 0.15))
m_wood2 = K.mat("M_wood_mid", (0.48, 0.34, 0.22))
m_wet = K.mat("M_wood_wet", (0.26, 0.18, 0.12), rough=0.45)
m_stone = K.mat("M_stone", (0.52, 0.49, 0.45))
m_stone2 = K.mat("M_stone_dark", (0.42, 0.40, 0.37))
m_iron = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)

R, W = 1.3, 0.7
AZ = R + 0.25            # eksen yüksekliği (çarkın altı kanala 0,05 m girer)
# --- taş kanal (çark altı) + düz su
CL = 4.2
for sx in (-1, 1):
    K.courses(root, "chw%d" % sx, (sx * (W / 2 + 0.35), 0, 0.3), (0.3, CL, 0.6), m_stone, m_stone2, block=(0.55, 0.3), axis='Y', seed=4 + sx)
    K.box(root, "chw%d-solid" % sx, (sx * (W / 2 + 0.35), 0, 0.3), (0.3, CL, 0.6), m_stone).name = "chw%d-colonly" % sx
K.box(root, "chbed", (0, 0, 0.02), (W + 0.4, CL, 0.04), m_stone2)
# --- dayanaklar (iki yanda A çerçeve) + eksen yatakları
for sx in (-1, 1):
    x = sx * (W / 2 + 0.35)
    for sy in (-1, 1):
        A.pipe(root, "leg%d%d" % (sx, sy), (x, sy * 0.75, 0.6), (x, sy * 0.06, AZ + 0.12), 0.07, m_wood, segs=6, col=True)
    K.box(root, "bear%d" % sx, (x, 0, AZ + 0.02), (0.22, 0.3, 0.22), m_wood2, col=True)
    K.box(root, "tie%d" % sx, (x, 0, 1.05), (0.1, 1.05, 0.1), m_wood)
    K.cyl(root, "bolt%d" % sx, (x + sx * 0.12, 0, AZ + 0.02), 0.04, 0.03, m_iron, segs=8, axis='X')
K.cyl(root, "axle", (0, 0, AZ), 0.07, W + 0.86, m_iron, segs=12, axis='X')
# --- oluk (kakehi): +Y'den gelip çarkın tepesinin biraz önüne su döker
FZ = AZ + R + 0.28
fy0, fy1 = 0.35, 3.25
K.box(root, "flume_floor", (0, (fy0 + fy1) / 2, FZ), (0.42, fy1 - fy0, 0.05), m_wet)
for sx in (-1, 1):
    K.box(root, "flume_side%d" % sx, (sx * 0.19, (fy0 + fy1) / 2, FZ + 0.12), (0.05, fy1 - fy0, 0.22), m_wood)
# oluk başı: taş set duvarı (oluk yamaç / teras suyundan beslenir: prop bir teras duvarına dayanır) + ağız
K.courses(root, "intake", (0, fy1 + 0.3, (FZ + 0.5) / 2), (1.6, 0.6, FZ + 0.5), m_stone, m_stone2, block=(0.5, 0.3), axis='X', seed=9)
K.box(root, "intake-solid", (0, fy1 + 0.3, (FZ + 0.5) / 2), (1.6, 0.6, FZ + 0.5), m_stone).name = "intake-colonly"
K.box(root, "intake_lip", (0, fy1 + 0.02, FZ + 0.1), (0.5, 0.06, 0.06), m_stone2)
for yy in (1.5, 2.8):
    for sx in (-1, 1):
        K.box(root, "fpost%d_%d" % (sx, int(yy * 10)), (sx * 0.17, yy, FZ / 2), (0.08, 0.08, FZ), m_wood, col=True)
    K.box(root, "fcross%d" % int(yy * 10), (0, yy, FZ - 0.06), (0.5, 0.08, 0.07), m_wood)
K.bevel_all(0.012)

# --- çark (dönen)
parts = []
for sx in (-1, 1):
    x = sx * W / 2
    ring = A.lathe(root, "rimtmp", [(R - 0.1, -0.04), (R, -0.04), (R, 0.04), (R - 0.1, 0.04)], m_wood2, segs=24, smooth=False)
    # lathe Z ekseninde -> X eksenine çevir; içi boş halka için iki silindir kabuk yerine: kenar halkası
    bpy.data.objects.remove(ring, do_unlink=True)
    import bmesh
    bm = bmesh.new()
    seg = 24
    for rr in ((R - 0.12, R),):
        vs = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            c, s = math.cos(a), math.sin(a)
            vs.append([bm.verts.new((x + dx, rr_ * c, AZ + rr_ * s)) for rr_, dx in ((rr[0], -0.04), (rr[1], -0.04), (rr[1], 0.04), (rr[0], 0.04))])
        for k in range(seg):
            a_, b_ = vs[k], vs[(k + 1) % seg]
            for q in range(4):
                bm.faces.new([a_[q], a_[(q + 1) % 4], b_[(q + 1) % 4], b_[q]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    parts.append(K.mesh_obj(root, "rim%d" % sx, bm, m_wood2))
    for k in range(6):
        a = 2 * math.pi * k / 6
        parts.append(K.box(root, "spoke%d_%d" % (sx, k), (x, math.cos(a) * R / 2, AZ + math.sin(a) * R / 2), (0.07, R - 0.05, 0.08), m_wood, rot=(a, 0, 0)))
    parts.append(K.cyl(root, "hub%d" % sx, (x, 0, AZ), 0.17, 0.14, m_wood2, segs=12, axis='X'))
for k in range(12):
    a = 2 * math.pi * (k + 0.5) / 12
    rc = R - 0.1
    parts.append(K.box(root, "pad%d" % k, (0, math.cos(a) * rc, AZ + math.sin(a) * rc), (W + 0.06, 0.34, 0.035), m_wet, rot=(a, 0, 0)))
    parts.append(K.box(root, "padrib%d" % k, (0, math.cos(a) * (R - 0.06), AZ + math.sin(a) * (R - 0.06)), (W - 0.02, 0.06, 0.05), m_wood, rot=(a, 0, 0)))
# taban (sole): jantlar + kanatlar + taban = gerçek kovalar (üstten dolan suyu aşağı taşır)
import bmesh as _bm
bm = _bm.new(); seg = 24; RS = R - 0.27
ra = [bm.verts.new((-W / 2, RS * math.cos(2 * math.pi * k / seg), AZ + RS * math.sin(2 * math.pi * k / seg))) for k in range(seg)]
rb = [bm.verts.new((W / 2, RS * math.cos(2 * math.pi * k / seg), AZ + RS * math.sin(2 * math.pi * k / seg))) for k in range(seg)]
for k in range(seg):
    bm.faces.new([ra[k], ra[(k + 1) % seg], rb[(k + 1) % seg], rb[k]])
_bm.ops.solidify(bm, geom=bm.faces[:], thickness=0.03)
parts.append(K.mesh_obj(root, "sole", bm, m_wet))
wheel = A.merge(root, "wheel", parts, bevel=0.008)
K.cyl(root, "wheel_vol", (0, 0, AZ), R, W + 0.1, m_wood, segs=16, axis='X').name = "wheel_vol-colonly"

# ---------------- su: oluk içi yüzey, oluk ucundan kovalara dökülen perde, inen kovalardan havuza dökülen perde,
# kanal yüzeyi, köpük çizgileri (akış yönünde kayar), dökülme yerinde genişleyen köpük halkaları
m_wa, m_foam = A.water_mats()
WZ = 0.24                                   # kanal su yüzeyi
K.box(root, "pool_water", (0, 0, WZ - 0.1), (W + 0.39, CL - 0.02, 0.2), m_wa)
FWZ = FZ + 0.1                              # oluk içi su yüzeyi
K.box(root, "flume_water", (0, (fy0 + fy1) / 2, FWZ - 0.035), (0.33, fy1 - fy0, 0.07), m_wa)
# oluk ucundan dökülen su (yatay hız 1,1 m/sn ile düşer; çarkın tepesinden hemen önceki kovaya)
top_pts = []
for i in range(9):
    t = 0.30 * i / 8
    top_pts.append((0, fy0 - 1.1 * t, FWZ - 0.03 - 4.9 * t * t))
pour, pour_path = A.ribbon(root, "pour", top_pts, 0.27, 0.04, m_wa, w_fn=lambda t: 1.0 - 0.15 * t)
# inen yandaki kovalardan havuza dökülen perde (kova ~ -40 derece)
ang = math.radians(-140)
sp0 = (0, R * 0.92 * math.cos(ang), AZ + R * 0.92 * math.sin(ang))
spill_pts = []
for i in range(7):
    t = i / 6
    spill_pts.append((0, sp0[1] - 0.18 * t, sp0[2] + (WZ - 0.01 - sp0[2]) * t * t * 0.6 + (WZ - 0.01 - sp0[2]) * t * 0.4))
spill, spill_path = A.ribbon(root, "spill", spill_pts, 0.5, 0.03, m_wa, w_fn=lambda t: 0.8 + 0.25 * t)
SIDE = Vector((-1, 0, 0))
fl_flume = A.Flow(None, root, "ff", A.Path([(0, fy1, FWZ), (0, fy0, FWZ)]), [(-0.1, 1.0), (0.0, 0.8), (0.1, 1.1)], 5, 1, m_foam, lift=0.0, side=SIDE)
fl_pour = A.Flow(None, root, "fp", pour_path, [(-0.06, 0.8), (0.07, 1.0)], 3, 6, m_foam, length=0.14, width=0.025, lift=0.021, fade=0.08, side=SIDE)
fl_chan = A.Flow(None, root, "fc", A.Path([(0, spill_pts[-1][1] + 0.1, WZ), (0, -CL / 2 + 0.05, WZ)]), [(-0.3, 1.0), (-0.12, 1.3), (0.08, 0.9), (0.27, 1.1)], 4, 2, m_foam,
                     length=0.22, width=0.035, lift=0.0, fade=0.3, side=SIDE)
FOAM_C = Vector((0, spill_pts[-1][1], WZ))
def foam_ring(name):
    bm = _bm.new(); seg = 20
    rr = [(0.17, 0.0), (0.21, 0.006), (0.25, 0.0)]
    rings = [[bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)] for r, z in rr]
    for a in range(2):
        for k in range(seg):
            bm.faces.new([rings[a][k], rings[a][(k + 1) % seg], rings[a + 1][(k + 1) % seg], rings[a + 1][k]])
    _bm.ops.solidify(bm, geom=bm.faces[:], thickness=0.004)
    o = K.mesh_obj(root, name, bm, m_foam)
    o.location = FOAM_C
    bpy.context.view_layer.update()
    return o

rig = A.Rig(root, NAME)
rig.bone("wheel", (-0.2, 0, AZ), (0.2, 0, AZ), roll_z=(0, 0, 1))
for fl in (fl_flume, fl_pour, fl_chan):
    fl.rig = rig
    fl.bones()
pour_b = A.path_chain(rig, "pour", pour_path, 4)
spill_b = A.path_chain(rig, "spill", spill_path, 3)
NR = 3
for i in range(NR):
    rig.bone("ring%d" % i, FOAM_C, FOAM_C + Vector((0, 0.05, 0)), roll_z=(0, 0, 1))
rig.done()
rig.bind_rigid(wheel, "wheel")
for fl in (fl_flume, fl_pour, fl_chan):
    fl.build()
A.bind_path_chain(rig, pour, pour_path, pour_b)
A.bind_path_chain(rig, spill, spill_path, spill_b)
for i in range(NR):
    rig.bind_rigid(foam_ring("foam_ring%d" % i), "ring%d" % i)

def pose(f, ph):
    out = {"wheel": (0, ph / 6.0, 0)}   # 4 sn'de 60 derece (6 katlı simetri)
    for fl in (fl_flume, fl_pour, fl_chan):
        fl.pose(f, N, out)
    for i, b in enumerate(pour_b):     # dökülen perde hafif titrer
        out[b] = (math.radians(0.8 + 0.5 * i) * math.sin(8 * ph + i * 0.9), 0, math.radians(0.6 * i) * math.sin(6 * ph - i))
    for i, b in enumerate(spill_b):
        out[b] = (math.radians(1.2 + 0.6 * i) * math.sin(6 * ph + i * 1.1), 0, math.radians(1.0) * math.sin(10 * ph - i))
    for i in range(NR):                # köpük halkası: doğar, büyür, sonda yüzeyin altına iner
        u = (2 * f / N + i / NR) % 1.0
        sc = 0.15 + 1.6 * (1 - (1 - u) ** 2)
        dz = -0.03 * max(0.0, (u - 0.7) / 0.3) ** 2
        out["ring%d" % i] = {'mat': Matrix.Translation(FOAM_C + Vector((0, 0, dz))) @ Matrix.Rotation(i * 0.7, 4, 'Z'), 'scale': (sc, sc, 1.0)}
    return out

rig.animate(N, pose)
A.finish_anim(root, NAME, rig, N, check_frames=(0, 60, 120, 180, 240), view=(70, 22), zoom=0.8)
