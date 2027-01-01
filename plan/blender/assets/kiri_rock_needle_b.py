"""Kaya iğnesi B (B-Ki3): 82 m çok ince katmanlı iğne, düz yosunlu tepe düzlüğünde 3 ağaç (taçları rüzgârda salınır),
raflardan sarkan sarmaşıklar (salınır). Çarpışma = kendi şekli (tek mesh -col).
Kaynak: köyler/Current_Kirigakure.webp (sol arkada tepesi ağaçlı iğneler), refs/kiri/Kirigakure.png, _tmp/kref/kiri_ref.jpg.
Orijin = taban merkezi (zemin / su seviyesi).
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _kiri_kit as KK
from mathutils import Vector

NAME = "kiri_rock_needle_b"
K.reset()
root = K.root(NAME)
p = KK.pal()
an = KK.Anim(root, NAME)
o, c, topz = KK.needle(root, "needle", 82.0, 7.0, 4.2, 21, p, segs=22, layer=(2.0, 4.5), lean=(-2.0, 1.5), cap=0.55)
bpy.context.view_layer.update()
from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get()
bvh = BVHTree.FromObject(o, dg)
rnd = random.Random(9)
# tepe ağaçları: düzlüğe dikey ışınla oturt
for i, (dx, dy, h, cr) in enumerate(((0.0, 0.0, 9.0, 3.6), (2.2, 1.4, 6.5, 2.8), (-2.0, 1.8, 5.5, 2.4))):
    hit = bvh.ray_cast(Vector((c.x + dx, c.y + dy, topz + 20)), Vector((0, 0, -1)))
    base = hit[0] if hit[0] is not None else Vector((c.x + dx, c.y + dy, topz))
    t, b = KK.tree(root, "tree%d" % i, base, h, cr, 30 + i, p)
    an.sway("tr%d" % i, b, [t], amp=(1.6, 1.2), k=(1, 1), phase=(i * 1.1, i * 0.7 + 0.5), length=1.0)
KK.bushes(root, "top_shrub", c.x - 0.5, c.y - 2.2, topz - 0.2, 1.2, 4, 3, p, size=(0.8, 1.2), soil=False)
k = 0
for z in (14.0, 26.0, 38.0, 50.0, 62.0, 72.0):
    a = rnd.uniform(0, 2 * math.pi)
    d = Vector((math.cos(a), math.sin(a), 0))
    hit = bvh.ray_cast(Vector((0, 0, z)) + d * 40, -d)
    if hit[0] is None:
        continue
    top = hit[0] + hit[1].normalized() * 0.12
    v, pts = KK.vine(root, "vine%d" % k, top, rnd.uniform(3.0, 5.5), 50 + k, p, n=7)
    an.strand("vn%d" % k, v, pts, nb=3, amp=5.0, k=1, lag=0.8, phase=k * 1.1)
    k += 1
an.build()
KK.finish(root, NAME, an, view=(20, 10), zoom=0.18, aim=(0, 0, 78))
