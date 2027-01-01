"""Konoha yamaç konutu: silindir kule (02_KONOHA §4.5). a = 2 kat, b = 3 kat, c = 4 kat.
Kaynak: _tmp/plan_ref/konoha.jpg + refs/konoha/_sheet.jpg (gece sahnesi: kat kat saçak halkalı silindir yapılar, düz
çatıda su tankları), refs/konoha_kat/_sheet.jpg (New Era / Orochimaru saldırısı: alçak silindir gövde + kiremit saçak
halkası + çatıda silindir tank), refs/konoha/Uchiha_Clan_massacre.png (silindir kulede ahşap kapı + küçük saçak).
Yapı: taş kaide, krem sıva silindir gövde, her kat çizgisinde renkli kiremit saçak halkası (radyal sıralar), en üstte
geniş saçak + korkuluk duvarlı düz çatı (yürünür), ayaklı su deposu + boruları; 1. kat balkonuna çıkan dış ahşap
merdiven (rampa çarpışmalı), üst katlarda küçük balkonlar; c'de çatıya çelik merdiven.
Çatı rengi: --roof orange|green|blue|red|yellow (varsayılan a=orange, b=green, c=blue). Varsayılan dışında bir renk
verilirse glb adı konoha_res_tower_<v>_<renk>. Oyunda renk ailesi malzeme takasıyla da verilebilir: saçak malzemeleri
M_roof_tile_<renk> / M_roof_rib_<renk>.
Orijin = kapı önü zemin, giriş -Y. Kullanım: blender -b --python konoha_res_tower.py -- a [--roof green]
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _konoha_new_kit as KN
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V = argv[0] if argv else "a"
DEF = {"a": "orange", "b": "green", "c": "blue"}
roof = argv[argv.index("--roof") + 1] if "--roof" in argv else DEF[V]
NAME = "konoha_res_tower_" + V + ("" if roof == DEF[V] else "_" + roof)
SPEC = {"a": dict(n=2, R=3.3, wins=6), "b": dict(n=3, R=3.7, wins=7), "c": dict(n=4, R=4.1, wins=8)}[V]

ctx = KN.Ctx(NAME, roof)
G, p = ctx.G, ctx.p
NF, R = SPEC["n"], SPEC["R"]
FH = 3.0
Z0 = 0.35
CX, CY = 0.0, R + 0.35        # kapı yüzü y = 0.35
SEG = 40
ZT = Z0 + NF * FH
DOOR_A = -math.pi / 2
BAL_A = -math.pi / 2 + math.radians(62)     # 1. kat balkonu (ön-sağ)
UP_BAL = [-math.pi / 2 - math.radians(70), math.pi / 2 + math.radians(30), -math.pi / 2 + math.radians(150)]


def fr(a, u, d, z):
    """Açı a'daki yüzde yerel nokta: u teğet, d dışa (duvar yüzünden), z yükseklik."""
    o = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-math.sin(a), math.cos(a), 0))
    return Vector((CX, CY, z)) + o * (R + d) + t * u


def axes(a):
    return Vector((-math.sin(a), math.cos(a), 0)), Vector((math.cos(a), math.sin(a), 0))


# ---------------------------------------------------------------- kaide + gövde
G.lathe(p["stone_dk"], CX, CY, [(0, 0), (R + 0.12, 0), (R + 0.12, Z0), (0, Z0)], segs=SEG, col=True)
G.lathe(p["stone"], CX, CY, [(R, Z0), (R + 0.16, Z0), (R + 0.16, Z0 + 0.06), (R, Z0 + 0.06)], segs=SEG)
for k in range(NF):
    m = p["plaster"] if k % 2 == 0 else p["plaster_w"]
    G.lathe(m, CX, CY, [(R - 0.28, Z0 + k * FH), (R, Z0 + k * FH), (R, Z0 + (k + 1) * FH), (R - 0.28, Z0 + (k + 1) * FH)], segs=SEG, col=True)
# iç koyu kütle (oyuncu içeri girmez; iç mekân ayrı)
G.cyl(ctx.m["dark"], (CX, CY, (Z0 + ZT) / 2), R - 0.28, ZT - Z0 - 0.02, segs=20, smooth=False)


def skirt(z, d=0.85, rise=0.5, gaps=()):
    """Kat çizgisinde kiremit saçak halkası: duvardan d dışarı, rise yükselen. gaps = (merkez açı, yarı açı) boşluk."""
    if not gaps:
        G.lathe(ctx.tile, CX, CY, [(R - 0.05, z + rise), (R - 0.05, z + rise - 0.12), (R + d, z - 0.12), (R + d, z)], segs=SEG, col=True)
        G.lathe(p["wood_dk"], CX, CY, [(R + d - 0.02, z - 0.24), (R + d + 0.08, z - 0.24), (R + d + 0.08, z - 0.06), (R + d - 0.02, z - 0.06)], segs=SEG)
        G.skirt_ribs(ctx.rib, CX, CY, R + 0.02, z + rise - 0.02, R + d, z + 0.02, int(2 * math.pi * R / 0.32), w=0.08, h=0.06)
        return
    # boşluklu: kalan yaylar
    gs = sorted(((c - h) % (2 * math.pi), (c + h) % (2 * math.pi)) for c, h in gaps)
    spans = []
    a = gs[0][1]
    for i in range(len(gs)):
        nxt = gs[(i + 1) % len(gs)][0]
        if nxt <= a:
            nxt += 2 * math.pi
        spans.append((a, nxt))
        a = gs[(i + 1) % len(gs)][1]
    for a0, a1 in spans:
        segs = max(4, int(SEG * (a1 - a0) / (2 * math.pi)))
        G.lathe(ctx.tile, CX, CY, [(R - 0.05, z + rise), (R - 0.05, z + rise - 0.12), (R + d, z - 0.12), (R + d, z)], segs=segs, a0=a0, a1=a1, col=True)
        G.lathe(p["wood_dk"], CX, CY, [(R + d - 0.02, z - 0.24), (R + d + 0.08, z - 0.24), (R + d + 0.08, z - 0.06), (R + d - 0.02, z - 0.06)], segs=segs, a0=a0, a1=a1)
        G.skirt_ribs(ctx.rib, CX, CY, R + 0.02, z + rise - 0.02, R + d, z + 0.02, max(2, int((a1 - a0) * R / 0.32)), w=0.08, h=0.06, a0=a0, a1=a1)


BAL_HALF = 1.25 / R + 0.08
for k in range(1, NF):
    gaps = [(BAL_A, BAL_HALF)] if k == 1 else []
    if k >= 2 and k - 2 < len(UP_BAL):
        gaps.append((UP_BAL[k - 2], 0.85 / R + 0.06))
    skirt(Z0 + k * FH - 0.05, gaps=gaps)

# ---------------------------------------------------------------- üst: geniş saçak + korkuluk duvarı + düz çatı
skirt(ZT - 0.25, d=1.0, rise=0.55)
G.lathe(p["plaster"], CX, CY, [(R - 0.25, ZT + 0.25), (R, ZT + 0.25), (R, ZT + 1.05), (R - 0.25, ZT + 1.05)], segs=SEG, col=True)
G.lathe(p["plaster_dk"], CX, CY, [(R - 0.3, ZT + 1.05), (R + 0.05, ZT + 1.05), (R + 0.05, ZT + 1.13), (R - 0.3, ZT + 1.13)], segs=SEG)
G.cyl(p["concrete"], (CX, CY, ZT + 0.15), R - 0.24, 0.2, segs=SEG, col=True)
DZ = ZT + 0.25
# su deposu (ayaklı) + boru çatıya
TR = 0.75 + 0.1 * NF
tx, ty = CX + R * 0.25, CY + R * 0.22
KN.water_tank(G, p, tx, ty, DZ, r=TR, h=1.0 + 0.15 * NF, pipe_to=(tx - TR - 0.25, ty - TR * 0.3, DZ))
if NF >= 3:
    KN.water_tank(G, p, CX - R * 0.45, CY + R * 0.3, DZ, r=0.6, h=0.9, pipe_to=(CX - R * 0.45 + 0.5, CY + R * 0.3 - 0.7, DZ))
# çatı kapağı (iniş kutusu) + havalandırma
G.box(p["plaster_w"], (CX - R * 0.35, CY - R * 0.3, DZ + 0.5), (1.1, 1.1, 1.0), col=True)
G.box(p["metal"], (CX - R * 0.35, CY - R * 0.3, DZ + 1.04), (1.25, 1.25, 0.08))
G.box(p["wood"], (CX - R * 0.35 + 0.56, CY - R * 0.3, DZ + 0.45), (0.04, 0.75, 0.9))
G.cyl(p["metal_lt"], (CX + R * 0.45, CY - R * 0.45, DZ + 0.35), 0.12, 0.7, segs=8)
G.cyl(p["metal"], (CX + R * 0.45, CY - R * 0.45, DZ + 0.75), 0.2, 0.1, segs=8, r2=0.05)
# yağmur iniş borusu (çatı korkuluğundan zemine)
pa = math.pi / 2 + 0.35
q0 = fr(pa, 0, 0.12, ZT + 0.9)
G.tube(p["metal"], [fr(pa, 0, -0.3, ZT + 0.3), fr(pa, 0, 0.12, ZT + 0.3), fr(pa, 0, 0.12, 0.25), fr(pa, 0, 0.4, 0.12)], 0.05, segs=6)

# ---------------------------------------------------------------- pencereler
for k in range(NF):
    zc = Z0 + k * FH + 1.55
    nw = SPEC["wins"]
    for i in range(nw):
        a = DOOR_A + 2 * math.pi * (i + 0.5) / nw
        def near(x, y, lim):
            return abs((x - y + math.pi) % (2 * math.pi) - math.pi) < lim
        if k == 0 and near(a, DOOR_A, 0.75):
            continue
        if k == 1 and near(a, BAL_A, BAL_HALF + 0.15):
            continue
        if k >= 2 and k - 2 < len(UP_BAL) and near(a, UP_BAL[k - 2], 0.55):
            continue
        if k == 0 and near(a, BAL_A + 0.55, 0.5):   # merdiven arkası
            continue
        w = 0.95 if k else 0.85
        G.curved_window(p["glass"], p["wood_dk"], CX, CY, R, a, zc, w, 1.15)
        t, o = axes(a)
        base = Vector((CX, CY, 0)) + o * R
        G.obox(p["wood_dk"], base + Vector((0, 0, zc)) + o * 0.05, t, Vector((0, 0, 1)), (0.045, 1.15, 0.06))
        G.obox(p["wood_dk"], base + Vector((0, 0, zc + 0.15)) + o * 0.05, t, Vector((0, 0, 1)), (w, 0.045, 0.06))

# ---------------------------------------------------------------- kapı (ön, -Y) + saçak + basamak
t, o = axes(DOOR_A)
dc = fr(DOOR_A, 0, 0.0, Z0)
G.obox(p["wood"], dc + Vector((0, 0, 1.1)) + o * 0.02, t, Vector((0, 0, 1)), (1.0, 2.2, 0.1), col=True)
for i in range(3):
    G.obox(p["wood_dk"], dc + Vector((0, 0, 0.4 + i * 0.75)) + o * 0.08, t, Vector((0, 0, 1)), (0.85, 0.06, 0.04))
G.obox(p["wood_dk"], dc + Vector((0, 0, 1.0)) + o * 0.09 + t * 0.33, t, Vector((0, 0, 1)), (0.05, 0.25, 0.06))
for s in (-1, 1):
    G.obox(p["wood_dk"], dc + Vector((0, 0, 1.15)) + o * 0.06 + t * (s * 0.56), t, Vector((0, 0, 1)), (0.12, 2.32, 0.14))
G.obox(p["wood_dk"], dc + Vector((0, 0, 2.3)) + o * 0.06, t, Vector((0, 0, 1)), (1.25, 0.14, 0.14))
KN.shed_hood(G, dc + Vector((0, 0, 2.55)), t, o, 1.9, 0.85, 0.3, (ctx.tile, ctx.rib))
G.obox(p["stone"], dc + o * 0.45 - Vector((0, 0, Z0 / 2 - 0.01)), t, Vector((0, 0, 1)), (1.6, 0.8, Z0), col=True)
# kapı yanı: posta kutusu + numara levhası
G.obox(p["metal_lt"], dc + Vector((0, 0, 1.3)) + o * 0.08 + t * (-0.95), t, Vector((0, 0, 1)), (0.3, 0.38, 0.14))
G.obox(ctx.m["sign"], dc + Vector((0, 0, 1.85)) + o * 0.03 + t * (-0.95), t, Vector((0, 0, 1)), (0.26, 0.18, 0.03))

# ---------------------------------------------------------------- balkon (1. kat) + dış merdiven
def balcony(a, z, half_w, depth, rail_open=None, door=True):
    t, o = axes(a)
    up = Vector((0, 0, 1))
    c = fr(a, 0, depth / 2 - 0.15, z - 0.1)
    G.obox(p["concrete"], c, t, o, (2 * half_w, depth + 0.3, 0.2), col=True)
    G.obox(p["plaster_dk"], c - up * 0.14, t, o, (2 * half_w + 0.08, depth + 0.34, 0.08))
    for uu in (-0.55, 0.55):   # konsollar (duvardan balkon altına)
        G.seg_box(p["wood_dk"], fr(a, uu, -0.15, z - 0.85), fr(a, uu, depth - 0.25, z - 0.22), 0.12, 0.12)
    # korkuluk: ön + yanlar (rail_open: açık taraf +1 / -1)
    corners = [fr(a, -half_w + 0.05, 0.0, z), fr(a, -half_w + 0.05, depth - 0.1, z), fr(a, half_w - 0.05, depth - 0.1, z), fr(a, half_w - 0.05, 0.0, z)]
    if rail_open != -1:
        KN.rail(G, p["wood_dk"], corners[0], corners[1], h=1.0)
    KN.rail(G, p["wood_dk"], corners[1], corners[2], h=1.0)
    if rail_open != 1:
        KN.rail(G, p["wood_dk"], corners[2], corners[3], h=1.0)
    if door:   # cam balkon kapısı
        dc = fr(a, 0, 0.0, z)
        G.obox(p["glass"], dc + up * 1.05 + o * 0.02, t, up, (0.95, 2.1, 0.08), col=True)
        G.obox(p["wood_dk"], dc + up * 1.05 + o * 0.06, t, up, (0.05, 2.1, 0.05))
        for s in (-1, 1):
            G.obox(p["wood_dk"], dc + up * 1.08 + o * 0.06 + t * (s * 0.52), t, up, (0.1, 2.2, 0.1))
        G.obox(p["wood_dk"], dc + up * 2.17 + o * 0.06, t, up, (1.14, 0.1, 0.1))
    # saksı
    G.cyl(p["stone_dk"], tuple(fr(a, -half_w + 0.35, depth - 0.45, z + 0.15)), 0.18, 0.3, segs=8)
    G.sphere(ctx.m["leaf"], tuple(fr(a, -half_w + 0.35, depth - 0.45, z + 0.45)), 0.25, segs=8, rings=5)


Z1 = Z0 + FH
balcony(BAL_A, Z1, 1.25, 1.7, rail_open=1)
for k in range(2, NF):
    if k - 2 < len(UP_BAL):
        balcony(UP_BAL[k - 2], Z0 + k * FH, 0.85, 1.1)
# dış merdiven: balkonun açık (+u) yanından, teğet boyunca aşağı iner
t, o = axes(BAL_A)
run = 0.28
nst = int(round(Z1 / 0.19))
L = run * nst
top = fr(BAL_A, 1.25 + 0.0, 1.0, 0)
base = top + t * L
KN.stair(G, p, (base.x, base.y), (-t.x, -t.y), 0.95, 0.0, Z1, run=run, rail_side=(1,))
# merdiven ayakları (alt kiriş altında dikmeler)
for f in (0.35, 0.7):
    q = base.lerp(top, f)
    for s in (-1, 1):
        qq = q + o * (s * 0.5)
        hz = Z1 * f - 0.15
        G.box(p["wood_dk"], (qq.x, qq.y, hz / 2), (0.12, 0.12, hz))
# ---------------------------------------------------------------- c: çatıya çelik merdiven (en üst balkondan)
if NF >= 4:
    a = UP_BAL[NF - 3] + 0.5
    t, o = axes(a)
    zb = Z0 + (NF - 1) * FH
    for s in (-0.22, 0.22):
        G.seg_box(p["metal"], fr(a, s, 0.25, zb), fr(a, s, 0.25, ZT + 1.3), 0.05, 0.05)
    nrg = int((ZT + 1.2 - zb) / 0.3)
    for i in range(1, nrg):
        G.seg_box(p["metal"], fr(a, -0.22, 0.25, zb + i * 0.3), fr(a, 0.22, 0.25, zb + i * 0.3), 0.03, 0.03)
    for zz in (zb + 0.8, zb + 2.2):
        G.seg_box(p["metal"], fr(a, 0, 0.0, zz), fr(a, 0, 0.25, zz), 0.04, 0.04)

# ---------------------------------------------------------------- ön kapı yanı fener (asılı, ışıklı, sallanır)
t, o = axes(DOOR_A)
hook = KN.lantern_hook(G, p, fr(DOOR_A, -0.95, 0.0, Z0 + 2.4), o, arm=0.45)
KN.hang_lantern(ctx.root, "lantern", hook, p, r=0.18, h=0.42, red=True, seed=3)

KN.finish(ctx, anim=True, closeups=[((1.0, 0.5, 2.6), 10.0, 30, 12)])
