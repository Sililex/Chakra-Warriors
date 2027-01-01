"""Kumo kartal tüneği (wildlife kartalının konma yeri): uçurum kenarındaki kaya çıkıntısında kayaya taş bilezikle
gömülü kalın ahşap direk; tepede deri / iple sarılı tünek çubuğu (konma noktası boş nesne perch_point_0), direkten
uçuruma doğru payandalı ikinci kol + ucunda ikinci tünek (perch_point_1, boşluğun üstünde). Kaya rafının girintisinde
dal örgüsü yuva (gerçek dal tüpleri halkası + yumuşak iç çanak). Direkte yem tablası. Tünek çubuğundan sarkan iki deri
bağ (salınır). Kumo'nun kanon şahin sözleşmesiyle uyumlu.
Kaynak: kanon kartal tüneği görseli yok; yapı dili Kumo kaya iğneleri (refs/kumo/Kumogakure.png). Orijin = kaya üstü,
direk ekseni (uçurum +X yönünde).
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import big_kit as BK
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _kumo_kit as U
from mathutils import Vector

NAME = "kumo_eagle_perch"
K.reset()
root = K.root(NAME)
p = U.pal()
an = KK.Anim(root, NAME)
G = BK.Geo(root)
rnd = random.Random(12)
# kaya çıkıntısı (+X uçurum)
pts = [(-3.5, -2.5), (0.0, -3.0), (2.4, -2.2), (3.4, -0.6), (3.0, 1.4), (1.0, 2.8), (-2.0, 2.6), (-3.8, 0.6)]
rock = U.crag(root, "outcrop", pts, 0.0, -9.0, 12, p, taper=0.75, levels=6, jag=0.9)
# direk
H = 3.4
G.cyl(p["stone_dk"], (0, 0, 0.2), 0.42, 0.4, segs=12, col=True)
G.box(p["wood"], (0, 0, H / 2), (0.3, 0.3, H), col=True)
# tünek çubuğu (sarılı)
G.cyl(p["wood"], (0, 0, H + 0.08), 0.07, 1.8, segs=10, axis='Y', col=True)
for k in range(9):
    G.cyl(p["leather"] if k % 2 else p["rope"], (0, -0.8 + k * 0.2, H + 0.08), 0.085, 0.12, segs=10, axis='Y')
for s in (-1, 1):
    G.seg_box(p["wood"], (0, 0, H - 0.6), (0, s * 0.6, H + 0.02), 0.1, 0.1, up=(1, 0, 0))
PH.empty(root, "perch_point_0", (0, 0, H + 0.16), 0.0)
# uçuruma uzanan kol + ikinci tünek
A0 = Vector((0.15, 0, 2.4)); A1 = Vector((4.2, 0, 2.7))
G.seg_box(p["wood"], A0, A1, 0.2, 0.2)
G.seg_box(p["wood"], Vector((0.15, 0, 1.2)), A0.lerp(A1, 0.55) - Vector((0, 0, 0.08)), 0.14, 0.14, up=(0, 1, 0))
G.box(p["iron"], (0.17, 0, 2.4), (0.06, 0.36, 0.36))
G.cyl(p["wood"], tuple(A1 + Vector((0.05, 0, 0.12))), 0.06, 1.0, segs=10, axis='Y')
for k in range(5):
    G.cyl(p["rope"], tuple(A1 + Vector((0.05, -0.4 + k * 0.2, 0.12))), 0.072, 0.1, segs=10, axis='Y')
PH.empty(root, "perch_point_1", tuple(A1 + Vector((0.05, 0, 0.19))), 0.0)
# yem tablası
G.box(p["wood_lt"], (-0.45, 0, 1.3), (0.5, 0.6, 0.05), col=True)
G.box(p["wood"], (-0.45, 0, 1.36), (0.5, 0.6, 0.08))
G.seg_box(p["wood"], (-0.15, 0, 0.9), (-0.6, 0, 1.27), 0.06, 0.06, up=(0, 1, 0))
# yuva: kaya üstünde arka kenarda
NX, NY = -2.2, 1.2
G.cyl(p["soil"], (NX, NY, 0.12), 0.7, 0.2, segs=14, r2=0.55)
for i in range(26):
    a0 = rnd.uniform(0, 2 * math.pi); L = rnd.uniform(0.8, 1.3)
    rr = 0.75 + rnd.uniform(-0.08, 0.1); zz = 0.12 + rnd.uniform(0, 0.35)
    q = [Vector((NX + rr * math.cos(a0 + t * L / rr), NY + rr * math.sin(a0 + t * L / rr), zz + 0.06 * math.sin(t * 3 + i))) for t in (0, 0.33, 0.66, 1.0)]
    G.tube(p["twig"], q, rnd.uniform(0.025, 0.04), segs=5)
G.cyl(K.mat("M_straw", (0.70, 0.60, 0.40), rough=1.0), (NX, NY, 0.33), 0.5, 0.08, segs=14)          # yumuşak iç (tüy / kuru ot)
# sarkan deri bağlar
for i, y in enumerate((-0.45, 0.4)):
    top = Vector((0, y, H + 0.0))
    pts2 = [top - Vector((0, 0, 0.12 * k)) for k in range(6)]
    o = A.tube(root, "jess%d" % i, pts2, 0.012, p["leather"], segs=4)
    G.cyl(p["iron"], tuple(top + Vector((0, 0, 0.02))), 0.03, 0.03, segs=6)
    an.strand("js%d" % i, o, pts2, nb=3, amp=12.0, k=1 + i, lag=0.7, phase=i * 1.3)
G.flush()
an.build()
U.finish(root, NAME, an, view=(30, 18), zoom=0.85, ground=-9.5)
