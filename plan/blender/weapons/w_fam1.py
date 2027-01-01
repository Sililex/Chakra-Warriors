"""Aile 1: sopa / mızrak / asa (bo, jo, konbo*, kanabo, mizrak, shakujo, sasumata, tonfa, sansetsukon, nunchaku, amagasa*).
Ölçüler character_model.gd weapon_mesh ve combat/fx/*_fx.gd model() ile aynı; vekiller oradaki çağrıların kopyası."""
import math
from mathutils import Vector, Matrix
import wkit as W
from wkit import (Part, Atlas, Proxy, V3, grid, lathe, torus, sweep, slab, catmull, cap, frame_fn, staff, ferrule, cone_at, ctube,
                  diamond_loft, look_mat)
from weapons_bl import finish_weapon, rotX, rotY, rotZ, tr, lerp, wrap_grip

RB = "refs/weapons_bl/"


def px_spike(pr, p, d, L, w, off=0.42, role="head"):
    """Oyundaki _spike koni vekili: Basis(x*w, y*L, z*w), merkez p + y*L*off."""
    y = Vector(d).normalized()
    x = y.cross(Vector((0, 0, 1)) if abs(y.z) < 0.9 else Vector((1, 0, 0))).normalized()
    z = x.cross(y)
    pr.add_basis("cone", [tuple(x * w), tuple(y * L), tuple(z * w)], tuple(Vector(p) + y * L * off), 5, role)


def _roles(b, fn):
    for i, p in enumerate(b.v):
        r = fn(p, b.role[i])
        if r:
            b.role[i] = r


# ------------------------------------------------------------------ bo / jo
def bo():
    A = Atlas(512)
    A.add("wood", "wood", {"color": (0.47, 0.33, 0.2), "period": 7.0}, 500, 160)
    A.add("iron", "iron", {"color": (0.16, 0.16, 0.17), "rust": 0.6}, 240, 120)
    b = Part("bo"); b.cur_role = "shaft"
    staff(b, -0.70, 0.90, 0.0185, 0.0168, "wood", segs=12, round_end=False)
    b.cur_role = "cap"
    for z0, z1 in ((-0.76, -0.68), (0.88, 0.96)):
        lathe(b, [(0.0, z0), (0.016, z0), (0.0205, z0 + 0.006), (0.021, z0 + 0.012), (0.021, z1 - 0.012), (0.0205, z1 - 0.006),
                  (0.016, z1), (0.0, z1)], 14, "iron", sharp_rows=(1, 6))
    pr = Proxy()
    pr.add("cyl", (0, 0, 0.1), (0.036, 1.7, 0.036), (90, 0, 0), 8, "shaft")
    for z in (-0.72, 0.92):
        pr.add("cyl", (0, 0, z), (0.042, 0.08, 0.042), (90, 0, 0), 8, "cap")
    finish_weapon("bo", b, A, pr, blade_roles=("cap",), grip_roles=("shaft",),
                  notes="rokushaku-bō: sert ağaç, uçlarda demir başlık (prosedürel koyu bant)", sources=[RB + "bo/Bo(weapon).png",
                  "refs/bo_asa/Chain_Wind_Staff.png"])


def jo():
    A = Atlas(512)
    A.add("wood", "wood", {"color": (0.62, 0.49, 0.32), "period": 6.0}, 500, 200)
    b = Part("jo"); b.cur_role = "shaft"
    staff(b, -0.455, 0.815, 0.0152, 0.0144, "wood", segs=12, round_end=True)
    pr = Proxy(); pr.add("cyl", (0, 0, 0.18), (0.03, 1.27, 0.03), (90, 0, 0), 8, "shaft")
    finish_weapon("jo", b, A, pr, blade_roles=("shaft",), grip_roles=("shaft",),
                  notes="beyaz meşe jō, uçlar yuvarlatılmış; jō için ayrı kaynak bulunamadı (bō fotoğrafı ortak)",
                  sources=[RB + "bo/Bo(weapon).png"])


# ------------------------------------------------------------------ mizrak (yari)
def mizrak():
    A = Atlas(512)
    A.add("wood", "wood", {"color": (0.33, 0.21, 0.14), "period": 6.0}, 500, 130)
    A.add("steel", "metal", {"color": (0.66, 0.68, 0.72), "rough": 0.26, "scratches": 50}, 240, 130)
    A.add("edge", "edge", {"color": (0.9, 0.9, 0.92)}, 240, 40)
    A.add("iron", "iron", {"color": (0.45, 0.45, 0.48), "rust": 0.5, "metal": 0.95, "rough": 0.4}, 120, 90)
    A.add("red", "cord", {"color": (0.72, 0.1, 0.1), "period": 3.0}, 240, 60)
    b = Part("mizrak"); b.cur_role = "shaft"
    staff(b, -0.69, 1.10, 0.0162, 0.015, "wood", segs=10, round_end=False)
    b.cur_role = "fitting"
    ferrule(b, 1.07, 1.13, 0.02, "iron")
    lathe(b, [(0.0, 1.13), (0.0145, 1.13), (0.012, 1.145), (0.0075, 1.15), (0.0, 1.15)], 10, "iron")
    lathe(b, [(0.0, -0.69), (0.0158, -0.69), (0.015, -0.705), (0.004, -0.758), (0.0, -0.76)], 10, "iron", sharp_rows=(1,))
    b.cur_role = "blade"
    WT = [(1.14, 0.011), (1.16, 0.021), (1.19, 0.031), (1.23, 0.0368), (1.27, 0.0375), (1.31, 0.034), (1.345, 0.025), (1.38, 0.016),
          (1.42, 0.0085), (1.45, 0.004)]
    st = [(z, w, 0.0062 * (1 - 0.55 * (z - 1.14) / 0.31)) for z, w in WT]
    diamond_loft(b, st, "steel", "edge", wide="x", tip=1.47)
    # püskül (sarkan, ayrı nesne): düğüm + 12 kordon
    t = Part("dangle_puskul"); t.cur_role = "tassel"
    ferrule(t, 1.05, 1.09, 0.0225, "red", segs=12)
    for k in range(12):
        a = 2 * math.pi * k / 12
        path = [V3(math.sin(a) * 0.021, math.cos(a) * 0.021, 1.065), V3(math.sin(a) * 0.0235, math.cos(a) * 0.0235, 1.04),
                V3(math.sin(a + 0.1) * 0.026, math.cos(a + 0.1) * 0.026, 1.015)]
        ctube(t, path, [0.003, 0.0028, 0.0022], "red", segs=4, sub=3)
    pr = Proxy()
    pr.add("cyl", (0, 0, 0.2), (0.032, 1.8, 0.032), (90, 0, 0), 8, "shaft")
    pr.add("cyl", (0, 0, 1.1), (0.04, 0.06, 0.04), (90, 0, 0), 8, "fitting")
    pr.add("box", (0, 0, 1.24), (0.075, 0.012, 0.2), role="blade")
    pr.add("cone", (0, 0, 1.4), (0.038, 0.14, 0.008), (90, 0, 0), 4, "blade")
    for k in range(4):
        pr.add("box", ((k - 1.5) * 0.015, 0.0, 1.06), (0.012, 0.012, 0.09), ((k - 1.5) * 12, 0, 0), role="tassel")
    pr.add("cone", (0, 0, -0.72), (0.03, 0.08, 0.03), (-90, 0, 0), 6, "fitting")
    pr.add("cyl", (0, 0, 1.07), (0.045, 0.04, 0.045), (90, 0, 0), 8, "tassel")
    finish_weapon("mizrak", b, A, pr, extra_parts=[("dangle_puskul", t)], grip_roles=("shaft",),
                  notes="su-yari: baklava kesitli yaprak ağız (en x ekseninde, prosedürel gibi), kızıl püskül ayrı nesne dangle_puskul",
                  sources=[RB + "mizrak/Hand_Spear_(Nage-yari)_or_Javelin_(Te-yari)_with_Sheath_MET_LC-36_25_1975a_b-002.jpg",
                           RB + "mizrak/Futamari_Yari.jpg"])


# ------------------------------------------------------------------ shakujo
SHK_HEAD = 0.94
SHK_PIVOT = [(-0.078, 0.0, 0.972), (0.078, 0.0, 0.972)]


def shakujo():
    A = Atlas(512)
    A.add("shaft", "lacquer", {"color": (0.17, 0.2, 0.15), "rough": 0.3}, 500, 120)
    A.add("gold", "gold", {"color": (0.86, 0.66, 0.24), "period": 9.0}, 300, 200)
    A.add("goldd", "gold", {"color": (0.6, 0.42, 0.14), "period": 6.0}, 190, 120)
    b = Part("shakujo"); b.cur_role = "shaft"
    staff(b, -0.70, 0.86, 0.018, 0.0175, "shaft", segs=12, round_end=False)
    b.cur_role = "fitting"
    ferrule(b, -0.735, -0.685, 0.0225, "gold")
    lathe(b, [(0.0, -0.735), (0.02, -0.735), (0.012, -0.78), (0.0, -0.845)], 10, "gold")
    ferrule(b, 0.849, 0.861, 0.0235, "goldd")
    ferrule(b, 0.86, 0.92, 0.026, "gold")
    lathe(b, [(0.0, 0.914), (0.03, 0.914), (0.035, 0.919), (0.035, 0.93), (0.026, 0.936), (0.0, 0.936)], 16, "gold", sharp_rows=(1, 4))
    b.cur_role = "head"
    pts = [(0.0, 0.0), (0.04, 0.006), (0.078, 0.04), (0.093, 0.09), (0.08, 0.138), (0.046, 0.16), (0.016, 0.15), (0.0, 0.13)]
    sm = catmull(pts, 5)
    for sx in (-1.0, 1.0):
        ctube(b, [V3(x * sx, 0, SHK_HEAD + y) for x, y in sm], [0.0082] * len(sm), "gold", segs=8, sub=1)
    ctube(b, [V3(0, 0, SHK_HEAD), V3(0, 0, SHK_HEAD + 0.13)], [0.005, 0.005], "goldd", segs=8, sub=1)
    lathe(b, [(0.0, -0.026), (0.008, -0.02), (0.014, 0.0), (0.008, 0.02), (0.0, 0.026)], 12, "gold",
          M=tr(0, 0, SHK_HEAD + 0.065), sy=0.36)
    ferrule(b, SHK_HEAD + 0.137, SHK_HEAD + 0.153, 0.021, "gold", segs=8, M=Matrix.Diagonal((1, 0.24, 1, 1)))
    st = [(SHK_HEAD + 0.153, 0.012, 0.0045), (SHK_HEAD + 0.17, 0.024, 0.005), (SHK_HEAD + 0.2, 0.02, 0.0045)]
    diamond_loft(b, st, "gold", "goldd", wide="x", tip=SHK_HEAD + 0.265)
    # sallanan halkalar: ayrı adlı nesneler (dinlenme konumunda) + tek halka glb (oyunun halka mesh çerçevesinde)
    rings = []
    for k, pv in enumerate(SHK_PIVOT):
        r = Part("dangle_halka_%s" % ("L" if k == 0 else "R")); r.cur_role = "ring"
        torus(r, 0.0322, 0.003, "gold", M=tr(pv[0], pv[1], pv[2] - 0.0475) @ rotX(90), segs=20, tsegs=6, sx=1.0, sy=1.357)
        rings.append((r.name, r))
    one = Part("shakujo_halka"); one.cur_role = "ring"
    torus(one, 0.0322, 0.003, "gold", M=tr(0, -0.0475, 0), segs=20, tsegs=6, sx=1.0, sy=1.357)
    pone = Proxy(); pone.add_basis("torus", [(0.07, 0, 0), (0, 0, 0.06), (0, -0.095, 0)], (0, -0.0475, 0), 14, "ring")
    pr = Proxy()
    pr.add("cyl", (0, 0, 0.07), (0.036, 1.58, 0.036), (90, 0, 0), 8, "shaft")
    pr.add("cyl", (0, 0, -0.71), (0.045, 0.05, 0.045), (90, 0, 0), 8, "fitting")
    pr.add("cone", (0, 0, -0.79), (0.04, 0.11, 0.04), (-90, 0, 0), 6, "fitting")
    pr.add("cyl", (0, 0, 0.855), (0.047, 0.012, 0.047), (90, 0, 0), 8, "fitting")
    pr.add("cyl", (0, 0, 0.89), (0.052, 0.06, 0.052), (90, 0, 0), 8, "fitting")
    pr.add("cyl", (0, 0, 0.925), (0.07, 0.022, 0.07), (90, 0, 0), 8, "fitting")
    for sx in (-1.0, 1.0):
        pr.tube([(x * sx, 0, SHK_HEAD + y) for x, y in sm], [0.008] * len(sm), "head")
    pr.add("box", (0, 0, SHK_HEAD + 0.145), (0.042, 0.01, 0.016), role="head")
    pr.add("cone", (0, 0, SHK_HEAD + 0.205), (0.048, 0.12, 0.01), (90, 0, 0), 4, "head")
    finish_weapon("shakujo", b, A, pr, extra_parts=rings, blade_roles=("head",), grip_roles=("shaft",),
                  notes="halkalar ayrı nesne (dangle_halka_L/R, pivot ±0,078/0,972'den sarkar); tek halka glb shakujo_halka "
                        "(_shk_ring_add çerçevesi: pivot orijinde, -Y'ye sarkar, XY düzlemi)",
                  sources=["refs/shakujo/Kazuma_NM.png", "refs/shakujo/Kazuma_Channels_Chakra_to_Shakujo.png", "refs/shakujo/Hagoromo.png"],
                  extra_glbs=[("shakujo_halka", one, pone)])


# ------------------------------------------------------------------ sasumata
def sasumata():
    A = Atlas(512)
    A.add("iron", "iron", {"color": (0.24, 0.25, 0.31), "rust": 0.7, "rough": 0.5}, 500, 200)
    A.add("dk", "iron", {"color": (0.14, 0.14, 0.18), "rust": 0.4, "rough": 0.4}, 240, 120)
    A.add("wrap", "tape", {"color": (0.22, 0.16, 0.13), "dirt": 0.4, "period": 3.0}, 250, 160)
    b = Part("sasumata"); b.cur_role = "shaft"
    staff(b, -0.62, 1.30, 0.021, 0.0205, "iron", segs=10, round_end=False)
    b.cur_role = "grip"
    lathe(b, [(0.0215, -0.5), (0.025, -0.497)], 12, "wrap")
    wrap_grip(b, -0.497, 0.397, 0.0235, 0.0018, 0.03, "wrap", cols=12, rows=160)
    lathe(b, [(0.025, 0.397), (0.0215, 0.4)], 12, "wrap")
    for k in range(6):
        z = -0.42 + k * 0.15
        ferrule(b, z - 0.009, z + 0.009, 0.027, "dk", segs=12)
    b.cur_role = "fitting"
    lathe(b, [(0.0, -0.695), (0.022, -0.688), (0.0375, -0.66), (0.034, -0.63), (0.02, -0.61), (0.0, -0.605)], 10, "dk")
    b.cur_role = "head"
    lathe(b, [(0.0, 1.28), (0.03, 1.29), (0.05, 1.33), (0.045, 1.37), (0.025, 1.395), (0.0, 1.40)], 10, "iron", sy=0.75)
    for sx in (-1.0, 1.0):
        pts = [V3(0, 0, 1.32), V3(0.1 * sx, 0, 1.43), V3(0.215 * sx, 0, 1.58), V3(0.225 * sx, 0, 1.76), V3(0.15 * sx, 0, 1.9)]
        ctube(b, pts, [0.044, 0.04, 0.034, 0.026, 0.012], "iron", segs=8, sub=4)
        P2 = catmull([tuple(p) for p in pts], 4)
        def at(u):
            f = u * (len(pts) - 1); i = min(int(f), len(pts) - 2)
            return pts[i].lerp(pts[i + 1], f - i)
        for j in range(4):
            u = (j + 0.6) / 4.0; p = at(u)
            cone_at(b, p, (sx, 0, 0.25), 0.082, 0.02, "dk", segs=5)
            if j % 2 == 0:
                cone_at(b, p, (0, 1, 0.1), 0.06, 0.015, "dk", segs=5); cone_at(b, p, (0, -1, 0.1), 0.06, 0.015, "dk", segs=5)
            else:
                cone_at(b, p, (-sx, 0, 0.3), 0.05, 0.013, "dk", segs=5)
    for k in range(5):
        a = k * 2.4
        b.cur_role = "shaft"
        cone_at(b, (math.cos(a) * 0.02, math.sin(a) * 0.02, 0.62 + k * 0.14), (math.cos(a), math.sin(a), 0.15), 0.07, 0.016, "dk", segs=5)
    pr = Proxy()
    pr.add("cyl", (0, 0, 0.36), (0.042, 2.0, 0.042), (90, 0, 0), 8, "shaft")
    pr.add("cyl", (0, 0, -0.05), (0.05, 0.9, 0.05), (90, 0, 0), 8, "grip")
    for k in range(6):
        pr.add("cyl", (0, 0, -0.42 + k * 0.15), (0.054, 0.018, 0.054), (90, 0, 0), 8, "grip")
    pr.add("sphere", (0, 0, -0.65), (0.075, 0.075, 0.09), seg=8, role="fitting")
    pr.add("sphere", (0, 0, 1.34), (0.1, 0.075, 0.12), seg=8, role="head")
    for sx in (-1.0, 1.0):
        pts = [Vector(q) for q in ((0, 0, 1.32), (0.1 * sx, 0, 1.43), (0.215 * sx, 0, 1.58), (0.225 * sx, 0, 1.76), (0.15 * sx, 0, 1.9))]
        pr.tube([tuple(q) for q in pts], [0.044, 0.04, 0.034, 0.026, 0.012], "head")
        for j in range(4):
            u = (j + 0.6) / 4.0; f = u * 4; i = min(int(f), 3); q = pts[i].lerp(pts[i + 1], f - i)
            px_spike(pr, q, (sx, 0, 0.25), 0.082, 0.041, 0.45)
            if j % 2 == 0:
                px_spike(pr, q, (0, 1, 0.1), 0.06, 0.03, 0.45); px_spike(pr, q, (0, -1, 0.1), 0.06, 0.03, 0.45)
            else:
                px_spike(pr, q, (-sx, 0, 0.3), 0.05, 0.025, 0.45)
    for k in range(5):
        a = k * 2.4
        px_spike(pr, (math.cos(a) * 0.02, math.sin(a) * 0.02, 0.62 + k * 0.14), (math.cos(a), math.sin(a), 0.15), 0.07, 0.035, 0.45, "shaft")
    finish_weapon("sasumata", b, A, pr, blade_roles=("head",), grip_roles=("grip",),
                  notes="Gamaken'in sasumatası: dikenli çatal + sarmal sap dikenleri; sap sargısı gerçek sarmal bez",
                  sources=["refs/sasumata/Gamaken.png", "refs/sasumata/Gamaken_vs_Rhino.png", "refs/sasumata/Exploding_Sasumata_Attack_1.png"])


# ------------------------------------------------------------------ kanabo
def kanabo():
    A = Atlas(1024)
    A.add("iron", "iron", {"color": (0.5, 0.5, 0.53), "rust": 1.0, "rough": 0.5}, 1000, 400)
    A.add("dk", "iron", {"color": (0.2, 0.2, 0.23), "rust": 0.5}, 480, 200)
    A.add("stud", "iron", {"color": (0.38, 0.38, 0.41), "rust": 0.6, "rough": 0.42}, 480, 200)
    A.add("cloth", "tape", {"color": (0.72, 0.6, 0.4), "dirt": 0.7, "period": 5.0}, 480, 300)
    radz = [-0.42, 0.26, 0.55, 0.98, 1.3]; radr = [0.034, 0.038, 0.062, 0.105, 0.118]
    def R(z):
        P = catmull([(z_, r_) for z_, r_ in zip(radz, radr)], 12)
        for i in range(len(P) - 1):
            if P[i][0] <= z <= P[i + 1][0]:
                t = (z - P[i][0]) / ((P[i + 1][0] - P[i][0]) or 1)
                return P[i][1] + (P[i + 1][1] - P[i][1]) * t
        return radr[-1]
    b = Part("kanabo"); b.cur_role = "head"
    prof = [(0.0, -0.42)] + [(R(z), z) for z in [lerp(-0.42, 1.3, k / 40) for k in range(41)]] + [(R(1.3) * 0.8, 1.31), (0.0, 1.315)]
    lathe(b, prof, 16, "iron")
    b.cur_role = "grip"
    lathe(b, [(0.0, -0.445), (0.042, -0.44)], 12, "cloth")
    wrap_grip(b, -0.44, 0.3, 0.0425, 0.003, 0.095, "cloth", cols=14, rows=90)
    lathe(b, [(0.046, 0.3), (0.038, 0.305)], 12, "cloth")
    b.cur_role = "head"
    import random
    rng = random.Random(3311)
    for k in range(22):        # dökme oyuklar (koyu basık çukur)
        z = rng.uniform(0.5, 1.32); a = rng.random() * 2 * math.pi
        n = Vector((math.cos(a), math.sin(a), 0))
        M = look_mat(tuple(n * (R(min(z, 1.3)) - 0.004) + Vector((0, 0, z))), tuple(n))
        lathe(b, [(0.0, 0.0046), (0.018, 0.0052), (0.025, 0.0035), (0.027, 0.0)], 10, "dk", M=M, sx=1.0, sy=0.34)
    for s in range(4):         # dört sıra yumru
        a = s * math.pi * 0.5 + 0.4
        for k in range(5):
            z = 0.62 + k * 0.16
            n = Vector((math.cos(a), math.sin(a), 0))
            lathe(b, [(0.024, -0.004), (0.0245, 0.006), (0.019, 0.018), (0.01, 0.026), (0.0, 0.0285)], 12, "stud",
                  M=look_mat(tuple(n * (R(z) - 0.0) + Vector((0, 0, z))), tuple(n)))
    b.cur_role = "fitting"
    ferrule(b, -0.475, -0.445, 0.03, "dk")
    torus(b, 0.059, 0.0055, "dk", M=tr(0, 0, -0.53) @ rotY(90), segs=20, tsegs=6)
    pr = Proxy()
    pr.tube([(0, 0, z) for z in radz], radr, "head")
    pr.tube([(0, 0, -0.44), (0, 0, 0.3)], [0.042, 0.046], "grip")
    for k in range(8):
        pr.add("cyl", (0, 0, -0.4 + k * 0.095), (0.095, 0.01, 0.095), (90 + (k % 2) * 6.0, 0, 0), 10, "grip")
    for s_ in range(4):
        a = s_ * math.pi * 0.5 + 0.4
        for k in range(5):
            z = 0.62 + k * 0.16
            pr.add("sphere", (math.cos(a) * (R(z) + 0.004), math.sin(a) * (R(z) + 0.004), z), (0.05, 0.05, 0.05), seg=6, role="head")
    pr.add("cyl", (0, 0, -0.46), (0.06, 0.03, 0.06), (90, 0, 0), 10, "fitting")
    pr.add("torus", (0, 0, -0.53), (0.13, 0.13, 0.13), (0, 0, 90), 12, "fitting")
    finish_weapon("kanabo", b, A, pr, blade_roles=("head",), grip_roles=("grip",),
                  notes="Doki'nin demir kanabōsu: dökme gövde, oyuklar, dört sıra yumru, bez sargılı sap, dip halkası",
                  sources=["refs/kanabo/Doki.png"])


# ------------------------------------------------------------------ konbo (deniz kabuğu topuz)
KON_HEAD_Z = 0.56


def _konbo_atlas():
    A = Atlas(1024)
    A.add("shell", "iron", {"color": (0.56, 0.49, 0.62), "rust": 0.0, "rough": 0.55, "metal": 0.0, "scratches": 30}, 600, 400)
    A.add("dark", "iron", {"color": (0.44, 0.38, 0.5), "rust": 0.0, "rough": 0.6, "metal": 0.0}, 380, 200)
    A.add("cloth", "tape", {"color": (0.9, 0.85, 0.72), "dirt": 0.7, "period": 4.0}, 380, 200)
    A.add("red", "lacquer", {"color": (0.62, 0.08, 0.14), "rough": 0.3}, 120, 80)
    A.add("yel", "lacquer", {"color": (0.9, 0.74, 0.2), "rough": 0.3}, 120, 80)
    A.add("blk", "lacquer", {"color": (0.05, 0.04, 0.05), "rough": 0.2}, 120, 80)
    return A


def _konbo_haft(b, pr):
    b.cur_role = "grip"
    pts = [V3(0, 0, -0.58), V3(0, 0, -0.1), V3(0, 0, 0.16), V3(0, 0, 0.3)]
    rr = [0.042, 0.046, 0.058, 0.09]
    P = catmull([tuple(p) for p in pts], 10)
    R = __import__("numpy").interp(__import__("numpy").linspace(0, 3, len(P)), range(4), rr)
    lathe(b, [(0.0, -0.585)] + [(r_, p[2]) for p, r_ in zip(P, R)] + [(0.0, 0.3)], 14, "cloth")
    for k in range(9):         # sargı kıvrımları: eğik bant
        z = -0.54 + k * 0.088
        r_ = float(__import__("numpy").interp(z, [p[2] for p in P], R)) + 0.002
        lathe(b, [(r_ - 0.002, -0.005), (r_ + 0.002, -0.003), (r_ + 0.002, 0.003), (r_ - 0.002, 0.005)], 14, "cloth",
              M=tr(0, 0, z) @ rotX((k % 3) * 4.0))
    b.cur_role = "fitting"
    torus(b, 0.078, 0.0075, "dark", M=tr(0, 0, -0.67) @ rotY(90), segs=24, tsegs=8)
    pr.tube([tuple(p) for p in pts], rr, "grip")
    for k in range(9):
        pr.add("cyl", (0, 0, -0.54 + k * 0.088), (0.1, 0.008, 0.1), (90 + (k % 3) * 4.0, 0, 0), 10, "grip")
    pr.add("torus", (0, 0, -0.67), (0.17, 0.17, 0.17), (0, 0, 90), 12, "fitting")


def _konbo_head(b, pr, kind, oz):
    flat = kind == "konbo_gomu"
    b.cur_role = "head"
    zs = [-0.3, -0.16, 0.04, 0.2, 0.36] if not flat else [-0.34, -0.14, 0.1, 0.34, 0.56]
    rs = [0.12, 0.3, 0.36, 0.25, 0.06] if not flat else [0.1, 0.26, 0.27, 0.16, 0.025]
    np_ = __import__("numpy")
    P = catmull([(z, r) for z, r in zip(zs, rs)], 8)
    prof = [(0.0, zs[0] + oz - 0.004)] + [(max(0.01, r), z + oz) for z, r in P] + [(0.0, zs[-1] + oz + 0.004)]
    # kabuk sarmal sırtları: yarıçapa hafif sarmal dalga (deniz kabuğu)
    segs = 28
    Pg = []; UV = []
    for k, (r, z) in enumerate(prof):
        row = []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            wv = 1.0 + 0.035 * math.sin(a * 7 + z * 18) if 0 < k < len(prof) - 1 else 1.0
            row.append(V3(math.cos(a) * r * wv, math.sin(a) * r * wv, z))
        Pg.append(row if r > 0 else V3(0, 0, z))
        UV.append([(k / (len(prof) - 1), j / segs) for j in range(segs + 1)] if r > 0 else (k / (len(prof) - 1), 0.5))
    grid(b, Pg, "shell", W.arr_uv(UV), closed=True)
    if not flat:
        for k in range(14):    # gövdeyi bölen kıvrım (sırt)
            a = 2 * math.pi * k / 14
            cone_at(b, (math.cos(a) * 0.31, math.sin(a) * 0.31, -0.1 + oz), (math.cos(a), math.sin(a), 0), 0.05, 0.028, "dark", segs=6,
                    base_back=0.0)
    ez = 0.06
    rz = float(__import__("numpy").interp(ez, [q[0] for q in P], [q[1] for q in P]))
    e = Vector((rz - 0.012, 0.0, ez + oz))
    lathe(b, [(0.0, -0.002), (0.135, 0.0), (0.12, 0.012), (0.06, 0.022), (0.0, 0.025)], 16, "red", M=look_mat(tuple(e), (1, 0, 0)), sx=0.37, sy=1.0)
    lathe(b, [(0.0, 0.016), (0.039, 0.02), (0.03, 0.028), (0.0, 0.03)], 14, "yel", M=look_mat(tuple(e), (1, 0, 0)))
    lathe(b, [(0.0, 0.027), (0.019, 0.029), (0.0, 0.034)], 10, "blk", M=look_mat(tuple(e), (1, 0, 0)))
    if flat:
        for k in range(5):
            a = math.pi * 0.5 + k * 0.5; z = -0.05 + k * 0.08
            cone_at(b, (math.cos(a) * 0.22, math.sin(a) * 0.22, z + oz), (math.cos(a) * 0.25, math.sin(a) * 0.25, 1.0), 0.14, 0.03, "dark")
    else:
        torus(b, 0.04, 0.0055, "dark", M=tr(0, -0.34, -0.2 + oz) @ rotY(90), segs=16, tsegs=6)
        if kind == "konbo_kanat":
            for sx in (-1.0, 1.0):
                for k in range(3):
                    root = Vector((sx * 0.26, 0.09 - k * 0.09, -0.06 - k * 0.05 + oz))
                    tip = Vector((sx * (1.18 - k * 0.14), 0.16 - k * 0.1, -0.62 - k * 0.1 + oz))
                    wd = 0.1 - k * 0.012
                    d = tip - root
                    sd = d.cross(Vector((0, 1, 0))).normalized()
                    outline = [(-wd, 0.0), (wd, 0.0), (wd * 0.93, 0.3), (wd * 0.8, 0.6), (wd * 0.35, 0.86), (0.0, 1.0),
                               (-wd * 0.4, 0.84), (-wd * 0.8, 0.6), (-wd * 0.95, 0.3)]
                    L = d.length
                    fr = (lambda R0=root, D=d.normalized(), S=sd, L=L: (lambda u, v, w: tuple(R0 + S * u + D * v * L + D.cross(S) * w)))()
                    slab(b, outline, [], 0.016, fr, "shell", "dark", bevel=0.003, flat_uv=lambda u, v, wd=wd: (0.5 + u / wd * 0.25, v),
                         edge_w=[0, 0, 0.6, 1, 1, 1, 1, 1, 0.6], grind=0.012)
            cone_at(b, (0, 0, 0.34 + oz), (0, 0, 1), 0.3, 0.05, "shell")
            for k in range(5):
                a = math.pi * 0.5 + (k - 2) * 0.36
                cone_at(b, (math.cos(a) * 0.2, math.sin(a) * 0.26, -0.04 + oz), (math.cos(a) * 0.6, math.sin(a), -0.5), 0.28, 0.03, "dark")
        else:
            for k in range(9):
                a = 2 * math.pi * k / 9 + 0.2
                cone_at(b, (math.cos(a) * 0.24, math.sin(a) * 0.24, 0.2 + oz), (math.cos(a), math.sin(a), 0.55), 0.3 + (k % 3) * 0.05, 0.035, "shell", segs=7)
            for k in range(7):
                a = 2 * math.pi * k / 7
                cone_at(b, (math.cos(a) * 0.1, math.sin(a) * 0.1, 0.34 + oz), (math.cos(a) * 0.5, math.sin(a) * 0.5, 1.0), 0.2, 0.025, "dark")
            for k in range(12):
                a = k * 2.4; z = -0.2 + math.fmod(k * 0.37, 1.0) * 0.3
                cone_at(b, (math.cos(a) * 0.3, math.sin(a) * 0.3, z + oz), (math.cos(a), math.sin(a), 0.1), 0.09, 0.025, "dark")
    pr.tube([(0, 0, z + oz) for z in zs], rs, "head")
    O = Vector((0, 0, oz))
    for k in range(14 if not flat else 0):
        a = 2 * math.pi * k / 14
        pr.add("box", (math.cos(a) * 0.335, math.sin(a) * 0.335, -0.1 + oz), (0.05, 0.05, 0.05), (0, 0, math.degrees(a)), role="head")
    if flat:
        for k in range(5):
            a = math.pi * 0.5 + k * 0.5; z = -0.05 + k * 0.08
            px_spike(pr, (math.cos(a) * 0.22, math.sin(a) * 0.22, z + oz), (math.cos(a) * 0.25, math.sin(a) * 0.25, 1.0), 0.14, 0.03)
    elif kind == "konbo_kanat":
        for sx in (-1.0, 1.0):
            for k in range(3):
                root = Vector((sx * 0.26, 0.09 - k * 0.09, -0.06 - k * 0.05)) + O
                tip = Vector((sx * (1.18 - k * 0.14), 0.16 - k * 0.1, -0.62 - k * 0.1)) + O
                d = tip - root; side = d.cross(Vector((0, 1, 0))).normalized() * (0.1 - k * 0.012)
                for q in (root - side, root + side, root.lerp(tip, 0.6) + side * 0.8, tip, root.lerp(tip, 0.6) - side * 0.8):
                    pr.add("box", tuple(q), (0.002, 0.002, 0.002), role="head")
        px_spike(pr, (0, 0, 0.34 + oz), (0, 0, 1), 0.3, 0.1)
        for k in range(5):
            a = math.pi * 0.5 + (k - 2) * 0.36
            px_spike(pr, (math.cos(a) * 0.2, math.sin(a) * 0.26, -0.04 + oz), (math.cos(a) * 0.6, math.sin(a), -0.5), 0.28, 0.06)
    else:
        pr.add("box", (0, -0.34, -0.2 + oz), (0.09, 0.09, 0.09), role="head")
        for k in range(9):
            a = 2 * math.pi * k / 9 + 0.2
            px_spike(pr, (math.cos(a) * 0.24, math.sin(a) * 0.24, 0.2 + oz), (math.cos(a), math.sin(a), 0.55), 0.3 + (k % 3) * 0.05, 0.07)
        for k in range(7):
            a = 2 * math.pi * k / 7
            px_spike(pr, (math.cos(a) * 0.1, math.sin(a) * 0.1, 0.34 + oz), (math.cos(a) * 0.5, math.sin(a) * 0.5, 1.0), 0.2, 0.05)
        for k in range(12):
            a = k * 2.4; z = -0.2 + math.fmod(k * 0.37, 1.0) * 0.3
            px_spike(pr, (math.cos(a) * 0.3, math.sin(a) * 0.3, z + oz), (math.cos(a), math.sin(a), 0.1), 0.09, 0.05)


def konbo_variant(kind):
    A = _konbo_atlas()
    b = Part(kind); pr = Proxy()
    if kind in ("konbo", "konbo_sap"):
        _konbo_haft(b, pr)
    if kind == "konbo":
        _konbo_head(b, pr, "konbo_bas", KON_HEAD_Z)
    elif kind != "konbo_sap":
        _konbo_head(b, pr, kind, 0.0)
    finish_weapon(kind, b, A, pr, blade_roles=("head",), grip_roles=("grip",),
                  notes="Kyodai Konbō: deniz kabuğu baş (sarmal sırtlı gövde, göz, dikenler), bez sargılı sap; varyant " + kind,
                  sources=["refs/konbo/Kotetsu_Summoning_Shell.png", "refs/konbo/Conch_Shell_Sword.png", "refs/konbo/Conch_shell_aerial_form.png"])


# ------------------------------------------------------------------ tonfa
def tonfa():
    A = Atlas(512)
    A.add("wood", "wood", {"color": (0.33, 0.21, 0.12), "period": 6.0}, 500, 160)
    A.add("dwood", "wood", {"color": (0.22, 0.14, 0.08), "period": 4.0}, 240, 120)
    A.add("metal", "iron", {"color": (0.25, 0.25, 0.28), "rust": 0.4, "rough": 0.4}, 240, 120)
    A.add("wrap", "tape", {"color": (0.17, 0.15, 0.16), "dirt": 0.3, "period": 3.0}, 240, 120)
    b = Part("tonfa"); b.cur_role = "grip"
    gz = -0.115
    lathe(b, [(0.0, -0.115), (0.0155, -0.115)], 12, "wood")
    wrap_grip(b, -0.115, 0.043, 0.0158, 0.0026, 0.022, "wrap", cols=12, rows=60)
    lathe(b, [(0.0, 0.04), (0.019, 0.04), (0.0225, 0.05), (0.022, 0.062), (0.014, 0.07), (0.0, 0.0705)], 12, "dwood")
    b.cur_role = "body"
    M = tr(0, 0, gz) @ rotY(-90)     # yerel z -> Godot -x
    prof = [(0.0, -0.171), (0.014, -0.168), (0.0195, -0.158), (0.021, -0.14)]
    prof += [(0.021, z) for z in (-0.1, 0.0, 0.1, 0.2, 0.3, 0.38)]
    prof += [(0.021, 0.425), (0.0195, 0.441), (0.014, 0.448), (0.0, 0.451)]
    lathe(b, prof, 16, "wood", M=M)
    for xx in (-0.4, 0.12):
        ferrule(b, -xx - 0.02, -xx + 0.02, 0.0235, "metal", segs=16, M=M)
    ferrule(b, gz + 0.024, gz + 0.036, 0.025, "metal", segs=12)
    pr = Proxy()
    pr.add("cyl", (0, 0, -0.035), (0.032, 0.16, 0.032), (90, 0, 0), 10, "grip")
    for k in range(5):
        pr.add("torus", (0, 0, -0.07 + k * 0.022), (0.038, 0.02, 0.038), (90, 0, 12 if k % 2 == 0 else -12), 8, "grip")
    pr.add("sphere", (0, 0, 0.055), (0.045, 0.045, 0.03), seg=8, role="grip")
    pr.add("cyl", (-0.14, 0, gz), (0.042, 0.56, 0.042), (0, 0, 90), 12, "body")
    for xx in (-0.4, 0.12):
        pr.add("cyl", (xx, 0, gz), (0.047, 0.04, 0.047), (0, 0, 90), 12, "body")
        pr.add("sphere", (xx + (-0.03 if xx < 0 else 0.03), 0, gz), (0.042, 0.042, 0.042), seg=10, role="body")
    pr.add("cyl", (0, 0, gz + 0.03), (0.05, 0.012, 0.05), (90, 0, 0), 10, "body")
    finish_weapon("tonfa", b, A, pr, blade_roles=("body",), grip_roles=("grip",),
                  notes="yan kabza z ekseninde, gövde -x yönünde (prosedürel çerçeve); sargılı kabza, metal bilezikler",
                  sources=[RB + "tonfa/Tonfas.jpg", "refs/ikiz_tonfa/Tonfa.png"])


# ------------------------------------------------------------------ nunchaku / sansetsukon
def _stick(b, z0, ln, A_wood="wood"):
    b.cur_role = "grip"
    prof = [(0.0, z0 + 0.003), (0.014, z0 + 0.003)]
    for k in range(9):           # sekizgen, uca doğru hafif kalınlaşan çubuk
        u = k / 8
        prof.append((lerp(0.0152, 0.0165, u), z0 + 0.012 + u * (ln - 0.024)))
    prof += [(0.014, z0 + ln - 0.003), (0.0, z0 + ln - 0.003)]
    lathe(b, prof, 8, A_wood, a0=math.pi / 8)
    b.cur_role = "fitting"
    for zc in (z0 + 0.005, z0 + ln - 0.005):
        ferrule(b, zc - 0.006, zc + 0.006, 0.0175, "metal", segs=12)
    lathe(b, [(0.0, z0 + ln), (0.004, z0 + ln + 0.001), (0.004, z0 + ln + 0.004)], 8, "metal")
    torus(b, 0.0055, 0.0017, "metal", M=tr(0, 0, z0 + ln + 0.01) @ rotY(90), segs=10, tsegs=5)


def _stick_proxy(pr, o, ln):
    pr.add("cyl", (0, 0, o + ln * 0.5), (0.032, ln, 0.032), (90, 0, 0), 8, "grip")
    pr.add("cyl", (0, 0, o + 0.005), (0.035, 0.012, 0.035), (90, 0, 0), 8, "fitting")
    pr.add("cyl", (0, 0, o + ln - 0.005), (0.035, 0.012, 0.035), (90, 0, 0), 8, "fitting")
    pr.add("torus", (0, 0, o + ln + 0.01), (0.014, 0.014, 0.014), (0, 0, 90), 6, "fitting")


def _stick_atlas():
    A = Atlas(512)
    A.add("wood", "wood", {"color": (0.42, 0.16, 0.09), "period": 5.0}, 500, 200)
    A.add("metal", "iron", {"color": (0.6, 0.6, 0.64), "rust": 0.3, "metal": 0.95, "rough": 0.35}, 240, 120)
    return A


def nunchaku():
    A = _stick_atlas(); b = Part("nunchaku"); _stick(b, -0.04, 0.3)
    pr = Proxy(); _stick_proxy(pr, -0.04, 0.3)
    finish_weapon("nunchaku", b, A, pr, blade_roles=("fitting",), grip_roles=("grip",),
                  notes="eldeki çubuk (ikinci çubuk ve zincir oyunda ayrı kurulur); sekizgen kırmızı sert ağaç, metal başlık + halka",
                  sources=[RB + "nunchaku/20061117_Nunchaku.JPG", RB + "nunchaku/Bruce_Lee's_Nunchaku_in_Game_of_Death.jpg"])


def sansetsukon():
    A = _stick_atlas(); b = Part("sansetsukon"); _stick(b, 0.0, 0.62)
    pr = Proxy(); _stick_proxy(pr, 0.0, 0.62)
    finish_weapon("sansetsukon", b, A, pr, blade_roles=("fitting",), grip_roles=("grip",),
                  notes="eldeki birinci parça (diğer iki parça + zincir oyunda ayrı)", sources=[RB + "sansetsukon/3-sectional-staff.jpg"])


# ------------------------------------------------------------------ amagasa (Ame şemsiyesi)
def _canopy(b, pr, apex, rim, r, hub_z, hub_r):
    n = 20
    top = V3(0, 0, apex)
    def pt(a, q):
        return V3(math.cos(a) * r * q, math.sin(a) * r * q, rim + (apex - rim) * (1.0 - q) * 0.25)
    b.cur_role = "canopy"
    # kâğıt: kaburgalar arası hafif içe sarkan panel (3 halka), iki yüz ayrı (kalınlık 1,2 mm)
    for side, off in (("paper", 0.0006), ("paper_in", -0.0006)):
        P = [top]; UV = [(0.0, 0.5)]
        for q in (0.35, 0.7, 1.0):
            row = []; uvr = []
            for j in range(n * 2):
                a = 2 * math.pi * j / (n * 2)
                sag = 0.93 if j % 2 else 1.0
                qq = q * (sag if q > 0.9 else (1 - (1 - sag) * 0.6))
                p = pt(a, qq) + V3(0, 0, off)
                row.append(p); uvr.append((q, j / (n * 2)))
            uvr.append((q, 1.0)); P.append(row); UV.append(uvr)
        grid(b, P, side, W.arr_uv(UV), closed=True)
    b.cur_role = "ribs"
    for i in range(n):
        a0 = 2 * math.pi * i / n
        p0 = pt(a0, 1.0)
        tipp = V3(p0.x * 1.05, p0.y * 1.05, p0.z)
        ctube(b, [top, tipp], [0.0045 + r * 0.002, 0.0035], "rib", segs=5, sub=1)
        if i % 2 == 0:
            q = top.lerp(p0, 0.55)
            ctube(b, [V3(0, 0, hub_z), q], [0.003 + r * 0.0015, 0.0025], "rib", segs=5, sub=1)
    ferrule(b, hub_z - 0.025, hub_z + 0.025, hub_r * 0.5, "rib", segs=14)
    pr.add("cyl", (0, 0, hub_z), (hub_r, 0.05, hub_r), (90, 0, 0), 12, "canopy")
    for i in range(n):
        a0 = 2 * math.pi * i / n
        p0 = pt(a0, 1.0)
        pr.add("box", (p0.x * 1.05, p0.y * 1.05, p0.z), (0.008, 0.008, 0.008), role="canopy")
    pr.add("box", (0, 0, apex), (0.01, 0.01, 0.01), role="canopy")


def amagasa_variant(kind):
    A = Atlas(512)
    A.add("wood", "wood", {"color": (0.36, 0.27, 0.24), "period": 5.0}, 500, 100)
    A.add("paper", "tape", {"color": (0.38, 0.37, 0.24), "dirt": 0.5, "period": 6.0, "grime": (0.2, 0.2, 0.12)}, 250, 180)
    A.add("paper_in", "tape", {"color": (0.22, 0.21, 0.14), "dirt": 0.3, "period": 6.0}, 240, 180)
    A.add("wrap", "tape", {"color": (0.9, 0.88, 0.82), "dirt": 0.6, "period": 3.0}, 250, 90)
    A.add("steel", "metal", {"color": (0.74, 0.77, 0.81), "rough": 0.22, "scratches": 40}, 240, 90)
    A.add("rib", "lacquer", {"color": (0.11, 0.1, 0.08), "rough": 0.4}, 120, 60)
    A.add("dk", "lacquer", {"color": (0.18, 0.13, 0.11), "rough": 0.3}, 120, 60)
    A.add("edge", "edge", {"color": (0.9, 0.91, 0.93)}, 240, 30)
    b = Part(kind); pr = Proxy()
    if kind != "amagasa_govde":
        b.cur_role = "grip"
        lathe(b, [(0.0, -0.3), (0.015, -0.3), (0.015, 0.24), (0.0, 0.24)], 10, "wood")
        for k in range(5):
            zc = -0.27 + k * 0.042
            lathe(b, [(0.015, zc - 0.015), (0.017, zc - 0.013), (0.017, zc + 0.013), (0.015, zc + 0.015)], 12, "wrap")
        ferrule(b, -0.315, -0.295, 0.018, "dk")
        pr.add("cyl", (0, 0, -0.03), (0.03, 0.54, 0.03), (90, 0, 0), 8, "grip")
        for k in range(5):
            pr.add("cyl", (0, 0, -0.27 + k * 0.042), (0.034, 0.03, 0.034), (90, 0, 0), 8, "grip")
        pr.add("cyl", (0, 0, -0.305), (0.036, 0.02, 0.036), (90, 0, 0), 8, "grip")
    if kind == "amagasa_kilic":
        ferrule(b, 0.236, 0.254, 0.018, "dk")
        b.cur_role = "blade"
        st = [(lerp(0.25, 0.87, k / 10), 0.013, 0.0035) for k in range(11)]
        diamond_loft(b, st, "steel", "edge", wide="x", tip=0.95)
        pr.add("cyl", (0, 0, 0.245), (0.036, 0.018, 0.036), (90, 0, 0), 8, "grip")
        pr.add("box", (0, 0, 0.56), (0.026, 0.007, 0.62), role="blade")
        pr.add("cone", (0, 0, 0.91), (0.018, 0.08, 0.005), (90, 0, 0), 4, "blade")
        finish_weapon(kind, b, A, pr, blade_roles=("blade",), grip_roles=("grip",),
                      notes="şemsiye sapından çekilen gizli kılıç", sources=["refs/amagasa/Umbrella.PNG", "refs/amagasa/Senbon_Shower.PNG"])
        return
    b.cur_role = "shaft"
    lathe(b, [(0.0, 0.24), (0.012, 0.24), (0.012, 1.06), (0.0, 1.06)], 10, "wood")
    lathe(b, [(0.0, 1.025), (0.018, 1.03), (0.025, 1.05), (0.022, 1.075), (0.01, 1.093), (0.0, 1.095)], 10, "dk")
    pr.add("cyl", (0, 0, 0.65), (0.024, 0.82, 0.024), (90, 0, 0), 8, "shaft")
    pr.add("sphere", (0, 0, 1.06), (0.05, 0.05, 0.07), seg=8, role="shaft")
    if kind == "amagasa_a":
        _canopy(b, pr, 1.03, 0.68, 0.82, 0.62, 0.075)
    elif kind == "amagasa_y":
        _canopy(b, pr, 1.03, 0.47, 0.4, 0.42, 0.05)
    else:
        _canopy(b, pr, 1.03, 0.3, 0.085, 0.31, 0.034)
        ferrule(b, 0.508, 0.532, 0.0375, "wrap", segs=14)
        pr.add("cyl", (0, 0, 0.52), (0.075, 0.024, 0.075), (90, 0, 0), 10, "canopy")
    finish_weapon(kind, b, A, pr, blade_roles=("canopy",), grip_roles=("grip",),
                  notes="Ame şemsiyesi (%s): yağlı kâğıt panel (iki yüz), kaburga + destek telleri, bez sargılı sap" % kind,
                  sources=["refs/amagasa/Umbrella.PNG", "refs/amagasa/Senbon_Shower.PNG", "refs/amagasa/Rain_Blood_Drops.PNG"])


BUILDERS = {"bo": bo, "jo": jo, "mizrak": mizrak, "shakujo": shakujo, "sasumata": sasumata, "kanabo": kanabo, "tonfa": tonfa,
            "nunchaku": nunchaku, "sansetsukon": sansetsukon}
for _k in ("konbo", "konbo_sap", "konbo_bas", "konbo_kanat", "konbo_gomu"):
    BUILDERS[_k] = (lambda k=_k: konbo_variant(k))
for _k in ("amagasa", "amagasa_y", "amagasa_a", "amagasa_kilic", "amagasa_govde"):
    BUILDERS[_k] = (lambda k=_k: amagasa_variant(k))
