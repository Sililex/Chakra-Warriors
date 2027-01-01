"""Kumo pazar tezgâhı (K0 pazar): taş taban üstünde 4 ahşap dikmeli tezgâh, öne eğik beyaz branda (arka kirişe bağlı,
iki gergi ipi dikmelere), ön kirişten sarkan mavi-beyaz noren perdeler (salınır), köşede dirseğe asılı fener (salınır),
iki kordonla asılı ahşap tabela üstünde Kumo simgesi kabartması (salınır). Tezgâhta sandıklar, sepetlerde yuvarlak
meyveler, pirinç çuvalları; arkada raf. Çarpışma: taban, tezgâh, dikmeler, branda (çıkılabilir) kendi şekli.
Kaynak: refs/kumo/Kumogakure.png renk dili (beyaz / mavi, ince metal / ahşap), DUNYA_PLANI §5 K0 pazar.
Orijin = tezgâh önü orta (müşteri tarafı), zemin.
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

NAME = "kumo_market_stall"
K.reset()
root = K.root(NAME)
p = U.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
G = BK.Geo(root)
rnd = random.Random(3)
W, D = 3.8, 2.4          # genişlik (X), derinlik (Y; tezgâh y=0.6..)
Y0, Y1 = 0.6, 0.6 + D
G.box(p["pave"], (0, (Y0 + Y1) / 2 - 0.3, 0.06), (W + 1.0, D + 1.2, 0.12), col=True)
HF, HB = 2.75, 3.05
posts = [(-W / 2, Y0, HF), (W / 2, Y0, HF), (-W / 2, Y1, HB), (W / 2, Y1, HB)]
for x, y, h in posts:
    G.box(p["wood"], (x, y, h / 2 + 0.12), (0.16, 0.16, h), col=True)
    G.box(p["stone_dk"], (x, y, 0.2), (0.26, 0.26, 0.16))
G.box(p["wood"], (0, Y0, HF - 0.02), (W + 0.3, 0.14, 0.18))
G.box(p["wood"], (0, Y1, HB + 0.12), (W + 0.3, 0.14, 0.18))
for x in (-W / 2, W / 2):
    G.seg_box(p["wood"], (x, Y0, HF + 0.05), (x, Y1, HB + 0.05), 0.12, 0.12, up=(1, 0, 0))
# branda: arka kirişten öne eğik, önde 0,5 m taşar
a0 = Vector((0, Y1 + 0.1, HB + 0.32)); a1 = Vector((0, Y0 - 0.55, HF + 0.08))
G.seg_box(p["cloth_w"], a0, a1, W + 0.5, 0.05, up=Vector((0, 1, 0)).cross(Vector((1, 0, 0))) * -1, col=True)
# branda kenar şeridi (mavi) + gergi ipleri
G.box(p["blue"], (0, Y0 - 0.56, HF + 0.02), (W + 0.5, 0.04, 0.18))
for x in (-W / 2 - 0.2, W / 2 + 0.2):
    G.tube(p["rope"], [Vector((x, Y0 - 0.5, HF + 0.07)), Vector((x * 0.95, Y0, 1.6))], 0.012, segs=4)
# tezgâh
G.box(p["wood_lt"], (0, Y0 + 0.35, 0.95), (W - 0.1, 0.8, 0.08), col=True)
G.box(p["wood"], (0, Y0 + 0.08, 0.53), (W - 0.1, 0.08, 0.82), col=True)
for x in (-W / 2 + 0.2, 0, W / 2 - 0.2):
    G.box(p["wood"], (x, Y0 + 0.4, 0.53), (0.1, 0.7, 0.82))
# raf (arka)
for z in (0.9, 1.6):
    G.box(p["wood_lt"], (0, Y1 - 0.25, z), (W - 0.2, 0.45, 0.05))
for x in (-W / 2 + 0.15, W / 2 - 0.15):
    G.box(p["wood"], (x, Y1 - 0.25, 0.95), (0.06, 0.45, 1.7))
# mallar: sepet + meyve, sandık, çuval
fruit = [K.mat("M_fruit_red", (0.78, 0.22, 0.18)), K.mat("M_fruit_orange", (0.92, 0.55, 0.18)), K.mat("M_fruit_green", (0.52, 0.66, 0.26))]
for i, x in enumerate((-1.3, -0.45, 0.45, 1.3)):
    G.cyl(p["twig"], (x, Y0 + 0.35, 1.06), 0.3, 0.16, segs=14, r2=0.36)
    for k in range(7):
        aa = k * 2.4; rr = 0.18 * math.sqrt(k / 7)
        G.sphere(fruit[i % 3], (x + rr * math.cos(aa), Y0 + 0.35 + rr * math.sin(aa), 1.2 + 0.03 * (k % 2)), 0.075, segs=8, rings=5)
for x, z in ((-1.2, 1.0), (0.2, 1.0), (1.1, 1.67), (-0.6, 1.67)):
    G.box(p["wood_lt"], (x, Y1 - 0.25, z + 0.13), (0.5, 0.36, 0.22))
for x in (-1.45, -0.85):
    G.sphere(p["paper"], (x, Y1 - 0.3, 0.5), 0.3, segs=10, rings=6, scale=(1, 0.75, 1.25))
# noren (ön kirişten sarkar, 4 parça)
NW = (W - 0.2) / 4
for i in range(4):
    x = -W / 2 + 0.1 + NW * (i + 0.5)
    cl = A.cloth(root, "noren%d" % i, NW - 0.04, 0.7, 3, 4, [p["blue"] if i % 2 == 0 else p["cloth_w"]], origin=(x, Y0 - 0.08, HF + 0.02), thick=0.008)
    an.sheet("nr%d" % i, cl, (x - NW / 2, Y0 - 0.08, HF + 0.02), (x + NW / 2, Y0 - 0.08, HF + 0.02), 0.7, cols=2, nseg=2, amp=7.0, k=1, lag=0.6, col_lag=0.4 + i * 0.3)
# fener (sol ön dikme dirseği)
hook = PH.bracket(root, "lbr", (-W / 2 - 0.08, Y0, 2.35), (-1, 0, 0), p["iron"], reach=0.45)
KK.hang_lantern(an, root, "lant", hook, p, phase=0.5)
# asılı tabela (sağ dikmeden kolla dışarı)
arm0 = Vector((W / 2 + 0.08, Y0, 2.55)); arm1 = arm0 + Vector((0.9, 0, 0))
PH.beam(root, "sign_arm", arm0, arm1, 0.06, 0.08, p["wood"])
sg = BK.Geo(root)
SC = arm0 + Vector((0.5, 0, -0.55))
sg.box(p["wood_lt"], tuple(SC), (0.62, 0.05, 0.62))
U.kumo_symbol(sg, p["blue_dk"], (SC.x, SC.y - 0.03, SC.z), 0.42, depth=0.03)
for dx in (-0.22, 0.22):
    sg.tube(p["rope"], [arm0 + Vector((0.5 + dx, 0, -0.02)), SC + Vector((dx, 0, 0.31))], 0.008, segs=4)
sobjs = sg.flush()
an.sway("sign", arm0 + Vector((0.5, 0, -0.02)), sobjs, amp=(6.0, 3.0), k=(1, 1), phase=(0.3, 1.0))
G.flush()
an.build()
U.finish(root, NAME, an, view=(25, 14), zoom=0.85)
