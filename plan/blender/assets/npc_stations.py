"""CW05 NPC iş istasyonları (B grubu): çalışanın durduğu / iş yaptığı yerin kendisi. ≤4000 üçgen, çarpışmalı.
Kullanım: blender -b --python npc_stations.py -- [ad ...]
Orijin = zeminde istasyonun önü ortası; çalışan +Y'deki işe bakar (Blender +Y = Godot -Z). Çarpışma: görselin kendi katı
parçaları (-col); yaprak, bez, ip, fide süs (geçilir). Hareket: tek aksiyon "<asset>_loop" (240 kare, 60 FPS).
Yerleştirme oyun kodunun işi (ör. "gerçek tarla yoksa fide yatağı konmaz"); bu dosya yalnız modeli üretir.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _npc_kit as NK
from _npc_kit import K, A, Vector, Matrix
import bpy

B = {}


def item(fn):
    B["npc_st_" + fn.__name__] = fn
    return fn


def sway(ax, az, kx=1, kz=1, p=0.0):
    return lambda ph: (math.radians(ax) * math.sin(kx * ph + p), 0.0, math.radians(az) * math.sin(kz * ph + p + 1.1))


def finish(root, name, rig=None, frames=(0, 60, 120, 180)):
    t = NK.eval_tris(root)
    print("NPC_ST", name, "tris=%d" % t, "OK" if t <= 4000 else "OVER")
    NK.record(name, tris=t, budget=4000, anims=[name + "_loop"] if rig else [],
              cols=len([o for o in root.children_recursive if o.name.endswith("-col") or o.name.endswith("-colonly")]))
    if rig is not None:
        A.finish_anim(root, name, rig, NK.N, check_frames=frames, view=(30, 25))
    else:
        K.finish(root, name)


def leaf(parent, name, c, size, rot, mat):
    """Alçak çokgen yaprak (5 köşe: sap + iki loblu uç), yatık; rot = (yön, eğim)."""
    import bmesh
    bm = bmesh.new()
    pts = [(0, -0.5), (0.32, -0.05), (0.22, 0.32), (0, 0.5), (-0.22, 0.32), (-0.32, -0.05)]
    vs = [bm.verts.new((x * size, y * size, 0)) for x, y in pts]
    bm.faces.new(vs)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.003)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rot[1], 3, 'X') @ Matrix.Rotation(rot[0], 3, 'Z'), verts=bm.verts)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rot[0], 3, 'Z'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(c), verts=bm.verts)
    return K.mesh_obj(parent, name, bm, mat)


# ====================================================================== süpürme eşiği
@item
def sweep_corner():
    """Dükkân önü taş eşik köşesi (Konoha ramen sokağı; Ame / Shimo aynı iş): iki kademeli kesme taş eşik (alt sahanlık +
    kapı eşiği), köşede ahşap dikme dibi ve taş pabuç, köşeye süpürülmüş yaprak öbeği (kahverengi-turuncu-sarı), etrafa
    dağılmış yapraklar — gevşek olanlar rüzgârda kıpırdar. Süpürgeci eşiğin önünde (+Y'ye bakar) çalışır."""
    n = "npc_st_sweep_corner"; r = NK.new(n); m = NK.P()
    K.box(r, "slab", (0, 0.85, 0.07), (2.4, 0.9, 0.14), m["stone"], col=True)
    K.box(r, "sill", (0, 1.15, 0.21), (2.2, 0.3, 0.14), m["stone_d"], col=True)
    for i in range(4):
        K.box(r, "joint%d" % i, (-0.9 + 0.6 * i, 0.85, 0.141), (0.012, 0.9, 0.002), m["stone_d"])
    K.box(r, "post_foot", (1.05, 1.15, 0.33), (0.26, 0.26, 0.10), m["stone"], col=True)
    K.box(r, "post", (1.05, 1.15, 0.86), (0.18, 0.18, 1.0), m["wood_d"], col=True)
    K.box(r, "wall", (0.0, 1.32, 0.86), (2.0, 0.06, 1.0), m["plaster"], col=True)
    K.box(r, "kick", (0.0, 1.28, 0.32), (2.0, 0.04, 0.08), m["wood_d"])
    rnd = random.Random(7)
    cols = [m["leaf_y"], m["clay"], K.mat("M_npc_leaf_red", (0.72, 0.24, 0.12)), K.mat("M_npc_leaf_gold", (0.90, 0.72, 0.22))]
    pc = Vector((0.75, 0.62, 0.14))
    NK.lathe(r, "pile", [(0.0, 0.0), (0.34, 0.0), (0.26, 0.05), (0.14, 0.09), (0.0, 0.11)], m["soil"], segs=10, center=pc)
    for i in range(46):
        a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(0, 0.3)
        h = 0.11 * max(0.0, 1 - (d / 0.34) ** 2) + 0.004
        leaf(r, "pl%d" % i, (pc.x + d * math.cos(a), pc.y + d * math.sin(a), pc.z + h), rnd.uniform(0.05, 0.08),
             (rnd.uniform(0, 6.3), rnd.uniform(-0.5, 0.5)), cols[i % 4])
    loose = []
    for i in range(14):
        x = rnd.uniform(-1.1, 0.4); y = rnd.uniform(0.45, 1.25)
        z = 0.143 if y < 1.0 else 0.283
        o = leaf(r, "ll%d" % i, (0, 0, 0), rnd.uniform(0.05, 0.075), (rnd.uniform(0, 6.3), 0.0), cols[(i + 1) % 4])
        o.location = (x, y, z + 0.007)
        loose.append(o)
    for i in range(10):   # zeminde (sahanlık önü) birkaç yaprak
        leaf(r, "lg%d" % i, (rnd.uniform(-1.2, 1.2), rnd.uniform(-0.3, 0.35), 0.003), rnd.uniform(0.05, 0.075), (rnd.uniform(0, 6.3), 0.0), cols[i % 4])
    rig = NK.swing_rig(r, n, [dict(bone="loose%d" % i, pivot=tuple(o.location), tail=(0, 0, 0.05), objs=[o],
                                   fn=(lambda k: (lambda ph: (math.radians(9) * max(0.0, math.sin(2 * ph + k)) ** 2,
                                                              math.radians(14) * math.sin(ph + k * 1.7), 0.0)))(i * 0.8))
                              for i, o in enumerate(loose)])
    finish(r, n, rig)


# ====================================================================== çöl su teslim noktası
@item
def water_desert():
    """Çöl su teslim noktası (Suna sarnıcının gölge tarafı): çölde açık su yok — su yalnız kapta. Ahşap ızgara altlık
    üstünde 5 büyük toprak küp (ahşap kapaklı, ikisi bezle bağlı), birinin kapağı açık (içinde su yüzü), önde 3 küçük
    taşıma testisi; iki direk arasında gerili gölgelik bezi (rüzgârda dalgalanır), direkte asılı kepçe (hishaku).
    Kuyunun / sarnıç ağzının önü açık kalsın diye istasyon tek yanlı."""
    n = "npc_st_water_desert"; r = NK.new(n); m = NK.P()
    K.box(r, "pallet", (0, 1.0, 0.06), (2.4, 1.1, 0.12), m["wood"], col=True)
    for i in range(5):
        K.box(r, "slat%d" % i, (-1.0 + 0.5 * i, 1.0, 0.125), (0.42, 1.1, 0.012), m["wood_l"])
    prof = [(0.0, 0.0), (0.14, 0.0), (0.24, 0.12), (0.27, 0.32), (0.22, 0.55), (0.16, 0.62), (0.17, 0.66)]
    for i, x in enumerate((-0.85, -0.28, 0.29, 0.86)):
        y = 1.0 + (0.15 if i % 2 else -0.12)
        c = (x, y, 0.13)
        NK.lathe(r, "jar%d" % i, prof, m["clay"], segs=12, center=c, cap=(i != 2))
        K.cyl(r, "jarcol%d" % i, (x, y, 0.13 + 0.33), 0.25, 0.66, None, segs=8, col=False).name = "jarcol%d-colonly" % i
        if i == 2:
            NK.lathe(r, "water%d" % i, [(0.0, 0.5), (0.2, 0.5)], m["water"], segs=12, center=c, cap=False)
            NK.lathe(r, "inside%d" % i, [(0.15, 0.66), (0.19, 0.55), (0.2, 0.5)], m["clay"], segs=12, center=c, cap=False)
            K.cyl(r, "lid_off", (x + 0.32, y - 0.32, 0.14 + 0.02), 0.19, 0.03, m["wood_l"], segs=12)
        else:
            K.cyl(r, "lid%d" % i, (x, y, 0.13 + 0.68), 0.19, 0.03, m["wood_l"], segs=12)
            K.cyl(r, "knob%d" % i, (x, y, 0.13 + 0.71), 0.03, 0.04, m["wood_d"], segs=8)
            if i in (0, 3):
                NK.lathe(r, "cloth%d" % i, [(0.0, 0.78), (0.2, 0.72), (0.215, 0.66), (0.20, 0.60)], m["white"], segs=12, center=(x, y, 0.13), cap=False)
                NK.loft(r, "tie%d" % i, [NK.ell((x, y, 0.13 + 0.63), 0.205, 0.205, 12), NK.ell((x, y, 0.13 + 0.65), 0.205, 0.205, 12)], m["rope"], cap0=False, cap1=False)
    small = [(0.0, 0.0), (0.07, 0.0), (0.11, 0.08), (0.11, 0.17), (0.05, 0.27), (0.04, 0.32), (0.05, 0.34)]
    for i, x in enumerate((-0.5, -0.2, 0.15)):
        NK.lathe(r, "pitcher%d" % i, small, m["adobe_d"], segs=10, center=(x, 0.25, 0.0), cap=True)
    # gölgelik: arkadaki iki direk + öne eğik bez (sarnıç ağzı istasyonun önünde açık)
    for s in (-1, 1):
        K.box(r, "pole%d" % s, (s * 1.25, 1.65, 1.15), (0.09, 0.09, 2.3), m["wood_d"], col=True)
        K.box(r, "polefoot%d" % s, (s * 1.25, 1.65, 0.1), (0.24, 0.24, 0.2), m["adobe"], col=True)
    K.box(r, "beam", (0, 1.65, 2.25), (2.7, 0.08, 0.08), m["wood_d"])
    cl = A.cloth(r, "shade", 2.5, 1.3, 6, 4, [m["beige"]], thick=0.008, origin=(0, 1.66, 2.22))
    # bezi öne-aşağı yatır: üst kenar kirişte, alt kenar önde 1,9 m'de (ön köşeler iple kazığa)
    for v in cl.data.vertices:
        t = (2.22 - v.co.z) / 1.3
        v.co.y = 1.66 - t * 1.15
        v.co.z = 2.22 - t * 0.35 - 0.12 * math.sin(math.pi * t)
    for s in (-1, 1):
        NK.tube(r, "guy%d" % s, [(s * 1.25, 0.51, 1.87), (s * 1.45, -0.2, 0.0)], 0.006, m["rope"], 3)
        K.box(r, "stake%d" % s, (s * 1.45, -0.2, 0.06), (0.05, 0.05, 0.12), m["wood_d"])
    NK.tube(r, "peg", [(1.2, 1.6, 1.4), (1.2, 1.5, 1.42)], 0.012, m["wood_d"], 4)
    lad = [NK.rod(r, "ladle_h", (1.2, 1.5, 1.42), (1.2, 1.5, 1.0), 0.008, m["bamboo"], segs=5),
           NK.lathe(r, "ladle_c", [(0, 0), (0.04, 0), (0.042, 0.07), (0.036, 0.07), (0.034, 0.008), (0, 0.008)], m["wood_l"], segs=8, center=(1.2, 1.46, 0.93), cap=False)]
    rig = A.Rig(r, n)
    top = 2.22
    rows = []
    for j in range(4):
        rows.append(rig.chain("sh%d_" % j, (-0.94 + 0.625 * j, 1.66, top), (0, -1.15, -0.35), 1.2, 3, roll_z=(0, 0, 1)))
    rig.bone("ladle", (1.2, 1.5, 1.42), (1.2, 1.5, 1.22))
    rig.done()

    def fn(p):
        a = (p.x + 0.94) / 0.625
        dy = 1.66 - p.y
        k = dy / (1.15 / 3 * 1.0) * 1.0
        return a, k
    rig.bind_grid(cl, rows, fn)
    lad_o = NK.join(r, "ladle", lad)
    rig.bind_rigid(lad_o, "ladle")

    def pose(f, ph):
        out = {}
        for j, row in enumerate(rows):
            for k, b in enumerate(row):
                out[b] = (math.radians(2.5 * (k + 1)) * math.sin(2 * ph - 0.7 * k + 0.5 * j), 0.0, math.radians(1.2) * math.sin(ph + j))
        out["ladle"] = (math.radians(3) * math.sin(ph), 0.0, math.radians(2) * math.sin(2 * ph + 0.4))
        return out
    rig.animate(NK.N, pose)
    finish(r, n, rig)


# ====================================================================== balık temizleme tezgâhı
@item
def fish_table():
    """Balık temizleme tezgâhı (Kiri / Nami iskelesi): kalın tahta tezgâh (ön kenarı su oluğuna eğik, oluk ağzı yanda),
    sehpa ayaklar, üstte kesme tahtası + 3 balık (biri yarılmış) + deba bıçağı; yanında içi su dolu yarım fıçı ve içi pul /
    sakatat dolu kova; tezgâh yanındaki çivide asılı tenugui havlu rüzgârda dalgalanır. Çalışan +Y'ye bakar."""
    n = "npc_st_fish_table"; r = NK.new(n); m = NK.P()
    W, D, H = 1.6, 0.7, 0.86
    cy = 0.75
    K.box(r, "top", (0, cy, H - 0.04), (W, D, 0.08), m["wood_l"], col=True)
    K.box(r, "lip", (0, cy + D / 2 - 0.02, H + 0.02), (W, 0.04, 0.05), m["wood"])
    for s in (-1, 1):
        K.box(r, "trestle%d" % s, (s * 0.6, cy, H / 2 - 0.04), (0.08, D - 0.1, H - 0.08), m["wood"], col=True)
        K.box(r, "foot%d" % s, (s * 0.6, cy, 0.04), (0.12, D, 0.08), m["wood_d"])
    K.box(r, "stretch", (0, cy, 0.25), (1.2, 0.06, 0.08), m["wood"])
    K.box(r, "gutter", (-W / 2 - 0.1, cy, H - 0.07), (0.26, 0.12, 0.04), m["wood_d"])
    K.box(r, "board", (0.1, cy - 0.02, H + 0.02), (0.6, 0.36, 0.04), m["wood"])

    def fish(name, c, L, ang, split=False):
        prof = [(0, 0), (0.25, 0.18), (0.5, 0.25), (0.75, 0.18), (0.92, 0.05), (1.0, 0)]
        rings = []
        for t, rr in prof:
            rings.append([Vector((t * L - L / 2, rr * L * 0.35 * math.cos(a), rr * L * 0.22 * (math.sin(a) + 1.0)))
                          for a in [2 * math.pi * k / 6 for k in range(6)]])
        rings = [[Matrix.Rotation(ang, 3, 'Z') @ p + Vector(c) for p in rg] for rg in rings]
        o = NK.loft(r, name, rings[1:-1], m["fish"], cap0=True, cap1=True)
        NK.leaf_blade(r, name + "_tail", Matrix.Rotation(ang, 3, 'Z') @ Vector((L * 0.45, 0, L * 0.05)) + Vector(c),
                      Matrix.Rotation(ang, 3, 'Z') @ Vector((1, 0, 0.1)), L * 0.25, L * 0.25, m["fish_d"], twist=math.pi / 2)
        if split:
            K.box(r, name + "_cut", Vector(c) + Vector((0, 0, L * 0.11)), (L * 0.5, 0.01, 0.006), K.mat("M_npc_fish_flesh", (0.90, 0.50, 0.45)), rot=(0, 0, ang))
        return o
    fish("fishA", (0.05, cy - 0.03, H + 0.04), 0.34, 0.15, split=True)
    fish("fishB", (-0.45, cy + 0.1, H), 0.30, -0.3)
    fish("fishC", (-0.5, cy - 0.12, H), 0.28, 0.4)
    K.box(r, "knife_h", (0.35, cy - 0.16, H + 0.05), (0.12, 0.022, 0.02), m["wood_d"], rot=(0, 0, 0.3))
    K.box(r, "knife_b", (0.47, cy - 0.12, H + 0.047), (0.16, 0.045, 0.004), m["steel"], rot=(0, 0, 0.3))
    # yarım fıçı (su) + kova (pul / sakatat)
    tx, ty = 1.15, cy
    NK.lathe(r, "tub", [(0.0, 0.0), (0.3, 0.0), (0.34, 0.42), (0.31, 0.42), (0.28, 0.03), (0.0, 0.03)], m["wood"], segs=14, center=(tx, ty, 0), cap=False, smooth=False)
    K.cyl(r, "tubcol", (tx, ty, 0.21), 0.34, 0.42, None, segs=10).name = "tubcol-colonly"
    for z in (0.08, 0.34):
        NK.loft(r, "tubhoop%d" % int(z * 100), [NK.ell((tx, ty, z), 0.307 + 0.1 * z, 0.307 + 0.1 * z, 14), NK.ell((tx, ty, z + 0.03), 0.31 + 0.1 * z, 0.31 + 0.1 * z, 14)], m["bamboo_d"], cap0=False, cap1=False)
    NK.lathe(r, "tubwater", [(0, 0.34), (0.32, 0.34)], m["water"], segs=14, center=(tx, ty, 0), cap=False)
    fish("fishD", (tx + 0.05, ty, 0.345), 0.24, 1.2)
    bx, by = -1.05, cy - 0.25
    NK.lathe(r, "pail", [(0.0, 0.0), (0.14, 0.0), (0.16, 0.28), (0.145, 0.28), (0.13, 0.02), (0, 0.02)], m["wood_l"], segs=10, center=(bx, by, 0), cap=False, smooth=False)
    NK.lathe(r, "guts", [(0, 0.2), (0.14, 0.19)], K.mat("M_npc_guts", (0.55, 0.28, 0.25), rough=0.4), segs=10, center=(bx, by, 0), cap=False)
    # havlu: tezgâh sağ ucundaki çividen sarkar
    K.box(r, "nail", (W / 2 + 0.01, cy - 0.2, H - 0.06), (0.03, 0.012, 0.012), m["iron"])
    tw = A.cloth(r, "towel", 0.16, 0.42, 2, 4, [m["white"]], thick=0.004, origin=(0, 0, 0))
    tw.rotation_euler = (0, 0, math.pi / 2)
    tw.location = (W / 2 + 0.025, cy - 0.2, H - 0.05)
    bpy.context.view_layer.update()
    tw.data.transform(tw.matrix_basis); tw.matrix_basis.identity()
    K.box(r, "towel_stripe", (W / 2 + 0.03, cy - 0.2, H - 0.40), (0.006, 0.16, 0.03), m["indigo"])
    stripe = bpy.data.objects["towel_stripe"]
    rig = A.Rig(r, n)
    top = Vector((W / 2 + 0.025, cy - 0.2, H - 0.05))
    ch = rig.chain("tw", top, (0, 0, -1), 0.42, 3)
    rig.done()
    rig.bind_grid(tw, [ch], lambda p: (0.0, (top.z - p.z) / 0.14))
    rig.bind_grid(stripe, [ch], lambda p: (0.0, (top.z - p.z) / 0.14))
    rig.animate(NK.N, lambda f, ph: {b: (math.radians(-3 - 4 * (k + 1) * (0.5 + 0.5 * math.sin(2 * ph - 0.8 * k))), 0.0,
                                         -math.radians(3 * (k + 1)) * (0.5 + 0.5 * math.sin(ph - 0.6 * k))) for k, b in enumerate(ch)})
    finish(r, n, rig)


# ====================================================================== erzak istif noktası
@item
def supply_stack():
    """Erzak istif noktası (Kumo halatçı istasyonu / Yu / kırsal): üst üste pirinç balyaları (tawara: hasır silindir,
    üç ip kuşağı, uç kapakları), çıtalı sandıklar, bağlı çuval, yük halatı kangalı; dikmeye çakılı sayım tahtası ve
    çividen sarkan ahşap sayım etiketleri (fuda) ipleriyle sallanır. Kasalar kaya tarafına konur: arka yüz düz."""
    n = "npc_st_supply_stack"; r = NK.new(n); m = NK.P()

    def tawara(name, c, L=0.75, R=0.24, axis='X', col=True):
        o = K.cyl(r, name, c, R, L, m["straw"], segs=10, axis=axis, col=col)
        for k, t in enumerate((-0.32, 0.0, 0.32)):
            off = Vector((t * L, 0, 0)) if axis == 'X' else Vector((0, t * L, 0))
            K.cyl(r, name + "_b%d" % k, Vector(c) + off, R + 0.008, 0.035, m["rope"], segs=10, axis=axis)
        for s in (-1, 1):
            off = Vector((s * L / 2, 0, 0)) if axis == 'X' else Vector((0, s * L / 2, 0))
            K.cyl(r, name + "_cap%d" % s, Vector(c) + off, R * 0.85, 0.04, m["straw_d"], segs=10, axis=axis)
        return o
    tawara("bale1", (-0.45, 1.0, 0.24))
    tawara("bale2", (0.35, 1.0, 0.24))
    tawara("bale3", (-0.05, 1.0, 0.68))
    for i, (x, y, z, s) in enumerate(((1.15, 0.95, 0.0, 0.5), (1.15, 0.95, 0.42, 0.4))):
        K.box(r, "crate%d" % i, (x, y, z + s * 0.42), (s * 1.1, s * 1.0, s * 0.84), m["wood_l"], col=True)
        for sx in (-1, 1):
            K.box(r, "cpost%d%d" % (i, sx), (x + sx * s * 0.53, y - s * 0.5, z + s * 0.42), (0.04, 0.02, s * 0.84), m["wood"])
        K.box(r, "cbelt%d" % i, (x, y - s * 0.5 - 0.005, z + s * 0.42), (s * 1.1, 0.02, 0.05), m["wood"])
    NK.lathe(r, "sack", [(0, 0), (0.2, 0.02), (0.24, 0.2), (0.18, 0.4), (0.06, 0.48), (0.05, 0.53), (0.09, 0.6), (0, 0.62)], m["beige"], segs=10, center=(-1.1, 0.85, 0))
    K.cyl(r, "sackcol", (-1.1, 0.85, 0.25), 0.22, 0.5, None, segs=8).name = "sackcol-colonly"
    NK.loft(r, "sacktie", [NK.ell((-1.1, 0.85, 0.49), 0.062, 0.062, 8), NK.ell((-1.1, 0.85, 0.52), 0.062, 0.062, 8)], m["rope"], cap0=False, cap1=False)
    rope = []
    for k in range(4):
        rope.append([(-0.55 + 0.21 * math.cos(2 * math.pi * i / 12) * (1 - 0.12 * k), 0.25 + 0.21 * math.sin(2 * math.pi * i / 12) * (1 - 0.12 * k), 0.03 + 0.045 * k) for i in range(13)])
    for k, pts in enumerate(rope):
        NK.tube(r, "coil%d" % k, pts, 0.022, m["rope"], 5)
    # sayım tahtası + sallanan etiketler
    K.box(r, "post", (1.85, 1.2, 0.85), (0.1, 0.1, 1.7), m["wood_d"], col=True)
    K.box(r, "board", (1.85, 1.14, 1.35), (0.5, 0.03, 0.36), m["wood_l"])
    for i in range(4):
        K.box(r, "mark%d" % i, (1.68 + 0.1 * i, 1.12, 1.42), (0.012, 0.004, 0.12), m["ink"])
    tags = []
    for i in range(4):
        x = 1.67 + 0.12 * i
        K.box(r, "pin%d" % i, (x, 1.12, 1.17), (0.012, 0.03, 0.012), m["iron"])
        tg = [NK.rod(r, "tcord%d" % i, (x, 1.11, 1.17), (x, 1.11, 1.10), 0.002, m["cord"], segs=3),
              K.box(r, "tag%d" % i, (x, 1.11, 1.04), (0.06, 0.008, 0.12), m["wood_l"]),
              K.box(r, "tagink%d" % i, (x, 1.105, 1.05), (0.012, 0.002, 0.07), m["ink"])]
        tags.append((x, tg))
    rig = NK.swing_rig(r, n, [dict(bone="tag%d" % i, pivot=(x, 1.11, 1.17), tail=(0, 0, -0.12), objs=tg,
                                   fn=(lambda k: (lambda ph: (math.radians(7) * math.sin(ph + k), 0.0, math.radians(5) * math.sin(2 * ph + k * 1.3))))(i * 1.1))
                              for i, (x, tg) in enumerate(tags)])
    finish(r, n, rig)


# ====================================================================== fide yatağı
@item
def seed_bed():
    """Fide yatağı (Kusa / Oto kayıtlı tarla): ahşap çerçeveli yükseltilmiş yatak (2,4 x 1,0 m, 0,25 m), kabarık toprak,
    5 sıra x 8 fide öbeği, sıra başlarında bambu kazık ve aralarında gergin sıra ipi, yanda su teknesi (içi su) ve
    toprağa saplı küçük çapa. Fideler sıra sıra rüzgârla eğilir. Çalışan uzun kenarda (önde) eğilir."""
    n = "npc_st_seed_bed"; r = NK.new(n); m = NK.P()
    L, W, H = 2.4, 1.0, 0.25
    cy = 0.75
    for s in (-1, 1):
        K.box(r, "sideL%d" % s, (0, cy + s * (W / 2 - 0.03), H / 2), (L, 0.06, H), m["wood"], col=True)
        K.box(r, "sideW%d" % s, (s * (L / 2 - 0.03), cy, H / 2), (0.06, W - 0.12, H), m["wood"], col=True)
    for sx in (-1, 0, 1):
        for sy in (-1, 1):
            K.box(r, "stake%d%d" % (sx, sy), (sx * (L / 2 - 0.03), cy + sy * (W / 2 + 0.01), H / 2 + 0.03), (0.07, 0.03, H + 0.06), m["wood_d"])
    NK.loft(r, "soil", [NK.rect((0, cy, 0), L - 0.12, W - 0.12, z=H - 0.04), NK.rect((0, cy, 0), L - 0.16, W - 0.2, z=H + 0.01)], m["soil"], cap0=False)
    for j in range(5):
        y = cy - 0.36 + 0.18 * j
        K.box(r, "ridge%d" % j, (0, y, H + 0.015), (L - 0.2, 0.08, 0.02), K.mat("M_npc_soil_dark", (0.26, 0.19, 0.13)))
    rows = []
    rnd = random.Random(3)
    for j in range(5):
        y = cy - 0.36 + 0.18 * j
        objs = []
        for i in range(8):
            x = -1.0 + 0.285 * i
            for k in range(3):
                a = rnd.uniform(0, 6.28)
                objs.append(NK.leaf_blade(r, "f%d%d%d" % (j, i, k), (x, y, H + 0.02), (0.5 * math.cos(a), 0.5 * math.sin(a), 1.0),
                                          0.10 + 0.03 * rnd.random(), 0.035, m["leaf"] if k else m["leaf_d"]))
        rows.append(objs)
    for s in (-1, 1):
        for j in range(5):
            y = cy - 0.36 + 0.18 * j
            NK.rod(r, "peg%d%d" % (s, j), (s * 1.16, y, H - 0.02), (s * 1.16, y, H + 0.18), 0.008, m["bamboo"], segs=4)
    for j in (1, 3):
        y = cy - 0.36 + 0.18 * j
        NK.rod(r, "line%d" % j, (-1.16, y, H + 0.15), (1.16, y, H + 0.15), 0.0015, m["white"], segs=3)
    NK.lathe(r, "trough", [(0, 0), (0.25, 0.0), (0.3, 0.22), (0.27, 0.22), (0.23, 0.03), (0, 0.03)], m["wood_l"], segs=10, center=(1.6, cy, 0), cap=False, smooth=False)
    K.cyl(r, "troughcol", (1.6, cy, 0.11), 0.3, 0.22, None, segs=8).name = "troughcol-colonly"
    NK.lathe(r, "troughw", [(0, 0.17), (0.28, 0.17)], m["water"], segs=10, center=(1.6, cy, 0), cap=False)
    # çapa: ağzı yerde, sapı yatağın kısa kenarına yaslı (üst ucu çerçevenin üstüne değer)
    NK.rod(r, "hoe_h", (-1.95, cy + 0.1, 0.05), (-1.17, cy + 0.1, H + 0.016), 0.016, m["wood"], segs=6)
    K.box(r, "hoe_b", (-2.0, cy + 0.1, 0.012), (0.08, 0.16, 0.022), m["iron"])
    rig = NK.swing_rig(r, n, [dict(bone="row%d" % j, pivot=(0, cy - 0.36 + 0.18 * j, H + 0.02), tail=(0, 0, 0.1), objs=rows[j],
                                   fn=(lambda k: (lambda ph: (math.radians(4) * math.sin(ph - 0.6 * k) + math.radians(1.5) * math.sin(3 * ph + k), 0.0, 0.0)))(j))
                              for j in range(5)])
    finish(r, n, rig)


# ====================================================================== silahçı örsü + bileği tezgâhı
@item
def anvil():
    """Silahçı köşesi: kalın meşe kütüğe oturan demir örs (düz tabla, boynuz, kesme deliği), yanında su dolu söndürme
    teknesi; alçak bileme tezgâhı (togi-dai: eğik bileği taşı yatağı, su kabı, bez); dikmeye çakılı askıda maşa ve
    çekiç asılı — maşa askısında hafifçe sallanır. Tezgâh başında oturularak bilenir (oturma yüksekliği 0,25 m)."""
    n = "npc_st_anvil"; r = NK.new(n); m = NK.P()
    sx, sy = -0.5, 0.9
    K.cyl(r, "stump", (sx, sy, 0.3), 0.3, 0.6, m["wood"], segs=12, col=True)
    NK.loft(r, "stump_top", [NK.ell((sx, sy, 0.6), 0.3, 0.3, 12), NK.ell((sx, sy, 0.605), 0.26, 0.26, 12)], K.mat("M_npc_wood_end", (0.76, 0.6, 0.4)), cap0=False)
    K.box(r, "anvil_foot", (sx, sy, 0.64), (0.22, 0.18, 0.08), m["iron"], col=True)
    K.box(r, "anvil_waist", (sx, sy, 0.72), (0.14, 0.11, 0.08), m["iron"])
    K.box(r, "anvil_top", (sx + 0.03, sy, 0.80), (0.34, 0.14, 0.08), m["iron"], col=True)
    NK.rod(r, "horn", (sx - 0.14, sy, 0.80), (sx - 0.32, sy, 0.82), 0.045, m["iron"], segs=8, r1=0.008)
    K.box(r, "face", (sx + 0.04, sy, 0.842), (0.30, 0.13, 0.004), m["steel"])
    K.box(r, "hardy", (sx + 0.15, sy, 0.845), (0.025, 0.025, 0.004), m["ink"])
    qx, qy = -1.25, 0.9
    NK.lathe(r, "quench", [(0, 0), (0.28, 0), (0.3, 0.5), (0.27, 0.5), (0.25, 0.03), (0, 0.03)], m["wood_d"], segs=12, center=(qx, qy, 0), cap=False, smooth=False)
    K.cyl(r, "quenchcol", (qx, qy, 0.25), 0.3, 0.5, None, segs=8).name = "quenchcol-colonly"
    NK.lathe(r, "quenchw", [(0, 0.42), (0.27, 0.42)], m["water"], segs=12, center=(qx, qy, 0), cap=False)
    for z in (0.1, 0.4):
        NK.loft(r, "qhoop%d" % int(z * 10), [NK.ell((qx, qy, z), 0.285 + 0.04 * z, 0.285 + 0.04 * z, 12), NK.ell((qx, qy, z + 0.035), 0.287 + 0.04 * z, 0.287 + 0.04 * z, 12)], m["iron"], cap0=False, cap1=False)
    # bileme tezgâhı
    bx, by = 0.75, 0.8
    K.box(r, "bench", (bx, by, 0.22), (1.1, 0.4, 0.06), m["wood_l"], col=True)
    for s in (-1, 1):
        K.box(r, "bleg%d" % s, (bx + s * 0.45, by, 0.095), (0.08, 0.36, 0.19), m["wood"], col=True)
    K.box(r, "bed", (bx + 0.2, by, 0.29), (0.3, 0.12, 0.08), m["wood_d"], rot=(0, math.radians(-6), 0))
    K.box(r, "stone", (bx + 0.2, by, 0.345), (0.22, 0.075, 0.05), m["stone"], rot=(0, math.radians(-6), 0))
    NK.lathe(r, "waterpot", [(0, 0), (0.09, 0), (0.1, 0.12), (0.09, 0.12), (0.08, 0.02), (0, 0.02)], m["ceramic_b"], segs=10, center=(bx - 0.15, by, 0.25), cap=False)
    NK.lathe(r, "potw", [(0, 0.09), (0.09, 0.09)], m["water"], segs=10, center=(bx - 0.15, by, 0.25), cap=False)
    K.box(r, "rag", (bx - 0.38, by + 0.05, 0.26), (0.16, 0.12, 0.02), m["beige"])
    # askı dikmesi
    px, py = 0.0, 1.45
    K.box(r, "rack_post", (px, py, 0.9), (0.1, 0.1, 1.8), m["wood_d"], col=True)
    K.box(r, "rack_bar", (px, py - 0.1, 1.45), (0.7, 0.05, 0.05), m["wood"])
    tong = []
    tx = px - 0.2
    tong.append(NK.tube(r, "tongA", [(tx, py - 0.13, 1.42), (tx - 0.02, py - 0.13, 1.1), (tx - 0.035, py - 0.13, 0.98)], 0.007, m["iron"], 4))
    tong.append(NK.tube(r, "tongB", [(tx, py - 0.13, 1.42), (tx + 0.02, py - 0.13, 1.1), (tx + 0.035, py - 0.13, 0.98)], 0.007, m["iron"], 4))
    tong.append(NK.tube(r, "tongHook", [(tx, py - 0.1, 1.45), (tx, py - 0.14, 1.47), (tx, py - 0.15, 1.42), (tx, py - 0.13, 1.40)], 0.005, m["iron"], 3))
    ham = []
    hx = px + 0.2
    ham.append(NK.tube(r, "hamLoop", [(hx, py - 0.1, 1.45), (hx, py - 0.14, 1.47), (hx, py - 0.15, 1.42), (hx, py - 0.13, 1.40)], 0.004, m["cord"], 3))
    ham.append(NK.rod(r, "hamH", (hx, py - 0.13, 1.40), (hx, py - 0.13, 1.08), 0.015, m["wood"], segs=6))
    ham.append(NK.rod(r, "hamHead", (hx - 0.07, py - 0.13, 1.06), (hx + 0.07, py - 0.13, 1.06), 0.024, m["iron"], segs=8))
    rig = NK.swing_rig(r, n, [dict(bone="tong", pivot=(tx, py - 0.14, 1.45), tail=(0, 0, -0.3), objs=tong, fn=sway(3, 2, 1, 2)),
                              dict(bone="ham", pivot=(hx, py - 0.14, 1.45), tail=(0, 0, -0.3), objs=ham, fn=sway(2, 1.5, 1, 1, 1.3))])
    finish(r, n, rig)


# ====================================================================== ulak durağı
@item
def post_box():
    """Ulak durağı (renraku-bako, Tetsu dış avlusu / köy kapıları): taş pabuçlu dikme üstünde çatılı ahşap gözlü dolap —
    3 x 3 göz, gözlerde mühürlü parşömenler ve bağlı mektuplar; önde kayar kapaklı kilitli teslim yarığı, yan çivide
    ulak çanı (ipinden sallanır), yan yüze iğnelenmiş duyuru kâğıdı (alt ucu rüzgârla kalkar). Yuvarlak kırmızı
    posta kutusundan (mailbox.glb) farklı: bu ulakların mesaj teslim / alım noktası."""
    n = "npc_st_post_box"; r = NK.new(n); m = NK.P()
    K.box(r, "foot", (0, 0.5, 0.1), (0.4, 0.4, 0.2), m["stone"], col=True)
    K.box(r, "post", (0, 0.5, 0.75), (0.14, 0.14, 1.1), m["wood_d"], col=True)
    cx, cy, cz = 0, 0.5, 1.35
    K.box(r, "cab", (cx, cy, cz + 0.3), (0.7, 0.4, 0.6), m["wood"], col=True)
    for i in range(3):
        for j in range(3):
            x = cx - 0.22 + 0.22 * i; z = cz + 0.1 + 0.19 * j + 0.06
            K.box(r, "cell%d%d" % (i, j), (x, cy + 0.17, z), (0.19, 0.08, 0.16), m["wood_d"])
            if (i + j) % 2 == 0:
                NK.rod(r, "scr%d%d" % (i, j), (x - 0.07, cy + 0.2, z - 0.04), (x + 0.07, cy + 0.2, z - 0.04), 0.025, m["paper"], segs=6)
                K.cyl(r, "seal%d%d" % (i, j), (x, cy + 0.2, z - 0.04), 0.028, 0.015, m["crimson"], segs=6, axis='X')
            else:
                K.box(r, "let%d%d" % (i, j), (x, cy + 0.2, z - 0.05), (0.14, 0.04, 0.05), m["white"])
                K.box(r, "lett%d%d" % (i, j), (x, cy + 0.2, z - 0.05), (0.01, 0.042, 0.052), m["crimson"])
    K.box(r, "slotbox", (cx, cy + 0.23, cz - 0.03), (0.5, 0.08, 0.14), m["wood_l"])
    K.box(r, "slot", (cx, cy + 0.272, cz), (0.3, 0.004, 0.02), m["ink"])
    K.box(r, "lock", (cx + 0.18, cy + 0.272, cz - 0.05), (0.04, 0.006, 0.05), m["brass"])
    # çatı: iki eğik pano + mahya
    for s in (-1, 1):
        K.box(r, "roof%d" % s, (cx + s * 0.22, cy, cz + 0.72), (0.5, 0.6, 0.03), m["tile"], rot=(0, s * math.radians(28), 0))   # dış kenar aşağı (beşik çatı)
    K.box(r, "ridge", (cx, cy, cz + 0.83), (0.06, 0.62, 0.05), m["wood_d"])
    # çan
    K.box(r, "arm", (cx + 0.44, cy, cz + 0.45), (0.2, 0.04, 0.04), m["wood_d"])
    bell = [NK.rod(r, "bcord", (cx + 0.5, cy, cz + 0.43), (cx + 0.5, cy, cz + 0.33), 0.003, m["cord"], segs=3),
            NK.lathe(r, "bell", [(0.0, 0.0), (0.05, 0.0), (0.045, 0.04), (0.03, 0.08), (0.0, 0.09)], m["brass"], segs=10, center=(cx + 0.5, cy, cz + 0.24), cap=True),
            NK.rod(r, "bstrip", (cx + 0.5, cy, cz + 0.24), (cx + 0.5, cy, cz + 0.12), 0.002, m["cord"], segs=3),
            K.box(r, "bpaper", (cx + 0.5, cy, cz + 0.08), (0.05, 0.004, 0.09), m["paper"])]
    # duyuru kâğıdı (sol yan yüz): üst kenarı iğneli, 3 kemikli zincirle alt ucu kalkar
    pap = A.cloth(r, "notice", 0.3, 0.36, 2, 3, [m["paper"]], thick=0.003, origin=(0, 0, 0))
    pap.rotation_euler = (0, 0, math.pi / 2)
    pap.location = (cx - 0.352, cy, cz + 0.55)
    bpy.context.view_layer.update()
    pap.data.transform(pap.matrix_basis); pap.matrix_basis.identity()
    K.box(r, "pinA", (cx - 0.356, cy - 0.12, cz + 0.54), (0.008, 0.015, 0.015), m["brass"])
    K.box(r, "pinB", (cx - 0.356, cy + 0.12, cz + 0.54), (0.008, 0.015, 0.015), m["brass"])
    rig = A.Rig(r, n)
    top = Vector((cx - 0.352, cy, cz + 0.55))
    ch = rig.chain("np", top, (0, 0, -1), 0.36, 3)
    rig.bone("bell", (cx + 0.5, cy, cz + 0.43), (cx + 0.5, cy, cz + 0.25))
    rig.done()
    rig.bind_grid(pap, [ch], lambda p: (0.0, (top.z - p.z) / 0.12))
    rig.bind_rigid(NK.join(r, "bell_all", bell), "bell")

    def pose(f, ph):
        out = {}
        for k, b in enumerate(ch):
            # kâğıt duvardan dışarı (-X) kalkar, duvara (+X) girmez
            lift = (0.5 + 0.5 * math.sin(2 * ph - 0.7 * k)) * math.radians(4 + 5 * k)
            out[b] = (0.0, 0.0, lift)   # yerel Z = dünya Y; +açı ucu -X'e (duvardan dışarı) götürür
        out["bell"] = (math.radians(5) * math.sin(ph), 0.0, math.radians(4) * math.sin(2 * ph + 0.5))
        return out
    rig.animate(NK.N, pose)
    finish(r, n, rig)


if __name__ == "__main__":
    NK.run(B)
