"""Konoha küçük yapı / sokak propları (02_KONOHA §4.1, §4.8, §5):
memorial_stone   : 3. Antrenman Alanı anma taşı. Kaynak refs/konoha_kat/Konoha_s_Memorial_Stone.png: koyu gri uzatılmış
                   altıgen dikili taş, iki yanında alçak eğimli kanat blokları, kırmızı-kahve tuğla döşeme + ışınsal derzler.
                   Ön yüzde kazınmış isim sıraları = boyalı doku (okunur isim yok, rastgele çizgi kümeleri).
training_stumps  : üç kütük (refs/konoha/Third_Training_Ground.png + konoha_training_ground): gömülü, halat sargılı,
                   darbe izli, dipte çiğnenmiş toprak.
utility_pole     : ahşap elektrik direği (refs/konoha/_sheet.jpg sol üst ve Uchiha_Clan_massacre.png: sokak boyu ahşap
                   direk, üstte travers + izolatörler, gövdede basamak civataları); trafo kovası + sokak lambası kolu.
power_cable_span : iki direk arası 20 m açıklık: 3 enerji teli + 1 telefon teli, sarkık; rüzgârda hafif salınır.
                   Yerleşim: kök = A direğinin dibi (direkle aynı konum ve yön), B direği +X yönünde 20 m'de.
Kullanım: blender -b --python konoha_props_new.py -- memorial_stone|training_stumps|utility_pole|power_cable_span
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _konoha_new_kit as KN
import asset_kit as K
import konoha_shop_parts as P
import _prop_anim as A
import bpy, bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V = argv[0] if argv else "memorial_stone"
NAME = "konoha_" + V
ctx = KN.Ctx(NAME, "dark")
G, p, m = ctx.G, ctx.p, ctx.m
up = Vector((0, 0, 1))

# direk / tel ölçüleri (utility_pole ve power_cable_span ortak)
SPAN = 20.0
WIRE_Z = 7.72
WIRE_Y = (-0.85, 0.0, 0.85)
TEL_Z, TEL_Y = 6.05, -0.32


def names_texture(path, w=512, h=1024, seed=7):
    """Koyu cilalı taş + kazınmış isim sıraları (açık gri, okunmaz çizgi kümeleri). numpy ile, PNG olarak."""
    import numpy as np
    rnd = np.random.default_rng(seed)
    base = np.array([0.20, 0.22, 0.25])
    img = np.ones((h, w, 4), dtype=np.float32)
    noise = rnd.normal(0, 0.012, (h, w))
    for c in range(3):
        img[:, :, c] = base[c] + noise
    # isim bloğu: v 0.40..0.88 (yukarıdan aşağı satırlar), 4 sütun
    r = random.Random(seed)
    rows = 15
    for i in range(rows):
        v = 0.86 - i * 0.031
        y = int((1 - v) * h)
        for col in range(4):
            x0 = int(w * (0.12 + col * 0.20))
            n = r.randint(3, 5)
            cx = x0
            for k in range(n):
                cw = int(w * 0.03)
                # karakter benzeri 3-5 kısa çizgi
                for s in range(r.randint(3, 5)):
                    if r.random() < 0.5:
                        yy = y + r.randint(-6, 6); xa = cx + r.randint(0, cw // 3); xb = xa + r.randint(cw // 2, cw)
                        img[yy:yy + 2, xa:xb, :3] = 0.62
                    else:
                        xx = cx + r.randint(0, cw); ya = y - 7 + r.randint(0, 4); yb = ya + r.randint(6, 12)
                        img[ya:yb, xx:xx + 2, :3] = 0.62
                cx += cw + 3
    img = np.flipud(img)
    im = bpy.data.images.new("names", w, h, alpha=True)
    im.pixels = img.ravel()
    im.filepath_raw = path
    im.file_format = 'PNG'
    im.save()


# ======================================================================== anma taşı
if V == "memorial_stone":
    tex_path = os.path.join(K.TEX_DIR, "konoha_memorial_names.png")
    os.makedirs(K.TEX_DIR, exist_ok=True)
    names_texture(tex_path)
    m_names = K.mat_tex("M_memorial_names", "konoha_memorial_names", rough=0.35, normal=False)
    m_stone = K.mat("M_stone_memorial", (0.27, 0.29, 0.33), rough=0.4)
    m_brick = K.mat("M_paving_brick", (0.58, 0.36, 0.32))
    m_brick_d = K.mat("M_paving_brick_dark", (0.42, 0.26, 0.24))
    # tuğla döşeme (yarım ay önde) + ışınsal derzler
    R0 = 4.2
    pave = [(0, 0.6)] + [(R0 * math.cos(a), 0.6 + R0 * 0.85 * math.sin(a)) for a in [math.pi + i * math.pi / 16 for i in range(17)]]
    pave = [(R0 * math.cos(math.pi + i * math.pi / 16), 0.6 + R0 * 0.85 * math.sin(math.pi + i * math.pi / 16)) for i in range(17)] + [(R0, 1.8), (-R0, 1.8)]
    G.prism(m_brick, pave, -0.1, 0.08, col=True)
    for i in range(1, 16):
        a = math.pi + i * math.pi / 16
        G.seg_box(m_brick_d, (0.9 * math.cos(a), 0.6 + 0.9 * math.sin(a) * 0.85, 0.085), (R0 * 0.97 * math.cos(a), 0.6 + R0 * 0.97 * 0.85 * math.sin(a), 0.085), 0.04, 0.012)
    for rr in (1.8, 3.0):
        for i in range(16):
            a0 = math.pi + i * math.pi / 16; a1 = a0 + math.pi / 16
            G.seg_box(m_brick_d, (rr * math.cos(a0), 0.6 + rr * 0.85 * math.sin(a0), 0.085), (rr * math.cos(a1), 0.6 + rr * 0.85 * math.sin(a1), 0.085), 0.04, 0.012)
    # dikili taş: uzatılmış altıgen levha (ön yüz ayrı, UV'li isim dokusu)
    hexp = [(-0.7, 0.08), (0.7, 0.08), (1.25, 1.3), (1.05, 2.9), (-1.05, 2.9), (-1.25, 1.3)]
    th = 0.45; YC = 0.6
    G.yprism(m_stone, [(x, z) for x, z in hexp], YC - th / 2 + 0.01, YC + th / 2, col=True)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new((x, YC - th / 2, z)) for x, z in hexp]
    f = bm.faces.new(vs)
    for lp in f.loops:
        x, _, z = lp.vert.co
        lp[uv].uv = ((x + 1.25) / 2.5, (z - 0.08) / 2.82)
    bmesh.ops.recalc_face_normals(bm, faces=[f])
    if f.normal.y > 0:
        f.normal_flip()
    K.mesh_obj(ctx.root, "names_face", bm, m_names)
    # kaide basamağı
    G.box(m_stone, (0, YC, 0.05), (2.0, th + 0.4, 0.1), col=True)
    # iki yanda eğimli kanat blokları
    for s in (-1, 1):
        base = Vector((s * 1.0, YC, 0))
        pts = []
        for (du, dz, dv) in ((0.0, 0.08, -0.9), (0.0, 0.08, 0.9), (2.1, 0.08, -1.1), (2.1, 0.08, 1.1), (0.0, 0.75, -0.6), (0.0, 0.75, 0.6), (1.7, 0.45, -0.8), (1.7, 0.45, 0.8)):
            pts.append(base + Vector((s * du, dv, dz)))
        G.hull(m_stone, pts, col=True)
    # köşe taş babaları + tütsü kabı
    for (x, y) in ((-3.4, 1.6), (3.4, 1.6)):
        G.cyl(p["stone"], (x, y, 0.28), 0.25, 0.4, segs=10, col=True)
    G.cyl(p["stone_dk"], (0, YC - 0.55, 0.16), 0.14, 0.16, segs=10, r2=0.17)
    G.cyl(K.mat("M_ash_incense", (0.70, 0.68, 0.64)), (0, YC - 0.55, 0.245), 0.13, 0.01, segs=10)
    for k in range(3):
        G.seg_box(K.mat("M_incense_stick_paint", (0.35, 0.45, 0.30)), (-0.04 + k * 0.04, YC - 0.55, 0.25), (-0.05 + k * 0.05, YC - 0.56, 0.45), 0.008, 0.008)
    KN.finish(ctx, anim=False, closeups=[((0, YC, 1.4), 5.0, 0, 6)])

# ======================================================================== antrenman kütükleri
elif V == "training_stumps":
    m_log = K.mat("M_wood_log", (0.55, 0.40, 0.26))
    m_top = K.mat("M_wood_endgrain", (0.80, 0.66, 0.46))
    m_bark = K.mat("M_bark", (0.36, 0.26, 0.18))
    m_rope = K.mat("M_rope", (0.78, 0.70, 0.52))
    m_dirt = K.mat("M_ground_dirt_packed", (0.62, 0.48, 0.34))
    rnd = random.Random(5)
    for i, x in enumerate((-2.6, 0.0, 2.6)):
        y = 0.0
        hh = 1.55 + (0.08 if i == 1 else -0.05 * i)
        pad = [(x + 0.95 * math.cos(2 * math.pi * k / 12) * (1 + 0.12 * rnd.random()), y + 0.8 * math.sin(2 * math.pi * k / 12) * (1 + 0.12 * rnd.random())) for k in range(12)]
        G.prism(m_dirt, pad, -0.05, 0.03)
        G.cyl(m_log, (x, y, (hh - 0.7) / 2), 0.36, hh + 0.7, segs=14, col=True)
        G.cyl(m_top, (x, y, hh + 0.015), 0.33, 0.04, segs=14, smooth=False)
        for k in range(5):   # kabuk şeritleri
            a = 2 * math.pi * k / 5 + i
            G.obox(m_bark, (x + 0.36 * math.cos(a), y + 0.36 * math.sin(a), 0.6 + 0.2 * (k % 2)), up, (-math.sin(a), math.cos(a), 0), (1.1, 0.12, 0.05))
        for z in (0.85, 1.12):   # halat sargısı
            G.lathe(m_rope, x, y, [(0.34, z - 0.045), (0.42, z - 0.045), (0.42, z + 0.045), (0.34, z + 0.045)], segs=14)
        G.tube(m_rope, [(x + 0.4, y - 0.05, 1.0), (x + 0.5, y - 0.12, 0.85), (x + 0.48, y - 0.1, 0.62)], 0.025, segs=5)
        for k in range(3):   # darbe izleri (kesik ağız)
            a = -math.pi / 2 + (k - 1) * 0.35
            G.obox(m_top, (x + 0.35 * math.cos(a), y + 0.35 * math.sin(a), 0.5 + k * 0.17), (-math.sin(a), math.cos(a), 0), up, (0.22, 0.035, 0.04))
        G.obox(m_top, (x, y - 0.36, 1.35), (1, 0, 0), up, (0.25, 0.3, 0.03))
    KN.finish(ctx, anim=False)

# ======================================================================== elektrik direği
elif V == "utility_pole":
    m_pole = K.mat("M_wood_pole", (0.42, 0.31, 0.22), rough=0.9)
    m_ins = K.mat("M_porcelain", (0.92, 0.92, 0.90), rough=0.25)
    m_trafo = K.mat("M_metal_trafo", (0.55, 0.58, 0.56), rough=0.5, metal=0.4)
    m_bulb = K.mat("M_lamp_bulb_glow", (1.0, 0.95, 0.8), emit=(1.0, 0.86, 0.6))
    m_wire = K.mat("M_cable_black", (0.06, 0.06, 0.06), rough=0.5)
    m_soil = K.mat("M_soil", (0.30, 0.24, 0.18), rough=1.0)
    G.lathe(m_pole, 0, 0, [(0.0, -1.5), (0.17, -1.5), (0.16, 0.0), (0.12, 8.0), (0.0, 8.06)], segs=12, col=True)
    G.lathe(m_soil, 0, 0, [(0.17, -0.05), (0.6, -0.05), (0.45, 0.06), (0.2, 0.12), (0.17, 0.12)], segs=12)
    # traversler (Y boyunca; hat +X)
    for z, L in ((WIRE_Z - 0.25, 2.2), (TEL_Z - 0.06, 0.9)):
        G.box(p["wood_dk"], (0.16, 0, z), (0.12, L, 0.12))
        if L > 1:
            for s in (-1, 1):   # çapraz destek (V)
                G.seg_box(p["metal"], (0.16, 0.0, z - 0.6), (0.16, s * 0.65, z - 0.04), 0.04, 0.02)
        G.box(p["metal"], (0.1, 0, z), (0.06, 0.3, 0.22))
    # pin izolatörler (üst traverste 3 adet) — tel oturma noktası = WIRE_Z
    for y in WIRE_Y:
        x = 0.16
        G.cyl(p["metal"], (x, y, WIRE_Z - 0.17), 0.014, 0.1, segs=6)
        A.lathe(ctx.root, "ins%d" % int(y * 10), [(0.035, 0.0), (0.08, 0.03), (0.055, 0.06), (0.07, 0.09), (0.045, 0.12), (0.04, 0.16), (0.0, 0.16)], m_ins, segs=10, center=(x, y, WIRE_Z - 0.16))
    # telefon teli makarası
    A.lathe(ctx.root, "telSpool", [(0.045, -0.05), (0.032, -0.02), (0.032, 0.02), (0.045, 0.05)], m_ins, segs=10, center=(0.16, TEL_Y, TEL_Z))
    G.seg_box(p["metal"], (0.1, TEL_Y, TEL_Z - 0.06), (0.16, TEL_Y, TEL_Z - 0.06), 0.03, 0.03)
    # trafo kovası (+Y yanda) + sigorta + iniş telleri
    TZ = 5.2
    G.box(p["metal"], (0.0, 0.22, TZ + 0.2), (0.08, 0.12, 0.9))
    G.cyl(m_trafo, (0.0, 0.52, TZ), 0.28, 0.75, segs=12, col=True)
    G.cyl(m_trafo, (0.0, 0.52, TZ + 0.4), 0.3, 0.06, segs=12)
    G.cyl(m_trafo, (0.0, 0.52, TZ - 0.4), 0.26, 0.05, segs=12)
    for k, yy in enumerate((0.42, 0.62)):
        A.lathe(ctx.root, "bush%d" % k, [(0.04, 0.0), (0.05, 0.05), (0.03, 0.1), (0.045, 0.14), (0.0, 0.16)], m_ins, segs=8, center=(0.0, yy, TZ + 0.42))
    A.tube(ctx.root, "lead0", [Vector((0.0, 0.42, TZ + 0.58)), Vector((0.08, 0.2, TZ + 1.4)), Vector((0.16, 0.0, WIRE_Z - 0.02))], 0.008, m_wire)
    A.tube(ctx.root, "lead1", [Vector((0.0, 0.62, TZ + 0.58)), Vector((0.1, 0.75, TZ + 1.4)), Vector((0.16, 0.85, WIRE_Z - 0.02))], 0.008, m_wire)
    A.tube(ctx.root, "drop", [Vector((-0.05, 0.55, TZ - 0.42)), Vector((-0.14, 0.2, TZ - 1.0)), Vector((-0.14, 0.15, 0.3)), Vector((-0.14, 0.15, -0.2))], 0.012, m_wire)
    # sokak lambası (−Y kolu): eğik boru kol + emaye şapka + ampul (ışıklı)
    LZ = 4.6
    G.tube(p["metal"], [(0.0, -0.13, LZ - 0.3), (0.0, -0.6, LZ + 0.1), (0.0, -1.2, LZ + 0.2)], 0.03, segs=6)
    G.seg_box(p["metal"], (0.0, -0.13, LZ - 0.7), (0.0, -0.5, LZ + 0.05), 0.03, 0.03)
    G.box(p["metal"], (0.0, -0.13, LZ - 0.5), (0.1, 0.06, 0.6))
    G.cyl(K.mat("M_lamp_shade_enamel", (0.30, 0.42, 0.38), rough=0.4, metal=0.2), (0.0, -1.2, LZ + 0.08), 0.26, 0.16, segs=12, r2=0.06)
    G.sphere(m_bulb, (0.0, -1.2, LZ - 0.04), 0.07, segs=8, rings=5)
    # basamak civataları + numara levhası + duvar ilanı
    for k in range(9):
        z = 2.4 + k * 0.45
        s = 1 if k % 2 else -1
        G.seg_box(p["metal"], (0.0, 0.0, z), (s * 0.3 * 0.7, s * 0.3 * 0.7, z), 0.025, 0.025)
    G.box(K.mat("M_sign_pole_number", (0.95, 0.80, 0.25)), (-0.13, 0, 1.8), (0.02, 0.14, 0.25))
    G.box(p["paper"], (-0.12, 0.05, 1.35), (0.02, 0.2, 0.3))
    KN.finish(ctx, anim=False, closeups=[((0.1, 0.0, 6.0), 4.5, 30, 10)])

# ======================================================================== tel açıklığı
else:
    m_wire = K.mat("M_cable_black", (0.06, 0.06, 0.06), rough=0.5)
    wires = [((0.16, y, WIRE_Z + 0.005), 0.55, 0.011) for y in WIRE_Y] + [((0.16, TEL_Y, TEL_Z), 0.7, 0.009)]
    for i, (a, sag, r) in enumerate(wires):
        a = Vector(a); b = a + Vector((SPAN, 0, 0))
        pts = []
        n = 28
        for k in range(n + 1):
            t = k / n
            q = a.lerp(b, t)
            q.z -= sag * 4 * t * (1 - t)
            pts.append(q - a)          # yerel (pivot a)
        o = A.tube(ctx.root, "wire%d" % i, pts, r, m_wire, segs=5)
        o.location = a
        # salınım: iki ucu birleştiren eksen (X) etrafında, uçlar sabit, orta yana savrulur
        P.swing(o, ax=0.10 + 0.02 * i, ay=0.0, az=0.0, phase=i * 0.8)
    # telin taşıdığı kuş dikeni yok; uç bağları (bağ teli sargısı) iki uçta
    for (a, sag, r) in wires:
        for x in (0.0, SPAN):
            G.cyl(m_wire, (a[0] + x + (0.12 if x == 0 else -0.12), a[1], a[2]), r * 2.2, 0.22, segs=6, axis='X')
    KN.finish(ctx, anim=True)
