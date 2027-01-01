"""Naka Nehri taş rıhtımı (K0, 20 m): nehir sekisinin suya inen kesme taş kıyı duvarı + üstünde taş döşeli gezinti yolu.
Kaynak: plan 02_KONOHA §2 K0 (taş merdivenli rıhtım, balıkçı, çamaşır, kayık iskeleleri), refs/konoha/_sheet.jpg (Konoha
nehir kıyısı ahşap / taş), Japon kanal kıyısı (kashi) yapısı: hafif eğimli (şevli) kesme taş duvar, iri başlık taşları.
Yapı: su seviyesi z=-2,2 (dip -3,5); duvar şevli, her taş sırası 3 cm geri basamaklı; su çizgisinde ıslak koyu bant + yosun;
iri başlık taşları (0,2 m taşkın); 5 m döşeli yol. Suya iniş: duvar önünde 12 rıht x 0,158 (basış 0,34) taş merdiven, altta
su üstünde 0,3 m sahanlık (kayık iskelesi). Bağlama: iki ahşap baba (demir başlık) + iki taş mantar baba, duvarda demir
halkalar; sahanlığa bağlı küçük ahşap kayık (halatla babaya bağlı, suda hafifçe sallanır). Taş fener, banklar.
Duvar, yol, merdiven (altında rampa), babalar, kayık katı.
Orijin = rıhtım üst kenarı ortası, z=0 = yol kotu; nehir -Y tarafında; rıhtım X boyunca (-10..10), uç uca dizilir.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import big_kit as BK
import _konoha_wall_kit as W

NAME = "konoha_river_quay"
root, G = W.setup(NAME)
p = W.pal()
rnd = random.Random(111)
X0, X1 = -10.0, 10.0
ZW, ZB, ZC = -2.2, -3.6, -0.28     # su, dip, başlık altı
PY1 = 5.0


def yface(z):
    return -0.06 - 0.45 * (ZC - z) / (ZC - ZB)


# çekirdek + döşeme altı
G.xprism(p["stone_d"], [(yface(ZB) + 0.05, ZB), (yface(ZC) + 0.05, ZC), (PY1, ZC), (PY1, ZB)], X0, X1, col=True)
# kesme taş yüz (sıra sıra geri basamaklı)
rows = 7
rh = (ZC - ZB) / rows
for r_ in range(rows):
    za = ZB + r_ * rh; zb = za + rh
    yf = yface(zb) - 0.04
    u = X0 - (rnd.uniform(0.3, 0.6) if r_ % 2 else 0.0)
    while u < X1:
        L = rnd.uniform(0.9, 1.6)
        ua = max(u, X0); ub = min(u + L, X1); u += L
        if ub - ua < 0.2:
            continue
        m = p["stone_w"] if rnd.random() < 0.6 else p["stone_w2"]
        if za < ZW + 0.15 and zb > ZW - 0.45:
            m = p["wet"]
        elif zb <= ZW - 0.45:
            m = p["stone_d"]
        d = rnd.uniform(0.0, 0.05)
        G.box(m, ((ua + ub) / 2, yf + 0.2 - d / 2, (za + zb) / 2), (ub - ua - 0.04, 0.4 + d, rh - 0.04))
# yosun şeritleri (su çizgisi üstü, ince gerçek katman)
for k in range(10):
    x = rnd.uniform(X0 + 0.8, X1 - 0.8); L = rnd.uniform(0.5, 1.6); h = rnd.uniform(0.12, 0.3)
    G.box(p["moss"], (x, yface(ZW + 0.2) - 0.07, ZW + 0.12 + h / 2), (L, 0.04, h))
# başlık taşları
u = X0
while u < X1 - 0.01:
    L = min(rnd.uniform(1.1, 1.5), X1 - u)
    G.box(p["stone_w"], (u + L / 2, 0.15, (ZC + 0.0) / 2), (L - 0.03, 0.82, -ZC), col=True)
    u += L
G.box(p["stone_d"], (0, -0.26, ZC + 0.03), (X1 - X0, 0.06, 0.06))
# döşeli yol
for i in range(10):
    for j in range(3):
        ya = 0.56 + j * (PY1 - 0.56) / 3; yb = ya + (PY1 - 0.56) / 3
        off = 1.0 if j % 2 else 0.0
        xa = X0 + i * 2.0 + off; xb = min(X1, xa + 2.0)
        if j % 2 and i == 0:
            G.box(p["pave"], ((X0 + xa) / 2, (ya + yb) / 2, -0.06), (xa - X0 - 0.04, yb - ya - 0.04, 0.12), col=True)
        G.box(p["pave"], ((xa + xb) / 2, (ya + yb) / 2, -0.06), (xb - xa - 0.04, yb - ya - 0.04, 0.12), col=True)
# ---------------------------------------------------------------- suya iniş merdiveni + iskele sahanlığı
N = 12; R = (0.0 - (ZW + 0.3)) / N
SY0, SY1 = -1.95, -0.3
SX_TOP = 7.0
sx0 = SX_TOP - N * W.TREAD
W.flight(G, root, "qs", (sx0, (SY0 + SY1) / 2, ZW + 0.3), (1, 0, 0), N, R, SY1 - SY0, p["stone_w"], p["stone_d"], fill_to=ZB)
LX0 = sx0 - 4.6
G.box(p["stone_w"], ((LX0 + sx0) / 2, (SY0 - 0.6 + SY1) / 2, (ZW + 0.3 + ZB) / 2), (sx0 - LX0, SY1 - SY0 + 0.6, ZW + 0.3 - ZB), col=True)
G.box(p["stone_d"], ((LX0 + sx0) / 2, SY0 - 0.6 + 0.08, ZW + 0.3 + 0.03), (sx0 - LX0, 0.16, 0.06))
G.box(p["wet"], ((LX0 + sx0) / 2, SY0 - 0.61, ZW + 0.0), (sx0 - LX0, 0.02, 0.45))
G.box(p["wet"], ((sx0 + SX_TOP) / 2, SY0 - 0.01, ZW + 0.0), (SX_TOP - sx0, 0.02, 0.45))
G.box(p["wet"], (LX0 - 0.01, (SY0 - 0.6 + SY1) / 2, ZW + 0.05), (0.02, SY1 - SY0 + 0.6, 0.5))
# ---------------------------------------------------------------- bağlama babaları + halkalar
for x in (-7.5, -1.0):
    G.cyl(p["wood"], (x, 0.35, 0.4), 0.19, 0.9, segs=12, col=True)
    G.cyl(p["metal"], (x, 0.35, 0.88), 0.21, 0.08, segs=12)
    G.sphere(p["metal"], (x, 0.35, 0.92), 0.15, segs=10, rings=5, scale=(1, 1, 0.6))
for x in (3.0, 9.0):
    G.lathe(p["stone"], x, 0.3, [(0, 0), (0.22, 0), (0.17, 0.45), (0.3, 0.55), (0.28, 0.68), (0, 0.72)], segs=14, col=True)
for x in (-7.5, -4.0, -1.0, 2.0):
    q = Vector((x, yface(-1.2) - 0.06, -1.2))
    G.tube(p["metal"], [q + Vector((0.16 * math.cos(2 * math.pi * k / 12), -0.06, -0.16 + 0.16 * math.sin(2 * math.pi * k / 12))) for k in range(13)], 0.025, segs=6, cap=False)
    G.box(p["metal"], (q.x, q.y + 0.02, q.z), (0.12, 0.1, 0.12))
# fener + banklar
fx, fy = 0.5, 3.6
G.box(p["stone_d"], (fx, fy, 0.12), (0.7, 0.7, 0.24), col=True)
G.cyl(p["stone"], (fx, fy, 0.75), 0.13, 1.0, segs=8, col=True)
G.box(p["stone"], (fx, fy, 1.33), (0.56, 0.56, 0.16))
G.box(p["warm"], (fx, fy, 1.6), (0.34, 0.34, 0.36))
for dx in (-1, 1):
    for dy in (-1, 1):
        G.box(p["stone"], (fx + dx * 0.2, fy + dy * 0.2, 1.6), (0.08, 0.08, 0.38))
G.hull(p["stone_d"], [(fx + a * 0.5, fy + b * 0.5, 1.8) for a in (-1, 1) for b in (-1, 1)] + [(fx, fy, 2.15)])
for bx in (-5.0, 5.5):
    G.box(p["wood"], (bx, 4.2, 0.45), (2.0, 0.45, 0.08), col=True)
    for dx in (-0.8, 0.8):
        G.box(p["beam"], (bx + dx, 4.2, 0.22), (0.1, 0.4, 0.44))
G.flush()
# ---------------------------------------------------------------- kayık (sahanlığa yanaşmış, sallanır)
bp = BK.pivot(root, "boat_piv", (LX0 + 1.8, SY0 - 1.75, ZW))
GB = BK.Geo(bp)
L2, B2 = 2.6, 0.62
import bmesh, bpy
import asset_kit as K


def hull_shell(inset):
    """Açık üstlü kayık kabuğu: boy kesitleri (küpeşte - sintine - omurga), uçlarda daralır."""
    secs = []
    n = 16
    for k in range(n + 1):
        t = -1 + 2 * k / n
        w = max(0.0, B2 * (1 - abs(t) ** 2.2) - inset)
        zr = 0.42 + 0.14 * abs(t) ** 2
        zk = -0.12 + 0.3 * abs(t) ** 3 + inset
        x = t * (L2 - inset * 2)
        secs.append([(x, w, zr), (x, w * 0.85, 0.08 + inset * 0.5), (x, 0.0, zk), (x, -w * 0.85, 0.08 + inset * 0.5), (x, -w, zr)])
    return secs


bm = bmesh.new()
O = [[bm.verts.new(q) for q in sec] for sec in hull_shell(0.0)]
I = [[bm.verts.new(q) for q in sec] for sec in hull_shell(0.05)]
for S, flip in ((O, False), (I, True)):
    for k in range(len(S) - 1):
        for j in range(4):
            f = (S[k][j], S[k + 1][j], S[k + 1][j + 1], S[k][j + 1])
            try:
                bm.faces.new(tuple(reversed(f)) if flip else f)
            except ValueError:
                pass
for k in range(len(O) - 1):          # küpeşte üst şeridi
    for j in (0, 4):
        try:
            bm.faces.new((O[k][j], O[k + 1][j], I[k + 1][j], I[k][j]) if j == 4 else (I[k][j], I[k + 1][j], O[k + 1][j], O[k][j]))
        except ValueError:
            pass
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.004)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("boat_hull"); bm.to_mesh(me); bm.free()
me.materials.append(p["beam"])
K._link(bpy.data.objects.new("boat_hull-col", me), bp)
GB.box(p["plank"], (0, 0, 0.12), (L2 * 0.95, B2 * 0.9, 0.04))
for xx in (-0.9, 0.7):
    GB.box(p["plank"], (xx, 0, 0.36), (0.3, B2 * 1.72, 0.05))
GB.cyl(p["wood"], (1.6, 0.0, 0.7), 0.03, 2.4, segs=6, rot=(0.0, 1.25, 0.2))        # sırık
GB.flush()
BK.loop_anim(NAME, [(bp, 'X', 2.0, 1, 0.0), (bp, 'Y', 1.2, 1, 0.3)], seconds=4.0)
# halat: babadan kayığın burnuna (sarkık)
a = Vector((-7.5, 0.35, 0.75)); b = Vector((LX0 + 1.8 - L2 + 0.25, SY0 - 1.75, ZW + 0.5))
pts = [a + (b - a) * (k / 10) - Vector((0, 0, 0.6 * math.sin(math.pi * k / 10))) for k in range(11)]
G.tube(p["rope"], pts, 0.025, segs=5)
G.flush()
W.preview_box((0, -12, ZW - 0.7), (60, 24, 1.4), (0.33, 0.55, 0.62), "water")
W.preview_box((0, 15, -0.5), (60, 20, 1.0), (0.45, 0.58, 0.32), "bank")
W.finish(root, NAME, views=((25, 22), (-150, 22), (60, 12)))
BK.export_loop(root, NAME)
W.closeup(NAME, (2.0, -1.0, -1.2), (-6, -11, 3), "steps")
