"""Raikage kulesinin giriş merdiveni (2026-12-27 Discord: "kulenin girişi yanlış yerde"): kulenin ofis balkonu +X yönünde
z 3,3'te açılır, ama oraya çıkış yoktu. Kulenin kendi taş + sarı bandıyla; kuleyle AYNI yere, aynı ölçekle (1,6) konur.
Basamak 0,157 (oyunda 0,25 m), orijin = kule orijini."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asset_kit as K, big_kit as BK, _kumo_kit as U
from mathutils import Vector
NAME = "kumo_raikage_stair"
K.reset(); root = K.root(NAME); p = U.pal(); G = BK.Geo(root)
N, TOP, X0, TR, W = 21, 3.3, 11.2, .22, 1.2
H = TOP / N
for k in range(N):          # üstten alta: k. basamağın üstü TOP - k*H, balkona değer
    x1 = X0 + .5 + k * TR; z1 = TOP - k * H
    x0 = X0 - .1 if k == 0 else x1 - TR - .02
    G.box(p["carved"], ((x0 + x1) / 2, 0, z1 / 2 - .15), (x1 - x0, 2 * W, z1 + .3), col=True)
    G.box(p["pave"], ((x0 + x1) / 2 + .02, 0, z1 - .02), (x1 - x0 + .04, 2 * W - .02, .05))
xe = X0 + .5 + (N - 1) * TR
for s in (-1, 1):           # iki yanda kulenin sarı bandı: eğimli korkuluk duvarı + başlık
    y = s * (W + .12)
    G.hull(p["shell"], [(X0, y + o, z) for o in (-.12, .12) for z in (-.3, TOP + .62)] + [(xe, y + o, z) for o in (-.12, .12) for z in (-.3, .78)], col=True)
    G.seg_box(p["gold"], Vector((X0 - .02, y, TOP + .68)), Vector((xe + .05, y, .84)), .34, .16)
    G.box(p["carved"], (xe + .15, y, .45), (.42, .42, 1.5), col=True)
    G.box(p["gold"], (xe + .15, y, 1.26), (.52, .52, .14))
G.flush()
BK.export_loop(root, NAME)
