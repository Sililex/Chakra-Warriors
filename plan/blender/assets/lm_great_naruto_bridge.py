"""Büyük Naruto Köprüsü modülleri (lm_gnb_span / lm_gnb_tower / lm_gnb_abutment) — 01_HARITA §5: Dalga adası -> anakara
1,5 km taş-ahşap köprü. Modüller X boyunca uç uca dizilir: 1 abutment + n x span (50 m) + araya tower (20 m) + ters abutment.
Kaynak: refs/landmarks/great_naruto_bridge/Great_Naruto_Bridge.png (kuşbakışı: denizin üstünde alçak, dümdüz, açık renkli geniş
tabliye; altında SIK ve düzenli küçük ayaklar (taş kemer dizisi); kıyı ucunda turuncu çatılı kapı yapısı, kıyı kumsal + orman).
Mantık: ayaklar deniz dibine (-8) oturur, akıntı yönünde (±Y) sivri mahmuzlu; ayak dibinde dalga köpüğü; 10 m'de bir ayak, arası
basık taş kemer; taş gövdenin üstünde ahşap kalas yol + taş bordür + ahşap korkuluk. Kule modülü: genişletilmiş büyük ayak
üstünde yolun üstünü kemerleyen iki katlı ahşap kapı kulesi (turuncu kiremit). Abutment: son yarım kemer kıyı mesnet bloğuna
oturur; blokta kapı yapısı + iki bekçi odası; yol 1:8 rampa ile kıyıya (z 3) iner; blok dibi iri taş dolgu (dalgakıran).
Ölçü: tabliye yüzü z=10,3 (deniz 0), yol 12,6 m + iki yanda 0,7 bordür. Döşeme: span x -25..25 (ayaklar -20,-10,0,10,20);
tower x -10..10 (büyük ayak -5..5); abutment x 0..78 (x=0 son span'ın +25 ucuna bağlanır). Çarpışma: gövde, ayak, yol, korkuluk (-col).
  blender -b --python lm_great_naruto_bridge.py -- [span tower abutment]
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy, bmesh
from mathutils import Vector, Matrix, noise
import asset_kit as K
import _cliff_kit as C
import _water_kit as W
import _nature as N
import _lm_kit as L

V = Vector
ZD = 10.0            # taş gövde üstü
ZR = ZD + 0.3        # yol yüzü (kalas)
HW = 6.3             # yol yarı genişliği
HB = 7.0             # gövde yarı genişliği
BED = -8.0
PH = 1.5             # ayak yarı kalınlığı
SPRING = 5.0
ARISE = 3.0


def mats():
    return dict(
        stone=K.mat_tex("M_lm_gnb_stone", "M_stone", tint=(1.0, 0.98, 0.92)),
        stone_dk=K.mat_tex("M_lm_gnb_stone_wet", "M_stone", tint=(0.56, 0.62, 0.60)),
        plank=K.mat_tex("M_lm_gnb_plank", "M_wood_light", tint=(0.98, 0.90, 0.76)),
        wood=K.mat_tex("M_lm_gnb_wood", "M_wood", tint=(0.74, 0.50, 0.36)),
        roof=K.mat_tex("M_lm_gnb_roof", "M_roof_tile", tint=(1.0, 0.56, 0.30)),
        plaster=K.mat_tex("M_lm_gnb_plaster", "M_plaster", tint=(0.98, 0.96, 0.90)),
        sand=K.mat_tex("M_lm_gnb_sand", "ground_sand", tint=(0.98, 0.92, 0.78)),
    )


def intrados(x, piers):
    """piers: [(xc, hw)] sıralı. Ayak içinde -> deniz dibi; iki ayak arası -> basık kemer (doğuş SPRING, yükselme ARISE)."""
    for xc, h in piers:
        if abs(x - xc) <= h + 1e-6:
            return BED
    for (a, ha), (b, hb) in zip(piers[:-1], piers[1:]):
        l, r = a + ha, b - hb
        if l < x < r:
            c, hw = (l + r) / 2, (r - l) / 2
            u = (x - c) / hw
            return SPRING + ARISE * math.sqrt(max(0.0, 1 - u * u))
    return BED


def body(root, P, x0, x1, piers, name="body"):
    xs = [x0 + (x1 - x0) * i / int((x1 - x0) * 2) for i in range(int((x1 - x0) * 2) + 1)]
    for xc, h in piers:
        for e in (xc - h, xc + h):
            for d in (-0.01, 0.01):
                if x0 < e + d < x1:
                    xs.append(e + d)
    xs = sorted(set(round(x, 3) for x in xs))
    bm = bmesh.new()
    L.arch_solid(bm, xs, lambda x: intrados(x, piers), lambda x: ZD, -HB + 0.4, HB - 0.4)
    L.obj(root, name, bm, [P["stone"]], None, tile=4.0, suffix="-col")
    # kemer alnı (voussoir bandı) + ayak mahmuzları + ıslak ayak dibi
    bm = bmesh.new()
    xa = [x for x in xs if intrados(x, piers) > BED]
    runs, cur = [], []
    for x in xs:
        if intrados(x, piers) > BED:
            cur.append(x)
        elif cur:
            runs.append(cur); cur = []
    if cur:
        runs.append(cur)
    for run in runs:
        for sy in (-1, 1):
            L.arch_solid(bm, run, lambda x: intrados(x, piers) - 0.02, lambda x: intrados(x, piers) + 0.9, sy * (HB - 0.45), sy * (HB - 0.25))
    # bordür kornişi (gövde üst kenarında taşan bant)
    for sy in (-1, 1):
        L.arch_solid(bm, [x0, x1], lambda x: ZD - 0.6, lambda x: ZD - 0.1, sy * (HB - 0.45), sy * (HB + 0.15))
    L.obj(root, name + "_trim", bm, [P["stone"]], None, tile=2.4)
    bm = bmesh.new(); bw = bmesh.new()
    for xc, h in piers:
        if not (x0 - 0.1 <= xc - h and xc + h <= x1 + 0.1):
            continue
        for sy in (-1, 1):
            # mahmuz: sivri uçlu prizma (akıntıyı yarar), tepesi şapka taşıyla kapanır
            pts = [(xc - h, sy * (HB - 0.5)), (xc + h, sy * (HB - 0.5)), (xc, sy * (HB + 2.2))]
            if sy < 0:
                pts = pts[::-1]
            vs0 = [V((x, y, BED)) for x, y in pts]
            vs1 = [V((x, y, SPRING - 0.4)) for x, y in pts]
            L.loft(bm, [vs0, vs1])
            top = [V((x, y, SPRING + 1.0)) for x, y in [((xc - h * 0.4), sy * (HB - 0.5)), ((xc + h * 0.4), sy * (HB - 0.5)), (xc, sy * (HB + 0.4))]]
            if sy < 0:
                top = [top[2], top[1], top[0]]
            L.loft(bm, [vs1, top])
        L.box_bm(bw, (xc, 0, BED / 2 + 0.75), (2 * h + 0.12, 2 * HB - 0.7, -BED + 1.5))      # ıslak dip (dalga çizgisi)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    L.obj(root, name + "_cutwater", bm, [P["stone"]], None, tile=3.0, suffix="-col")
    L.obj(root, name + "_wet", bw, [P["stone_dk"]], None, tile=3.0)


def road(root, P, x0, x1, zfn=lambda x: ZR, name="road", rail=True, gaps=()):
    """ahşap kalas yol + taş bordür + ahşap korkuluk (dikme her 2,5 m, iki tutamak)."""
    rnd = random.Random(int(x0 * 7 + x1))
    bm = bmesh.new()
    n = int((x1 - x0) / 0.5)
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        a = math.atan((zfn(x + 0.1) - zfn(x - 0.1)) / 0.2)
        L.box_bm(bm, (x, 0, zfn(x) - 0.12 + rnd.uniform(-0.01, 0.01)), ((x1 - x0) / n - 0.05, 2 * HW, 0.24), rot=(0, -a, 0))
    L.obj(root, name + "_planks", bm, [P["plank"]], None, tile=2.0, suffix="-col")
    xs = [x0 + (x1 - x0) * i / max(2, int(x1 - x0)) for i in range(max(2, int(x1 - x0)) + 1)]
    bm = bmesh.new()
    for sy in (-1, 1):
        L.arch_solid(bm, xs, lambda x: zfn(x) - 0.4, lambda x: zfn(x) + 0.45, sy * HW, sy * (HB - 0.2))
    L.obj(root, name + "_curb", bm, [P["stone"]], None, tile=2.4, suffix="-col")
    if not rail:
        return
    bm = bmesh.new()
    for sy in (-1, 1):
        y = sy * (HB - 0.55)
        x = x0 + 1.25
        while x < x1:
            if not any(g0 < x < g1 for g0, g1 in gaps):
                L.box_bm(bm, (x, y, zfn(x) + 0.45 + 0.55), (0.2, 0.2, 1.1))
            x += 2.5
        segs = [(x0, x1)]
        for g0, g1 in gaps:
            segs = [s for a, b in segs for s in ((a, min(b, g0)), (max(a, g1), b)) if s[1] - s[0] > 0.3]
        for a, b in segs:
            pts = [V((a + (b - a) * t / 8, y, 0)) for t in range(9)]
            for dz, w, h in ((1.55, 0.18, 0.12), (1.05, 0.1, 0.1)):
                for p, q in zip(pts[:-1], pts[1:]):
                    L.seg_box(bm, (p.x, y, zfn(p.x) + dz), (q.x, y, zfn(q.x) + dz), w, h)
    L.obj(root, name + "_rail", bm, [P["wood"]], None, tile=2.0, suffix="-col")


def hip_roof(bm, cx, cy, z, lx, ly, h, over=1.2, flare=0.5):
    """kalça çatı: saçak (dışa taşan, uçları hafif kalkık) -> mahya. lx > ly."""
    rings = []
    for t, k in ((0.0, 1.0), (0.12, 0.93), (0.45, 0.62), (1.0, 0.05)):
        ex, ey = (lx / 2 + over) * k, (ly / 2 + over) * k
        zz = z + h * t + (flare if t == 0.0 else 0.0)
        r = [V((cx - ex, cy - ey, zz)), V((cx + ex, cy - ey, zz)), V((cx + ex, cy + ey, zz)), V((cx - ex, cy + ey, zz))]
        if t == 1.0:
            ridge = max(0.0, (lx - ly) / 2)
            r = [V((cx - ridge, cy - 0.15, zz)), V((cx + ridge, cy - 0.15, zz)), V((cx + ridge, cy + 0.15, zz)), V((cx - ridge, cy + 0.15, zz))]
        rings.append(r)
    under = [V((p.x, p.y, p.z - 0.35)) for p in rings[0]]
    L.loft(bm, [under] + rings)


def gate_house(root, P, cx, lx, ly, z0, posts_y, name, two_story=False):
    """yolun üstünü kemerleyen kapı yapısı: 4-6 kalın ahşap dikme, üstte kiriş + beyaz sıvalı kat (çerçeveli), turuncu çatı."""
    bw = bmesh.new(); bp = bmesh.new(); br = bmesh.new()
    hx = lx / 2
    H1 = 6.2
    for x in (cx - hx + 0.4, cx + hx - 0.4):
        for y in posts_y:
            L.box_bm(bw, (x, y, z0 + H1 / 2), (0.7, 0.7, H1))
            L.box_bm(bw, (x, y, z0 + 0.25), (1.1, 1.1, 0.5))
    for x in (cx - hx + 0.4, cx + hx - 0.4):
        L.box_bm(bw, (x, 0, z0 + H1 - 0.3), (0.6, ly + 0.6, 0.6))              # kiriş
    for y in posts_y:
        L.box_bm(bw, (cx, y, z0 + H1 - 0.3), (lx, 0.6, 0.6))
    zt = z0 + H1
    if two_story:
        L.box_bm(bp, (cx, 0, zt + 2.0), (lx - 0.6, ly - 0.6, 4.0))
        for x in [cx - hx + 0.3 + i * (lx - 0.6) / 4 for i in range(5)]:
            for sy in (-1, 1):
                L.box_bm(bw, (x, sy * (ly / 2 - 0.25), zt + 2.0), (0.3, 0.12, 4.0))
        for sy in (-1, 1):
            L.box_bm(bw, (cx, sy * (ly / 2 - 0.25), zt + 0.15), (lx - 0.4, 0.16, 0.3))
            L.box_bm(bw, (cx, sy * (ly / 2 - 0.25), zt + 3.9), (lx - 0.4, 0.16, 0.3))
        hip_roof(br, cx, 0, zt + 4.0, lx - 0.2, ly - 0.2, 0.9, over=1.6, flare=0.45)      # alt saçak
        L.box_bm(bp, (cx, 0, zt + 6.6), (lx * 0.62, ly * 0.62, 3.0))
        hip_roof(br, cx, 0, zt + 8.0, lx * 0.62, ly * 0.62, 3.0, over=1.4, flare=0.5)
    else:
        L.box_bm(bp, (cx, 0, zt + 1.2), (lx - 0.6, ly - 0.6, 2.4))
        hip_roof(br, cx, 0, zt + 2.4, lx, ly, 3.0, over=1.5, flare=0.5)
    L.obj(root, name + "_frame", bw, [P["wood"]], None, tile=2.0, suffix="-col")
    L.obj(root, name + "_wall", bp, [P["plaster"]], None, tile=3.0, suffix="-col")
    L.obj(root, name + "_roof", br, [P["roof"]], None, tile=2.0, suffix="-col")


def guard_room(root, P, cx, cy, z0, name):
    bw = bmesh.new(); bp = bmesh.new(); br = bmesh.new()
    L.box_bm(bp, (cx, cy, z0 + 1.5), (4.4, 3.4, 3.0))
    for dx in (-2.2, 2.2):
        for dy in (-1.7, 1.7):
            L.box_bm(bw, (cx + dx, cy + dy, z0 + 1.6), (0.3, 0.3, 3.2))
    hip_roof(br, cx, cy, z0 + 3.0, 4.6, 3.6, 1.6, over=0.8, flare=0.25)
    L.obj(root, name + "_frame", bw, [P["wood"]], None, tile=2.0, suffix="-col")
    L.obj(root, name + "_wall", bp, [P["plaster"]], None, tile=3.0, suffix="-col")
    L.obj(root, name + "_roof", br, [P["roof"]], None, tile=2.0, suffix="-col")


def foam(root, M, piers, x0, x1):
    for i, (xc, h) in enumerate(piers):
        if x0 - 0.1 <= xc - h and xc + h <= x1 + 0.1:
            for sy in (-1, 1):
                W.foam_ring(root, M, "pier_foam%d_%d" % (i, sy), (xc, sy * (HB + 1.6), 0), h + 1.4, 1.6, 0.0, 0.5, n_ang=20, seed=i * 3 + sy)


def preview_sea(x0, x1, y0=-60, y1=60):
    """görüntü için deniz yüzü (asset koleksiyonunda değil -> glb'ye girmez)."""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((x0, y0, 0.02), (x1, y0, 0.02), (x1, y1, 0.02), (x0, y1, 0.02))]
    bm.faces.new(vs)
    me = bpy.data.meshes.new("_scale_sea"); bm.to_mesh(me); bm.free()
    me.materials.append(K.mat("_sea", (0.30, 0.56, 0.70), rough=0.3))
    o = bpy.data.objects.new("_scale_sea", me)
    bpy.context.scene.collection.objects.link(o)


def build(var):
    name = {"span": "lm_gnb_span", "tower": "lm_gnb_tower", "abutment": "lm_gnb_abutment"}[var]
    K.reset()
    root = K.root(name)
    M = W.Mats()
    P = mats()
    if var == "span":
        piers = [(x, PH) for x in (-30, -20, -10, 0, 10, 20, 30)]
        body(root, P, -25, 25, piers)
        road(root, P, -25, 25)
        foam(root, M, piers, -25, 25)
        preview_sea(-60, 60)
        views = ((0, 8), (40, 18), (90, 30))
        closeups = (("pier", (0, -HB, 4.0), (14.0, -22.0, 2.0), 32), ("deck", (0, 0, ZR + 1), (-14.0, -10.0, 3.5), 30))
    elif var == "tower":
        piers = [(-15, PH), (0, 5.0), (15, PH)]
        body(root, P, -10, 10, piers)
        # büyük ayak üstü yan platformlar (kule dikmeleri yolun dışında oturur)
        bm = bmesh.new()
        for sy in (-1, 1):
            L.box_bm(bm, (0, sy * (HB + 2.6), (BED + ZD) / 2), (10.0, 5.2, ZD - BED))
            pts = [(-5, sy * (HB + 5.2)), (5, sy * (HB + 5.2)), (0, sy * (HB + 8.0))]
            if sy < 0:
                pts = pts[::-1]
            L.loft(bm, [[V((x, y, BED)) for x, y in pts], [V((x, y, ZD - 1.5)) for x, y in pts]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        L.obj(root, "tower_base", bm, [P["stone"]], None, tile=4.0, suffix="-col")
        road(root, P, -10, 10, gaps=((-5.2, 5.2),))
        gate_house(root, P, 0.0, 9.0, 2 * HB + 4.0, ZR + 0.45, (-(HB + 1.3), HB + 1.3), "tower", two_story=True)
        for i, sy in enumerate((-1, 1)):
            W.foam_ring(root, M, "tower_foam%d" % i, (0, sy * (HB + 7.0), 0), 6.5, 2.0, 0.0, 0.6, n_ang=24, seed=4 + i)
        preview_sea(-50, 50)
        views = ((0, 8), (40, 18), (90, 30))
        closeups = (("gate", (0, 0, 15.0), (16.0, -28.0, 2.0), 32),)
    else:
        piers = [(-5, PH), (100.0, 96.5)]           # ikinci: kıyı mesnet bloğu (ön yüzü x=3,5)
        body(root, P, 0, 3.6, piers)
        ZRAMP0, XB, XR = ZR, 22.0, 78.0
        zr = lambda x: ZR if x <= XB else ZR - (ZR - 3.0) * C.ss(XB, XR, x)
        # mesnet bloğu (denizden yol kotuna) + rampa gövdesi
        bm = bmesh.new()
        L.arch_solid(bm, [3.5, XB], lambda x: BED, lambda x: ZD, -HB - 5.0, HB + 5.0)
        xs = [XB + (XR - XB) * i / 28 for i in range(29)]
        L.arch_solid(bm, xs, lambda x: -2.0, lambda x: zr(x) - 0.3, -HB + 0.2, HB - 0.2)
        L.obj(root, "abut_block", bm, [P["stone"]], None, tile=4.0, suffix="-col")
        bm = bmesh.new()
        L.box_bm(bm, (3.4, 0, (BED + 2.0) / 2), (0.3, 2 * HB + 10.2, -BED + 2.0))
        L.obj(root, "abut_wet", bm, [P["stone_dk"]], None, tile=3.0)
        road(root, P, 0, XB, gaps=((8.8, 19.2),))
        road(root, P, XB, XR, zfn=zr, name="ramp")
        # blok üstünde yan meydanlar + bekçi odaları + kapı yapısı (kaynak: kıyı ucunda turuncu çatılı kapı)
        bm = bmesh.new()
        for sy in (-1, 1):
            L.box_bm(bm, (12.8, sy * (HB + 2.5), ZD + 0.15), (18.6, 5.0, 0.3))
        L.obj(root, "abut_terrace", bm, [P["plank"]], None, tile=2.0, suffix="-col")
        gate_house(root, P, 14.0, 10.0, 2 * HB + 3.0, ZR + 0.45, (-(HB + 0.9), HB + 0.9), "gate")
        for sy in (-1, 1):
            guard_room(root, P, 7.0, sy * (HB + 2.6), ZD + 0.3, "guard%d" % (sy + 1))
        # iri taş dolgu (dalgakıran) blok dibinde + kumsal
        rnd = random.Random(11)
        for i in range(34):
            a = rnd.uniform(0, 1)
            if a < 0.5:
                x = rnd.uniform(1.0, 4.0); y = rnd.uniform(-HB - 5, HB + 5)
            else:
                x = rnd.uniform(3.5, 24); y = rnd.choice((-1, 1)) * (HB + 5.0 + rnd.uniform(0.5, 3.5))
            sz = rnd.uniform(1.8, 3.6)
            N.rock_obj(root, "riprap%d" % i, (sz * 1.3, sz, sz * 0.8), 600 + i, (x, y, rnd.uniform(-1.2, 0.4)), rnd.uniform(0, 6.28),
                       M.boulder, M.moss, tile=sz * 1.5, sink=0.3, moss_dot=0.85)
        bm = bmesh.new()
        sx0, sx1, sy0, sy1, st = 4.0, 92.0, -40.0, 40.0, 4.0
        nx, ny = int((sx1 - sx0) / st), int((sy1 - sy0) / st)
        Gs = [[bm.verts.new((sx0 + i * st, sy0 + j * st, -2.5 + 5.5 * C.ss(14.0, 46.0, sx0 + i * st) + 0.3 * noise.noise(V((i * 0.4, j * 0.4, 1.0)))))
               for i in range(nx + 1)] for j in range(ny + 1)]
        for j in range(ny):
            for i in range(nx):
                bm.faces.new((Gs[j][i], Gs[j][i + 1], Gs[j + 1][i + 1], Gs[j + 1][i]))
        L.obj(root, "shore", bm, [P["sand"]], None, tile=6.0, suffix="-col")
        W.foam_ring(root, M, "shore_foam", (3.0, 0, 0), 2.5, HB + 6.0, 0.0, 0.6, n_ang=28, seed=2)
        preview_sea(-40, 95)
        views = ((0, 8), (40, 20), (90, 32))
        closeups = (("gate", (14, 0, 14.0), (-26.0, -30.0, 4.0), 32), ("ramp", (50, 0, 6.0), (10.0, -40.0, 10.0), 30))
    L.finish(root, name, M, views=views, ground=BED - 0.5, closeups=closeups)


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for v in (args or ["span", "tower", "abutment"]):
    build(v)
