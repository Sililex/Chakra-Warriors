# Doton: Ganseki Atsu v2 (Doton rehberi kart 052): hedef üzerinde baskı kuran tek masif kaya.
# Parçalar: ana kaya (kalın, kırık köşeli; geniş pahlı düz yüzler; yere bakan DÜZ ve KOYU alt yüz — işlenmiş geniş kenar yok,
# Otoshibuta değil), aynı kayanın 4 parçası (yıkılırken; birleşince ana kayayı verir), toplanan 3 kopuk taş, 2 çakıl;
# dokular: keskin kenarlı gölge lekesi, ışınsal yarık izi. Eksen: Blender Z yukarı, kaya tabanı z = 0.
# Çıkış: godot/data/fx_doton_ganseki_atsu.bin
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d49_56_yardim import *
import numpy as np

basla(52)
ID = "doton_ganseki_atsu"
B = (4.6, 4.3, 2.9)


def ana_bm():
    bm = kaya_bm(B, kesik=12, pah=0.1, tohum=5209, alt_duz=True, kes_min=0.2, kes_max=0.34, egik=(0.1, -0.06))
    bm_tasi(bm, kay=(0, 0, B[2] / 2))
    return bm


def renk_kaya(co, pah, n, fi):
    if n.z < -0.85:
        return (0.0, 0.2, 0.0, 0.1)                           # düz koyu alt yüz
    rr = max(0.0, min(1.0, 0.25 + co.z / (B[2] * 0.5)))
    return (rr, 0.85 if pah else 0.3, (fi % 5) / 5.0, 0.15 + 0.8 * min(1.0, co.z / B[2]))


kaya_nesne("kaya_ana", ana_bm(), renk=renk_kaya)

# 4 parça: iki dikey kırık düzlemi (ana kayayla aynı tohum → parçalar birleşince ana kaya)
DUZ = [(Vector((0.25, 0.1, 0)), Vector((1.0, 0.22, 0.12)).normalized()), (Vector((-0.1, -0.3, 0)), Vector((-0.18, 1.0, -0.1)).normalized())]
for i, (s1, s2) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)]):
    bm = ana_bm()
    kesik_yuz = set()
    for (co, no), s in zip(DUZ, (s1, s2)):
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no * s, clear_outer=True)
        kes = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if kes:
            f = bmesh.ops.holes_fill(bm, edges=kes, sides=0)
            for ff in f["faces"]:
                kesik_yuz.add(ff)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    m = ana_bm()   # yalnız konum için
    m.free()
    kaya_nesne("kaya_p%d" % i, bm, renk=renk_kaya)

for i, (b, t) in enumerate([((0.9, 0.75, 0.6), 71), ((0.7, 0.6, 0.5), 72), ((1.1, 0.8, 0.65), 73)]):
    kaya_nesne("kaya_t%d" % i, kaya_bm(b, kesik=6, pah=0.05, tohum=t, alt_duz=False))
for i, (b, t) in enumerate([((0.26, 0.2, 0.16), 74), ((0.34, 0.24, 0.18), 75)]):
    kaya_nesne("cakil%d" % i, kaya_bm(b, kesik=4, pah=0.025, tohum=t, alt_duz=False))

# dokular (256): gölge lekesi (keskin kenar, düz koyu) ve ışınsal yarık (koyu çizgiler + kahve dudak)
S = 256
yy, xx = np.mgrid[0:S, 0:S]
x = xx / S * 2 - 1
z = yy / S * 2 - 1
r = np.hypot(x, z)
a = np.arctan2(z, x)
gol = np.zeros((S, S, 4))
sinir = 0.86 + 0.05 * np.sin(a * 3 + 0.7) + 0.03 * np.sin(a * 7 + 2.0)
ic = r < sinir
gol[ic] = [0.05, 0.04, 0.04, 0.62]
yar = np.zeros((S, S, 4))
rng = random.Random(5252)
for k in range(11):
    a0 = k / 11 * math.tau + rng.uniform(-0.2, 0.2)
    boy = rng.uniform(0.55, 0.95)
    # kırık çizgi: kısa düz parçalar
    px, pz = math.cos(a0) * 0.22, math.sin(a0) * 0.22
    aa = a0
    adim = 9
    for s in range(adim):
        aa += rng.uniform(-0.35, 0.35)
        L = (boy - 0.22) / adim
        qx, qz = px + math.cos(aa) * L, pz + math.sin(aa) * L
        # çizgiye uzaklık
        dx, dz = qx - px, qz - pz
        t = np.clip(((x - px) * dx + (z - pz) * dz) / (dx * dx + dz * dz), 0, 1)
        d = np.hypot(x - (px + t * dx), z - (pz + t * dz))
        w = 0.022 * (1 - s / adim) + 0.006
        dudak = (d < w * 1.9) & (yar[..., 3] < 0.5)
        yar[dudak] = [0.42, 0.3, 0.22, 0.75]
        yar[d < w] = [0.07, 0.05, 0.045, 0.92]
        px, pz = qx, qz
merk = r < 0.24 + 0.03 * np.sin(a * 5)
yar[merk & (yar[..., 3] < 0.5)] = [0.3, 0.22, 0.17, 0.8]
disa_aktar(ID, {"golge": (S, gol.reshape(-1).tolist()), "yarik": (S, yar.reshape(-1).tolist())})
if "--onizle" in sys.argv:
    for i, o in enumerate(["kaya_p0", "kaya_p1", "kaya_p2", "kaya_p3"]):
        ob = bpy.data.objects[o]
        c = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        ob.location = (8 + c.x * 0.5, c.y * 0.5, 0)
    bpy.data.objects["kaya_ana"].location = (0, 0, 2.0)
    for i, o in enumerate(["kaya_t0", "kaya_t1", "kaya_t2", "cakil0", "cakil1"]):
        bpy.data.objects[o].location = (-5, -3 + i * 1.4, 0.4)
    onizle_d(ID, "T", acilar=[("on", (2, -16, 4), (2, 0, 2), 15.0), ("yan", (16, 3, 3), (2, 0, 2), 15.0),
                              ("omuz", (5, -8, 2.0), (0, 0, 2.5), -24), ("ust", (2, 0, 20), (2, 0, 0), 15.0)])
