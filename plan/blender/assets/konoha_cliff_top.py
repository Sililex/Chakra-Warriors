"""Hokage kayalığı tepe kenarı (40 x 24 m): konoha_cliff_module_a/b/c'nin z=70 tepesine oturan çimenli kenar şeridi.
Kaynak: refs/konoha/_sheet.jpg, _tmp/plan_ref/konoha.jpg (kayalığın tepesi çimen + koyu yeşil yuvarlak ağaç kümeleri,
kenarda çıplak okra kaya başları). Çimen örtüsü dalgalı (gerçek yükseklik alanı), ön kenarda toprak saçağı 1 m aşağı
kıvrılır (çimen kaya dudağının 0,9 m gerisinde biter) (modül kenarındaki küçük farkları örter); kenar boyunca okra kaya başları, çalılar, çimen tutamları;
geride çamlar ve yuvarlak taçlı ağaçlar. Çimen ve kayalar çarpışmalı (-col), ağaç gövdeleri çarpışmalı.
Döşeme: 40 m aralıkla yan yana (x = ±20'de yükseklik 0,25 sabit). Orijin = ön kenar ortası, z=0 = modül tepesi;
modüle göre konum (0, 6,1, 70) (modül kenarlarındaki tepe ön çizgisi).
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, noise
import asset_kit as K
import _konoha_wall_kit as W

NAME = "konoha_cliff_top"
root, G = W.setup(NAME)
p = W.pal()
rnd = random.Random(61)
WW, DD = 40.0, 24.0
S = 0.9


def hz(x, y):
    ew = W.smoothstep(0.0, 4.0, WW / 2 - abs(x))
    z = 0.25 + ew * (0.45 * noise.noise(Vector((x * 0.12, y * 0.12, S))) + 0.25 * noise.noise(Vector((x * 0.4, y * 0.4, S + 2))))
    z -= 0.35 * (1 - W.smoothstep(1.5, 4.0, y))      # kenara doğru yuvarlanır
    return z


xs = [-WW / 2 + i * 0.8 for i in range(int(WW / 0.8) + 1)]
ys = [0.9, 1.5] + [2.0 + i * 0.9 for i in range(int((DD - 2.0) / 0.9) + 1)]
ys[-1] = DD
bm = bmesh.new()
V = []
for x in xs:
    row = []
    for y in ys:
        if y < 1.0:
            z = -1.0 + 0.3 * noise.noise(Vector((x * 0.5, 0, S + 4)))
            yy = y + 0.15 * noise.noise(Vector((x * 0.7, 1, S)))
        else:
            z = hz(x, y); yy = y
        row.append(bm.verts.new((x, yy, z)))
    V.append(row)
for i in range(len(xs) - 1):
    for j in range(len(ys) - 1):
        f = bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
        c = f.calc_center_median()
        if j == 0:
            f.material_index = 2
        else:
            f.material_index = 0 if noise.noise(Vector((c.x * 0.15, c.y * 0.15, S + 6))) > -0.15 else 1
me = bpy.data.meshes.new("turf"); bm.to_mesh(me); bm.free()
for m in (p["grass"], p["grass_d"], p["soil"]):
    me.materials.append(m)
for poly in me.polygons:
    poly.use_smooth = True
K._link(bpy.data.objects.new(NAME + "_turf-col", me), root)

# kenar kaya başları (yarı gömülü okra kaya)
x = -WW / 2 + rnd.uniform(1, 3)
k = 0
while x < WW / 2 - 1.5:
    s = rnd.uniform(0.7, 2.0)
    W.boulder(G, p["rock"] if k % 3 else p["rock_b"], (x, rnd.uniform(1.2, 2.6), hz(x, 2.0) - s * 0.3), s, 600 + k, flat=0.55)
    if rnd.random() < 0.6:
        W.shrub(G, p, (x + rnd.uniform(-1.5, 1.5), rnd.uniform(1.5, 3.5), hz(x, 2.5) - 0.1), rnd.uniform(0.6, 1.2), 700 + k)
    x += rnd.uniform(3.0, 7.0); k += 1
# geride kayalar
for k in range(5):
    x = rnd.uniform(-17, 17); y = rnd.uniform(6, 22); s = rnd.uniform(0.6, 1.5)
    W.boulder(G, p["rock_b"], (x, y, hz(x, y) - s * 0.35), s, 800 + k, flat=0.6)
# ağaçlar: kenara yakın eğik çamlar, geride yuvarlak taçlılar
for k in range(5):
    x = -17 + k * 8.5 + rnd.uniform(-2, 2); y = rnd.uniform(3.0, 6.0)
    W.pine(G, p, (x, y, hz(x, y) - 0.05), rnd.uniform(5.0, 8.0), 900 + k, lean=(rnd.uniform(-0.1, 0.1), -rnd.uniform(0.1, 0.25)), col=True)
for k in range(6):
    x = -18 + k * 7.2 + rnd.uniform(-1.5, 1.5); y = rnd.uniform(10, 21)
    W.round_tree(G, p, (x, y, hz(x, y) - 0.05), rnd.uniform(6.5, 10.0), 950 + k)
for k in range(16):
    x = rnd.uniform(-19, 19); y = rnd.uniform(0.8, 20)
    W.grass_tufts(G, p, (x, y, hz(x, y) - 0.02), 0.8, 9, 1000 + k, h=0.45)
G.flush()
W.preview_cliff((0, 6.1, -70))
W.finish(root, NAME, views=((20, 25), (-150, 25), (0, 60)))
