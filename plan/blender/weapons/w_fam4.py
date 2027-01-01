"""Aile 4: yelpaze ve kâğıt / özel (yelpaze = tessen, fuma_makimono, kyodai_shuriken, el_shuriken, fuma_shuriken, fuma_kapali,
fuma_kare). Ölçüler character_model.gd: yelpaze kolu, _w_star, _fuma, _kyodai, _fuma_kare, _makimono."""
import math
from mathutils import Vector, Matrix
import wkit as W
from wkit import (Part, Atlas, Proxy, V3, grid, lathe, torus, sweep, slab, catmull, cap, frame_fn, staff, ferrule, cone_at, ctube,
                  diamond_loft, look_mat)
from weapons_bl import finish_weapon, rotX, rotY, rotZ, tr, lerp, wrap_grip
from w_fam2 import bbox, dome

RB = "refs/weapons_bl/"


def to_xy_M(c=(0, 0, 0), ang_deg=0.0):
    """Oyundaki to_xy (profil u -> y, v -> -x, kalınlık -> z), z etrafında ang döndürülmüş, c'de."""
    B = Matrix(((0, 0, -1, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
    return tr(*c) @ rotZ(ang_deg) @ B


def star_outline(R, w, n, ratio=-1.0):
    r_in = R * (ratio if ratio > 0 else min(0.36, max(0.26, w / R)))
    o = []
    for k in range(n):
        a = 2 * math.pi * k / n; a2 = 2 * math.pi * (k + 0.5) / n; a3 = 2 * math.pi * (k + 1) / n
        P = lambda ang, rr: Vector((math.sin(ang), math.cos(ang))) * rr
        o.append(tuple(P(a, R)))
        for j in (1, 2, 3):
            t = j / 4
            p = P(a, R) * (1 - t) + P(a2, r_in) * t
            o.append(tuple(p * (1 - 0.07 * math.sin(t * math.pi))))
        o.append(tuple(P(a2, r_in)))
        for j in (1, 2, 3):
            t = j / 4
            p = P(a2, r_in) * (1 - t) + P(a3, R) * t
            o.append(tuple(p * (1 - 0.07 * math.sin(t * math.pi))))
    return o, r_in


def make_star(b, pr, c, R, w, n, steel, edge, hub, ratio=-1.0, role="blade", hole=True):
    o, r_in = star_outline(R, w, n, ratio)
    M = to_xy_M(c)
    thf = lambda u, v: max(0.004, R * 0.03 * (1.0 - 0.75 * max(math.hypot(u, v), r_in) / R))
    # ince ara noktalar (eğri kenar düzgün dursun)
    oo = []
    for i in range(len(o)):
        p = Vector(o[i]); q = Vector(o[(i + 1) % len(o)])
        oo.append(tuple(p)); oo.append(tuple(p.lerp(q, 0.5)))
    ew = [0.0 if abs(math.hypot(*p) - r_in) < 1e-6 else 1.0 for p in oo]
    holes = []
    if hole:
        hr = r_in * 0.13
        holes = [[(math.cos(2 * math.pi * k / 16) * hr, math.sin(2 * math.pi * k / 16) * hr) for k in range(16)]]
    b.cur_role = role
    slab(b, oo, holes, R * 0.03, lambda u, v, w_, M=M: tuple(M @ Vector((w_, u, v))), steel, steel, edge, bevel=max(0.0008, R * 0.002),
         edge_w=ew, grind=R * 0.07, edge_half=max(0.0004, R * 0.0012), th_fn=thf)
    torus(b, r_in * 0.19, r_in * 0.025, hub, M=tr(*c), segs=20, tsegs=6)
    pr.slab(o, max(0.012, R * 0.03), xf=M, role=role, thick_fn=lambda a, b_: thf(a, b_))
    pr.add("torus", c, (r_in * 0.42, r_in * 0.42, r_in * 0.42), (90, 0, 0), 12, role)
    return r_in


def _star_atlas(steel_col, big=False, rust=0.6, inner=False):
    k = 2 if big else 1
    A = Atlas(512 * k)
    A.add("steel", "iron", {"color": steel_col, "rust": rust, "rough": 0.42, "scratches": 60, "metal": 0.9}, 300 * k, 200 * k)
    A.add("hub", "iron", {"color": (0.12, 0.12, 0.13), "rust": 0.4}, 195 * k, 100 * k)
    A.add("edge", "edge", {"color": (0.8, 0.81, 0.84)}, 500 * k, 60 * k)
    A.add("wrap", "tape", {"color": (0.16, 0.15, 0.17), "dirt": 0.4, "period": 3.0}, 200 * k, 120 * k)
    A.add("dark", "lacquer", {"color": (0.05, 0.05, 0.06), "rough": 0.6}, 140 * k, 80 * k)
    if inner:
        A.add("inner", "iron", {"color": (0.28, 0.28, 0.31), "rust": 0.5}, 140 * k, 110 * k)
    return A


# ------------------------------------------------------------------ el_shuriken
def el_shuriken():
    A = _star_atlas((0.5, 0.52, 0.56))
    b = Part("el_shuriken"); pr = Proxy()
    b.cur_role = "grip"
    lathe(b, [(0.0, -0.1), (0.015, -0.1), (0.015, 0.3), (0.0, 0.3)], 10, "hub")
    wrap_grip(b, -0.095, 0.15, 0.016, 0.0018, 0.022, "wrap", cols=10, rows=90)
    pr.add("cyl", (0, 0, 0.1), (0.03, 0.4, 0.03), (90, 0, 0), 8, "grip")
    make_star(b, pr, (0, 0, 0.3), 0.34, 0.17, 4, "steel", "edge", "hub")
    finish_weapon("el_shuriken", b, A, pr, grip_roles=("grip",), face_z=True,
                  notes="sapta tutulan büyük dört kollu shuriken: kararmış dövme çelik, her kolda bileylenmiş pah, göbek halkası + delik",
                  sources=[RB + "shuriken/Shaken.JPG", "refs/ikiz_fuma/Hiruzen_s_Shuriken.png"])


def kyodai_shuriken():
    A = _star_atlas((0.22, 0.21, 0.2), big=True, rust=0.9)
    b = Part("kyodai_shuriken"); pr = Proxy()
    make_star(b, pr, (0, 0, 0.12), 1.25, 0.42, 4, "steel", "edge", "hub", ratio=0.44)
    b.cur_role = "grip"
    torus(b, 0.147, 0.0128, "hub", M=tr(0, 0, 0.12), segs=28, tsegs=8)
    pr.add("torus", (0, 0, 0.12), (0.32, 0.32, 0.32), (90, 0, 0), 16, "grip")
    finish_weapon("kyodai_shuriken", b, A, pr, blade_roles=("blade",), grip_roles=("grip",), face_z=True,
                  notes="dev shuriken (2,5 m): kararmış dövme çelik dört kol, geniş bileylenmiş pahlar, göbekte kalın tutma halkası", sources=[RB + "shuriken/Shaken.JPG", "refs/shuriken/F_ma_Shuriken.png"])


def fuma_kare():
    A = _star_atlas((0.74, 0.75, 0.78), rust=0.3, inner=True)
    b = Part("fuma_kare"); pr = Proxy()
    R = 0.55
    make_star(b, pr, (0, 0, 0), R, R * 0.36, 4, "steel", "edge", "hub", ratio=0.62, hole=True)
    o = []
    for k in range(4):
        a = 2 * math.pi * k / 4; a2 = 2 * math.pi * (k + 0.5) / 4
        o.append((math.sin(a) * R * 0.72, math.cos(a) * R * 0.72)); o.append((math.sin(a2) * R * 0.46, math.cos(a2) * R * 0.46))
    hr = R * 0.62 * 0.13
    hole = [[(math.cos(2 * math.pi * k / 16) * hr * 1.3, math.sin(2 * math.pi * k / 16) * hr * 1.3) for k in range(16)]]
    for sz in (-1.0, 1.0):
        M = to_xy_M((0, 0, sz * 0.012))
        slab(b, o, hole, 0.004, lambda u, v, w_, M=M: tuple(M @ Vector((w_, u, v))), "inner", "inner", bevel=0.0012)
        pr.slab(o, 0.004, xf=M, role="blade")
    b.cur_role = "grip"
    lathe(b, [(0.05, -0.0175), (0.08, -0.0175), (0.08, 0.0175), (0.05, 0.0175)], 24, "steel", closed_prof=True)
    pr.add("torus", (0, 0, 0), (0.16, 0.16, 0.16), (90, 0, 0), 14, "grip")
    pr.add("cyl", (0, 0, 0), (0.1, 0.035, 0.1), (90, 0, 0), 12, "grip")
    finish_weapon("fuma_kare", b, A, pr, grip_roles=("grip",), face_z=True,
                  notes="kare fūma: dört sivri köşe, açık çelik çerçeve (bileylenmiş), iki yüzde koyu iç plaka, ortada delik + halka", sources=[RB + "shuriken/Shaken.JPG", "refs/shuriken/F_ma_Shuriken.png"])


# ------------------------------------------------------------------ fuma_shuriken / fuma_kapali
def fuma_variant(kind):
    closed = kind == "fuma_kapali"
    A = Atlas(1024)
    A.add("dark", "iron", {"color": (0.13, 0.13, 0.15), "rust": 0.6, "rough": 0.42, "scratches": 60}, 600, 400)
    A.add("edge", "edge", {"color": (0.82, 0.83, 0.86)}, 380, 140)
    A.add("hub", "iron", {"color": (0.17, 0.17, 0.19), "rust": 0.5}, 300, 160)
    A.add("wrap", "tape", {"color": (0.2, 0.18, 0.2), "dirt": 0.4, "period": 3.0}, 300, 160)
    b = Part(kind); pr = Proxy()
    hub = (0, 0, 0.09); R = 0.58
    b.cur_role = "blade"
    for k in range(4):
        ang = 360.0 * k / 4 if not closed else -12.0 + k * 8.0
        zoff = (k - 1.5) * 0.007 if closed else 0.0
        n = 14
        cen = []
        for i in range(n + 1):
            t = i / n
            c = Vector((0.07 + t * (R - 0.07), 0.32 * R * t * t))
            wv = 0.21 * math.sin(math.pi * min(1.0, max(0.0, 0.1 + t * 0.92))) * (1.0 - t * 0.25) + 0.03
            cen.append((c, wv))
        lo = [tuple(c + Vector((0, -1)) * wv * 0.5) for c, wv in cen]
        hi = [tuple(c + Vector((0, 1)) * wv * 0.5) for c, wv in cen][::-1]
        bl = lo + hi
        ew = [0.0] * len(lo) + [1.0] * len(hi)
        ew[len(lo)] = 1.0; ew[-1] = 0.0; ew[-2] = 0.4
        M = to_xy_M((hub[0], hub[1], hub[2] + zoff), ang)
        slab(b, bl, [], 0.012, lambda u, v, w_, M=M: tuple(M @ Vector((w_, u, v))), "dark", "dark", "edge", bevel=0.0012, edge_w=ew,
             grind=0.03, edge_half=0.0005)
        pr.slab(bl, 0.012, xf=M, role="blade")
    b.cur_role = "grip"
    torus(b, 0.062, 0.012, "wrap", M=tr(*hub), segs=24, tsegs=8)
    th = 0.03 if not closed else 0.045
    lathe(b, [(0.0, -th / 2), (0.045, -th / 2), (0.05, -th / 2 + 0.004), (0.05, th / 2 - 0.004), (0.045, th / 2), (0.0, th / 2)], 16, "hub",
          M=tr(*hub), sharp_rows=(1, 4))
    for k in range(4):         # göbek perçinleri
        a = 2 * math.pi * (k + 0.5) / 4
        for sz in (-1.0, 1.0):
            dome(b, (math.cos(a) * 0.03, math.sin(a) * 0.03, hub[2] + sz * (th / 2 - 0.002)), (0, 0, sz), 0.006, 0.0022, "dark")
    pr.add("torus", hub, (0.15, 0.15, 0.15), (90, 0, 0), 14, "grip")
    pr.add("cyl", hub, (0.1, th, 0.1), (90, 0, 0), 12, "grip")
    finish_weapon(kind, b, A, pr, grip_roles=("grip",), face_z=True,
                  notes="fūma shuriken (%s): dört orak kol (içbükey kenarı bileylenmiş), sargılı tutma halkası, perçinli göbek%s"
                        % (kind, "; kollar yelpaze gibi üst üste kapalı" if closed else ""), sources=["refs/ikiz_fuma/Fūma_Shuriken.png", "refs/shuriken/F_ma_Shuriken.png"])


# ------------------------------------------------------------------ fuma_makimono (çağırma parşömeni)
def fuma_makimono():
    A = Atlas(512)
    A.add("paper", "tape", {"color": (0.9, 0.86, 0.74), "dirt": 0.6, "period": 6.0, "grime": (0.5, 0.42, 0.3)}, 500, 220)
    A.add("paper_end", "wood", {"color": (0.86, 0.8, 0.66), "period": 3.0}, 200, 120)
    A.add("wood", "lacquer", {"color": (0.35, 0.2, 0.12), "rough": 0.32}, 250, 120)
    A.add("red", "cord", {"color": (0.75, 0.12, 0.1), "period": 3.0}, 250, 120)
    b = Part("fuma_makimono"); b.cur_role = "grip"
    M = tr(0, 0, 0.05) @ rotY(90)       # rulo ekseni x
    lathe(b, [(0.052, -0.205), (0.055, -0.2), (0.055, 0.2), (0.052, 0.205)], 24, "paper", M=M)
    for sx in (-1.0, 1.0):     # kâğıt katları görünen yan yüz: iç içe halkalar (spiral)
        z0 = sx * 0.205
        prof = [(0.052, z0)]
        for k in range(8):
            r = 0.052 - (k + 1) * 0.0045
            prof += [(r + 0.0015, z0 - sx * 0.0006), (r, z0)]
        prof += [(0.0, z0)]
        lathe(b, prof if sx < 0 else prof, 24, "paper_end", M=M)
        z1 = sx * 0.205; z2 = sx * 0.235
        lathe(b, [(0.0, z1), (0.03, z1), (0.06, z1 + sx * 0.004), (0.0625, z1 + sx * 0.01), (0.0625, z2 - sx * 0.008),
                  (0.058, z2 - sx * 0.002), (0.04, z2), (0.0, z2 + sx * 0.002)], 24, "wood", M=M)
    lathe(b, [(0.055, -0.022), (0.059, -0.02), (0.059, 0.02), (0.055, 0.022)], 24, "red", M=M)
    # mühür bağı düğümü
    ctube(b, [V3(0.0, 0.0, 0.05 + 0.0595), V3(0.012, 0.015, 0.05 + 0.0575), V3(0.026, 0.03, 0.05 + 0.049), V3(0.036, 0.042, 0.05 + 0.034)],
          [0.004, 0.004, 0.0035, 0.003], "red", segs=6, sub=4)
    pr = Proxy()
    pr.add("cyl", (0, 0, 0.05), (0.11, 0.42, 0.11), (0, 0, 90), 14, "grip")
    for sx in (-1.0, 1.0):
        pr.add("cyl", (sx * 0.22, 0, 0.05), (0.125, 0.03, 0.125), (0, 0, 90), 14, "grip")
    pr.add("cyl", (0, 0, 0.05), (0.118, 0.04, 0.118), (0, 0, 90), 14, "grip")
    finish_weapon("fuma_makimono", b, A, pr, blade_roles=("grip",), grip_roles=("grip",), plate_y=True,
                  notes="çağırma parşömeni: sarılı yıpranmış kâğıt (yanlarda kat halkaları), lake ahşap uç başlıkları, kızıl mühür bağı + düğüm",
                  sources=["refs/parsomen/Scroll.png", "refs/bel_parsomen/Scroll_of_Seals.png"])


# ------------------------------------------------------------------ yelpaze (tessen)
def yelpaze():
    A = Atlas(1024)
    A.add("paper", "tape", {"color": (0.93, 0.9, 0.8), "dirt": 0.4, "period": 8.0, "grime": (0.55, 0.5, 0.4)}, 600, 400)
    A.add("red", "tape", {"color": (0.7, 0.12, 0.12), "dirt": 0.3, "period": 8.0, "grime": (0.35, 0.06, 0.06)}, 380, 200)
    A.add("rib", "iron", {"color": (0.22, 0.22, 0.25), "rust": 0.6, "rough": 0.42}, 380, 200)
    A.add("dark", "lacquer", {"color": (0.12, 0.12, 0.14), "rough": 0.35}, 200, 120)
    A.add("brass", "gold", {"color": (0.6, 0.55, 0.4), "period": 5.0}, 200, 100)
    b = Part("yelpaze"); b.cur_role = "grip"
    lathe(b, [(0.0, -0.16), (0.012, -0.16), (0.015, -0.15), (0.015, 0.035), (0.0, 0.04)], 10, "dark")
    wrap_grip(b, -0.15, 0.02, 0.0158, 0.0016, 0.02, "dark", cols=10, rows=70)
    lathe(b, [(0.0, -0.015), (0.022, -0.015), (0.025, -0.012), (0.025, 0.012), (0.022, 0.015), (0.0, 0.015)], 14, "brass",
          M=tr(0, 0, 0.05) @ rotY(90), sharp_rows=(1, 4))
    b.cur_role = "blade"
    # kıvrımlı kâğıt: 8 bölme x 4 kıvrım; x'te ±3,5 mm testere; iç r 0.06, kırmızı bant 0.5..0.62
    NA = 8 * 4 * 2
    rows_r = [0.06, 0.15, 0.25, 0.35, 0.45, 0.5]
    def ring(rr, amp):
        row = []
        for j in range(NA + 1):
            a = math.radians(lerp(-55.0, 55.0, j / NA))
            x = (amp if j % 2 else -amp) if 0 < j < NA else 0.0
            row.append(V3(x, math.sin(a) * rr, 0.05 + math.cos(a) * rr))
        return row
    P = [ring(r, 0.0035 * r / 0.5) for r in rows_r]
    grid(b, P, "paper", lambda i, j, reg: (rows_r[min(i, len(rows_r) - 1)] / 0.5, j / NA), closed=False)
    P2 = [ring(r, 0.0035 * r / 0.5 + (0.002 if r > 0.5 else 0.0)) for r in (0.5, 0.56, 0.62)]
    grid(b, P2, "red", lambda i, j, reg: (i / 2, j / NA), closed=False)
    for k in range(9):         # demir kaburgalar: kökte kalın, uca incelen
        a = math.radians(lerp(-55.0, 55.0, k / 8))
        d = Vector((0, math.sin(a), math.cos(a))); s = Vector((0, math.cos(a), -math.sin(a)))
        o = [(-0.008, 0.0), (0.008, 0.0), (0.0055, 0.6), (-0.0055, 0.6)]
        fr = lambda u, v, w_, d=d, s=s: tuple(Vector((0, 0, 0.05)) + s * u + d * (v + 0.02) + Vector((w_, 0, 0)))
        slab(b, o, [], 0.008 if k not in (0, 8) else 0.012, fr, "rib", "rib", bevel=0.0012)
    pr = Proxy()
    pr.add("cyl", (0, 0, -0.06), (0.03, 0.2, 0.03), (90, 0, 0), 8, "grip")
    pr.add("cyl", (0, 0, 0.05), (0.05, 0.03, 0.05), (0, 0, 90), 10, "grip")
    fan = [(0, 0.05)] + [(math.sin(math.radians(lerp(-55, 55, k / 11))) * 0.62, 0.05 + math.cos(math.radians(lerp(-55, 55, k / 11))) * 0.62)
                         for k in range(12)]
    pr.slab(fan, 0.008, role="blade")
    pr.slab([(p[0], p[1]) for p in fan[1:]] + [(math.sin(math.radians(lerp(-55, 55, k / 11))) * 0.5,
             0.05 + math.cos(math.radians(lerp(-55, 55, k / 11))) * 0.5) for k in range(11, -1, -1)], 0.012, role="blade")
    for k in range(9):
        a = math.radians(lerp(-55.0, 55.0, k / 8))
        pr.add("box", (0, math.sin(a) * 0.32, 0.05 + math.cos(a) * 0.32), (0.016, 0.012, 0.6), (-math.degrees(a), 0, 0), role="blade")
    finish_weapon("yelpaze", b, A, pr, grip_roles=("grip",),
                  notes="tessen (demir savaş yelpazesi): 110° açık kıvrımlı kâğıt, dokuz demir kaburga (dış ikisi kalın), kızıl kenar bandı, "
                        "pirinç mafsal, sargılı sap", sources=[RB + "yelpaze/Gunsen_Asian_Art_Museum_SF.JPG"])


BUILDERS = {"el_shuriken": el_shuriken, "kyodai_shuriken": kyodai_shuriken, "fuma_kare": fuma_kare, "fuma_makimono": fuma_makimono,
            "yelpaze": yelpaze}
for _k in ("fuma_shuriken", "fuma_kapali"):
    BUILDERS[_k] = (lambda k=_k: fuma_variant(k))
