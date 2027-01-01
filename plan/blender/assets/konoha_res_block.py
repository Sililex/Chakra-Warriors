"""Konoha yamaç konutu: kare blok (02_KONOHA §4.5). a = 2 kat (kırmızı saçak), b = 3 kat (sarı saçak).
Kaynak: refs/konoha/_sheet.jpg (Ichiraku sokağı: kare kütleler, düz çatı + çatı tankları + borular),
refs/konoha_kat/_sheet.jpg (çatı kenarını saran kiremit sundurma bandı, düz çatıda tank), refs/konoha/Uchiha_Clan_massacre.png
(kare blok: kat bandı, saçaklı pencere, yan duvarda dış klima kutusu + borusu, düz çatı).
Yapı: taş kaide, krem sıva gövde + kat bantları, çatı kenarını saran renkli kiremit saçak (dört yönlü sundurma), korkuluk
duvarlı yürünür düz çatı, çelik ayaklı tank platformu (merdivenli, borulu), önde basamaklı giriş (saçaklı kapı), sağ yanda
üst kat(lar)a çıkan dış ahşap merdiven + sahanlık kapıları, sahanlıktan çatıya çelik merdiven.
Çatı rengi: --roof <renk> (varsayılan a=red, b=yellow); farklıysa ad konoha_res_block_<v>_<renk>.
Orijin = ön kapı önü zemin, giriş -Y. Kullanım: blender -b --python konoha_res_block.py -- a
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _konoha_new_kit as KN
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V = argv[0] if argv else "a"
DEF = {"a": "red", "b": "yellow"}
roof = argv[argv.index("--roof") + 1] if "--roof" in argv else DEF[V]
NAME = "konoha_res_block_" + V + ("" if roof == DEF[V] else "_" + roof)
NF = {"a": 2, "b": 3}[V]
W, D = {"a": (8.0, 7.0), "b": (9.0, 7.6)}[V]

ctx = KN.Ctx(NAME, roof)
G, p = ctx.G, ctx.p
FH = 3.0
Z0 = 0.45
DX = 1.6                        # kapı ekseni x (orijine kaydırılır)
X0, X1 = -W / 2 - DX, W / 2 - DX
Y0, Y1 = 0.0, D
ZT = Z0 + NF * FH
T = 0.25
hood = (ctx.tile, ctx.rib)

KN.plinth(G, p, X0, X1, Y0, Y1, Z0)
for k in range(NF):
    m = p["plaster"] if k % 2 == 0 else p["plaster_w"]
    KN.body(G, p, X0, X1, Y0, Y1, Z0 + k * FH, Z0 + (k + 1) * FH, m=m)
    if k:
        KN.band(G, p["plaster_dk"], X0, X1, Y0, Y1, Z0 + k * FH, h=0.18, out=0.08)
G.box(ctx.m["dark"], ((X0 + X1) / 2, (Y0 + Y1) / 2, (Z0 + ZT) / 2), (W - 2 * T - 0.02, D - 2 * T - 0.02, ZT - Z0 - 0.02))

# ---------------------------------------------------------------- pencereler
up = Vector((0, 0, 1))
for k in range(NF):
    zc = Z0 + k * FH + 1.55
    xs = [X0 + W * f for f in ((0.2, 0.5, 0.8) if W > 8.5 else (0.22, 0.52, 0.8))]
    for i, x in enumerate(xs):
        if k == 0 and abs(x - 0.0) < 1.2:
            continue
        KN.win(G, p, (x, Y0, zc), '-Y', 1.15 if k else 1.4, 1.15, grid=(2, 2) if k else (3, 2), hood=hood if k == 0 else None, shutter=(k > 0 and i == 1))
    for x in (X0 + W * 0.3, X0 + W * 0.72):
        KN.win(G, p, (x, Y1, zc), '+Y', 1.0, 1.0, grid=(2, 1))
    KN.win(G, p, (X0, Y0 + D * 0.5, zc), '-X', 1.1, 1.15, grid=(2, 2), shutter=True)
    if k == 0:
        KN.win(G, p, (X1, Y0 + D * 0.3, zc), '+X', 0.9, 1.0, grid=(2, 1))
# kapı (ön, basamaklı giriş)
KN.door(G, p, (0.0, Y0, Z0), '-Y', 1.0, 2.2, kind="wood", hood=hood, step=False)
nst = 3
for i in range(nst):
    hz = Z0 * (nst - i) / nst
    G.box(p["stone"], (0.0, -0.3 - i * 0.32, hz / 2), (1.8 + 0.2 * i, 0.34 + 0.0, hz), col=True)
KN.colonly_box(G.root, "stoopRamp", (0.0, -0.55, Z0 / 2 - 0.05), (1, 0, 0), (1.6, 1.0, Z0 - 0.1))
G.box(p["metal_lt"], (-0.95, Y0 - 0.07, Z0 + 1.35), (0.3, 0.14, 0.38))
G.box(ctx.m["sign"], (0.95, Y0 - 0.02, Z0 + 1.9), (0.3, 0.04, 0.2))

# ---------------------------------------------------------------- çatı: saçak bandı + korkuluk + düz çatı
KN.pent_eave(G, ctx.tile, ctx.rib, X0, X1, Y0, Y1, ZT - 0.35, d=0.85, rise=0.5, p=p)
KN.flat_roof(G, p, X0, X1, Y0, Y1, ZT + 0.15, parapet=0.85)
G.box(p["plaster"], ((X0 + X1) / 2, (Y0 + Y1) / 2, ZT), (W, D, 0.3))
RZ = ZT + 0.15
# tank platformu: 4 çelik dikme + kirişler + ızgara döşeme + çapraz bağ
PX, PY, PS, PH = X0 + W * 0.66, Y0 + D * 0.62, 2.6, 1.4
for sx in (-1, 1):
    for sy in (-1, 1):
        G.box(p["metal"], (PX + sx * (PS / 2 - 0.08), PY + sy * (PS / 2 - 0.08), RZ + PH / 2), (0.12, 0.12, PH), col=True)
        G.box(p["concrete"], (PX + sx * (PS / 2 - 0.08), PY + sy * (PS / 2 - 0.08), RZ + 0.06), (0.3, 0.3, 0.12))
for sy in (-1, 1):
    G.box(p["metal"], (PX, PY + sy * (PS / 2 - 0.08), RZ + PH - 0.08), (PS, 0.12, 0.16))
    G.seg_box(p["metal"], (PX - PS / 2 + 0.1, PY + sy * (PS / 2 - 0.08), RZ + 0.2), (PX + PS / 2 - 0.1, PY + sy * (PS / 2 - 0.08), RZ + PH - 0.2), 0.05, 0.05)
for sx in (-1, 1):
    G.box(p["metal"], (PX + sx * (PS / 2 - 0.08), PY, RZ + PH - 0.08), (0.12, PS, 0.16))
G.box(p["metal_lt"], (PX, PY, RZ + PH), (PS, PS, 0.06), col=True)
for i in range(9):
    G.box(p["metal"], (PX - PS / 2 + 0.15 + i * (PS - 0.3) / 8, PY, RZ + PH + 0.035), (0.03, PS, 0.02))
ntank = 1 if NF == 2 else 2
if ntank == 1:
    KN.water_tank(G, p, PX, PY, RZ + PH, r=0.9, h=1.2, legs=0.25, stand=True, pipe_to=(PX - 0.45, PY - 0.45, RZ + PH))
else:
    for dx in (-0.6, 0.6):
        KN.water_tank(G, p, PX + dx, PY, RZ + PH, r=0.55, h=1.15, legs=0.2, stand=True, pipe_to=(PX + dx - 0.28, PY - 0.28, RZ + PH))
# platformdan çatıya inen boru + çatı geçişi
G.tube(p["metal"], [(PX - 0.45, PY - 0.45, RZ + PH), (PX - 0.45, PY - 0.45, RZ + 0.25), (PX - 1.6, PY - 0.45, RZ + 0.25), (PX - 1.6, PY - 0.45, RZ)], 0.045, segs=6)
G.cyl(p["metal"], (PX - 1.6, PY - 0.45, RZ + 0.03), 0.1, 0.06, segs=8)
# platform merdiveni (çelik)
for s in (-0.22, 0.22):
    G.seg_box(p["metal"], (PX - PS / 2 - 0.05, PY + s, RZ), (PX - PS / 2 - 0.05, PY + s, RZ + PH + 0.9), 0.05, 0.05)
for i in range(1, int((PH + 0.8) / 0.3)):
    G.seg_box(p["metal"], (PX - PS / 2 - 0.05, PY - 0.22, RZ + i * 0.3), (PX - PS / 2 - 0.05, PY + 0.22, RZ + i * 0.3), 0.03, 0.03)
KN.rail(G, p["metal"], (PX - PS / 2 + 0.05, PY + PS / 2 - 0.05, RZ + PH), (PX + PS / 2 - 0.05, PY + PS / 2 - 0.05, RZ + PH), h=0.9)
KN.rail(G, p["metal"], (PX + PS / 2 - 0.05, PY + PS / 2 - 0.05, RZ + PH), (PX + PS / 2 - 0.05, PY - PS / 2 + 0.05, RZ + PH), h=0.9)
KN.rail(G, p["metal"], (PX + PS / 2 - 0.05, PY - PS / 2 + 0.05, RZ + PH), (PX - PS / 2 + 0.05, PY - PS / 2 + 0.05, RZ + PH), h=0.9)
# çatı kapağı + havalandırma bacası
G.box(p["plaster_w"], (X0 + 1.2, Y1 - 1.3, RZ + 0.45), (1.1, 1.1, 0.9), col=True)
G.box(p["metal"], (X0 + 1.2, Y1 - 1.3, RZ + 0.94), (1.25, 1.25, 0.08))
G.cyl(p["metal_lt"], (X0 + 1.0, Y0 + 1.2, RZ + 0.35), 0.12, 0.7, segs=8)
G.cyl(p["metal"], (X0 + 1.0, Y0 + 1.2, RZ + 0.75), 0.2, 0.1, segs=8, r2=0.05)

# ---------------------------------------------------------------- sağ yanda dış merdiven (+X yüzü), sahanlıklar
SX = X1 + 0.65               # merdiven ekseni
SW = 0.95
run = 0.28
landings = []
z = Z0 * 0.0
direction = 1
y_start = Y0 + (0.4 if NF == 2 else 1.0)
for k in range(1, NF):
    zt = Z0 + k * FH
    n = int(round((zt - z) / 0.19))
    L = run * n
    if direction > 0:
        base = (SX, y_start)
        top = KN.stair(G, p, base, (0, 1), SW, z, zt, run=run, rail_side=(-1,))
    else:
        base = (SX, y_start)
        top = KN.stair(G, p, base, (0, -1), SW, z, zt, run=run, rail_side=(1,))
    # sahanlık (merdiven ucundan ileri) + dikmeler
    ly = top.y + direction * 0.6
    G.box(p["wood"], (SX, ly, zt - 0.06), (SW + 0.2, 1.3, 0.12), col=True)
    G.box(p["wood_dk"], (SX, ly, zt - 0.2), (SW + 0.25, 1.35, 0.16))
    for sy in (-0.55, 0.55):
        G.box(p["wood_dk"], (SX + 0.5, ly + sy, (zt - 0.2) / 2), (0.12, 0.12, zt - 0.2), col=True)
    KN.rail(G, p["wood_dk"], (SX + 0.55, ly - 0.65, zt), (SX + 0.55, ly + 0.65, zt), h=1.0)
    KN.rail(G, p["wood_dk"], (SX - 0.55, ly + direction * 0.65, zt), (SX + 0.55, ly + direction * 0.65, zt), h=1.0)
    # sahanlık kapısı (yan duvarda)
    KN.door(G, p, (X1, ly, zt), '+X', 0.9, 2.1, kind="wood", step=False, hood=hood)
    landings.append((ly, zt))
    # merdiven dikmeleri
    for f in (0.4, 0.75):
        q = Vector((SX, base[1] + direction * L * f, 0))
        hz = z + (zt - z) * f - 0.25
        if hz > 0.4:
            G.box(p["wood_dk"], (SX + 0.5, q.y, hz / 2), (0.1, 0.1, hz))
    z = zt
    direction = -direction
    y_start = ly + direction * 0.65
# en üst sahanlıktan çatıya çelik merdiven (duvara bitişik)
ly, zt = landings[-1]
lx = X1 + 0.08
for s in (-0.22, 0.22):
    G.seg_box(p["metal"], (lx, ly + s + 0.3, zt), (lx, ly + s + 0.3, RZ + 1.4), 0.05, 0.05)
for i in range(1, int((RZ + 1.3 - zt) / 0.3)):
    G.seg_box(p["metal"], (lx, ly + 0.08, zt + i * 0.3), (lx, ly + 0.52, zt + i * 0.3), 0.03, 0.03)

# ---------------------------------------------------------------- yan duvar klima kutusu + yağmur borusu
G.box(p["metal_lt"], (X0 - 0.3, Y0 + D * 0.78, Z0 + FH + 0.6), (0.55, 0.85, 0.6), col=True)
G.cyl(p["metal"], (X0 - 0.58, Y0 + D * 0.78, Z0 + FH + 0.6), 0.22, 0.03, segs=12, axis='X')
G.tube(p["metal"], [(X0 - 0.3, Y0 + D * 0.78 + 0.45, Z0 + FH + 0.5), (X0 - 0.1, Y0 + D * 0.78 + 0.6, Z0 + FH + 0.5), (X0 - 0.1, Y0 + D * 0.78 + 0.6, Z0 + FH + 1.4), (X0 + 0.05, Y0 + D * 0.78 + 0.6, Z0 + FH + 1.4)], 0.03, segs=6)
G.tube(p["metal"], [(X0 + 0.2, Y1 - 0.25, RZ + 0.2), (X0 - 0.12, Y1 - 0.25, RZ + 0.2), (X0 - 0.12, Y1 - 0.25, 0.25), (X0 - 0.4, Y1 - 0.25, 0.1)], 0.05, segs=6)

# ---------------------------------------------------------------- giriş feneri
hook = KN.lantern_hook(G, p, (0.95, Y0, Z0 + 2.45), (0, -1, 0), arm=0.4)
KN.hang_lantern(ctx.root, "lantern", hook, p, r=0.17, h=0.4, red=False, seed=5)

KN.finish(ctx, anim=True, closeups=[((0.5, 0.0, 2.5), 11.0, 40, 12)])
