"""Kumo asma köprü (A-M5): iğneler arası halat köprü, uzunluk parametreli (KUMO_BRIDGE_L ortam değişkeni, varsayılan 30 m;
sehim = L/12). İki uçta ankraj: taş temel bloğuna gömülü iki ahşap dikme + üst kiriş + demir halkalar; iki taban halatı
ve iki el halatı dikmelere bağlı (iki uç da ankraja bağlı). Taban halatları üstünde 0,34 m aralıklı kalaslar, el halatı ile
taban halatı arası her 1 m'de askı ipi (el halatı güverteden 1,1 m yukarıda). Köprü iki ankraj arasındaki eksende
sarkaç gibi yanal salınır (ortada en çok, ankrajda sıfır; ağırlık uca doğru söner), 4 sn kusursuz döngü.
Çarpışma: sehimi izleyen güverte şeridi + iki yanda 1,1 m ince halat duvarı (-colonly).
Kaynak: refs/kumo/Kumogakure.png (sağdaki iki iğne tepesi arasında halat köprü), DUNYA_PLANI §5 A-M5.
Orijin = birinci ankrajın güverte ucu (z=0, köprü +X boyunca).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import big_kit as BK
import _pass_helpers as PH
import _kiri_kit as KK
import _kumo_kit as U
from mathutils import Vector

NAME = os.environ.get("KUMO_BRIDGE_NAME", "kumo_rope_bridge")
L = float(os.environ.get("KUMO_BRIDGE_L", "30"))
SAG = L / float(os.environ.get("KUMO_BRIDGE_SAGDIV", "12"))   # 2026-12-21: eğimli iğneler arası (yokuş ~23°) "kumo_rope_bridge_egim" L/40: sehim ucu 40°+ dikleştirip yürünmez yapıyordu
W = 0.62          # taban halatı yarı açıklığı
K.reset()
root = K.root(NAME)
p = U.pal()
an = KK.Anim(root, NAME)
GS = BK.Geo(root)        # sabit (ankrajlar)
GM = BK.Geo(root)        # salınan (güverte, halatlar)


def zdeck(x):
    t = x / L
    return -SAG * 4 * t * (1 - t)


def slope(x):
    return -SAG * 4 * (1 - 2 * x / L) / L


# ---------------- ankrajlar
for e, sgn in ((0.0, -1), (L, 1)):
    GS.box(p["stone_dk"], (e + sgn * 0.95, 0, -0.45), (1.9, 2.8, 0.9), col=True)   # 2026-12-21: üstü güverte hizasının altında, uç güverteye taşmaz (0.09 m eşik oyuncuyu durduruyordu)
    GS.box(p["wood_lt"], (e + sgn * 0.6, 0, -0.01), (1.4, 1.5, 0.08), col=True)           # uç sahanlık kalası (üstü güverteyle aynı 0.03)
    for s in (-1, 1):
        b = Vector((e + sgn * 0.35, s * 0.85, 0))
        GS.box(p["wood"], b + Vector((0, 0, 0.75)), (0.28, 0.28, 2.1), col=True)
        GS.cyl(p["wood"], tuple(b + Vector((0, 0, 1.82))), 0.17, 0.06, segs=8)
        for zz in (0.12, 1.15):
            GS.cyl(p["iron"], tuple(b + Vector((-sgn * 0.16, 0, zz))), 0.09, 0.03, segs=10, axis='X', smooth=False)
            GS.tube(p["rope"], [b + Vector((-sgn * 0.14, -0.16, zz - 0.04)), b + Vector((-sgn * 0.14, 0.16, zz + 0.04))], 0.035, segs=5)
        # payanda (dikmeyi temele bastırır)
        GS.seg_box(p["wood"], b + Vector((0, 0, 1.3)), b + Vector((sgn * 1.2, 0, -0.05)), 0.16, 0.16, up=(0, 1, 0))
    GS.box(p["wood"], (e + sgn * 0.35, 0, 1.75), (0.3, 2.1, 0.24))
    U.col_path(root, "anc_c%d" % int(e), [Vector((e + sgn * 0.35, -1.0, 0)), Vector((e + sgn * 0.35, -0.7, 0))], h=1.9, t=0.3)
    U.col_path(root, "anc_d%d" % int(e), [Vector((e + sgn * 0.35, 0.7, 0)), Vector((e + sgn * 0.35, 1.0, 0))], h=1.9, t=0.3)

# ---------------- halatlar + kalaslar + askılar (salınan)
n = max(16, int(L / 0.75))
xs = [L * i / n for i in range(n + 1)]
for s in (-1, 1):
    foot = [Vector((-0.2, s * W, 0.1))] + [Vector((x, s * W, zdeck(x) - 0.03)) for x in xs] + [Vector((L + 0.2, s * W, 0.1))]
    hand = [Vector((-0.2, s * (W + 0.15), 1.15))] + [Vector((x, s * (W + 0.1), zdeck(x) + 1.1)) for x in xs] + [Vector((L + 0.2, s * (W + 0.15), 1.15))]
    GM.tube(p["rope"], foot, 0.035, segs=6)
    GM.tube(p["rope"], hand, 0.03, segs=6)
    k = 1
    x = 1.0
    while x < L - 0.6:
        z = zdeck(x)
        GM.tube(p["rope"], [Vector((x, s * (W + 0.1), z + 1.1)), Vector((x, s * W, z - 0.02))], 0.012, segs=4, cap=False)
        GM.tube(p["rope"], [Vector((x - 0.5, s * (W + 0.05), z + 0.55)), Vector((x + 0.5, s * (W + 0.05), z + 0.55))], 0.01, segs=4, cap=False) if k % 2 else None
        x += 1.0; k += 1
NP = int(L / 0.34)
for i in range(NP):
    x = (i + 0.5) * L / NP
    a = math.atan(slope(x))
    GM.box(p["wood_lt"], (x, 0, zdeck(x) + 0.0), (0.25, 2 * W + 0.18, 0.05), rot=(0, -a, 0))
    if i % 6 == 0:
        GM.box(p["wood"], (x, 0, zdeck(x) - 0.06), (0.12, 2 * W + 0.3, 0.07), rot=(0, -a, 0))     # alt traversa

# ---------------- çarpışma (statik)
dpts = [Vector((-1.9, 0, 0.0))] + [Vector((x, 0, zdeck(x))) for x in xs] + [Vector((L + 1.9, 0, 0.0))]   # yürüme şeridi taş ayağın ucuna kadar kesintisiz
import bmesh
bm = bmesh.new()
rows = [[bm.verts.new((q.x, y, q.z + dz)) for y, dz in ((-W - 0.05, -0.25), (W + 0.05, -0.25), (W + 0.05, 0.03), (-W - 0.05, 0.03))] for q in dpts]
for i in range(len(rows) - 1):
    for k in range(4):
        l = (k + 1) % 4
        bm.faces.new([rows[i][k], rows[i][l], rows[i + 1][l], rows[i + 1][k]])
bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("deck_col"); bm.to_mesh(me); bm.free()
K._link(bpy.data.objects.new("deck_col-colonly", me), root)
for s in (-1, 1):
    U.col_path(root, "side%d" % s, [Vector((x, s * (W + 0.1), zdeck(x))) for x in xs], h=1.1, t=0.08)

GS.flush()
moving = GM.flush()
# ---------------- salınım: ankraj-ankraj ekseni çevresinde dönme (sarkaç), uca doğru ağırlık söner
an.bone("swing", (0, 0, 0.6), (L, 0, 0.6), roll=(0, 0, 1))
def wfn(co):
    w = max(0.0, min(1.0, min(co.x, L - co.x) / 3.0))
    return {"swing": w}
for o in moving:
    an.weights(o, wfn)
def pose(f, ph, out):
    out["swing"] = (0.0, math.radians(2.6) * math.sin(ph) + math.radians(0.5) * math.sin(2 * ph + 1.0), 0.0)
an.pose(pose)
an.build()
U.finish(root, NAME, an, view=(28, 18), zoom=0.75, ground=-SAG - 3.0)
