# Doton: Gansetsukon v2 (Doton rehberi kart 056): önkoldan uzayan çift vuruşlu taş mızrak (palet A).
# Parçalar: bileğe oturan üçgen kesitli taban, iç içe geçen dört üçgen kesitli taş boğum (teleskop: esnemez, birbirinden kayarak
# uzar; sonuncusunda sivri uç), temas kırığı (2). Eksen: Blender Z = el kemiği ekseni (parmaklara doğru, Godot Y); boğumların
# tabanı z = 0 (oyunda kaydırılır). Geniş pahlı düz yüzler. Çıkış: godot/data/fx_doton_gansetsukon.bin
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d49_56_yardim import *

basla(56)
ID = "doton_gansetsukon"


def ucgen_bm(r0, r1, z0, z1, pah, don=0.0, uc=None):
    """üçgen kesitli prizma (r0 tabanda, r1 üstte); uc: üstte sivri uç boyu"""
    bm = bmesh.new()
    pl = bm.faces.layers.int.new("pah")
    alt, ust = [], []
    for k in range(3):
        a = math.radians(90 + 120 * k + don)
        alt.append(bm.verts.new((math.cos(a) * r0, math.sin(a) * r0, z0)))
        ust.append(bm.verts.new((math.cos(a) * r1, math.sin(a) * r1, z1)))
    bm.faces.new(list(reversed(alt)))
    for k in range(3):
        bm.faces.new((alt[k], alt[(k + 1) % 3], ust[(k + 1) % 3], ust[k]))
    if uc:
        tep = bm.verts.new((0.004, -0.003, z1 + uc))
        for k in range(3):
            bm.faces.new((ust[k], ust[(k + 1) % 3], tep))
    else:
        bm.faces.new(ust)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    r = bmesh.ops.bevel(bm, geom=bm.edges[:], offset=pah, offset_type='OFFSET', segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)
    for f in r["faces"]:
        f[pl] = 1
    return bm


def renk_mz(sira):
    def f(co, pah, n, fi):
        return (1.0 if n.z > -0.7 else 0.12, 0.85 if pah else 0.3, sira / 4.0, 0.95 - 0.85 * min(1.0, max(0.0, co.z / 0.8)))
    return f


# taban: bileğin dışına oturan kalın üçgen yaka (iki katlı)
bm = ucgen_bm(0.13, 0.11, -0.07, 0.07, 0.014)
k2 = ucgen_bm(0.11, 0.095, 0.06, 0.15, 0.012, don=60)
bm_ekle(bm, k2); k2.free()
kaya_nesne("sert_taban", bm, renk=lambda co, pah, n, fi: (0.2 if co.z < -0.05 else 1.0, 0.85 if pah else 0.3, 0.0, 0.2 + 0.7 * (co.z + 0.06) / 0.2))

BOGUM = [(0.088, 0.08, 0.6, None, 0), (0.074, 0.067, 0.6, None, 0), (0.061, 0.055, 0.6, None, 0), (0.05, 0.042, 0.42, 0.4, 0)]
for i, (r0, r1, L, uc, dn) in enumerate(BOGUM):
    bm = ucgen_bm(r0, r1, 0.0, L, 0.012 if i < 3 else 0.009, don=dn, uc=uc)
    # boğum dudağı: üst uçta hafif kalın halka (bir sonrakinin çıktığı yer)
    if uc is None:
        k2 = ucgen_bm(r1 * 1.1, r1 * 1.07, L - 0.08, L, 0.01, don=dn)
        bm_ekle(bm, k2); k2.free()
    kaya_nesne("sert_mz%d" % i, bm, renk=renk_mz(i))

for i, (b, t) in enumerate([((0.06, 0.045, 0.035), 561), ((0.08, 0.05, 0.04), 562)]):
    kaya_nesne("kirik%d" % i, kaya_bm(b, kesik=3, pah=0.008, tohum=t, alt_duz=False))

disa_aktar(ID)
if "--onizle" in sys.argv:
    off = [0.1, 0.62, 1.14, 1.66]
    for i in range(4):
        bpy.data.objects["sert_mz%d" % i].location = (0, 0, off[i])
    for o in bpy.data.objects:
        if o.name.startswith("sert_"):
            o.rotation_euler = (math.radians(90), 0, 0)
            p = o.location.copy()
            o.location = (p.x, -p.z, 1.0)
    bpy.data.objects["kirik0"].location = (0.3, 0.3, 0.9)
    bpy.data.objects["kirik1"].location = (0.5, 0.3, 0.9)
    onizle_d(ID, "A", acilar=[("on", (0, -1.2, 1.8), (0, -1.2, 1.0), 2.8), ("yan", (2.5, -1.2, 1.2), (0, -1.2, 1.0), 2.8),
                              ("omuz", (0.6, 0.8, 1.4), (0, -1.0, 1.0), -35), ("ust", (0, -1.2, 4), (0, -1.2, 1), 2.8)])
