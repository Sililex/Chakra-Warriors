"""KUSA prop: HASTANE BAHÇESİ GÖLGELİ REVAĞI — cities2: "3 hastane bahçesi ve gölgeli revak". Kusa = şifacı / hastane köyü
(refs: Kusagakure hastanesi 医 kulesi). 9 m uzun, 3 m geniş açık revak: taş ayaklı ahşap dikmeler, üstte bambu kiriş ızgarası
ve üstüne serili saz hasır (yoshizu) gölgelik; hasırın iki uzun kenarından saçaklar sarkar. Kirişlere asılı kurutulmuş su
kabakları (hyōtan, ilaç kabı) ve ot demetleri; altında iki bank + bir şifa çayı ocağı (küçük kor, tam üstü açık: duman hasıra
değil yana). Zemin taş döşeme (yürünür, katı).
Hareket: hasır saçakları (4 sudare şeridi), 4 su kabağı, 4 ot demeti salınır.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _rural_kit as RK
import _small_kit as S

NAME = "kusa_shade_arbor"
K.reset()
root = K.root(NAME)
P = S.pal('kusa')
an = KK.Anim(root, NAME)
cx = RK.ctx(NAME)
gourd_m = K.mat("M_gourd_dry", (0.82, 0.66, 0.36), rough=0.7)

L, W, H = 9.0, 3.0, 2.6
RK.block(root, "pave", -L / 2 - 0.3, L / 2 + 0.3, -0.3, W + 0.3, 0.0, 0.08, P['stone'])
rnd = random.Random(2)
for i in range(16):
    K.box(root, "flag%d" % i, (-L / 2 + 0.3 + i * 0.56, rnd.uniform(0.3, W - 0.3), 0.085), (0.5, rnd.uniform(0.6, 1.0), 0.01), P['stone_dk'])
for i in range(4):
    x = -L / 2 + i * L / 3
    for s, y in ((0, 0.0), (1, W)):
        K.box(root, "foot%d_%d" % (i, s), (x, y, 0.2), (0.34, 0.34, 0.24), P['stone_dk'], col=True)
        RK.frame_post(root, "post%d_%d" % (i, s), x, y, 0.3, H, P, s=0.16)
    PH.beam(root, "tie%d" % i, (x, -0.2, H - 0.05), (x, W + 0.2, H - 0.05), 0.14, 0.18, P['wood_dk'])
for s, y in ((0, 0.0), (1, W)):
    PH.beam(root, "plate%d" % s, (-L / 2 - 0.4, y, H + 0.1), (L / 2 + 0.4, y, H + 0.1), 0.16, 0.16, P['wood_dk'])
for i in range(13):
    x = -L / 2 + i * L / 12
    K.cyl(root, "bam%d" % i, (x, W / 2, H + 0.24), 0.05, W + 0.8, P['bamboo'], segs=6, axis='Y')
# saz hasır gölgelik (ince, katı değil: tırmanılmaz yükseklik ama üstü düz)
K.box(root, "mat", (0, W / 2, H + 0.31), (L + 0.6, W + 0.7, 0.04), P['thatch'], col=True)
for i in range(30):
    x = -L / 2 - 0.25 + i * (L + 0.5) / 29
    K.box(root, "matline%d" % i, (x, W / 2, H + 0.335), (0.02, W + 0.7, 0.012), P['thatch_dk'])
# kenar saçakları (sudare şerit) — iki uzun kenar, ikişer parça
for s, y in ((0, -0.36), (1, W + 0.36)):
    for j, (a, b) in enumerate(((-L / 2 - 0.3, -0.05), (0.05, L / 2 + 0.3))):
        S.sudare(an, root, "fr%d_%d" % (s, j), (a, y, H + 0.29), (b, y, H + 0.29), 0.35, P, m=P['thatch'], slats=5, amp=7.0, phase=s * 1.5 + j)
# asılı su kabakları + ot demetleri (orta kirişlerden)
for i, x in enumerate((-2.6, -1.4, 1.4, 2.6)):
    top = (x, W / 2 - 0.5 + (i % 2) * 1.0, H + 0.19)
    objs = [PH.pipe(root, "gc%d" % i, top, (top[0], top[1], top[2] - 0.35), 0.008, P['rope'], segs=4)]
    objs.append(A.lathe(root, "gourd%d" % i, [(0.0, -0.0), (0.12, 0.05), (0.15, 0.13), (0.08, 0.24), (0.1, 0.3), (0.06, 0.37), (0.02, 0.4)], gourd_m, segs=10,
                        center=(top[0], top[1], top[2] - 0.75)))
    g = A.merge(root, "gourd_all%d" % i, objs)
    an.sway("gd%d" % i, top, [g], amp=(5.0, 3.0), k=(1, 1), phase=(i * 1.4, i * 0.5), length=0.3)
for i, x in enumerate((-3.6, -0.3, 0.3, 3.6)):
    top = (x, 0.15 + (i % 2) * (W - 0.3), H + 0.19)
    hb = S.herb_bundle(root, "hb%d" % i, top, P, m=P['herb'] if i % 2 else P['herb2'], L=0.5)
    an.sway("hb%d" % i, top, [hb], amp=(6.0, 4.0), k=(1, 1), phase=(i * 0.8 + 0.3, i), length=0.3)
# banklar
for j, x in enumerate((-3.0, 3.0)):
    K.box(root, "bench%d" % j, (x, 0.45, 0.5), (2.2, 0.45, 0.07), P['wood'], col=True)
    for s in (-1, 1):
        K.box(root, "bl%d_%d" % (j, s), (x + s * 0.9, 0.45, 0.28), (0.08, 0.4, 0.4), P['wood_dk'])
# şifa çayı ocağı (revak ortası, açık taraf): taş ocak + demlik
K.box(root, "stove", (0.0, W - 0.5, 0.4), (0.8, 0.6, 0.64), P['stone_dk'], col=True)
K.box(root, "stove_ember", (0.0, W - 0.79, 0.35), (0.32, 0.03, 0.18), P['ember'])
A.lathe(root, "kettle", [(0.0, 0.0), (0.16, 0.02), (0.19, 0.12), (0.14, 0.22), (0.05, 0.26), (0.0, 0.27)], P['iron'], segs=10, center=(0.0, W - 0.5, 0.72))
S.plant(root, NAME, "flora_sari_ot_A", (-L / 2 - 0.9, W / 2, 0.0), scale=0.7)
S.plant(root, NAME, "flora_egrelti_A", (L / 2 + 1.1, 0.8, 0.0), scale=0.7)

RK.figure(cx, "fig", 1.5, 1.4, 0.08)
RK.finish(root, NAME, an, view=(28, 20), zoom=0.85, details=(
    ("detail_under", (6.5, -4.5, 1.7), (0.0, 1.5, 1.6), 30),
))
