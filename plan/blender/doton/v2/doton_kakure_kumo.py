# Doton: Nogarenu Kurushimi v2 (Doton rehberi kart 051, oyun kimliği doton_kakure_kumo): çevreyi kapatan kesintisiz kaya halkası.
# Parçalar: 2 çeşit duvar modülü — çarpışma kutusuyla aynı ölçü (2.8 genişlik × 4.5 boy × 1.2 kalınlık; görünmez duvar yok),
# yatay tortu katmanları (ön ve iç cephede kat çizgisi pahları), yan uçta kopmuş damarlar, kırık tepe; zemin altına 0.8 m etek (eğimde).
# 3 kopan parça (çözülürken dışa düşer). Eksen: Blender +Y = dış cephe (Godot -Z, look_at yönü), +Z yukarı, taban z = 0.
# Çıkış: godot/data/fx_doton_kakure_kumo.bin
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d49_56_yardim import *

basla(51)
ID = "doton_kakure_kumo"
W, D, H, ETEK = 2.8, 1.2, 4.5, 0.8
KAT = [(-ETEK, 0.35), (0.35, 1.3), (1.3, 2.3), (2.3, 3.4), (3.4, H)]


def renk_duvar(co, pah, n, fi):
    rr = max(0.0, min(1.0, (co.z + ETEK) / 1.0))
    a = 0.08 + 0.87 * (1.0 - max(0.0, min(1.0, co.z / H)))
    return (rr, 0.85 if pah else 0.3, (fi % 7) / 7.0, a)


for c in range(2):
    rng = random.Random(510 + c)
    bm = bm_bos()
    kat = [KAT[0]] + [(KAT[i][0] + (rng.uniform(-0.15, 0.15) if i > 1 else 0), KAT[i][1]) for i in range(1, len(KAT))]
    kat = [(kat[i][0], kat[i + 1][0] if i + 1 < len(kat) else H) for i in range(len(kat))]
    for i, (z0, z1) in enumerate(kat):
        hz = z1 - z0
        dx = rng.uniform(-0.05, 0.05)
        dy = rng.uniform(-0.04, 0.04)
        ust = i == len(KAT) - 1
        # tepe katında kırık taç: yukarı bakan kesimler (çarpışma boyunun ±0.15'i içinde)
        k = kaya_bm((W - rng.uniform(0.0, 0.08), D - rng.uniform(0.0, 0.05), hz + (0.12 if ust else 0.04)), kesik=4 if ust else 3, pah=0.045,
                    tohum=5100 + c * 10 + i, alt_duz=True, kes_min=0.40 if not ust else 0.36, kes_max=0.48)
        bm_tasi(k, kay=(dx, dy, (z0 + z1) / 2 + (0.02 if ust else 0.0)))
        if ust:   # kırık taç: iki eğik kesim (en çok 0.2 m iner; çarpışma boyunun içinde)
            for sx in ((-1, 1) if c == 0 else (1,)):
                n = Vector((sx * rng.uniform(0.28, 0.4), rng.uniform(-0.15, 0.15), 0.94)).normalized()
                r = bmesh.ops.bisect_plane(k, geom=k.verts[:] + k.edges[:] + k.faces[:], plane_co=Vector((sx * rng.uniform(0.6, 1.0), 0, H + 0.03)),
                                           plane_no=n, clear_outer=True)
                kes = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
                if kes:
                    bmesh.ops.holes_fill(k, edges=kes, sides=0)
        bm_ekle(bm, k)
        k.free()
    kaya_nesne("sert_duvar%d" % c, bm, renk=renk_duvar)

for i, (b, t) in enumerate([((0.7, 0.45, 0.55), 61), ((0.55, 0.4, 0.5), 62), ((0.85, 0.5, 0.45), 63)]):
    kaya_nesne("kaya%d" % i, kaya_bm(b, kesik=5, pah=0.04, tohum=t, alt_duz=False))

disa_aktar(ID)
if "--onizle" in sys.argv:
    # 8 modül halka (oyundaki gibi: yarıçap 3.2, dış cephe dışa)
    ana = [bpy.data.objects["sert_duvar0"], bpy.data.objects["sert_duvar1"]]
    for k in range(8):
        a = math.tau * k / 8
        if k < 2:
            o = ana[k]
        else:
            o = ana[k % 2].copy(); bpy.context.scene.collection.objects.link(o)
        o.location = (math.cos(a) * 3.2, math.sin(a) * 3.2, 0)
        o.rotation_euler = (0, 0, a - math.pi / 2)
    for i, o in enumerate(["kaya0", "kaya1", "kaya2"]):
        bpy.data.objects[o].location = (5.5 + i, -3, 0.3)
    onizle_d(ID, "S", acilar=[("on", (0, -16, 4), (0, 0, 2), 11.0), ("yan", (14, 6, 6), (0, 0, 2), 11.0),
                              ("omuz", (6, -9, 3.0), (0, 0, 2.0), -24), ("ust", (0, 0, 20), (0, 0, 0), 11.0)])
