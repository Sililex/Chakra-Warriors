"""Ağ kurutma iskelesi (Kiri limanı kıyısı): 7 m uzun ahşap kurutma çatısı (A ayaklı 4 çift direk + üst mertek + iki
yanda ara mertekler), ip gergileri yerdeki kazıklara bağlı. Merteklerin üstüne serilmiş 3 balık ağı iki yana sarkar;
ağ gözleri gerçek boşluk, alt kenarlarında turuncu mantar şamandıralar (ağla birlikte salınır). Ağlar rüzgârda dalgalanır.
Kaynak: DUNYA_PLANI §4.3 (liman: ağ kurutma), Kiri balıkçılık teması. Orijin = iskelenin orta noktası zemin; X boyunca.
Çarpışma: direkler / ayaklar (-col); ağ ve iplerden geçilir değil -> ağ düzlemine ince katı yok (kumaş = süs).
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
from mathutils import Vector

NAME = "kiri_net_rack"
K.reset()
root = K.root(NAME)
p = KK.pal()
an = KK.Anim(root, NAME)

HL = 3.5
TOP = 2.5
frame = []
xs = [-HL, -HL / 3, HL / 3, HL]
for i, x in enumerate(xs):
    for s in (-1, 1):
        PH.pipe(root, "leg%d_%d" % (i, s), (x, s * 0.9, -0.3), (x, s * 0.05, TOP), 0.07, p["wood"], segs=7, col=True)
    frame.append(PH.beam(root, "cross%d" % i, (x, -0.55, 0.9), (x, 0.55, 0.9), 0.07, 0.07, p["wood"]))
    frame.append(K.cyl(root, "lash%d" % i, (x, 0, TOP - 0.05), 0.1, 0.18, p["rope"], segs=8))
PH.pipe(root, "ridge", (-HL - 0.3, 0, TOP + 0.04), (HL + 0.3, 0, TOP + 0.04), 0.06, p["wood"], segs=8, col=True)
for s in (-1, 1):
    frame.append(PH.pipe(root, "side%d" % s, (-HL - 0.2, s * 0.48, 1.55), (HL + 0.2, s * 0.48, 1.55), 0.045, p["wood"], segs=6))
# uç gergileri: tepe -> yerdeki kazık
for s in (-1, 1):
    st = Vector((s * (HL + 1.6), 0, 0))
    frame.append(K.cyl(root, "stake%d" % s, (st.x, st.y, 0.15), 0.05, 0.6, p["wood"], segs=6))
    r, _ = A.sag_rope(root, "guy%d" % s, (s * HL, 0, TOP), (st.x, st.y, 0.38), 0.05, 0.012, p["rope"], n=10, segs=4)
    frame.append(r)
KK.merge(root, "frame", frame)
# ---------------- ağlar: mertek üstünden iki yana sarkan iki yaprak (gözler gerçek boşluk) + şamandıralar
NETS = [(-2.35, 2.1, 1.9), (0.0, 2.2, 2.05), (2.35, 2.0, 1.8)]
mesh_fn = lambda u, v: -1 if (int(u * 24) % 2 == 1 and int(v * 20) % 2 == 1 and 0.04 < u < 0.96 and 0.05 < v < 0.95) else 0
for ni, (cx, w, h) in enumerate(NETS):
    for s in (-1, 1):
        y = s * 0.09
        top = Vector((cx, y, TOP + 0.08))
        net = A.cloth(root, "net%d_%d" % (ni, s), w, h, 24, 20, [p["net"]], mat_fn=mesh_fn, origin=(0, 0, 0), thick=0.012)
        # mertekten dışa doğru 20° açılmış sarkma
        net.rotation_euler = (s * math.radians(14), 0, 0)
        net.location = top
        bpy.context.view_layer.update()
        fl = []
        for q in range(5):
            u = -w / 2 + w * (q + 0.5) / 5
            bot = net.matrix_world @ Vector((u, 0, -h + 0.02))
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, segments=8, ring_count=5, location=bot)
            b = bpy.context.object
            for c_ in b.users_collection:
                c_.objects.unlink(b)
            b.name = "float%d_%d_%d" % (ni, s, q); b.data.materials.append(p["float"]); K._link(b, root); fl.append(b)
        merged = A.merge(root, "net%d_%d_m" % (ni, s), [net] + fl)
        bot = Vector((cx, y + s * h * math.sin(math.radians(14)), TOP + 0.08 - h * math.cos(math.radians(14))))
        # zincir kemikleri dik iner (sheet); ağın açısı ağırlık hesabında z farkıyla doğru kalır
        an.sheet("nt%d_%d" % (ni, s), merged, (cx - w / 2, y, top.z), (cx + w / 2, y, top.z), h + 0.1, cols=3, nseg=3,
                 amp=6.0 + ni, k=1, lag=0.7, col_lag=0.6 + 0.2 * s)
an.build()
KK.finish(root, NAME, an, view=(30, 15), zoom=0.8, aim=(0, 0, 1.3))
