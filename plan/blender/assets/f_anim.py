"""CW03 mobilya: hareketli (asılı / esnek) parçalar — lantern plant cloth.
KURAL: asılı / esnek her şey animasyonlu; tek armature + tek aksiyon "<ad>_loop", 60 FPS, 240 kare = 4 sn kusursuz döngü
(sin(2*pi*k*f/N), kare 0 == kare N; finish_anim LOOP_CHECK ile ölçülür). Ateş / duman kartı yok.
  lantern: tepe halkasından asılı kâğıt fener, hafif salınım; kâğıt kabuk emissive (içte mum = ışık kaynağı)
  plant:   çömlek + iki kat yaprak (dış alçak / iç yüksek), her yaprak kendi kemiği, çok hafif salınım
  cloth:   kumaş rayı, rayın üstünden sarkan üç kumaş (her biri düşey kıvrımlı, altta kısa saçak), hafif dalga
Ön = +Y. Pivot taban ortası.
  blender -b --python f_anim.py -- [id ...]
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _furn_kit as F
import asset_kit as K
import _prop_anim as A
import bpy, bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
N = 240


def start(id_):
    K.reset()
    return K.root("f_" + id_), F.M()


def done(r, name, rig, check, view=(35, 12), zoom=1.0):
    vis = F.visible_meshes(r)
    tris = F._tris_of(vis)
    lo, hi = F.bounds(r)
    print("FURN", name, "tris=%d" % tris, "size=%.3fx%.3fx%.3f" % tuple(hi - lo), "lo=(%.3f,%.3f,%.3f)" % tuple(lo))
    F.record(name, tris=tris, size=[round(v, 3) for v in (hi - lo)], lo=[round(v, 3) for v in lo], cols=0, glbs=[name], anim=name + "_loop")
    A.finish_anim(r, name, rig, N, check_frames=check, view=view, zoom=zoom)


def b_lantern():
    r, m = start("lantern")
    paper = K.mat("M_flantern_paper", (0.96, 0.86, 0.62), rough=0.9, emit=(1.0, 0.72, 0.38))
    cap = K.mat("M_flacquer_black", (0.10, 0.08, 0.07), rough=0.6)
    TOP = 0.56
    h = (TOP - 0.035) / 0.982
    parts = A.chochin(r, "lant", (0, 0, TOP), h, 0.18, paper, cap, ribs=6, segs=10)
    # ışık kaynağı: alt kapak üstünde mum (kâğıt kabuğu içten aydınlatan; dışarıdan görünmez)
    zb = TOP - 0.035 - h * 0.09 - h * 0.82
    wax = K.mat("M_fcandle", (0.95, 0.92, 0.84), emit=(1.0, 0.8, 0.5))
    parts.append(K.cyl(r, "candle", (0, 0, zb + 0.04), 0.018, 0.08, wax, segs=8))
    lm = A.merge(r, "lantern", parts)
    rig = A.Rig(r, "f_lantern")
    rig.bone("swing", (0, 0, TOP), (0, 0, TOP - 0.3))
    rig.done()
    rig.bind_rigid(lm, "swing")

    def pose(f, ph):
        return {"swing": (math.radians(3.0) * math.sin(ph) + math.radians(0.8) * math.sin(3 * ph + 0.7),
                          math.radians(5.0) * math.sin(ph + 0.4),
                          math.radians(2.0) * math.sin(2 * ph + 1.1))}
    rig.animate(N, pose)
    done(r, "f_lantern", rig, (0, 60, 120, 180, 240), view=(70, 8), zoom=0.6)


def leaf_mesh(r, name, az, elev, droop, L, Wd, z0, mats, segs=5):
    """Saptan uca kıvrılan yaprak: orta damar hafif kabarık, uçlar sivri; çift yüzlü malzeme."""
    bm = bmesh.new()
    rows = []
    p = Vector((0, 0, z0))
    d_az = Vector((math.cos(az), math.sin(az), 0))
    side = Vector((-math.sin(az), math.cos(az), 0))
    step = L / segs
    for i in range(segs + 1):
        t = i / segs
        a = elev - droop * t ** 1.3
        w = Wd * (math.sin(math.pi * min(1.0, t * 1.08)) ** 0.8) if t > 0.25 else Wd * 0.08   # alt kısım sap
        rows.append([bm.verts.new(p - side * w / 2 - Vector((0, 0, 0.006 * w / max(Wd, 1e-3)))),
                     bm.verts.new(p + Vector((0, 0, 0.004))),
                     bm.verts.new(p + side * w / 2 - Vector((0, 0, 0.006 * w / max(Wd, 1e-3))))])
        p = p + (d_az * math.cos(a) + Vector((0, 0, math.sin(a)))) * step
    for i in range(segs):
        for k in range(2):
            bm.faces.new([rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K.mesh_obj(r, name, bm, mats, smooth=True)


def b_plant():
    r, m = start("plant")
    leaf = K.mat("M_fleaf", (0.30, 0.52, 0.26), rough=0.9); leaf.use_backface_culling = False
    leafd = K.mat("M_fleaf_dark", (0.18, 0.36, 0.18), rough=0.9); leafd.use_backface_culling = False
    PT = 0.34
    A.lathe(r, "pot", [(0.0, 0.0), (0.15, 0.0), (0.16, 0.015), (0.2, PT - 0.03), (0.215, PT - 0.02), (0.215, PT),
                       (0.19, PT), (0.185, PT - 0.03), (0.0, PT - 0.03)], m["clay"], segs=10)
    A.lathe(r, "pot_band", [(0.207, PT - 0.11), (0.212, PT - 0.11), (0.212, PT - 0.085), (0.207, PT - 0.085)], m["clay_d"], segs=10, smooth=False)
    A.lathe(r, "soil", [(0.0, PT - 0.035), (0.186, PT - 0.035), (0.186, PT - 0.025), (0.0, PT - 0.025)], m["ct"], segs=10, smooth=False)
    A.lathe(r, "pot_ct", [(0.0, 0.0), (0.152, 0.0), (0.152, 0.012), (0.0, 0.012)], m["ct"], segs=10, smooth=False)
    rnd = random.Random(4)
    leaves = []
    zs = PT - 0.03
    for i in range(6):   # dış alçak kat (koyu)
        az = i * math.pi / 3 + rnd.uniform(-0.2, 0.2)
        leaves.append((az, math.radians(80), math.radians(75), rnd.uniform(0.38, 0.40), 0.10, leafd))
    for i in range(5):   # iç yüksek kat (açık)
        az = i * 2 * math.pi / 5 + 0.5 + rnd.uniform(-0.2, 0.2)
        leaves.append((az, math.radians(89), math.radians(40), rnd.uniform(0.88, 0.93), 0.11, leaf))
    objs = []
    for i, (az, el, dr, L, Wd, mm) in enumerate(leaves):
        objs.append((leaf_mesh(r, "leaf%02d" % i, az, el, dr, L, Wd, zs, mm), az, el, L))
    rig = A.Rig(r, "f_plant")
    for i, (o, az, el, L) in enumerate(objs):
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        rig.bone("lf%02d" % i, (0, 0, zs), Vector((0, 0, zs)) + d * L * 0.6)
    rig.done()
    for i, (o, az, el, L) in enumerate(objs):
        rig.bind_rigid(o, "lf%02d" % i)
    ph0 = [rnd.uniform(0, 2 * math.pi) for _ in objs]

    def pose(f, ph):
        out = {}
        for i in range(len(objs)):
            a = math.radians(1.6 if i < 6 else 2.2)
            out["lf%02d" % i] = (a * math.sin(ph + ph0[i]), 0.0, a * 0.6 * math.sin(2 * ph + ph0[i] * 1.3))
        return out
    rig.animate(N, pose)
    done(r, "f_plant", rig, (0, 60, 120, 180, 240), view=(30, 10), zoom=0.7)


def b_cloth():
    r, m = start("cloth")
    W, D, H = 1.6, 0.55, 1.85
    RZ = 1.78
    for s in (-1, 1):
        x = s * (W / 2 - 0.03)
        F.B(r, "post%d" % s, (x, 0, (0.05 + RZ + 0.05) / 2), (0.05, 0.05, RZ + 0.05 - 0.05), m["wd"], 0.005)
        F.B(r, "foot%d" % s, (x, 0, 0.015 + 0.0175), (0.06, D, 0.035), m["wd"], 0.006)
        F.B(r, "foot_ct%d" % s, (x, 0, 0.0075), (0.06, D - 0.02, 0.015), m["ct"])
        F.B(r, "finial%d" % s, (x, 0, H - 0.02), (0.06, 0.06, 0.04), m["wm"], 0.008)
    K.cyl(r, "rail", (0, 0, RZ), 0.022, W - 0.06, m["wm"], segs=10, axis='X')
    F.B(r, "low_bar", (0, 0, 0.12), (W - 0.06, 0.03, 0.03), m["wd"])
    cols = [(m["indigo"], m["wd"]), (m["red"], m["linen"]), (m["linen"], m["indigo"])]
    CW, CH = 0.44, 1.2
    nu, nv = 12, 12
    rig = A.Rig(r, "f_cloth")
    chains = []
    centers = (-0.5, 0.0, 0.5)
    for c, cx in enumerate(centers):
        grid = []
        for a in range(3):
            x = cx - CW / 2 + CW * a / 2
            grid.append(rig.chain("c%d_%d_" % (c, a), (x, 0.0, RZ - 0.02), (0, 0, -1), CH, 4))
        chains.append(grid)
    rig.done()
    for c, cx in enumerate(centers):
        def mf(u, v):
            if v > 1 - 1.0 / nv and (int(u * nu) % 2 == 1):
                return -1                 # saçak: en alt sırada bir boş bir dolu
            return 1 if v > 1 - 1.0 / nv else 0
        o = A.cloth(r, "cloth%d" % c, CW, CH, nu, nv, [cols[c][0], cols[c][1]], mat_fn=mf, thick=0.006, origin=(cx, 0.03, RZ - 0.02))
        for vtx in o.data.vertices:   # üç düşey kıvrım (en boyunca dalga), alta doğru biraz açılır
            u = (vtx.co.x - (cx - CW / 2)) / CW
            t = (RZ - 0.02 - vtx.co.z) / CH
            vtx.co.y += 0.028 * (0.6 + 0.6 * t) * math.sin(2 * math.pi * 3 * u)
        rig.bind_grid(o, chains[c], lambda w, cx=cx: ((w.x - (cx - CW / 2)) / CW * 2, (RZ - 0.02 - w.z) / (CH / 4)))
        # rayın üstünden dönen kumaş (arka yarı kısa, sabit)
        K.cyl(r, "wrap%d" % c, (cx, 0.0, RZ), 0.03, CW, cols[c][0], segs=10, axis='X')
        F.B(r, "back%d" % c, (cx, -0.026, RZ - 0.12), (CW, 0.006, 0.22), cols[c][0])
    ph0 = [0.0, 1.7, 3.4]

    def pose(f, ph):
        out = {}
        for c in range(3):
            for a in range(3):
                for k in range(4):
                    amp = math.radians(1.2 + 1.3 * k)
                    rx = amp * math.sin(ph + ph0[c] + a * 0.7 - k * 0.8)
                    ry = math.radians(0.8) * math.sin(2 * ph + ph0[c] + k * 0.5) * (k / 3)
                    out["c%d_%d_%d" % (c, a, k)] = (rx, ry, 0.0)
        return out
    rig.animate(N, pose)
    done(r, "f_cloth", rig, (0, 60, 120, 180, 240), view=(30, 10), zoom=0.8)


F.run({"lantern": b_lantern, "plant": b_plant, "cloth": b_cloth}, argv)
