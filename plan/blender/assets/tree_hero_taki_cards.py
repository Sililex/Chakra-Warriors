"""tree_hero_taki.py'nin YERİNE GEÇER (aynı çıktı: tree_hero_taki.glb; eski betik dokunulmadı).
Eski sürümün tacı topak kütlelerdi; bu sürüm onaylı dev ağaç üretecini (_flora_giant.giant: gövde -> payanda -> açık kökler
-> yürünür ninja dalları -> ikincil dal -> sürgün -> alfa yaprak kartı, FLORA_CHECK) kullanır.
Kaynak: refs/villages_small/taki/Takigakure.png (anime: gölün ortasında tek dev ağaç; dipte birbirine dolanan köklerden bir ada,
oluklu gri-zeytin gövde, gövdeden yatay uzanan çok uzun dallar, altından ışık sızan çok geniş koyu yeşil şemsiye taç).
Ölçü (eskisiyle aynı): ~60 m boy, ~85 m taç, orijin = su yüzeyi; kök adası 21 m yarıçap, suyun 2 m altına iner.
Dev ağaç üreteci dal boylarını mutlak metreyle kurar (40-55 m orman devi oranı); Taki ağacının çok geniş / basık oranı için
ağaç H=22 m olarak kurulup (taç dalları bunu ~30 m'ye taşır) tümüyle 2 kat ölçeklenir (dal / gövde / kart oranı korunur, eklem denetimi ölçekten bağımsız).
Çarpışma: gövde + payanda + kökler + ana dallar (-col, yürünür) + kök adası (-col).
Kullanım: blender -b --python tree_hero_taki_cards.py"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector, noise
import asset_kit as K
import _konoha_new_kit as KN
import _konoha_land_kit as L
import _nature as N
import _flora_cards as FC
import _flora_giant as FG

NAME = "tree_hero_taki"
SC = 2.0
ctx = KN.Ctx(NAME, "dark")
R = ctx.root
S = bpy.data.objects.new(NAME + "_scale2", None)
K._link(S, R)
S.scale = (SC, SC, SC)
FC.DENS = 1.0
FG.LEAF_T = [(0.40, 0.58, 0.40), (0.34, 0.50, 0.36), (0.48, 0.66, 0.46), (0.30, 0.46, 0.32), (0.42, 0.56, 0.34)]
tris = FG.giant(S, NAME, 311, H=22.0, D=4.6, lean=0.02, n_limb=7, n_crown=5, n_roots=9, n_fins=7, dens=0.85)

# kök adası: köklerin arasını dolduran yosunlu toprak / kök yığını, kenarda suya iner (z0 = -2)
mb = N.MB()
RI, HI, Z0 = 21.0, 2.4, -2.0
nr, ns = 8, 40
rings = []
for i in range(nr + 1):
    r = RI * (i / nr) ** 0.9
    row = []
    for k in range(ns):
        a = 2 * math.pi * k / ns
        rr = r * (1 + 0.10 * math.sin(a * 3 + 1.0) + 0.06 * math.sin(a * 7)) if i else 0.0
        p = Vector((math.cos(a) * rr, math.sin(a) * rr, 0))
        z = HI * (1 - (rr / RI) ** 2.2) + 0.4 * noise.noise(p * 0.18) if i < nr else Z0
        p.z = max(Z0, z)
        m = 0.5 + 0.5 * noise.noise(p * 0.15)
        wet = 0.72 if p.z < 0.3 else 1.0
        c = tuple(x * wet for x in ((0.46 * (1 - m) + 0.34 * m), (0.46 * (1 - m) + 0.46 * m), (0.32 * (1 - m) + 0.24 * m)))
        row.append(mb.vert(p, None, col=c))
    rings.append(row)
for i in range(nr):
    for k in range(ns):
        k2 = (k + 1) % ns
        mb.face((rings[i][k], rings[i + 1][k], rings[i + 1][k2], rings[i][k2]), [(0, 0), (1, 0), (1, 1), (0, 1)], 0)
mb.build(R, NAME + "_isle-col", [FC.bark_mat("flora_bark_smooth", (0.85, 0.85, 0.75))], smooth=True)
tot = sum(tris.values()) + mb.tris()
print("TAKI_TOTAL tris=%d (tree %d + isle %d)" % (tot, sum(tris.values()), mb.tris()))
L.finish(ctx, anim=True, views=((20, 8), (110, 8), (0, 70)),
         closeups=[((0, 0, 34), 60.0, 30, 8), ((0, 0, 6), 34.0, -40, 15)])
