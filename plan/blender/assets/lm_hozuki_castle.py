"""Hōzuki Kalesi (lm_hozuki_castle) — 01_HARITA §5 Çimen gölü (24.5,27.5): göl ortasında hapishane kalesi.
Kaynak: refs/landmarks/hozuki_castle/The_Shinobi_Prison_Hozuki_Castle.png (gölden bakış: ada = düz tepeli, dikey oluklu,
dimdik gri kayalık; çevresinde sudan çıkan koyu sivri kaya iğneleri; kayalık tepesinde kenarda çim şerit, üstünde eğimli
dev taş kaide (ishigaki) ve kaide kenarında sur; solda çok katlı pencereli yüksek hapishane kulesi + kademeli bloklar, ortada
5 katlı tenshu kale, sağda yuvarlak ince kule, alçak kubbeli salon, en sağda taş sivri), Hozukijo.png (yakın: koyu ahşap
tenshu, gri kiremit kalkık saçaklar, kalın taş sur duvarları, sur kapısına çıkan geniş merdiven), A_Test_of_Willpower.png
(yuvarlak kule: tuğla gövde, tepede balkon halkası + kubbe başlık).
Mantık: gölden tek giriş = doğu yüzündeki SU KAPISI (kayalığa oyulmuş kemerli tünel ağzı, demir parmaklık, önünde kazıklı
iskele); iskeleden güney yüzü boyunca kayaya yaslı taş merdiven kayalık tepesine (35 m), oradan ishigaki yüzü boyunca ikinci
merdiven surdaki kapıya (50 m). Çarpışma: kayalık, kaide, sur, binalar, merdivenler, iskele, iğneler (-col).
Yön: +Y kuzey. Orijin: ada ortası, göl yüzü z=0. Göl yüzü (dairesel, r 160) glb'de (akan doku), göl dibi dünyada.
  blender -b --python lm_hozuki_castle.py
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy, bmesh
from mathutils import Vector, Matrix, noise
import asset_kit as K
import _flora_kit as F
import _cliff_kit as C
import _water_kit as W
import _nature as N
import _lm_kit as L

V = Vector
NAME = "lm_hozuki_castle"
K.reset()
root = K.root(NAME)
M = W.Mats()
ZT = 35.0           # kayalık tepesi
ZP = 50.0           # kaide tepesi
A, B = 70.0, 50.0   # kayalık yarı boyları
NA = 160


def rrect(a, b, r, t):
    """yuvarlatılmış dikdörtgen kenarında açı parametresiyle nokta (süperelips)."""
    c, s = math.cos(t), math.sin(t)
    n = 6.0
    k = (abs(c) ** n + abs(s) ** n) ** (-1.0 / n)
    return a * k * c, b * k * s


# ------------------------------------------------------------------ ada kayalığı (dikey oluklu, düz tepe)
def flute(t, z):
    return (1.6 * noise.noise(V((math.cos(t) * 9, math.sin(t) * 9, 0.3))) + 0.9 * noise.noise(V((math.cos(t) * 31, math.sin(t) * 31, z * 0.03)))
            + 0.6 * math.sin(t * 57))
rings = []
for z, sc in ((-14.0, 1.10), (-2.0, 1.04), (4.0, 1.02), (12.0, 1.01), (20.0, 1.0), (28.0, 0.995), (33.5, 0.99), (35.0, 0.975)):
    r = []
    for k in range(NA):
        t = 2 * math.pi * k / NA
        x, y = rrect(A * sc, B * sc, 0, t)
        d = flute(t, z) * (0.4 if z >= 35 else 1.0)
        nx, ny = math.cos(t), math.sin(t)
        r.append(V((x + nx * d, y + ny * d, z)))
    rings.append(r)
bm = bmesh.new()
vs = L.loft(bm, rings, True, False)
top = vs[-1]
c = bm.verts.new((0, 0, ZT))
for k in range(NA):
    bm.faces.new([top[k], top[(k + 1) % NA], c])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
GREY = (0.70, 0.74, 0.80); GREY2 = (0.60, 0.64, 0.72); GRASS = (0.52, 0.66, 0.42)


def cliff_fn(cc, n):
    if n.z > 0.7:
        return (1, C.mul(GRASS, 1.0))
    t = noise.noise(V((cc.x * 0.12, cc.y * 0.12, cc.z * 0.02)))
    col = C.mixc(GREY, GREY2, 0.5 + 0.5 * t)
    k = C.shade(n, up=1.05, hi=1.0, mid=0.84, lo=0.70, down=0.6)
    k *= 0.7 + 0.3 * C.ss(-2.0, 10.0, cc.z)
    return (0, C.mul(col, k))
mc = F.tex_vc_mat("M_lm_hz_cliff", "flora_rock_streak", (1, 1, 1), normal=False)
mg = F.tex_vc_mat("M_lm_hz_grass", "ground_grass", (1, 1, 1), normal=False)
L.obj(root, "island_cliff", bm, [mc, mg], cliff_fn, tile=8.0, suffix="-col")

# ------------------------------------------------------------------ ishigaki kaide (içbükey eğimli taş duvar)
mst = K.mat_tex("M_lm_hz_ishigaki", "M_stone", tint=(0.66, 0.68, 0.72))
A0, B0, A1, B1 = 60.0, 40.0, 55.0, 35.0
rings = []
for t in (0.0, 0.25, 0.5, 0.75, 1.0):
    u = t ** 1.7                                   # altta yatık, üstte dik (ishigaki eğrisi)
    a, b = A0 + (A1 - A0) * u, B0 + (B1 - B0) * u
    rings.append([V((*rrect(a, b, 0, 2 * math.pi * k / 96), ZT - 1.0 + (ZP - ZT + 1.0) * t)) for k in range(96)])
bm = bmesh.new()
L.loft(bm, rings, True, True)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
L.obj(root, "ishigaki", bm, [mst], None, tile=3.0, suffix="-col")

# ------------------------------------------------------------------ sur (beyaz sıva + koyu kiremit kapak), güneyde kapı boşluğu
mpl = K.mat_tex("M_lm_hz_plaster", "M_plaster", tint=(0.86, 0.86, 0.84))
mroof = K.mat_tex("M_lm_hz_roof", "M_roof_tile_blue", tint=(0.52, 0.52, 0.50))
mdark = K.mat_tex("M_lm_hz_board", "M_wood", tint=(0.34, 0.34, 0.38))
GATE_X = (-7.0, 1.0)
bw = bmesh.new(); bc = bmesh.new()
NW = 96
for k in range(NW):
    t0, t1 = 2 * math.pi * k / NW, 2 * math.pi * (k + 1) / NW
    p0 = V((*rrect(A1 - 0.8, B1 - 0.8, 0, t0), ZP)); p1 = V((*rrect(A1 - 0.8, B1 - 0.8, 0, t1), ZP))
    mid = (p0 + p1) / 2
    if mid.y < 0 and GATE_X[0] < mid.x < GATE_X[1]:
        continue
    L.seg_box(bw, p0 + V((0, 0, 1.6)), p1 + V((0, 0, 1.6)), 1.2, 3.2)
    L.seg_box(bc, p0 + V((0, 0, 3.4)), p1 + V((0, 0, 3.4)), 2.0, 0.4)
L.obj(root, "parapet", bw, [mpl], None, tile=3.0, suffix="-col")
L.obj(root, "parapet_cap", bc, [mroof], None, tile=2.0)
# sur kapısı (yagura-mon): iki taş ayak + üstte kiriş katı + kalkık çatı
bm = bmesh.new(); br = bmesh.new(); bb = bmesh.new()
gx = (GATE_X[0] + GATE_X[1]) / 2
gy = -(B1 - 0.8)
for dx in (-5.2, 5.2):
    L.box_bm(bm, (gx + dx, gy, ZP + 2.5), (2.4, 3.0, 5.0))
L.box_bm(bb, (gx, gy, ZP + 6.2), (13.0, 3.6, 2.6))
L.hip_roof(br, gx, gy, ZP + 7.5, 13.0, 3.6, 2.2, over=1.4, flare=0.45)
L.obj(root, "gate_piers", bm, [mst], None, tile=3.0, suffix="-col")
L.obj(root, "gate_house", bb, [mdark], None, tile=2.0, suffix="-col")
L.obj(root, "gate_roof", br, [mroof], None, tile=2.0, suffix="-col")


# ------------------------------------------------------------------ binalar
def windows(bm, cx, cy, lx, ly, z0, z1, row_h, col_w, w=1.0, h=1.3, faces="NSEW"):
    """cephelerde küçük koyu pencere dizisi (kaynak: hapishane kulesinin ızgara pencereleri)."""
    nz = int((z1 - z0) / row_h)
    for f in faces:
        if f in "NS":
            n = int(lx / col_w); y = cy + (ly / 2 + 0.05) * (1 if f == "N" else -1)
            for i in range(n):
                for j in range(nz):
                    L.box_bm(bm, (cx - lx / 2 + (i + 0.5) * lx / n, y, z0 + (j + 0.5) * row_h), (w, 0.2, h))
        else:
            n = int(ly / col_w); x = cx + (lx / 2 + 0.05) * (1 if f == "E" else -1)
            for i in range(n):
                for j in range(nz):
                    L.box_bm(bm, (x, cy - ly / 2 + (i + 0.5) * ly / n, z0 + (j + 0.5) * row_h), (0.2, w, h))


mtw = K.mat_tex("M_lm_hz_prison", "M_plaster", tint=(0.92, 0.80, 0.76))
mwin = K.mat("M_lm_hz_window", (0.16, 0.16, 0.20), rough=0.6)
bp = bmesh.new(); bwn = bmesh.new(); brf = bmesh.new()
# hapishane kulesi (sol, en yüksek): 28x20, 75 m, üst kademe geri çekik
L.box_bm(bp, (-20, 6, ZP + 25.0), (28.0, 20.0, 50.0))
L.box_bm(bp, (-20, 6, ZP + 62.0), (24.0, 17.0, 24.0))
L.box_bm(bp, (-20, 6, ZP + 74.6), (25.0, 18.0, 1.2))
L.hip_roof(brf, -20, 6, ZP + 75.0, 22.0, 15.0, 3.0, over=0.6, flare=0.0)
windows(bwn, -20, 6, 28.0, 20.0, ZP + 6.0, ZP + 49.0, 3.4, 3.4)
windows(bwn, -20, 6, 24.0, 17.0, ZP + 51.0, ZP + 73.0, 3.4, 3.4)
# kademeli hapishane blokları (kulenin önü / yanı), alçak kalça çatılı
for cx, cy, lx, ly, h in ((-22, -16, 40.0, 16.0, 16.0), (-40, 14, 16.0, 26.0, 26.0), (-4, 16, 14.0, 14.0, 34.0)):
    L.box_bm(bp, (cx, cy, ZP + h / 2), (lx, ly, h))
    L.hip_roof(brf, cx, cy, ZP + h, lx, ly, 3.0, over=0.8, flare=0.2)
    windows(bwn, cx, cy, lx, ly, ZP + 3.0, ZP + h - 1.5, 3.6, 4.2)
L.obj(root, "prison", bp, [mtw], None, tile=3.0, suffix="-col")
# tenshu (ortada, 5 kat): taş taban + koyu tahta katlar + gri kalkık saçaklar
bk = bmesh.new(); bks = bmesh.new()
L.box_bm(bks, (16, 0, ZP + 2.5), (25.0, 21.0, 5.0))
z = ZP + 5.0
for lx, ly, h in ((22.0, 18.0, 6.5), (19.0, 15.0, 6.0), (16.0, 12.5, 5.5), (12.5, 9.5, 5.0), (9.5, 7.5, 5.0)):
    L.box_bm(bk, (16, 0, z + h / 2), (lx, ly, h))
    for f in ("N", "S"):
        y = (ly / 2 + 0.06) * (1 if f == "N" else -1)
        for i in range(int(lx / 2.6)):
            L.box_bm(bwn, (16 - lx / 2 + (i + 0.5) * lx / int(lx / 2.6), y, z + h * 0.5), (0.9, 0.16, 1.4))
    last = lx < 10
    L.hip_roof(brf, 16, 0, z + h - 0.4, lx, ly, 4.0 if last else 2.4, over=2.0, flare=0.7)
    z += h
L.obj(root, "keep_base", bks, [mst], None, tile=3.0, suffix="-col")
L.obj(root, "keep", bk, [mdark], None, tile=2.0, suffix="-col")
# yuvarlak kule (sağ önde): tuğla gövde hafif daralan, balkon halkası + kubbe
bt = bmesh.new()
TX, TY, TH = 38.0, -16.0, 44.0
L.loft(bt, [L.ring((TX, TY, ZP + z_), r, r, 20) for z_, r in ((0.0, 5.2), (TH * 0.5, 4.6), (TH, 4.0))])
L.loft(bt, [L.ring((TX, TY, ZP + TH + dz), r, r, 20) for dz, r in ((0.0, 4.0), (0.4, 5.4), (1.8, 5.4), (2.2, 4.4))])
L.loft(bt, [L.ring((TX, TY, ZP + TH + 2.2 + dz), r, r, 20) for dz, r in ((0.0, 3.8), (2.4, 3.8))])
L.loft(bt, [L.ring((TX, TY, ZP + TH + 4.6 + 3.6 * math.sin(a)), 3.9 * math.cos(a) + 0.05, 3.9 * math.cos(a) + 0.05, 20)
            for a in (0.0, 0.4, 0.8, 1.15, 1.45)])
L.obj(root, "round_tower", bt, [K.mat_tex("M_lm_hz_brick", "M_stone", tint=(0.62, 0.64, 0.74))], None, tile=2.0, suffix="-col")
# kubbeli salon (sağ arka) + taş sivri (en sağ)
bh = bmesh.new(); bd = bmesh.new()
L.box_bm(bh, (38, 16, ZP + 4.5), (20.0, 14.0, 9.0))
windows(bwn, 38, 16, 20.0, 14.0, ZP + 2.0, ZP + 8.0, 6.0, 3.0, w=1.4, h=2.6, faces="S")
L.loft(bd, [L.ring((38, 16, ZP + 9.0 + 5.5 * math.sin(a)), 9.0 * math.cos(a) + 0.05, 6.4 * math.cos(a) + 0.05, 24)
            for a in (0.0, 0.35, 0.7, 1.05, 1.35, 1.52)])
L.obj(root, "hall", bh, [mpl], None, tile=3.0, suffix="-col")
L.obj(root, "hall_dome", bd, [K.mat_tex("M_lm_hz_dome", "M_roof_tile", tint=(0.78, 0.80, 0.56))], None, tile=2.0, suffix="-col")
bs = bmesh.new()
L.loft(bs, [L.ring((50, 24, ZP + z_), r, r, 6, a0=0.3) for z_, r in ((0.0, 3.2), (3.0, 3.2), (3.4, 2.6), (24.0, 0.05))])
L.obj(root, "spire", bs, [mst], None, tile=3.0, suffix="-col")
L.obj(root, "roofs", brf, [mroof], None, tile=2.0, suffix="-col")
L.obj(root, "windows", bwn, [mwin], None)

# ------------------------------------------------------------------ su kapısı (doğu yüzü), iskele, merdivenler
gyc = -22.0
xf = rrect(A, B, 0, math.atan2(gyc, A))[0]
bm = bmesh.new(); bdk = bmesh.new(); bir = bmesh.new()
# kayaya oyulmuş tünel ağzı: taş çerçeve (iki ayak + kemer bandı) + koyu iç boşluk
for dy in (-7.5, 7.5):
    L.box_bm(bm, (xf + 1.0, gyc + dy, 6.0), (4.0, 3.0, 14.0))
xs = [gyc - 9.0 + 18.0 * i / 24 for i in range(25)]
bmA = bmesh.new()
L.arch_solid(bmA, xs, lambda y: 0.0 if abs(y - gyc) > 6.0 else 10.0 + 3.0 * math.sqrt(max(0.0, 1 - ((y - gyc) / 6.0) ** 2)),
             lambda y: 16.0, xf - 1.0, xf + 3.0)
for v in bmA.verts:                     # arch_solid X boyunca kurar: burada Y boyunca gerekli -> x / y değiştir
    v.co.x, v.co.y = v.co.y, v.co.x
bmesh.ops.recalc_face_normals(bmA, faces=bmA.faces)
L.box_bm(bdk, (xf + 0.9, gyc, 6.0), (0.4, 12.2, 14.0))
for i in range(9):                      # demir parmaklık (portcullis): yarı inik
    L.box_bm(bir, (xf + 2.0, gyc - 5.2 + i * 1.3, 7.5), (0.25, 0.25, 11.0))
for zz in (3.0, 6.5, 10.0):
    L.box_bm(bir, (xf + 2.0, gyc, zz), (0.22, 11.0, 0.3))
L.obj(root, "watergate_frame", bm, [mst], None, tile=3.0, suffix="-col")
L.obj(root, "watergate_arch", bmA, [mst], None, tile=3.0, suffix="-col")
L.obj(root, "watergate_dark", bdk, [K.mat("M_lm_hz_void", (0.05, 0.05, 0.07), rough=1.0)], None)
L.obj(root, "watergate_bars", bir, [K.mat("M_lm_hz_iron", (0.22, 0.22, 0.25), rough=0.5, metal=0.6)], None, suffix="-col")
# iskele: doğu yüzü boyunca (su kapısı ağzının önü açık: kayık girer) + güneydoğu köşesini dönüp merdiven dibine
mwd = K.mat_tex("M_lm_hz_dock", "M_wood", tint=(0.62, 0.50, 0.42))
bm = bmesh.new()
DZ = 1.2
for (x0, x1, y0, y1) in ((A + 2.0, A + 12.0, -66.0, gyc - 8.5), (52.0, A + 12.0, -66.0, -B - 4.0)):
    L.box_bm(bm, ((x0 + x1) / 2, (y0 + y1) / 2, DZ), (x1 - x0, y1 - y0, 0.4))
    x = x0 + 1.0
    while x < x1:
        y = y0 + 1.0
        while y < y1:
            L.tube(bm, [(x, y, -4.0), (x, y, DZ)], 0.28, segs=6)
            y += 5.0
        x += 4.5
L.obj(root, "dock", bm, [mwd], None, tile=2.0, suffix="-col")
# kayalık merdiveni: güney yüzü boyunca, doğudan (iskele, z 1,2) batıya (tepe 35), altı taş dolgu (kayaya yaslı)
bm = bmesh.new(); bstp = bmesh.new()
SX0, SX1 = 58.0, -12.0
Y0S, Y1S = -B - 9.0, -B + 3.0
zs = lambda x: DZ + (ZT - DZ) * (SX0 - x) / (SX0 - SX1) if x >= SX1 else ZT
xs = [SX1 - 10.0 + (SX0 - SX1 + 10.0) * i / 40 for i in range(41)]
L.arch_solid(bm, xs, lambda x: -3.0, lambda x: zs(x) - 0.2, Y0S, Y1S)
n = int((SX0 - SX1) / 0.5)
for i in range(n):
    x = SX0 - (i + 0.5) * (SX0 - SX1) / n
    L.box_bm(bstp, (x, Y0S + 2.4, zs(x) - 0.1), (0.5, 4.8, 0.2))
L.obj(root, "cliff_stair", bm, [mst], None, tile=3.0, suffix="-col")
L.obj(root, "cliff_stair_steps", bstp, [K.mat_tex("M_lm_hz_step", "M_stone", tint=(0.80, 0.80, 0.82))], None, tile=1.0)
# ishigaki merdiveni: kayalık tepesinden (z 35) kaide yüzü boyunca batıya sur kapısına (z 50)
bm = bmesh.new(); bstp = bmesh.new()
IX0, IX1 = 36.0, GATE_X[1] + 0.5
yb0, yb1 = -B0 - 6.0, -B1 - 0.2
zi = lambda x: ZT + (ZP - ZT) * (IX0 - x) / (IX0 - IX1) if x >= IX1 else ZP
xs = [GATE_X[0] - 0.5 + (IX0 - GATE_X[0] + 0.5) * i / 30 for i in range(31)]
L.arch_solid(bm, xs, lambda x: ZT - 2.0, lambda x: zi(x) - 0.2, yb0, yb1)
n = int((IX0 - IX1) / 0.5)
for i in range(n):
    x = IX0 - (i + 0.5) * (IX0 - IX1) / n
    L.box_bm(bstp, (x, yb0 + 2.0, zi(x) - 0.1), (0.5, 4.0, 0.2))
L.obj(root, "keep_stair", bm, [mst], None, tile=3.0, suffix="-col")
L.obj(root, "keep_stair_steps", bstp, [K.mat_tex("M_lm_hz_step2", "M_stone", tint=(0.80, 0.80, 0.82))], None, tile=1.0)

# ------------------------------------------------------------------ göl yüzü + koyu kaya iğneleri
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
R0, R1 = 160.0, 0.0
outer = [bm.verts.new((R0 * math.cos(2 * math.pi * k / 64), R0 * math.sin(2 * math.pi * k / 64), 0.0)) for k in range(64)]
inner = [bm.verts.new((*[q * 0.97 for q in rrect(A, B, 0, 2 * math.pi * k / 64)], 0.0)) for k in range(64)]
for k in range(64):
    f = bm.faces.new((inner[k], inner[(k + 1) % 64], outer[(k + 1) % 64], outer[k]))
    for l in f.loops:
        l[uvl].uv = (l.vert.co.x / 40.0, l.vert.co.y / 40.0)
me = bpy.data.meshes.new("lake"); bm.to_mesh(me); bm.free()
me.materials.append(M.pool())
K._link(bpy.data.objects.new("lake", me), root)
mdk = F.tex_vc_mat("M_lm_hz_spike", "flora_rock_streak", (1, 1, 1), normal=False)
sfn = L.stone_fn((0.56, 0.58, 0.68), None, up=1.1, hi=1.0, mid=0.78, lo=0.58, down=0.5)
rnd = random.Random(21)
k = 0
for i in range(60):
    a = rnd.uniform(0, 2 * math.pi)
    rr = rnd.uniform(1.18, 1.9)
    x, y = rrect(A * rr, B * rr, 0, a)
    if A + 1 < x < A + 14 and -68 < y < 2 or (y < -B and 50 < x < A + 14):      # iskele / su kapısı önü boş
        continue
    h = rnd.uniform(12.0, 42.0) * (0.6 if rr < 1.35 else 1.0)
    L.obj(root, "spike%d" % k, C.spire_bm(rnd.uniform(3.0, 7.0), h, 700 + i, segs=5, rings=6, chips=5, bury=6.0,
                                           apex_off=(rnd.uniform(-4, 4), rnd.uniform(-4, 4))),
          [mdk], sfn, tile=5.0, rot_z=rnd.uniform(0, 6.28), loc=(x, y, -2.0), suffix="-col")
    k += 1
    if k >= 30:
        break
W.foam_ring(root, M, "gate_foam", (A + 1.0, gyc, 0), 4.0, 9.0, 0.0, 1.0, n_ang=24, seed=5)

L.finish(root, NAME, M, views=((-10, 6), (40, 22), (15, 55)), ground=-14.0,
         closeups=(("keep", (0, 0, 75.0), (-30.0, -150.0, -10.0), 35),
                   ("watergate", (A, -30, 8.0), (45.0, -40.0, 6.0), 35)))
