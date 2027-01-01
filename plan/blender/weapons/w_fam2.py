"""Aile 2: ağır ve kesici (savas_cekici, kama, ono, cift_tirpan, kusarigama, uc_tirpan, katar, pence, tekko, tate(+kirik),
hiraki_tate(+acik)). Ölçüler character_model.gd weapon_mesh kolları ve combat/fx/*_fx.gd model()/build() ile aynı."""
import math
import random
from mathutils import Vector, Matrix
import wkit as W
from wkit import (Part, Atlas, Proxy, V3, grid, lathe, torus, sweep, slab, catmull, cap, frame_fn, staff, ferrule, cone_at, ctube,
                  diamond_loft, look_mat)
from weapons_bl import finish_weapon, rotX, rotY, rotZ, tr, lerp, wrap_grip
from w_fam1 import px_spike

RB = "refs/weapons_bl/"
FR_YZ = frame_fn((0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))     # oyundaki add_slab: profil (y, z), kalınlık x


def chamf_rect(w, h, c):
    return [(-w / 2 + c, -h / 2), (w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2 + c, h / 2),
            (-w / 2, h / 2 - c), (-w / 2, -h / 2 + c)]


def bbox(part, c, size, region, reg_bev=None, bev=0.004, corner=None, axis="x"):
    """Pahlı kutu: axis yönünde kalınlık (slab), diğer iki eksende köşeleri pahlı dikdörtgen."""
    sx, sy, sz = size
    corner = corner if corner is not None else bev
    if axis == "x":
        fr = frame_fn(c, (0, 1, 0), (0, 0, 1), (1, 0, 0)); o = chamf_rect(sy, sz, corner); th = sx
    elif axis == "y":
        fr = frame_fn(c, (1, 0, 0), (0, 0, 1), (0, 1, 0)); o = chamf_rect(sx, sz, corner); th = sy
    else:
        fr = frame_fn(c, (1, 0, 0), (0, 1, 0), (0, 0, 1)); o = chamf_rect(sx, sy, corner); th = sz
    slab(part, o, [], th, fr, region, reg_bev or region, bevel=bev)


def dome(part, p, n, r, h, region, segs=10, sy=1.0):
    lathe(part, [(r, -0.002), (r, 0.0), (r * 0.8, h * 0.6), (r * 0.45, h * 0.92), (0.0, h)], segs, region, M=look_mat(p, n), sy=sy)


def qbez(a, c, e, t):
    return a * (1 - t) ** 2 + c * 2 * t * (1 - t) + e * t * t


# ------------------------------------------------------------------ savas_cekici (savaş çekici)
def savas_cekici():
    A = Atlas(1024)
    A.add("blk", "iron", {"color": (0.2, 0.2, 0.23), "rust": 0.6, "rough": 0.5, "scratches": 40}, 600, 400)
    A.add("blk_e", "metal", {"color": (0.36, 0.36, 0.38), "rough": 0.35, "scratches": 60}, 380, 200)
    A.add("band", "metal", {"color": (0.6, 0.62, 0.66), "rough": 0.3, "scratches": 60}, 380, 300)
    A.add("wrap", "tape", {"color": (0.58, 0.58, 0.62), "dirt": 0.7, "period": 4.0, "grime": (0.25, 0.25, 0.27)}, 600, 300)
    A.add("crack", "lacquer", {"color": (0.05, 0.05, 0.06), "rough": 0.8}, 120, 60)
    b = Part("savas_cekici"); b.cur_role = "grip"
    lathe(b, [(0.0, -0.105), (0.03, -0.1)], 12, "wrap")
    wrap_grip(b, -0.1, 1.1, 0.031, 0.004, 0.072, "wrap", cols=12, rows=200)
    b.cur_role = "fitting"
    ferrule(b, -0.105, -0.055, 0.0375, "blk_e", segs=14)
    torus(b, 0.0635, 0.0065, "blk", M=tr(0, 0, -0.16) @ rotX(90), segs=20, tsegs=8, sx=0.685, sy=1.0)
    b.cur_role = "head"
    bbox(b, (0, 0, 1.12), (0.2, 0.2, 0.05), "blk", "blk_e", bev=0.006, axis="z")
    hz = 1.36
    bbox(b, (0, 0, hz), (0.62, 0.42, 0.44), "blk", "blk_e", bev=0.02, corner=0.03)
    for sx in (-1.0, 1.0):     # vuruş yüzü: hafif bombeli, dövülmüş pah
        bbox(b, (sx * 0.32, 0, hz), (0.04, 0.36, 0.38), "blk_e", "blk_e", bev=0.012, corner=0.05)
    bbox(b, (0, 0, hz), (0.13, 0.44, 0.46), "band", "band", bev=0.004, corner=0.02)
    for sy in (-1.0, 1.0):
        for sz in (-1.0, 0.0, 1.0):
            dome(b, (0, sy * 0.22, hz + sz * 0.15), (0, sy, 0), 0.0125, 0.008, "blk_e")
    for sz in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            dome(b, (0, sy * 0.14, hz + sz * 0.23), (0, 0, sz), 0.0125, 0.008, "blk_e")
    for cx, cy, ang in ((0.2, 0.08, 20.0), (-0.18, -0.1, -35.0), (0.24, -0.12, 60.0)):
        a = math.radians(ang)
        pts = []
        rng = random.Random(int(ang * 7))
        for k in range(6):          # zikzak çatlak
            t = (k / 5 - 0.5) * 0.12
            j = rng.uniform(-0.006, 0.006)
            pts.append(V3(cx + math.cos(a) * t - math.sin(a) * j, cy + math.sin(a) * t + math.cos(a) * j, hz + 0.2205))
        ctube(b, pts, [0.0012, 0.0025, 0.003, 0.003, 0.0022, 0.001], "crack", segs=4, sub=2, flat=(1.0, 0.4))
    pr = Proxy()
    pr.add("cyl", (0, 0, 0.5), (0.062, 1.2, 0.062), (90, 0, 0), 10, "grip")
    pr.add("torus", (0, 0, -0.16), (0.14, 0.14, 0.1), (0, 90, 0), 12, "fitting")
    pr.add("cyl", (0, 0, -0.08), (0.075, 0.05, 0.075), (90, 0, 0), 10, "fitting")
    pr.add("box", (0, 0, 1.12), (0.2, 0.2, 0.05), role="head")
    pr.add("box", (0, 0, hz), (0.62, 0.42, 0.44), role="head")
    for sx in (-1.0, 1.0):
        pr.add("box", (sx * 0.32, 0, hz), (0.04, 0.36, 0.38), role="head")
    pr.add("box", (0, 0, hz), (0.13, 0.44, 0.46), role="head")
    finish_weapon("savas_cekici", b, A, pr, blade_roles=("head",), grip_roles=("grip",),
                  notes="blok başlı savaş çekici: pahlı dövme kafa, perçinli çelik kuşak, üstte çatlaklar, gri bez sargılı sap, dip halkası",
                  sources=["refs/savas_cekici/Kabutowari.png"])


# ------------------------------------------------------------------ kama (uzun saplı orak, _orak)
def kama():
    A = Atlas(1024)
    A.add("blk", "lacquer", {"color": (0.09, 0.09, 0.11), "rough": 0.3}, 600, 200)
    A.add("blade", "iron", {"color": (0.12, 0.12, 0.14), "rust": 0.3, "rough": 0.38, "scratches": 50}, 600, 300)
    A.add("edge", "edge", {"color": (0.82, 0.83, 0.86)}, 380, 100)
    A.add("red", "lacquer", {"color": (0.66, 0.06, 0.11), "rough": 0.28}, 380, 200)
    A.add("wrap", "tape", {"color": (0.64, 0.64, 0.68), "dirt": 0.6, "period": 3.0}, 380, 200)
    A.add("band", "metal", {"color": (0.62, 0.63, 0.67), "rough": 0.3}, 200, 100)
    b = Part("kama"); b.cur_role = "shaft"
    staff(b, -0.25, 1.61, 0.025, 0.0245, "blk", segs=12, round_end=False)
    b.cur_role = "grip"
    wrap_grip(b, -0.192, 0.112, 0.0275, 0.0025, 0.035, "wrap", cols=12, rows=90)
    b.cur_role = "shaft"
    wrap_grip(b, 1.288, 1.487, 0.0268, 0.0025, 0.035, "wrap", cols=12, rows=60)
    b.cur_role = "fitting"
    torus(b, 0.0506, 0.0044, "blk", M=tr(0, 0, -0.3) @ rotX(90), segs=20, tsegs=6, sx=0.70, sy=1.0)
    ferrule(b, -0.262, -0.242, 0.027, "band")
    b.cur_role = "head"
    bbox(b, (0, -0.04, 1.62), (0.07, 0.16, 0.11), "blk", "blk", bev=0.005)
    bbox(b, (0, -0.04, 1.62), (0.075, 0.12, 0.02), "band", "band", bev=0.002)
    b.cur_role = "blade"
    outer = [(-0.1, 1.66), (-0.35, 1.63), (-0.58, 1.5), (-0.76, 1.28), (-0.86, 1.02), (-0.9, 0.82)]
    inner = [(-0.8, 0.98), (-0.68, 1.22), (-0.5, 1.4), (-0.28, 1.5), (-0.1, 1.55)]
    oc = catmull(outer, 4); ic = catmull(inner, 4)
    o = oc + ic
    ew = [0.0] * len(oc) + [1.0] * len(ic)
    ew[-1] = 0.0; ew[-2] = 0.3; ew[len(oc) - 1] = 0.5
    slab(b, o, [], 0.022, FR_YZ, "blade", "blade", "edge", bevel=0.002, edge_w=ew, grind=0.03, edge_half=0.0006)
    # kızıl şerit: iç kenarın 3 cm gerisinde, iki yüzde (kalın lake bant)
    rs_out = catmull([(-0.14, 1.58), (-0.32, 1.54), (-0.54, 1.42), (-0.72, 1.22), (-0.82, 1.0), (-0.86, 0.86)], 4)
    def toward(p, q, d):
        v = Vector(q) - Vector(p); L = v.length
        return tuple(Vector(p) + v * min(1.0, d / L)) if L > 1e-6 else p
    rs_in = []
    for p in ic:
        q = min(rs_out, key=lambda r: (r[0] - p[0]) ** 2 + (r[1] - p[1]) ** 2)
        rs_in.append(toward(p, q, 0.035))
    slab(b, rs_out + rs_in, [], 0.026, FR_YZ, "red", "red", bevel=0.0015)
    pr = Proxy()
    pr.add("cyl", (0, 0, 0.68), (0.05, 1.86, 0.05), (90, 0, 0), 10, "shaft")
    for k in range(9):
        pr.add("cyl", (0, 0, -0.18 + k * 0.035), (0.058, 0.024, 0.058), (90, 0, 0), 10, "grip")
    for k in range(6):
        pr.add("cyl", (0, 0, 1.3 + k * 0.035), (0.056, 0.024, 0.056), (90, 0, 0), 10, "shaft")
    pr.add("torus", (0, 0, -0.3), (0.11, 0.11, 0.08), (0, 90, 0), 12, "fitting")
    pr.add("box", (0, -0.04, 1.62), (0.07, 0.16, 0.11), role="head")
    pr.add("box", (0, -0.04, 1.62), (0.075, 0.12, 0.02), role="head")
    pr.slab(outer + inner, 0.022, role="blade")
    pr.slab([(-0.14, 1.58), (-0.32, 1.54), (-0.54, 1.42), (-0.72, 1.22), (-0.82, 1.0), (-0.86, 0.86), (-0.8, 0.98), (-0.68, 1.22),
             (-0.5, 1.4), (-0.28, 1.5), (-0.12, 1.555)], 0.026, role="blade")
    finish_weapon("kama", b, A, pr, grip_roles=("grip",),
                  notes="uzun saplı savaş orağı: kara lake sap, gri sargılar, hilal ağız (iç kavis bileylenmiş çelik), kızıl lake bant",
                  sources=[RB + "kama/Kamas.jpg", "refs/kusarigama_bel/Kama.png"])


# ------------------------------------------------------------------ ono (balta)
def ono():
    A = Atlas(1024)
    A.add("wood", "wood", {"color": (0.33, 0.24, 0.17), "period": 7.0}, 600, 200)
    A.add("rope", "cord", {"color": (0.66, 0.56, 0.4), "period": 4.0}, 380, 200)
    A.add("iron", "iron", {"color": (0.27, 0.28, 0.27), "rust": 1.0, "rough": 0.5, "scratches": 40}, 600, 400)
    A.add("edge", "edge", {"color": (0.8, 0.81, 0.76), "worn": (0.34, 0.34, 0.33)}, 380, 200)
    A.add("dk", "iron", {"color": (0.15, 0.15, 0.15), "rust": 0.5}, 200, 100)
    b = Part("ono"); b.cur_role = "grip"
    staff(b, -0.62, 1.2, 0.0255, 0.0245, "wood", segs=12, round_end=False)
    b.cur_role = "fitting"
    ferrule(b, -0.65, -0.61, 0.031, "dk")
    for k in range(7):     # başın altındaki ip sargısı: yan yana tur
        zc = 0.46 + k * 0.05
        lathe(b, [(0.0262, -0.02), (0.0305, -0.016), (0.0315, 0.0), (0.0305, 0.016), (0.0262, 0.02)], 12, "rope",
              M=tr(0, 0, zc) @ rotX((k % 2) * 7.0))
    b.cur_role = "head"
    arc = [(-0.76 + 0.15 * u * u, 0.98 + 0.5 * u) for u in [-1.0 + i * 0.2 for i in range(11)]]
    arc_s = catmull(arc, 3)
    body = [(0.04, 0.82), (-0.12, 0.8), (-0.36, 0.62)] + arc_s + [(-0.36, 1.34), (-0.12, 1.16), (0.04, 1.14)]
    ew = [0.0, 0.0, 0.0] + [1.0] * len(arc_s) + [0.0, 0.0, 0.0]
    slab(b, body, [], 0.054, FR_YZ, "iron", "iron", "edge", bevel=0.003, edge_w=ew, grind=0.1, edge_half=0.0008,
         th_fn=lambda u, v: lerp(0.058, 0.03, min(1.0, max(0.0, (-u - 0.05) / 0.6))))
    lathe(b, [(0.0, 0.8), (0.04, 0.8), (0.046, 0.81), (0.046, 1.15), (0.04, 1.16), (0.0, 1.16)], 12, "iron", sharp_rows=(1, 4))
    bbox(b, (0, 0.1, 0.98), (0.06, 0.14, 0.2), "iron", "iron", bev=0.006, axis="y")
    # sırttaki rulo topuz: x ekseninde silindir, yüzlerinde sarmal oyuk
    M = tr(0, 0.2, 0.98) @ rotY(90)
    lathe(b, [(0.0, -0.046), (0.07, -0.046), (0.094, -0.04), (0.1, -0.03), (0.1, 0.03), (0.094, 0.04), (0.07, 0.046), (0.0, 0.046)], 20,
          "iron", M=M, sharp_rows=(1, 6))
    for sgn in (-1.0, 1.0):
        sp = [V3(sgn * 0.0465, 0.2 + math.cos(a) * r, 0.98 + math.sin(a) * r) for a, r in
              [(t * 2 * math.pi * 1.6, 0.012 + 0.055 * t) for t in [k / 30 for k in range(31)]]]
        ctube(b, sp, [0.004] * len(sp), "dk", segs=4, sub=1, flat=(0.5, 1.0))
    pr = Proxy()
    pr.add("cyl", (0, 0, 0.29), (0.05, 1.84, 0.05), (90, 0, 0), 8, "grip")
    for k in range(7):
        pr.add("cyl", (0, 0, 0.46 + k * 0.05), (0.062, 0.04, 0.062), (90 + (k % 2) * 7.0, 0, 0), 8, "fitting")
    pr.add("cyl", (0, 0, -0.63), (0.062, 0.04, 0.062), (90, 0, 0), 8, "fitting")
    pr.slab([(0.04, 0.82), (-0.12, 0.8), (-0.36, 0.62)] + arc + [(-0.36, 1.34), (-0.12, 1.16), (0.04, 1.14)], 0.05, role="head")
    pr.slab(arc + [(p[0] + 0.11, p[1]) for p in arc[::-1]], 0.058, role="head")
    pr.add("cyl", (0, 0, 0.98), (0.092, 0.36, 0.092), (90, 0, 0), 8, "head")
    pr.add("box", (0, 0.1, 0.98), (0.06, 0.14, 0.2), role="head")
    pr.add("cyl", (0, 0.2, 0.98), (0.2, 0.09, 0.2), (0, 0, 90), 12, "head")
    finish_weapon("ono", b, A, pr, blade_roles=("head",), grip_roles=("grip",),
                  notes="Sabu'nun dev baltası: dövme demir baş, geniş bileylenmiş ağız (incelen), sırtta rulo topuz, ip sargılı boyun",
                  sources=["refs/ono/Yosaku_Cut.PNG", RB + "ono/Ono_1.JPG"])


# ------------------------------------------------------------------ cift_tirpan (çift ağızlı tırpan)
def _crescent(z):
    o = [(0.03 + 0.5 * u, z + 0.06 - 0.3 * u * u) for u in [i / 12 for i in range(13)]]
    o += [(0.03 + 0.46 * u, z - 0.05 - 0.22 * u * u) for u in [i / 12 for i in range(12, -1, -1)]]
    return o


def cift_tirpan():
    A = Atlas(512)
    A.add("red", "lacquer", {"color": (0.44, 0.13, 0.16), "rough": 0.28}, 500, 120)
    A.add("silver", "metal", {"color": (0.66, 0.68, 0.72), "rough": 0.3}, 240, 120)
    A.add("wrap", "tape", {"color": (0.6, 0.61, 0.65), "dirt": 0.5, "period": 3.0}, 250, 150)
    A.add("blade", "metal", {"color": (0.78, 0.47, 0.49), "rough": 0.3, "scratches": 50, "metal": 0.75}, 240, 150)
    A.add("edge", "edge", {"color": (0.92, 0.88, 0.88)}, 240, 60)
    b = Part("cift_tirpan"); b.cur_role = "shaft"
    staff(b, -0.29, 1.21, 0.016, 0.016, "red", segs=10, round_end=False)
    lathe(b, [(0.0, 1.21), (0.016, 1.21), (0.0, 1.216)], 10, "red")
    b.cur_role = "grip"
    wrap_grip(b, -0.41, 0.21, 0.019, 0.0022, 0.05, "wrap", cols=12, rows=150)
    ferrule(b, -0.435, -0.405, 0.023, "red")
    b.cur_role = "blade"
    for z in (0.9, 1.14):
        lathe(b, [(0.0, z - 0.06), (0.026, z - 0.06), (0.029, z - 0.055), (0.029, z + 0.055), (0.026, z + 0.06), (0.0, z + 0.06)], 12,
              "silver", sharp_rows=(1, 4))
        ferrule(b, z - 0.083, z - 0.067, 0.033, "red", segs=12)
        o = _crescent(z)
        ew = [0.0] * 13 + [1.0] * 13
        ew[12] = 1.0; ew[13] = 1.0; ew[-1] = 0.0
        slab(b, o, [], 0.012, FR_YZ, "blade", "blade", "edge", bevel=0.0012, edge_w=ew, grind=0.022, edge_half=0.0005)
    pr = Proxy()
    pr.add("cyl", (0, 0, 0.46), (0.032, 1.5, 0.032), (90, 0, 0), 8, "shaft")
    pr.add("cyl", (0, 0, -0.1), (0.038, 0.62, 0.038), (90, 0, 0), 8, "grip")
    for k in range(12):
        pr.add("cyl", (0, 0, -0.38 + k * 0.05), (0.041, 0.01, 0.041), (90, 0, 0), 8, "grip")
    pr.add("cyl", (0, 0, -0.42), (0.046, 0.03, 0.046), (90, 0, 0), 8, "grip")
    for z in (0.9, 1.14):
        pr.add("cyl", (0, 0, z), (0.058, 0.12, 0.058), (90, 0, 0), 10, "blade")
        pr.add("cyl", (0, 0, z - 0.075), (0.066, 0.016, 0.066), (90, 0, 0), 10, "blade")
        pr.slab(_crescent(z), 0.012, role="blade")
    finish_weapon("cift_tirpan", b, A, pr, grip_roles=("grip",),
                  notes="çift ağızlı tırpan: kızıl lake sap, gümüş yakalar, iki hilal ağız (alt kavis bileylenmiş)",
                  sources=["refs/cift_tirpan/Double-Bladed_Scythe.png"])


# ------------------------------------------------------------------ kusarigama (Hanzō tipi, sap + orak; zincir ayrı glb)
def kusarigama():
    A = Atlas(512)
    A.add("pur", "lacquer", {"color": (0.2, 0.17, 0.29), "rough": 0.3}, 500, 140)
    A.add("dpur", "iron", {"color": (0.12, 0.1, 0.18), "rust": 0.2, "rough": 0.4, "metal": 0.7}, 240, 130)
    A.add("blade", "metal", {"color": (0.22, 0.19, 0.3), "rough": 0.32, "metal": 0.8, "scratches": 50}, 250, 130)
    A.add("edge", "edge", {"color": (0.9, 0.9, 0.93)}, 240, 60)
    A.add("wrap", "tape", {"color": (0.9, 0.9, 0.93), "dirt": 0.6, "period": 3.0}, 250, 120)
    A.add("chain", "iron", {"color": (0.3, 0.3, 0.33), "rust": 0.6, "rough": 0.45}, 120, 60)
    b = Part("kusarigama"); b.cur_role = "fitting"
    ferrule(b, -0.365, -0.335, 0.022, "dpur")
    torus(b, 0.011, 0.0028, "chain", M=tr(0, 0, -0.375) @ rotY(90), segs=14, tsegs=6)
    b.cur_role = "grip"
    wrap_grip(b, -0.34, 0.28, 0.0178, 0.0022, 0.066, "wrap", cols=12, rows=160)
    b.cur_role = "shaft"
    lathe(b, [(0.0, 0.27), (0.017, 0.27), (0.017, 0.7), (0.0, 0.7)], 10, "pur")
    b.cur_role = "blade"
    bbox(b, (0, 0.005, 0.72), (0.048, 0.07, 0.11), "dpur", "dpur", bev=0.004)
    p_out = Vector((0.03, 0.765)); c_out = Vector((0.4, 0.82)); tip = Vector((0.63, 0.58))
    NB = 24
    outer = []; inner = []
    for j in range(NB + 1):
        t = j / NB
        q = qbez(p_out, c_out, tip, t)
        tg = (qbez(p_out, c_out, tip, min(1.0, t + 0.01)) - qbez(p_out, c_out, tip, max(0.0, t - 0.01))).normalized()
        nrm = Vector((-tg.y, tg.x))
        if nrm.y > 0:
            nrm = -nrm
        wd = 0.11 * max(0.0, 1.0 - t ** 2.2) ** 0.7
        outer.append(tuple(q)); inner.append(tuple(q + nrm * wd))
    o = inner[:-1] + outer[::-1]
    ew = [1.0] * (NB) + [0.0] * (NB + 1)
    ew[0] = 0.0; ew[NB] = 1.0
    slab(b, o, [], 0.013, FR_YZ, "blade", "blade", "edge", bevel=0.0012, edge_w=ew, grind=0.04, edge_half=0.0005)
    pr = Proxy()
    pr.add("cyl", (0, 0, -0.35), (0.044, 0.03, 0.044), (90, 0, 0), 10, "fitting")
    pr.add("torus", (0, 0, -0.375), (0.028, 0.028, 0.028), (0, 0, 90), 8, "fitting")
    pr.add("cyl", (0, 0, -0.03), (0.036, 0.62, 0.036), (90, 0, 0), 10, "grip")
    pr.add("cyl", (0, 0, 0.5), (0.034, 0.44, 0.034), (90, 0, 0), 8, "shaft")
    pr.add("box", (0, 0.005, 0.72), (0.048, 0.07, 0.11), role="blade")
    pr.slab(inner + outer[::-1], 0.013, role="blade")
    finish_weapon("kusarigama", b, A, pr, grip_roles=("grip",),
                  notes="Hanzō tipi kusarigama: beyaz sargılı sap, mor lake üst sap, uzun kavisli orak (iç kenar beyaz çelik); "
                        "zincir oyunda fizikli, aile 3'te ayrı halka nesnesi",
                  sources=[RB + "kusarigama/Kusarigama-crop.jpg", "refs/kusarigama_bel/Kusarigama.png", "refs/kusarigama_bel/Kama.png"])


# ------------------------------------------------------------------ uc_tirpan (Hidan'ın üç ağızlı tırpanı)
def uc_tirpan():
    A = Atlas(1024)
    A.add("red", "lacquer", {"color": (0.5, 0.06, 0.07), "rough": 0.3}, 600, 160)
    A.add("blade", "metal", {"color": (0.45, 0.06, 0.07), "rough": 0.3, "metal": 0.7, "scratches": 70, "bare": (0.6, 0.3, 0.3)}, 600, 300)
    A.add("edge", "edge", {"color": (0.92, 0.92, 0.9)}, 380, 120)
    A.add("dred", "iron", {"color": (0.3, 0.04, 0.05), "rust": 0.2, "metal": 0.6}, 380, 160)
    A.add("blk", "lacquer", {"color": (0.06, 0.05, 0.05), "rough": 0.3}, 600, 140)
    A.add("wrap", "tape", {"color": (0.9, 0.88, 0.84), "dirt": 0.7, "period": 3.0}, 380, 200)
    A.add("ring", "lacquer", {"color": (0.88, 0.87, 0.84), "rough": 0.35}, 200, 100)
    o = -0.16
    b = Part("uc_tirpan"); b.cur_role = "grip"
    lathe(b, [(0.0, o + 0.02), (0.019, o + 0.025)], 12, "wrap")
    wrap_grip(b, o + 0.025, o + 0.59, 0.0205, 0.0022, 0.058, "wrap", cols=12, rows=150)
    b.cur_role = "shaft"
    lathe(b, [(0.0, o + 0.585), (0.02, o + 0.585), (0.02, o + 1.16), (0.02, o + 2.05), (0.0, o + 2.05)], 12, "red")
    lathe(b, [(0.0201, o + 1.16), (0.0201, o + 2.05)], 12, "blk")
    ferrule(b, o + 2.045, o + 2.085, 0.022, "red")
    BL = [(1.27, 1.47, 0.60, 0.92), (1.53, 1.73, 0.80, 1.15), (1.80, 2.03, 1.02, 1.39)]
    pr = Proxy()
    pr.add("cyl", (0, 0, o + 0.31), (0.042, 0.56, 0.042), (90, 0, 0), 10, "grip")
    pr.add("cyl", (0, 0, o + 0.875), (0.04, 0.57, 0.04), (90, 0, 0), 8, "shaft")
    pr.add("cyl", (0, 0, o + 1.605), (0.04, 0.89, 0.04), (90, 0, 0), 8, "shaft")
    pr.add("cyl", (0, 0, o + 2.065), (0.044, 0.04, 0.044), (90, 0, 0), 8, "shaft")
    b.cur_role = "blade"
    for za_, zb_, ty, tz in BL:
        za = o + za_; zb = o + zb_
        tip = Vector((ty, o + tz))
        bbox(b, (0, 0, (za + zb) / 2), (0.052, 0.062, zb - za), "ring", "ring", bev=0.003, axis="z")
        bbox(b, (0, -0.05, (za + zb) / 2 + 0.01), (0.034, 0.04, (zb - za) * 0.85), "dred", "dred", bev=0.004, axis="z")
        p_out = Vector((0.03, zb - 0.01)); c_out = Vector((0.46 * tip.x, zb + 0.005))
        N = 22; W0 = (zb - za) - 0.01
        outer = []; inner = []
        for j in range(N + 1):
            t = j / N
            q = qbez(p_out, c_out, tip, t)
            tg = (qbez(p_out, c_out, tip, min(1.0, t + 0.01)) - qbez(p_out, c_out, tip, max(0.0, t - 0.01))).normalized()
            nrm = Vector((-tg.y, tg.x))
            if nrm.y > 0:
                nrm = -nrm
            outer.append(tuple(q)); inner.append(tuple(q + nrm * W0 * max(0.0, 1.0 - t ** 2.4) ** 0.75))
        ol = inner[:-1] + outer[::-1]
        ew = [0.0] * N + [1.0] * (N + 1)
        ew[-1] = 0.3
        slab(b, ol, [], 0.016, FR_YZ, "blade", "blade", "edge", bevel=0.0012, edge_w=ew, grind=0.035, edge_half=0.0006)
        pr.add("box", (0, 0, (za + zb) * 0.5), (0.052, 0.062, zb - za), role="blade")
        pr.add("box", (0, -0.05, (za + zb) * 0.5 + 0.01), (0.034, 0.04, (zb - za) * 0.85), role="blade")
        pr.slab(inner + outer[::-1], 0.018, role="blade")
    finish_weapon("uc_tirpan", b, A, pr, grip_roles=("grip",),
                  notes="Hidan'ın üç ağızlı kızıl tırpanı: bez sargı, kızıl/siyah sap, beyaz bilezikler, dış kenarı bileylenmiş üç hilal",
                  sources=["refs/uc_tirpan/Hidan_s_Scythe1.png", "refs/uc_tirpan/NSUNRHidan.png", "refs/uc_tirpan/Hidan.png"])


# ------------------------------------------------------------------ katar
def katar():
    A = Atlas(512)
    A.add("steel", "metal", {"color": (0.72, 0.74, 0.78), "rough": 0.24, "scratches": 60}, 300, 160)
    A.add("edge", "edge", {"color": (0.92, 0.93, 0.95)}, 200, 60)
    A.add("brass", "gold", {"color": (0.62, 0.48, 0.24), "period": 6.0}, 300, 160)
    A.add("dark", "cord", {"color": (0.22, 0.18, 0.15), "period": 3.0}, 200, 120)
    b = Part("katar"); b.cur_role = "frame"
    for s_ in (-1.0, 1.0):
        bbox(b, (-0.015, 0.0, 0.056 * s_), (0.22, 0.016, 0.014), "brass", "brass", bev=0.002, axis="z")
        lathe(b, [(0.0, -0.011), (0.007, -0.009), (0.011, -0.003), (0.011, 0.003), (0.007, 0.009), (0.0, 0.011)], 10, "brass",
              M=tr(-0.125, 0, 0.056 * s_))
    b.cur_role = "grip"
    for x in (-0.018, 0.022):
        lathe(b, [(0.0, -0.056), (0.009, -0.056), (0.0115, -0.03), (0.0125, 0.0), (0.0115, 0.03), (0.009, 0.056), (0.0, 0.056)], 10,
              "dark", M=tr(x, 0, 0))
    b.cur_role = "blade"
    bbox(b, (0.096, 0, 0), (0.022, 0.024, 0.128), "brass", "brass", bev=0.003, axis="y")
    st = [(0.105, 0.046, 0.006), (0.16, 0.042, 0.0058), (0.22, 0.036, 0.0054), (0.27, 0.03, 0.005), (0.33, 0.021, 0.0045),
          (0.39, 0.011, 0.0035)]
    diamond_loft(b, [(z, w, t) for z, w, t in st], "steel", "edge", wide="x", tip=0.44, z_axis_M=rotY(90))
    pr = Proxy()
    for s_ in (-1.0, 1.0):
        pr.add("box", (-0.015, 0.0, 0.056 * s_), (0.22, 0.016, 0.014), role="frame")
        pr.add("sphere", (-0.125, 0.0, 0.056 * s_), (0.022, 0.022, 0.022), seg=6, role="frame")
    for x in (-0.018, 0.022):
        pr.add("cyl", (x, 0, 0), (0.022, 0.112, 0.022), (90, 0, 0), 6, "grip")
    pr.add("box", (0.096, 0, 0), (0.022, 0.024, 0.128), role="blade")
    flip = Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))
    pr.slab([(0.105, -0.046), (0.27, -0.03), (0.44, 0.0), (0.27, 0.03), (0.105, 0.046)], 0.012, xf=flip, role="blade")
    pr.add("box", (0.25, 0, 0), (0.3, 0.015, 0.006), role="blade")
    finish_weapon("katar", b, A, pr, grip_roles=("grip",), plate_y=True,
                  notes="H kabzalı yumruk hançeri: pirinç yan kollar, iki sargılı tutamak, +x yönünde baklava kesitli üçgen ağız",
                  sources=[RB + "katar/Ornamental_katar.jpg"])


# ------------------------------------------------------------------ pence (pençe)
def pence():
    A = Atlas(512)
    A.add("dk", "iron", {"color": (0.15, 0.15, 0.17), "rust": 0.4, "rough": 0.42}, 300, 160)
    A.add("plate", "iron", {"color": (0.32, 0.32, 0.35), "rust": 0.5, "rough": 0.45}, 300, 160)
    A.add("edge", "edge", {"color": (0.7, 0.71, 0.74), "worn": (0.2, 0.2, 0.22)}, 200, 80)
    A.add("hole", "lacquer", {"color": (0.06, 0.06, 0.07), "rough": 0.7}, 100, 60)
    b = Part("pence"); b.cur_role = "plate"
    holes = [ellipse_pts((-0.03 + (k % 2) * 0.03 + 0.02, -0.025 + k * 0.025), 0.006, 10) for k in range(3)]
    # el sırtı plakası: oyundakinde plaka x boyunca 0.11, z boyunca 0.1, kalınlık y 0.022 (üç delik)
    fr = frame_fn((-0.02, 0.048, 0.0), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    slab(b, chamf_rect(0.11, 0.1, 0.012), holes, 0.022, fr, "plate", "plate", bevel=0.003)
    bbox(b, (0.04, 0.035, 0.0), (0.035, 0.04, 0.095), "dk", "dk", bev=0.004, axis="y")
    b.cur_role = "blade"
    for k in range(3):
        z = (k - 1) * 0.03
        torus(b, 0.0118, 0.0024, "dk", M=tr(0.06, 0.015, z) @ rotX(90), segs=14, tsegs=6, sx=1.0, sy=0.72)
        top = []; bot = []
        for j in range(17):
            t = j / 16
            yc = 0.04 + 0.03 * math.sin(t * math.pi * 0.8) - t * t * 0.05
            wv = 0.024 * (1.0 - t * 0.85) + 0.003
            x = 0.06 + t * 0.42
            top.append((x, yc + wv * 0.5)); bot.append((x, yc - wv * 0.5))
        ol = bot + top[::-1]
        ew = [0.0] * 17 + [1.0] * 17
        ew[16] = 1.0; ew[-1] = 0.0
        def frm(u, v, w, z=z):
            t = max(0.0, (u - 0.06) / 0.42)
            return (u, v, z * (1 + t * 0.25) + w)
        slab(b, ol, [], 0.006, frm, "dk", "dk", "edge", bevel=0.0008, edge_w=ew, grind=0.005, edge_half=0.0004)
    pr = Proxy()
    pr.add("box", (-0.02, 0.048, 0.0), (0.11, 0.022, 0.1), role="plate")
    pr.add("box", (0.04, 0.035, 0.0), (0.035, 0.04, 0.095), role="plate")
    for k in range(3):
        z = (k - 1) * 0.03
        pr.add("torus", (0.06, 0.015, z), (0.028, 0.028, 0.02), seg=8, role="blade")
        prev = Vector((0.06, 0.04, z))
        for j in range(1, 9):
            t = j / 8
            p = Vector((0.06 + t * 0.42, 0.04 + 0.03 * math.sin(t * math.pi * 0.8) - t * t * 0.05, z * (1.0 + t * 0.25)))
            wv = 0.024 * (1.0 - t * 0.85) + 0.003
            pr.add("box", tuple((p + prev) / 2), (0.006, wv, 0.006), role="blade")
            pr.add("box", tuple(p), (0.003, 0.003, 0.003), role="blade")
            prev = p
    finish_weapon("pence", b, A, pr, grip_roles=("plate",), plate_y=True,
                  notes="pençe: el sırtı plakası (üç delik), parmak halkaları, +x yönünde üç kavisli pençe bıçağı (üst kenar bileylenmiş)",
                  sources=[RB + "pence/Indian_bagh_nakh.jpg"])


def ellipse_pts(c, r, n):
    return [(c[0] + math.cos(2 * math.pi * k / n) * r, c[1] + math.sin(2 * math.pi * k / n) * r) for k in range(n)]


# ------------------------------------------------------------------ tekko
def tekko():
    A = Atlas(512)
    A.add("iron", "iron", {"color": (0.26, 0.26, 0.28), "rust": 0.7, "rough": 0.45}, 300, 160)
    A.add("iron_l", "metal", {"color": (0.42, 0.42, 0.45), "rough": 0.35, "scratches": 50}, 300, 160)
    b = Part("tekko"); b.cur_role = "grip"
    lathe(b, [(0.0, -0.054), (0.0105, -0.054), (0.012, -0.048), (0.012, 0.048), (0.0105, 0.054), (0.0, 0.054)], 10, "iron")
    b.cur_role = "blade"
    bbox(b, (0.062, 0, 0), (0.014, 0.038, 0.102), "iron_l", "iron_l", bev=0.0025, corner=0.008)
    for z in (-0.034, 0.0, 0.034):
        lathe(b, [(0.0, -0.002), (0.009, -0.002), (0.0085, 0.004), (0.004, 0.018), (0.0, 0.026)], 7, "iron_l",
              M=look_mat((0.068, 0, z), (1, 0, 0)), sharp_rows=(1,))
    for sz in (-1.0, 1.0):
        a = V3(0, 0, sz * 0.05); m = V3(0.028, 0.034, sz * 0.054); c = V3(0.058, 0.012, sz * 0.05)
        ctube(b, [a, m, c], [0.0052, 0.0052, 0.0052], "iron", segs=8, sub=5)
    pr = Proxy()
    pr.add("cyl", (0, 0, 0), (0.024, 0.108, 0.024), (90, 0, 0), 8, "grip")
    pr.add("box", (0.062, 0, 0), (0.014, 0.038, 0.102), role="blade")
    for z in (-0.034, 0.0, 0.034):
        pr.add("cone", (0.082, 0, z), (0.018, 0.028, 0.018), (0, 0, -90), 5, "blade")
    for sz in (-1.0, 1.0):
        pr.tube([(0, 0, sz * 0.05), (0.028, 0.034, sz * 0.054), (0.058, 0.012, sz * 0.05)], [0.005] * 3, "blade")
    finish_weapon("tekko", b, A, pr, grip_roles=("grip",), plate_y=True,
                  notes="tekkō: avuç çubuğu, üç çivili eklem plakası, parmak üstünden geçen iki üzengi kemeri (dövme demir)",
                  sources=["refs/tekko/Tentens_tools.png"])


# ------------------------------------------------------------------ tate (yuvarlak tahta kalkan)
def tate_variant(kind):
    A = Atlas(1024)
    A.add("planks", "planks", {"color": (0.5, 0.36, 0.22), "n": 7, "period": 9.0, "dirt": 0.5}, 600, 600)
    A.add("wood_in", "wood", {"color": (0.4, 0.29, 0.18), "period": 7.0}, 380, 300)
    A.add("iron", "iron", {"color": (0.3, 0.31, 0.33), "rust": 1.0, "rough": 0.5, "scratches": 40}, 380, 300)
    A.add("strap", "tape", {"color": (0.24, 0.16, 0.1), "dirt": 0.4, "period": 5.0}, 200, 100)
    A.add("crack", "lacquer", {"color": (0.06, 0.045, 0.035), "rough": 0.9}, 100, 60)
    r = 0.4
    b = Part(kind); b.cur_role = "blade"
    # ön yüz: tahta kubbe (x yönüne bakar), düzlemsel UV ile tahtalar y yönünde dizili
    xs = [0.03, 0.075, 0.115]; rr = [r, r * 0.86, r * 0.42]
    prof = catmull(list(zip(xs, rr)), 6)
    segs = 40
    P = []; UVs = []
    for i, (x, rad) in enumerate(prof):
        row = []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            row.append(V3(x, math.cos(a) * rad, math.sin(a) * rad))
        P.append(row)
    P.append(V3(xs[-1] + 0.0, 0, 0))
    def uvf(i, j, reg):
        if i >= len(prof):
            return (0.5, 0.5)
        x, rad = prof[i]
        a = 2 * math.pi * (j % segs) / segs
        return (0.5 + math.cos(a) * rad / (2 * r) * 0.98, 0.5 + math.sin(a) * rad / (2 * r) * 0.98)
    grid(b, P, "planks", uvf, closed=True)
    # arka yüz (iç): 1.2 cm geride ince kabuk
    prof_in = [(x - 0.012, max(0.0, rad - 0.006)) for x, rad in prof]
    lathe(b, [(rad, x) for x, rad in prof_in] + [(0.0, prof_in[-1][0])], 40, "wood_in", M=rotY(90))
    for k in range(7):          # arka çapraz lata yerine: tahtaları birleştiren iki enine kiriş
        pass
    for s_ in (-1.0, 1.0):
        bbox(b, (0.012, 0, 0.09 * s_), (0.012, 0.13, 0.03), "strap", "strap", bev=0.002)
        bbox(b, (0.02, 0, 0.2 * s_), (0.014, 0.6, 0.05), "wood_in", "wood_in", bev=0.003)
    # demir kenar: yassı bant (radyal 6,6 cm, kalınlık 8 mm) + ön yüze dönen dudak
    lathe(b, [(0.379, 0.036), (0.392, 0.032), (0.412, 0.034), (0.414, 0.04), (0.412, 0.046), (0.392, 0.048), (0.379, 0.044)], 48,
          "iron", M=rotY(90), closed_prof=True)
    lathe(b, [(0.0, 0.18), (0.03, 0.178), (0.06, 0.168), (0.085, 0.15), (0.1, 0.125), (0.104, 0.11)], 20, "iron", M=rotY(90))
    lathe(b, [(0.104, 0.11), (0.135, 0.114), (0.135, 0.096), (0.104, 0.098)], 24, "iron", M=rotY(90), closed_prof=True)
    for k in range(12):
        a = 2 * math.pi * k / 12
        yy = math.cos(a) * r * 0.9; zz = math.sin(a) * r * 0.9
        xs_ = float(__import__("numpy").interp(r * 0.9, rr[::-1], xs[::-1]))
        dome(b, (xs_ - 0.002, yy, zz), (1, 0, 0), 0.0135, 0.011, "iron")
    if kind == "tate_kirik":
        for yc, zc, L, ang in ((0.16, 0.05, 0.3, 30.0), (-0.12, 0.17, 0.24, -48.0), (0.03, -0.2, 0.2, 76.0)):
            a = math.radians(ang); rng = random.Random(int(L * 1000))
            pts = []
            for k in range(9):
                t = (k / 8 - 0.5) * L
                j = rng.uniform(-0.008, 0.008)
                y = yc + math.cos(a) * t - math.sin(a) * j; z = zc + math.sin(a) * t + math.cos(a) * j
                rad = math.hypot(y, z)
                x = float(__import__("numpy").interp(min(rad, r), rr[::-1], xs[::-1])) + 0.001
                pts.append(V3(x, y, z))
            ctube(b, pts, [0.002, 0.004, 0.006, 0.007, 0.007, 0.006, 0.005, 0.003, 0.001], "crack", segs=4, sub=2, flat=(0.3, 1.0))
    pr = Proxy()
    pr.tube([(0.03, 0, 0), (0.075, 0, 0), (0.115, 0, 0)], [r, r * 0.86, r * 0.42], "blade")
    pr.add("torus", (0.04, 0, 0), (r * 2.06, 0.1, r * 2.06), (0, 0, 90), 28, "blade")
    pr.add("sphere", (0.135, 0, 0), (0.09, 0.2, 0.2), seg=12, role="blade")
    pr.add("cyl", (0.105, 0, 0), (0.27, 0.018, 0.27), (0, 0, 90), 14, "blade")
    for s_ in (-1.0, 1.0):
        pr.add("box", (0.012, 0, 0.09 * s_), (0.012, 0.13, 0.03), role="grip")
    finish_weapon(kind, b, A, pr, blade_roles=("blade",), grip_roles=("grip",), plate_y=True,
                  notes="yuvarlak tahta kalkan (%s): yedi tahta, demir kenar bandı, demir göbek, on iki perçin, iç kayış" % kind,
                  sources=["refs/tate/Renga_Vs_Chunin.png", "refs/tate/Retractable_Shield_2.png"])


# ------------------------------------------------------------------ hiraki_tate (açılır kalkan)
def hiraki_tate_variant(kind):
    A = Atlas(512)
    A.add("blue", "metal", {"color": (0.21, 0.27, 0.38), "rough": 0.4, "metal": 0.6, "scratches": 40}, 300, 300)
    A.add("white", "lacquer", {"color": (0.86, 0.84, 0.88), "rough": 0.32}, 200, 140)
    A.add("red", "lacquer", {"color": (0.8, 0.13, 0.13), "rough": 0.3}, 200, 100)
    A.add("black", "lacquer", {"color": (0.1, 0.1, 0.12), "rough": 0.3}, 200, 100)
    A.add("blue_e", "edge", {"color": (0.62, 0.64, 0.68), "worn": (0.21, 0.27, 0.38)}, 200, 60)
    b = Part(kind); b.cur_role = "grip"
    lathe(b, [(0.0, -0.12), (0.055, -0.12), (0.0625, -0.112), (0.0625, 0.112), (0.055, 0.12), (0.0, 0.12)], 20, "white",
          sharp_rows=(1, 4))
    bbox(b, (0.058, 0, 0.0), (0.016, 0.03, 0.25), "red", "red", bev=0.002)
    bbox(b, (0.067, 0, 0.0), (0.008, 0.012, 0.2), "black", "black", bev=0.0015)
    pr = Proxy()
    pr.add("cyl", (0, 0, 0.0), (0.125, 0.24, 0.125), (90, 0, 0), 12, "grip")
    pr.add("box", (0.058, 0, 0.0), (0.016, 0.03, 0.25), role="grip")
    pr.add("box", (0.067, 0, 0.0), (0.008, 0.012, 0.2), role="grip")
    if kind == "hiraki_tate_acik":
        b.cur_role = "blade"
        R = 0.41
        fr = frame_fn((0.075, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
        for k in range(8):
            a0 = 2 * math.pi * k / 8 + 0.012; a1 = 2 * math.pi * (k + 1) / 8 - 0.012
            o = [(0.0, 0.0)] + [(math.cos(lerp(a0, a1, j / 8)) * R, math.sin(lerp(a0, a1, j / 8)) * R) for j in range(9)]
            ew = [0.0] + [1.0] * 9
            slab(b, o, [], 0.014, fr, "blue", "blue", "blue_e", bevel=0.0015, edge_w=ew, grind=0.012, edge_half=0.0015)
            pr.slab(o, 0.014, xf=tr(0.075, 0, 0), role="blade")
        for k in range(20):
            if k % 7 == 3:
                continue
            a = 2 * math.pi * k / 20
            M = tr(0.084, math.cos(a) * 0.27, math.sin(a) * 0.27) @ rotX(-math.degrees(a))
            o = chamf_rect(0.018, 0.075, 0.004)
            slab(b, o, [], 0.004, lambda u, v, w, M=M: tuple(M @ Vector((w, u, v))), "white", "white", bevel=0.0008)
        for yc, zc, col in ((0.15, -0.08, "red"), (-0.15, 0.08, "black")):
            M = tr(0.09, yc, zc) @ rotX(28)
            slab(b, chamf_rect(0.3, 0.035, 0.006), [], 0.012, lambda u, v, w, M=M: tuple(M @ Vector((w, u, v))), col, col, bevel=0.002)
            pr.add("box", (0.09, yc, zc), (0.012, 0.3, 0.035), (28, 0, 0), role="blade")
    finish_weapon(kind, b, A, pr, blade_roles=("blade",) if kind == "hiraki_tate_acik" else ("grip",), grip_roles=("grip",),
                  plate_y=kind == "hiraki_tate_acik",
                  notes="açılır kalkan (%s): beyaz lake bilek silindiri, kızıl/siyah şerit; açıkken sekiz mavi çelik dilim + beyaz işaretler" % kind,
                  sources=["refs/hiraki_tate/Retractable_Shield_2.png"])


BUILDERS = {"savas_cekici": savas_cekici, "kama": kama, "ono": ono, "cift_tirpan": cift_tirpan, "kusarigama": kusarigama,
            "uc_tirpan": uc_tirpan, "katar": katar, "pence": pence, "tekko": tekko}
for _k in ("tate", "tate_kirik"):
    BUILDERS[_k] = (lambda k=_k: tate_variant(k))
for _k in ("hiraki_tate", "hiraki_tate_acik"):
    BUILDERS[_k] = (lambda k=_k: hiraki_tate_variant(k))
