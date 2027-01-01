"""Kaya iğnesi A (B-Ki3): 46 m ince, katmanlı (1,6-3,6 m tabakalar, sınırlarda yosunlu raflar), hafif eğik sivri tepe.
Göl / zeminden çıkar (taban -3 m'ye gömülü). Raflardan sarmaşıklar sarkar ve rüzgârda salınır.
Çarpışma = kendi şekli (tek mesh -col; raflar tutunma / tırmanma yeri).
Kaynak: köyler/Current_Kirigakure.webp, refs/kiri/Kirigakure.png + _tmp/kref/kiri_ref.jpg (manga): köyün arkasındaki
sivri, dikey tabakalı, tepesi yeşil kaya iğneleri. Orijin = taban merkezi (zemin / su seviyesi).
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _kiri_kit as KK
from mathutils import Vector

NAME = "kiri_rock_needle_a"
K.reset()
root = K.root(NAME)
p = KK.pal()
an = KK.Anim(root, NAME)
o, c, topz = KK.needle(root, "needle", 46.0, 5.2, 1.4, 7, p, segs=20, lean=(1.8, -1.0))
# sarmaşıklar: yüzeye yakın raf noktalarından (ışın ile kaya yüzeyini bul)
bpy.context.view_layer.update()
rnd = random.Random(4)
from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get()
bvh = BVHTree.FromObject(o, dg)
k = 0
for z in (9.0, 15.0, 22.0, 30.0, 36.0):
    for j in range(2):
        a = rnd.uniform(0, 2 * math.pi)
        d = Vector((math.cos(a), math.sin(a), 0))
        hit = bvh.ray_cast(Vector((0, 0, z)) + d * 30, -d)
        if hit[0] is None:
            continue
        top = hit[0] + hit[1].normalized() * 0.12
        L = rnd.uniform(2.5, 4.5)
        v, pts = KK.vine(root, "vine%d" % k, top, L, 11 + k, p, n=7)
        an.strand("vn%d" % k, v, pts, nb=3, amp=5.0, k=1, lag=0.8, phase=k * 0.9)
        k += 1
an.build()
KK.finish(root, NAME, an, view=(30, 8), zoom=0.45, aim=(0, 0, 20))
