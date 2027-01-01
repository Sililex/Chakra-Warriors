# Konoha plan maketi (DUNYA_PLANI.md §2) — gerçek arazi + sokaklar + nehirler + plandaki katmanlar / yapılar
# blender.exe -b --python konoha_plan.py
import bpy, bmesh, json, math, random, os
import numpy as np
from mathutils import Vector

ROOT = r"D:\Naruto 3D Game"
OUT = os.path.join(ROOT, "plan", "cizim")
os.makedirs(OUT, exist_ok=True)
G = os.path.join(ROOT, "godot", "data", "world")
W = json.load(open(os.path.join(G, "world.json"), encoding="utf-8"))
WI = W["world"]
V = [v for v in W["villages"] if v["id"] == "konoha"][0]
VX, VY, BASE = float(V["x"]), float(V["y"]), 8.0
HM = np.fromfile(os.path.join(G, "height.bin"), np.float32).reshape(WI["h"], WI["w"])
PH = np.fromfile(os.path.join(G, "patch_hokage.bin"), np.float32).reshape(800, 800)
R = 1460.0
rng = random.Random(7)

# ---------------------------------------------------------------- yardımcılar
def _bil(A, c, r):
    c0, r0 = int(math.floor(c)), int(math.floor(r))
    c0 = max(0, min(A.shape[1] - 2, c0)); r0 = max(0, min(A.shape[0] - 2, r0))
    tx, tz = c - c0, r - r0
    return (A[r0, c0] * (1 - tx) + A[r0, c0 + 1] * tx) * (1 - tz) + (A[r0 + 1, c0] * (1 - tx) + A[r0 + 1, c0 + 1] * tx) * tz

def H(x, n):
    """yerel (x doğu, n kuzey) -> köy tabanına göre yükseklik"""
    mx, my = VX + x, VY + n
    h = _bil(HM, (mx - WI["x0"]) / WI["res"], (WI["y1"] - my) / WI["res"])
    c, r = (mx + 2100.0) / 4.0, (2520.0 - my) / 4.0
    if 0 <= c < 799 and 0 <= r < 799:
        e = min(c, r, 799 - c, 799 - r) * 4.0
        w = min(1.0, e / 200.0)
        h = h * (1 - w) + _bil(PH, c, r) * w
    return float(h) - BASE

MATS = {}
def mat(name, col):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*col, 1.0)
    MATS[name] = m
    return m

def _lin(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def hexc(h):
    h = h.lstrip("#")
    return tuple(_lin(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4))

K = {"K-1": hexc("3d8fd6"), "K0": hexc("bdb6a6"), "K1": hexc("f08a2a"), "K2": hexc("f2d23a"), "K3": hexc("d9483b"), "K4": hexc("9b59d0")}

def obj_from_bm(bm, name, m):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if m: o.data.materials.append(m)
    return o

def box(cx, cn, z0, w, d, h, m, yaw=0.0, name="b"):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * w, v.co.y * d, (v.co.z + 0.5) * h))
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(yaw, 3, "Z"))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(cx, cn, z0))
    return obj_from_bm(bm, name, m)

def cyl(cx, cn, z0, r, h, m, seg=24, name="c"):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(cx, cn, z0 + h / 2))
    return obj_from_bm(bm, name, m)

def ribbon(pts, width, dz, m, name="r", follow=True, z=None):
    """yerel noktalar boyunca araziye oturan şerit"""
    bm = bmesh.new(); prev = None
    P = [Vector((p[0], p[1], 0)) for p in pts]
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); t.z = 0
        if t.length < 1e-6: continue
        t.normalize(); s = Vector((-t.y, t.x, 0)) * width / 2
        zz = (H(p.x, p.y) if follow else z) + dz
        a = bm.verts.new((p.x - s.x, p.y - s.y, zz)); b = bm.verts.new((p.x + s.x, p.y + s.y, zz))
        if prev: bm.faces.new((prev[0], prev[1], b, a))
        prev = (a, b)
    return obj_from_bm(bm, name, m)

def densify(pts, step):
    out = []
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1]); L = (b - a).length
        k = max(1, int(L / step))
        for j in range(k): out.append(tuple(a + (b - a) * (j / k)))
    out.append(tuple(pts[-1]))
    return out

def catmull(ctrl, sub=8):
    P = [Vector(c) for c in ctrl]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        for s in range(sub):
            t = s / sub; p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
    out.append(tuple(P[-2]))
    return out

FONT = bpy.data.fonts.load(r"C:\Windows\Fonts\arialbd.ttf")
LABELS = []
def label(text, x, n, z, size=34.0, col=(0.02, 0.02, 0.03), name="L"):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = text; cu.font = FONT; cu.size = size
    cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0.6
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    o.location = (x, n, z); o.data.materials.append(mat("lab_" + "%.2f%.2f%.2f" % col, col))
    LABELS.append(o)
    return o

# ---------------------------------------------------------------- sahne
bpy.ops.wm.read_factory_settings(use_empty=True)
FONT = bpy.data.fonts.load(r"C:\Windows\Fonts\arialbd.ttf")
sc = bpy.context.scene

# arazi (2 malzeme: çimen / kaya yüzü)
EXT, STEP = 1900.0, 10.0
N = int(2 * EXT / STEP) + 1
bm = bmesh.new()
grid = [[None] * N for _ in range(N)]
for j in range(N):
    for i in range(N):
        x, n = -EXT + i * STEP, -EXT + j * STEP
        grid[j][i] = bm.verts.new((x, n, H(x, n)))
for j in range(N - 1):
    for i in range(N - 1):
        f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
        f.normal_update()
        r2 = (-EXT + i * STEP) ** 2 + (-EXT + j * STEP) ** 2
        f.material_index = 1 if f.normal.z < 0.75 else (0 if r2 < R * R else 2)
ter = obj_from_bm(bm, "terrain", None)
for m in (mat("grass_in", hexc("8fbf6a")), mat("rock", hexc("a08a70")), mat("grass_out", hexc("6e9e55"))):
    ter.data.materials.append(m)
for p in ter.data.polygons: p.use_smooth = False

# ---------------------------------------------------------------- yollar (roads.json street + road)
roads = json.load(open(os.path.join(G, "roads.json"), encoding="utf-8"))
STREETS = []
for rd in roads:
    pts = [(q[0] - VX, q[1] - VY) for q in rd["pts"]]
    if not any(math.hypot(*p) < R + 300 for p in pts): continue
    pts = [p for p in pts if math.hypot(*p) < EXT - 20]
    if len(pts) < 2: continue
    w = 12.0 if rd["kind"] == "street" else 10.0
    ribbon(densify(pts, 12.0), w, 0.25, mat("road", hexc("d9c9a3")), "road")
    STREETS.append(pts)

# yol ızgarası (bina yerleşimi için hızlı mesafe)
SEG = []
for pts in STREETS:
    for i in range(len(pts) - 1): SEG.append((Vector(pts[i]), Vector(pts[i + 1])))
def dseg(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-6)))
    return (a + ab * t - p).length
BUCK = {}
for k, (a, b) in enumerate(SEG):
    for t in np.linspace(0, 1, max(2, int((b - a).length / 40) + 2)):
        q = a + (b - a) * float(t); BUCK.setdefault((int(q.x // 60), int(q.y // 60)), set()).add(k)
def road_d(x, n):
    p = Vector((x, n)); best = 1e9
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            for k in BUCK.get((int(x // 60) + di, int(n // 60) + dj), ()):
                best = min(best, dseg(p, *SEG[k]))
    return best

# ---------------------------------------------------------------- nehirler (K-1) + kemer köprüler + iniş basamakları
cliff_n = 1170.0
pond_n = Vector((-900, -1150)).normalized() * (R + 120)
pond_e = Vector((720, -1270)).normalized() * (R + 110)
naka = catmull([(-640, cliff_n - 14), (-700, 960), (-705, 790), (-655, 640), (-600, 470), (-520, 330), (-430, 170), (-380, 0),
                (-380, -180), (-405, -360), (-520, -520), (-680, -700), (-770, -900), (-860, -1080), tuple(Vector((-900, -1150)).normalized() * (R - 45)), tuple(pond_n)])
east = catmull([(1124, 500), (1135, 380), (1090, 220), (1000, 40), (930, -180), (900, -420), (840, -620), (800, -850), (760, -1060),
                tuple(Vector((720, -1270)).normalized() * (R - 45)), tuple(pond_e)])
RIV = []
for pts, w in ((naka, 12.0), (east, 6.0)):
    ribbon(pts, w + 8, 0.12, mat("bank", hexc("7d7466")), "bank")
    ribbon(pts, w, 0.3, mat("water", K["K-1"]), "river")
    RIV.append((pts, w))
    for i in range(6, len(pts) - 4, 9):   # kanala inen taş basamaklar (K-1 erişimi)
        p, q = Vector(pts[i]), Vector(pts[i + 1]); t = (q - p).normalized(); s = Vector((-t.y, t.x))
        for sd in (-1, 1):
            c = p + s * sd * (w / 2 + 2.5)
            box(c.x, c.y, H(c.x, c.y) - 1.5, 3.0, 5.0, 1.8, mat("K-1s", K["K-1"]), math.atan2(t.y, t.x), "kanal_inis")
for lake, rr in ((pond_n, 150), (pond_e, 110)):
    cyl(lake.x, lake.y, H(lake.x, lake.y) - 0.5, rr, 1.0, mat("water", K["K-1"]), 40, "gol")

def seg_x(a, b, c, d):
    r = b - a; s = d - c; den = r.x * s.y - r.y * s.x
    if abs(den) < 1e-9: return None
    t = ((c - a).x * s.y - (c - a).y * s.x) / den; u = ((c - a).x * r.y - (c - a).y * r.x) / den
    return a + r * t if 0 <= t <= 1 and 0 <= u <= 1 else None
for pts, w in RIV:
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        for (c, d) in SEG:
            q = seg_x(a, b, c, d)
            if q is not None:   # A-M6 taiko-bashi
                t = (d - c).normalized()
                br = box(q.x, q.y, H(q.x, q.y) + 0.3, w + 10, 11.0, 2.2, mat("bridge", hexc("c0392b")), math.atan2(t.y, t.x) - math.pi / 2 + math.pi / 2, "kopru")
BRIDGE_N = 0

# ---------------------------------------------------------------- sur (A-W3) + kapılar
gates = [float(a) for a in V["gates"]]
SUR_H = 28.0
bm = bmesh.new()
NS = 360
for k in range(NS):
    a0, a1 = 2 * math.pi * k / NS, 2 * math.pi * (k + 1) / NS
    am = math.degrees((a0 + a1) / 2)
    if any(abs((am - g + 180) % 360 - 180) < 1.6 for g in gates): continue
    p0 = Vector((math.sin(a0), math.cos(a0))) * R; p1 = Vector((math.sin(a1), math.cos(a1))) * R
    if H(p0.x, p0.y) > 40 or H(p1.x, p1.y) > 40: continue   # kayanın olduğu kuzeyde sur yok
    z0 = min(H(p0.x, p0.y), H(p1.x, p1.y)) - 1
    for (q0, q1, rad) in ((p0, p1, 0),):
        nrm = Vector((q0.x, q0.y)).normalized() * 2.5
        vs = [bm.verts.new((q.x + sx * nrm.x, q.y + sx * nrm.y, z)) for q in (q0, q1) for sx in (-1, 1) for z in (z0, z0 + SUR_H)]
        # vs: q0(-1,lo),q0(-1,hi),q0(1,lo),q0(1,hi),q1(-1,lo),q1(-1,hi),q1(1,lo),q1(1,hi)
        for f in ((0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)):
            bm.faces.new([vs[i] for i in f])
obj_from_bm(bm, "sur", mat("sur", hexc("e3d3b0")))
# sur üstü devriye yolu (K3) — ince kırmızı şerit
ring = [(math.sin(math.radians(a)) * R, math.cos(math.radians(a)) * R) for a in np.arange(0, 361, 2)]
for chunk in [ring]:
    pts = [p for p in chunk if H(*p) < 40]
bm = bmesh.new(); prev = None
for a in np.arange(0, 361, 1.0):
    p = Vector((math.sin(math.radians(a)), math.cos(math.radians(a)))) * R
    ok = H(p.x, p.y) < 40 and not any(abs((a - g + 180) % 360 - 180) < 1.6 for g in gates)
    if not ok: prev = None; continue
    nn = p.normalized() * 1.6; z = H(p.x, p.y) + SUR_H - 1 + 0.2
    v0 = bm.verts.new((p.x - nn.x, p.y - nn.y, z)); v1 = bm.verts.new((p.x + nn.x, p.y + nn.y, z))
    if prev: bm.faces.new((prev[0], prev[1], v1, v0))
    prev = (v0, v1)
obj_from_bm(bm, "sur_yolu", mat("K3", K["K3"]))
for g in gates:
    p = Vector((math.sin(math.radians(g)), math.cos(math.radians(g)))) * R; yaw = math.radians(-g)
    z = H(p.x, p.y)
    main_gate = abs(g - 180) < 1
    for sd in (-1, 1):
        t = Vector((math.cos(math.radians(g)), -math.sin(math.radians(g))))
        q = p + t * sd * (9 if main_gate else 6)
        box(q.x, q.y, z, 1.5 if main_gate else 1.0, 10 if main_gate else 6, 18 if main_gate else 12, mat("gate", hexc("2f7d4a")), yaw, "kapi_kanat")
    box(p.x, p.y, z + (19 if main_gate else 13), 36 if main_gate else 22, 6, 3, mat("gate_roof", hexc("4a4a52")), yaw, "kapi_kiris")
    for sd in (-1, 1):   # kapı yanında sur merdiven kulesi
        q = p + Vector((math.cos(math.radians(g)), -math.sin(math.radians(g)))) * sd * 30 - p.normalized() * 8
        box(q.x, q.y, z, 8, 8, SUR_H + 4, mat("K3", K["K3"]), yaw, "sur_kule")

# ---------------------------------------------------------------- simge yapılar (mevcut yerler) + yasak alanlar
EXCL = []   # (x, n, r) — bina yerleştirme bu alanlara girmez
def excl(x, n, r): EXCL.append((x, n, r))

# Hokage yerleşkesi + kule (0, 626)
cyl(0, 626, H(0, 626), 41.5, 4.0, mat("stone", hexc("9d9890")), 40, "kule_kaide")
cyl(0, 626, H(0, 626) + 4, 34, 34, mat("hokage", hexc("c8372d")), 40, "hokage_kulesi")
cyl(0, 626, H(0, 626) + 38, 37, 1.5, mat("roof_g", hexc("3d5a40")), 40, "kule_catisi")
for (dx, dn, w, d) in ((0, -110, 260, 4), (-128, -15, 4, 190), (128, -15, 4, 190)):
    box(dx, 626 + dn, H(dx, 626 + dn), w, d, 5, mat("wallw", hexc("f2ede2")), 0, "yerleske_duvari")
for (dx, dn) in ((-90, 40), (90, 40), (-90, -40), (90, -40)):
    box(dx, 626 + dn, H(dx, 626 + dn), 50, 34, 16, mat("admin", hexc("efe6d8")), 0, "idari_blok")
excl(0, 630, 150)
# Akademi (-540, 627)
box(-540, 627, 0, 100, 34, 14, mat("academy", hexc("e8a04a")), 0, "akademi")
cyl(-540, 627 - 22, 0, 12, 18, mat("academy2", hexc("c9762f")), 24, "akademi_silindir")
box(-540, 560, 0.2, 120, 70, 0.4, mat("yard", hexc("cdb48a")), 0, "akademi_avlu")
excl(-540, 600, 95)
# Hastane
box(545, 251, 0, 76, 40, 24, mat("hosp", hexc("f7f7f2")), 0, "hastane")
box(545, 251, 24, 30, 18, 8, mat("hosp", hexc("f7f7f2")), 0, "hastane_ust")
excl(545, 251, 70)
# ANBU (kaya dibi)
box(-480, 1080, H(-480, 1080), 40, 22, 10, mat("anbu", hexc("3b3f4a")), 0, "anbu")
excl(-480, 1080, 40)
# su kulesi (yeni, x 700 n 500)
for dx in (-5, 5):
    for dn in (-5, 5):
        box(700 + dx, 500 + dn, 0, 1.2, 1.2, 25, mat("wood", hexc("7a5230")), 0, "su_kulesi_ayak")
cyl(700, 500, 25, 7, 8, mat("tank", hexc("8a5a35")), 20, "su_kulesi_depo")
excl(700, 500, 20)
# stadyum + antrenman alanı 3 + mezarlık
cyl(1050, -700, 0, 95, 18, mat("stad", hexc("d8cbb0")), 48, "stadyum")
cyl(1050, -700, 0.5, 70, 18.2, mat("stad_in", hexc("b9a37a")), 48, "stadyum_ic")
excl(1050, -700, 110)
cyl(1050, 560, 0.1, 70, 0.4, mat("tg", hexc("a8cf80")), 40, "antrenman3")
for k in range(3): cyl(1030 + k * 20, 560, 0, 1.2, 4, mat("wood", hexc("7a5230")), 12, "kutuk")
excl(1050, 560, 80)

# klan konakları (duvarlı)
def compound(cx, cn, w, d, wall_col, bcol, name, nb=6, h=7.0, raise_=0.0):
    z = H(cx, cn) + raise_
    if raise_ > 0:
        box(cx, cn, H(cx, cn), w + 6, d + 6, raise_, mat("K1", K["K1"]), 0, name + "_kaide")
    for (dx, dn, ww, dd) in ((0, -d / 2, w, 2), (0, d / 2, w, 2), (-w / 2, 0, 2, d), (w / 2, 0, 2, d)):
        box(cx + dx, cn + dn, z, ww, dd, 4.5, mat(name + "_wall", wall_col), 0, name + "_duvar")
    box(cx, cn - d / 2, z, 16, 3, 7, mat("gatewood", hexc("6b3b26")), 0, name + "_kapi")
    for k in range(nb):
        bx = cx + rng.uniform(-w / 2 + 18, w / 2 - 18); bn = cn + rng.uniform(-d / 2 + 16, d / 2 - 16)
        box(bx, bn, z, rng.uniform(18, 28), rng.uniform(12, 18), h, mat(name + "_b", bcol), rng.choice((0, math.pi / 2)), name + "_ev")
    excl(cx, cn, max(w, d) * 0.62)

compound(-1050, 280, 170, 130, hexc("f4f1ea"), hexc("d8cfbf"), "hyuga", 7, 7, 3.0)
compound(-900, 470, 110, 80, hexc("cdbf9f"), hexc("8a6e4f"), "nara", 4)
compound(-780, 60, 110, 90, hexc("e0b070"), hexc("b5763a"), "akimichi", 5)
compound(760, -200, 120, 90, hexc("c9b49a"), hexc("9b7650"), "inuzuka", 5)
compound(880, 520, 110, 90, hexc("9bb09a"), hexc("5f7a62"), "aburame", 5)
# Uchiha: duvarlı daire bölge
UX, UN, UR = -1020.0, -640.0, 210.0
bm = bmesh.new()
for k in range(96):
    a0, a1 = 2 * math.pi * k / 96, 2 * math.pi * (k + 1) / 96
    if abs(math.degrees(a0) - 90) < 5: continue   # doğuda giriş
    p0 = Vector((UX + math.sin(a0) * UR, UN + math.cos(a0) * UR)); p1 = Vector((UX + math.sin(a1) * UR, UN + math.cos(a1) * UR))
    z0 = min(H(*p0), H(*p1))
    vs = [bm.verts.new((q.x, q.y, z)) for q in (p0, p1) for z in (z0, z0 + 6)]
    bm.faces.new((vs[0], vs[2], vs[3], vs[1]))
obj_from_bm(bm, "uchiha_duvar", mat("uchiha_wall", hexc("efe9de")))
box(UX + UR + 2, UN, H(UX + UR, UN), 3, 24, 14, mat("uchiwa", hexc("b3242a")), 0, "uchiha_bayrak")
for i in range(-4, 5):
    for j in range(-4, 5):
        x, n = UX + i * 42, UN + j * 42
        if math.hypot(x - UX, n - UN) > UR - 30 or math.hypot(x - UX, n - (UN + 6)) < 45: continue
        box(x, n, H(x, n), 24, 16, rng.choice((6, 7, 9)), mat("uchiha_ev", hexc("d4c7b0")), 0, "uchiha_ev")
box(UX, UN + 6, H(UX, UN), 58, 30, 11, mat("naka", hexc("8e2c24")), 0, "naka_tapinagi")
box(UX + 160, UN + 74, H(UX + 160, UN + 74), 28, 18, 9, mat("polis", hexc("5b6b7d")), 0, "polis")
excl(UX, UN, UR + 15)

# ---------------------------------------------------------------- Kayaaltı terası (K1, +6 m) n 660..1110, x -470..470
TX0, TX1, TN0, TN1, TH = -470.0, 470.0, 700.0, 1110.0, 6.0
box((TX0 + TX1) / 2, (TN0 + TN1) / 2, 0, TX1 - TX0, TN1 - TN0, TH, mat("K1", K["K1"]), 0, "kayaalti_terasi")
box((TX0 + TX1) / 2, TN0 - 1.5, 0, TX1 - TX0, 3, TH + 1.0, mat("istinat", hexc("8d8478")), 0, "istinat_duvari")
for sx in (-170.0, 170.0):   # büyük merdivenler (A-M1, 12 m)
    for k in range(20):
        box(sx, TN0 - 3 - 18 + k * 0.9, 0, 12, 0.9, TH * (k + 1) / 20, mat("K1s", hexc("f6b26b")), 0, "buyuk_merdiven")
box(330, TN0 - 3 - 30, 0, 8, 60, 0.0001, mat("K1s", hexc("f6b26b")), 0, "rampa_iz")
bm = bmesh.new()   # yük rampası A-M9
vs = [bm.verts.new(v) for v in ((326, TN0 - 63, 0.2), (334, TN0 - 63, 0.2), (334, TN0 - 3, TH), (326, TN0 - 3, TH))]
bm.faces.new(vs); obj_from_bm(bm, "rampa", mat("K1s", hexc("f6b26b")))
def on_terrace(x, n): return TX0 + 8 < x < TX1 - 8 and TN0 + 8 < n < TN1 - 8

# ---------------------------------------------------------------- Hokage Kayası: Kaya Merdiveni (K3) + seki + tepe terası (K4)
def n_at(x, z):   # kayanın yüzünde z yüksekliğinin n'si
    lo, hi = 1100.0, 1400.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if H(x, mid) < z: lo = mid
        else: hi = mid
    return lo
STX0, STX1 = -330.0, -200.0
runs = 9; top = H(-260, 1320); face_n = n_at(-265, 60.0)
for k in range(runs):
    z0 = top * k / runs; z1 = top * (k + 1) / runs
    xa, xb = (STX0, STX1) if k % 2 == 0 else (STX1, STX0)
    na = face_n - 5 - (runs - 1 - k) * 6.5          # alttaki kol en dışta, her kol bir öncekinin arkasında ve üstünde
    # kolun altı dolu taş (basamaklı payanda): kaya yüzüne kadar uzanır
    box((STX0 + STX1) / 2, (na - 3.25 + face_n) / 2, 0, STX1 - STX0 + 12, face_n - na + 3.25, z0, mat("stone_d", hexc("8c8276")), 0, "payanda")
    # kol: eğik basamak plakası (6 m genişlik) + korkuluk
    bm = bmesh.new()
    vv = [bm.verts.new(v) for v in ((xa, na - 3.0, z0), (xa, na + 3.0, z0), (xb, na + 3.0, z1), (xb, na - 3.0, z1))]
    bm.faces.new(vv); o = obj_from_bm(bm, "kaya_merdiveni", mat("K3", K["K3"]))
    o.modifiers.new("t", "SOLIDIFY").thickness = 1.0
    bm = bmesh.new()
    vv = [bm.verts.new(v) for v in ((xa, na - 3.0, z0), (xb, na - 3.0, z1), (xb, na - 3.0, z1 + 1.1), (xa, na - 3.0, z0 + 1.1))]
    bm.faces.new(vv); obj_from_bm(bm, "korkuluk", mat("rail", hexc("b03a2e")))
    box(xb + (6 if xb > xa else -6), na, 0, 12, 6.5, z1, mat("stone_d", hexc("8c8276")), 0, "sahanlik_kaide")
    box(xb + (6 if xb > xa else -6), na, z1 - 0.2, 12, 6.5, 0.6, mat("K3", K["K3"]), 0, "sahanlik")
# seki (K3) kayanın dibinde +25 m boyunca
for xx in np.arange(-700, 700, 25):
    if -345 < xx < -185: continue
    nn = n_at(xx, 30.0) - 4
    box(xx, nn, 0, 26, 8, 25.0, mat("stone_d", hexc("8c8276")), 0, "seki_kaide")
    box(xx, nn, 24.6, 26, 8, 0.8, mat("K3", K["K3"]), 0, "seki")
# tepe terası (K4)
box(-60, 1300, H(-60, 1300), 160, 45, 1.5, mat("K4", K["K4"]), 0, "tepe_terasi")
box(60, 1310, H(60, 1310), 18, 12, 7, mat("siginak", hexc("4a4a52")), 0, "siginak_girisi")
box(-260, 1300, H(-260, 1300), 3, 3, 6, mat("K4", K["K4"]), 0, "teleskop")
# Hokage yüzleri (mevcut, kanon kişi yok -> yalnız yer bandı)
box(-0, n_at(0, 110) - 2, 70, 1650, 3, 90, mat("faces", hexc("b8a48a")), 0, "yuzler_bandi")
excl(-265, 1130, 90)

# ---------------------------------------------------------------- bloklar (B-K1) — sokak boylarına, çekirdek sık / orta seyrek
PAL = [hexc(h) for h in ("efe2c4", "f2b8a0", "cfe3c3", "e9eef5", "f6d6a8", "d7e7ea", "f3c9c9")]
BLK = []
BGRID = {}
def add_blk(t):
    BLK.append(t); BGRID.setdefault((int(t[0] // 40), int(t[1] // 40)), []).append((t[0], t[1], t[2]))
def free(x, n, r):
    if math.hypot(x, n) > R - 40: return False
    for (ex, en, er) in EXCL:
        if math.hypot(x - ex, n - en) < er + r: return False
    gx, gn = int(x // 40), int(n // 40)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            for (bx, bn, br) in BGRID.get((gx + di, gn + dj), ()):
                if math.hypot(x - bx, n - bn) < br + r + 1.0: return False
    for pts, w in RIV:
        for q in pts[::2]:
            if math.hypot(x - q[0], n - q[1]) < w / 2 + r + 6: return False
    if H(x, n) > 12: return False
    return road_d(x, n) > r + 6.5
def core_k(x, n):
    return ((x - 0) / 780.0) ** 2 + ((n - 300) / 720.0) ** 2
for pts in STREETS:
    dp = densify(pts, 20.0)
    for i in range(len(dp) - 1):
        a, b = Vector(dp[i]), Vector(dp[i + 1]); t = b - a
        if t.length < 1: continue
        t.normalize(); s = Vector((-t.y, t.x))
        for sd in (-1, 1):
            w, d = rng.uniform(13, 20), rng.uniform(11, 16)
            c = a + s * sd * (6.0 + 6.5 + d / 2) + t * rng.uniform(-3, 3)
            ck = core_k(c.x, c.y); terr = on_terrace(c.x, c.y)
            dense = ck < 1.0 or terr
            if not dense and (ck > 2.6 or rng.random() > 0.35): continue
            r = math.hypot(w, d) / 2
            if not free(c.x, c.y, r * 0.8): continue
            if terr: fl = rng.randint(5, 7)
            elif dense: fl = rng.randint(3, 5) if ck < 0.6 else rng.randint(2, 4)
            else: fl = rng.randint(1, 2)
            add_blk((c.x, c.y, r * 0.8, w, d, fl, math.atan2(t.y, t.x), dense, terr))
# bitişik nizam dolgu: çekirdek elipsin ve Kayaaltı terasının içi (sokak aralarındaki adalar)
for gx in np.arange(-800, 800, 21.0):
    for gn in np.arange(-450, 1110, 21.0):
        x, n = gx + rng.uniform(-3, 3), gn + rng.uniform(-3, 3)
        terr = on_terrace(x, n); ck = core_k(x, n)
        if not (ck < 1.0 or terr): continue
        w, d = rng.uniform(13, 19), rng.uniform(11, 17); r = math.hypot(w, d) / 2
        if rng.random() < 0.12: continue   # avlu / küçük meydan boşlukları
        if not free(x, n, r * 0.72): continue
        fl = rng.randint(5, 7) if terr else (rng.randint(3, 5) if ck < 0.6 else rng.randint(2, 4))
        add_blk((x, n, r * 0.72, w, d, fl, rng.choice((0.0, math.pi / 2)) + rng.uniform(-0.05, 0.05), True, terr))
print("bina", len(BLK))
roof_tops = []
for (x, n, r, w, d, fl, yaw, dense, terr) in BLK:
    z0 = (TH if terr else H(x, n))
    h = fl * 3.2
    col = rng.choice(PAL) if dense else hexc("d9c7a6")
    box(x, n, z0, w, d, h, mat("blk_%d" % PAL.index(col) if col in PAL else "house", col), yaw, "blok")
    if dense:
        if rng.random() < 0.65:   # A-P1 su deposu
            cyl(x + rng.uniform(-w / 4, w / 4), n + rng.uniform(-d / 4, d / 4), z0 + h, 1.6, 2.2, mat("tank", hexc("8a5a35")), 12, "su_deposu")
        roof_tops.append((x, n, z0 + h))
    else:   # kiremit beşik çatı
        bm = bmesh.new()
        ca, sa = math.cos(yaw), math.sin(yaw)
        def P(u, v, z): return bm.verts.new((x + u * ca - v * sa, n + u * sa + v * ca, z))
        a1, a2, a3, a4 = P(-w / 2 - .6, -d / 2 - .6, z0 + h), P(w / 2 + .6, -d / 2 - .6, z0 + h), P(w / 2 + .6, d / 2 + .6, z0 + h), P(-w / 2 - .6, d / 2 + .6, z0 + h)
        r1, r2 = P(-w / 2 - .6, 0, z0 + h + d * 0.35), P(w / 2 + .6, 0, z0 + h + d * 0.35)
        bm.faces.new((a1, a2, r2, r1)); bm.faces.new((a4, r1, r2, a3)); bm.faces.new((a1, r1, a4)); bm.faces.new((a2, a3, r2))
        obj_from_bm(bm, "kiremit", mat("tile", hexc("5b6a7a")))
# çatı geçitleri (K2, A-M8): yakın çatıları zincirle
bm_walk = 0
used = set()
for i, (x, n, z) in enumerate(roof_tops):
    best = None
    for j, (x2, n2, z2) in enumerate(roof_tops):
        if j <= i or (i, j) in used: continue
        dd = math.hypot(x2 - x, n2 - n)
        if 18 < dd < 34 and abs(z2 - z) < 7 and (best is None or dd < best[0]): best = (dd, j)
    if best and rng.random() < 0.55:
        j = best[1]; x2, n2, z2 = roof_tops[j]; used.add((i, j))
        zz = min(z, z2) + 0.3; L = best[0]
        o = box((x + x2) / 2, (n + n2) / 2, zz, L, 1.4, 0.4, mat("K2", K["K2"]), math.atan2(n2 - n, x2 - x), "cati_gecidi")
        bm_walk += 1
print("gecit", bm_walk)

# ---------------------------------------------------------------- tören caddesi sakuraları + dış halka tarla / koru
for nn in np.arange(-1430, -440, 22):
    for sx in (-16, 16):
        if H(sx, nn) < 12:
            o = bpy.ops.mesh.primitive_uv_sphere_add(radius=5, location=(sx, nn, H(sx, nn) + 7), segments=10, ring_count=6)
            bpy.context.object.data.materials.append(mat("sakura", hexc("f4b6c8")))
            box(sx, nn, H(sx, nn), 0.8, 0.8, 4, mat("wood", hexc("7a5230")), 0, "govde")
for i in range(-6, 7):
    for j in range(-6, 7):
        cx, cn = i * 240.0 + 60, j * 240.0 + 40
        rr = math.hypot(cx, cn)
        if rr < 900 or rr > R - 90 or H(cx, cn) > 10 or (TX0 - 120 < cx < TX1 + 120 and cn > TN0 - 120): continue
        if any(math.hypot(cx - ex, cn - en) < er + 60 for (ex, en, er) in EXCL): continue
        if (i * 7 + j * 3) % 5 == 0:   # koru
            for k in range(26):
                x, n = cx + rng.uniform(-100, 100), cn + rng.uniform(-100, 100)
                if road_d(x, n) < 12: continue
                bpy.ops.mesh.primitive_uv_sphere_add(radius=rng.uniform(6, 10), location=(x, n, H(x, n) + 9), segments=10, ring_count=6)
                bpy.context.object.data.materials.append(mat("tree", hexc("3f7a3a")))
        else:   # tarla parselleri
            for a in range(3):
                for b2 in range(3):
                    x, n = cx - 75 + a * 75, cn - 75 + b2 * 75
                    if road_d(x, n) < 40: continue
                    box(x, n, H(x, n) + 0.05, 68, 68, 0.35, mat("field%d" % ((a + b2 + i) % 3), (hexc("b9d27a"), hexc("d8cf78"), hexc("98c46a"))[(a + b2 + i) % 3]), 0.05 * (i - j), "tarla")
# kaya üstü orman
for k in range(500):
    x, n = rng.uniform(-1800, 1800), rng.uniform(1260, 1880)
    if math.hypot(x + 60, n - 1300) < 110: continue
    bpy.ops.mesh.primitive_uv_sphere_add(radius=rng.uniform(7, 12), location=(x, n, H(x, n) + 10), segments=10, ring_count=6)
    bpy.context.object.data.materials.append(mat("tree", hexc("3f7a3a")))

# ---------------------------------------------------------------- etiketler (kuşbakışı okunur)
TOPZ = 260.0
for (t, x, n, s) in (("HOKAGE KAYASI (K3-K4)", 0, 1420, 46), ("Hokage Konutu", 0, 520, 30), ("KAYAALTI MAHALLESİ (K1 +6 m)", 0, 900, 36),
                      ("Akademi", -540, 520, 28), ("Hastane", 545, 180, 28), ("Hyūga", -1050, 380, 30), ("Uchiha", -1020, -400, 34),
                      ("Nara", -900, 540, 24), ("Akimichi", -780, -10, 24), ("Inuzuka", 760, -280, 24), ("Aburame", 880, 600, 24),
                      ("ÇEKİRDEK ŞEHİR / Shōtengai (K0+K2)", 60, 170, 34), ("Naka Nehri (K-1)", -300, -130, 26), ("Stadyum", 1050, -830, 26),
                      ("Antrenman Alanı 3", 1050, 660, 24), ("Su Kulesi", 700, 440, 22), ("A-Un Kapısı", 0, -1545, 30), ("Kaya Merdiveni", -470, 1230, 26),
                      ("Tepe Terası (K4)", -60, 1345, 24), ("Tören Caddesi", 70, -1000, 24), ("Tarlalar / korular (dış halka)", -900, -1150, 26),
                      ("Sur + devriye yolu (K3)", 1170, 960, 24)):
    label(t, x, n, TOPZ, s * 1.35)

# ---------------------------------------------------------------- render
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_shadows = True; sh.shadow_intensity = 0.45
sh.show_cavity = True; sh.cavity_type = "WORLD"; sh.show_object_outline = True; sh.object_outline_color = (0.12, 0.1, 0.1)
sc.display.light_direction = (0.45, -0.35, 0.82)
sc.render.film_transparent = False
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.78, 0.86, 0.95)
sh.background_type = "WORLD"
sc.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.clip_end = 20000

def shot(fn, loc, look, ortho=None, res=(2400, 2400), lens=35, labels=True):
    for o in LABELS: o.hide_render = not labels
    cam.location = loc
    d = Vector(look) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if ortho:
        cam.data.type = "ORTHO"; cam.data.ortho_scale = ortho
    else:
        cam.data.type = "PERSP"; cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.join(OUT, fn)
    bpy.ops.render.render(write_still=True)
    print("SHOT", fn)

shot("konoha_01_kusbakisi.png", (0, 50, 3000), (0, 50.01, 0), ortho=3500)
for o in LABELS: o.rotation_euler = (math.radians(60), 0, 0)
shot("konoha_02_guneyden.png", (300, -2600, 1500), (0, 300, 0), res=(2800, 1600), lens=30)
shot("konoha_03_kaya_merdiveni.png", (-150, 700, 160), (-260, 1180, 80), res=(2400, 1500), lens=28, labels=False)
shot("konoha_04_cekirdek_cati.png", (250, 50, 140), (0, 450, 10), res=(2400, 1500), lens=30, labels=False)
shot("konoha_05_kayaalti.png", (-350, 450, 90), (0, 850, 10), res=(2400, 1500), lens=30, labels=False)
shot("konoha_06_uchiha.png", (-700, -950, 260), (-1020, -640, 0), res=(2000, 1300), lens=35, labels=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "plan", "blender", "konoha_plan.blend"))
print("BITTI")
