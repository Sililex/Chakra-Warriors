"""Ölüm Ormanı (44. Antrenman Alanı, chūnin sınavı 2. aşama) seti.
Kaynak: refs/forest_death/fod_0.png (Narutopedia "Forest tower": üst üste daralan kırmızı silindir katlar, her katın
üstünde açık renk tahta kaplamalı eteklik çatı, katları saran kırmızı halatlar, duvara yapışık küçük kutu odalar,
balkon + kırmızı fener, tepede beyaz kubbe), fod_1.png (harita: 44 kapılı çit çemberi, ortada kule, nehir),
refs/cw04/flora/Forest_of_Death__* (kalın yosunlu dev kökler, koyu orman).
Varyantlar (blender -b --python konoha_forest.py -- <v>):
  giant_a | giant_b | giant_c   -> flora_giant_forest_<x>.glb  (40-60 m, bkz. _flora_giant)
  exam_tower                    -> konoha_exam_tower.glb
  gate <n>                      -> konoha_df_gate_numbered_<n>.glb (çit kapısı, büyük numara levhası)
  floor_set                     -> flora_forest_floor_set.glb (eğrelti, devrik kütük, dev mantar, kök kemeri)
Orijin zemin z=0, ön -Y. Asılı / esnek parçalar '<ad>_loop'."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import asset_kit as K
import big_kit as BK
import konoha_shop_parts as P
import _konoha_new_kit as KN
import _konoha_land_kit as L
import _flora_cards as FC
import _flora_giant as FG
import _nature as N

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V = argv[0] if argv else "giant_a"
UP = Vector((0, 0, 1))
FC.DENS = 1.0


# ====================================================================== dev ağaçlar
def giant(v):
    spec = {"a": dict(seed=901, H=52.0, D=6.0, lean=0.04, n_limb=5, n_crown=5, n_roots=5, n_fins=6),
            "b": dict(seed=917, H=44.0, D=4.6, lean=0.09, n_limb=4, n_crown=4, n_roots=5, n_fins=5),
            "c": dict(seed=933, H=55.0, D=7.0, lean=0.03, n_limb=6, n_crown=5, n_roots=6, n_fins=7)}[v]
    name = "flora_giant_forest_" + v
    ctx = KN.Ctx(name, "dark")
    FG.giant(ctx.root, name, **spec, dens=1.08)
    H = spec["H"]
    L.finish(ctx, anim=True, views=((20, 6), (110, 6), (0, 70)),
             closeups=[((0, 0, 2.5), 26.0, 30, 18), ((0, 0, H * 0.45), 30.0, -60, 12), ((0, 0, H * 0.4), 16.0, 140, 30)])


# ====================================================================== sınav kulesi (merkez kule)
def banner(ctx, name, top, w, h, mat, glyph, gmat, phase):
    """Asılı kumaş afiş (üst çubuktan sarkar, alt kenar salınır) + yazı."""
    pv = BK.pivot(ctx.root, name, top)
    g = BK.Geo(pv)
    g.cyl(ctx.p["wood_dk"], (0, 0, 0), 0.08, w + 0.6, segs=6, axis='X')
    g.box(mat, (0, -0.02, -h / 2), (w, 0.04, h))
    g.flush()
    KN.text(pv, name + "_g", glyph, (0, -0.05, -h * 0.45), w * 0.7, gmat, face='-Y', depth=0.03)
    P.swing(pv, ax=0.03, ay=0.01, phase=phase)


def exam_tower():
    name = "konoha_exam_tower"
    ctx = KN.Ctx(name, "orange")
    G, p, m = ctx.G, ctx.p, ctx.m
    rnd = random.Random(44)
    red = K.mat("M_tower_red_plaster", (0.60, 0.20, 0.16))
    red_d = K.mat("M_tower_red_dark", (0.44, 0.14, 0.12))
    pk_a = K.mat("M_tower_plank_pale", (0.88, 0.82, 0.62))
    pk_b = K.mat("M_tower_plank_grey", (0.74, 0.73, 0.68))
    rope = K.mat("M_tower_rope_red", (0.74, 0.16, 0.12))
    white = K.mat("M_tower_dome_white", (0.92, 0.92, 0.90))
    stone = p["stone_dk"]
    glass = m["dark"]; frame = p["wood_dk"]
    R0 = 40.0
    tiers = [(R0, 19.0), (36.5, 14.0), (33.0, 13.0), (29.0, 13.0), (25.0, 12.0), (21.0, 11.0)]
    ZB = 3.0                                    # taş temel üstü
    # ---- taş temel (kademeli, ön ortada merdiven) + yosun
    G.lathe(stone, 0, 0, [(0, -0.5), (R0 + 4.5, -0.5), (R0 + 4.5, 1.4), (R0 + 3.0, 1.6), (R0 + 3.0, ZB), (0, ZB)], segs=72, col=True)
    for k in range(72):                         # temel taş sıraları (derz)
        a = 2 * math.pi * k / 72
        if abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < 0.2:
            continue
        for zz in (0.6, 2.2):
            rr = R0 + (4.52 if zz < 1.4 else 3.02)
            G.obox(p["stone"], Vector((math.cos(a) * rr, math.sin(a) * rr, zz)), Vector((-math.sin(a), math.cos(a), 0)),
                   Vector((math.cos(a), math.sin(a), 0)), (0.06, 0.04, 0.6))
    # ön merdiven (kesintisiz dolu basamaklar) -> kapı sahanlığı
    n_st = 16
    for i in range(n_st):
        z = ZB * (i + 1) / n_st
        y0 = -(R0 + 4.5 + 4.0) + i * 0.3
        G.box(p["stone"], (0, y0 + (-(R0 + 1.0) - y0) / 2, z / 2), (14.0, -(R0 + 1.0) - y0, z), col=True)
    # ---- katlar (kırmızı silindir) + eteklik çatı + halatlar + pencereler + kutu odalar
    z = ZB
    shells = []
    for ti, (r, h) in enumerate(tiers):
        G.lathe(red, 0, 0, [(0, 0), (r, 0), (r, h), (0, h)], segs=64, col=True, cz=z)
        G.ring_band(red_d, 0, 0, r + 0.08, z + 0.0, z + 0.6, depth=0.3, segs=64)
        shells.append((r, z, h))
        # pencere sırası
        nw = max(6, int(r / 3.2))
        for k in range(nw):
            a = 2 * math.pi * (k + 0.5 * (ti % 2)) / nw
            if ti == 0 and abs(a - 1.5 * math.pi) < 0.35:
                continue
            G.curved_window(glass, frame, 0, 0, r, a, z + h * 0.58, 1.6, 1.4, sill=False)
        # halatlar: üstte yatay kuşak + kat boyunca eğik dolanan halat (kaynakta katları saran kırmızı ip)
        pts = [Vector((math.cos(2 * math.pi * i / 40) * (r + 0.35), math.sin(2 * math.pi * i / 40) * (r + 0.35), z + h - 1.2))
               for i in range(41)]
        G.tube(rope, pts, [0.32] * len(pts), segs=5)
        ph = rnd.uniform(0, 2 * math.pi)
        pts = []
        for i in range(41):
            a = ph + 2 * math.pi * i / 40
            pts.append(Vector((math.cos(a) * (r + 0.35), math.sin(a) * (r + 0.35),
                               z + 1.5 + (h - 3.5) * (0.5 + 0.5 * math.sin(a * 1 + ph)) + 0.4 * math.sin(a * 6))))
        G.tube(rope, pts, [0.26] * len(pts), segs=5)
        # eteklik çatı: alt katın üstünden dışa iner, alternatif açık / gri tahta dilimleri (üstünde koşulur: çarpışma)
        if ti < len(tiers) - 1:
            rn = tiers[ti + 1][0]
            zt = z + h
            nsec = 48
            for k in range(nsec):
                a0 = 2 * math.pi * k / nsec; a1 = 2 * math.pi * (k + 1) / nsec
                G.lathe(pk_a if k % 2 else pk_b, 0, 0, [(r + 2.6, zt - 1.6), (rn - 0.2, zt + 0.9), (rn - 0.2, zt + 1.3), (r + 2.6, zt - 1.2)],
                        segs=1, a0=a0, a1=a1, col=True)
        # kutu odalar (duvara yapışık, eteklik üstüne oturur)
        if ti > 0:
            pr = tiers[ti - 1][0]
            for k in range(3 if ti < 4 else 2):
                a = rnd.uniform(0, 2 * math.pi)
                if ti == 1 and abs(a - 1.5 * math.pi) < 0.4:
                    a += 0.9
                out = Vector((math.cos(a), math.sin(a), 0)); tg = Vector((-out.y, out.x, 0))
                bw, bd, bh = rnd.uniform(5.0, 7.5), 4.0, rnd.uniform(4.0, 5.5)
                c = out * (r + bd / 2 - 0.6) + UP * (z + 0.9 + bh / 2)
                G.obox(red, c, tg, out, (bw, bd, bh), col=True)
                for wx in (-bw * 0.25, bw * 0.25):
                    G.obox(glass, c + out * (bd / 2 + 0.02) + tg * wx + UP * 0.4, tg, out, (1.1, 0.06, 1.0))
                    G.obox(frame, c + out * (bd / 2 + 0.05) + tg * wx + UP * -0.18, tg, out, (1.3, 0.1, 0.1))
                # tek eğimli tahta çatı (duvardan dışa iner)
                t0 = c + UP * (bh / 2 + 0.9) - out * (bd / 2 + 0.2); t1 = c + UP * (bh / 2 + 0.1) + out * (bd / 2 + 0.7)
                pts = []
                for sx in (-1, 1):
                    for q in (t0, t1):
                        pts += [q + tg * sx * (bw / 2 + 0.5), q + tg * sx * (bw / 2 + 0.5) + UP * 0.3]
                G.hull(pk_a if k % 2 else pk_b, pts, col=True)
        z += h
    # ---- tepe: düz eteklik + gözetleme odası + beyaz kubbeler
    r_top = tiers[-1][0]
    G.lathe(pk_b, 0, 0, [(r_top + 2.5, z - 1.8), (14.5, z + 1.0), (14.5, z + 1.3), (r_top + 2.5, z - 1.5)], segs=48, col=True)
    G.lathe(red, 0, 0, [(0, 0), (14.0, 0), (14.0, 5.0), (0, 5.0)], segs=48, col=True, cz=z + 1.0)
    G.lathe(pk_a, 0, 0, [(15.5, z + 5.6), (6.4, z + 7.6), (6.4, z + 7.9), (15.5, z + 5.9)], segs=48, col=True)
    G.lathe(red, 0, 0, [(0, 0), (6.0, 0), (6.0, 5.0), (0, 5.0)], segs=40, col=True, cz=z + 6.8)
    z += 5.8
    for k in range(6):
        G.curved_window(glass, frame, 0, 0, 6.0, k * math.pi / 3 + 0.3, z + 3.6, 1.2, 1.0, sill=False)
    G.lathe(pk_a, 0, 0, [(7.2, z + 5.8), (0.1, z + 7.6), (0.1, z + 7.8), (7.2, z + 6.1)], segs=40, col=True)
    G.sphere(white, (1.8, 1.0, z + 7.4), 3.2, segs=20, rings=10, scale=(1, 1, 0.85), col=True)
    G.sphere(white, (-3.5, -2.2, z + 6.6), 1.6, segs=14, rings=7, scale=(1, 1, 0.9), col=True)
    G.cyl(p["metal"], (-3.5, -2.2, z + 9.0), 0.06, 2.2, segs=6)
    # ---- balkon + kırmızı kâğıt fener (4. kat, sağda; kaynaktaki gibi)
    r3, z3, h3 = shells[3]
    a = -0.35
    out = Vector((math.cos(a), math.sin(a), 0)); tg = Vector((-out.y, out.x, 0))
    bc = out * (r3 + 2.2) + UP * (z3 + h3 * 0.55)
    G.obox(pk_b, bc, tg, out, (6.0, 4.6, 0.35), col=True)
    for sx in (-1, 1):
        G.obox(frame, bc + tg * sx * 2.9 + UP * 0.6, out, tg, (4.4, 0.1, 1.0))
    G.obox(frame, bc + out * 2.2 + UP * 0.6, tg, out, (6.0, 0.1, 1.0))
    for i in range(7):
        G.obox(frame, bc + out * 2.2 + tg * (-2.8 + i * 0.93) + UP * 0.55, tg, out, (0.08, 0.08, 1.0))
    G.seg_box(frame, bc + out * 2.2 + tg * 2.9 + UP * 0.1, bc + out * 3.6 + tg * 2.9 + UP * -0.6, 0.15, 0.15)
    lt = bc + out * 3.6 + tg * 2.9 + UP * -0.6
    pv = BK.pivot(ctx.root, "lantern", lt)
    g = BK.Geo(pv)
    g.cyl(p["metal"], (0, 0, -0.4), 0.02, 0.8, segs=4)
    lan = K.mat("M_paper_lantern_red", (0.82, 0.14, 0.10))
    g.sphere(lan, (0, 0, -2.0), 0.9, segs=14, rings=8, scale=(1, 1, 1.45))
    for zz in (-0.75, -3.25):
        g.cyl(m["crest_line"], (0, 0, zz), 0.45, 0.18, segs=12)
    g.cyl(m["crest_line"], (0, 0, -3.55), 0.04, 0.5, segs=4)
    g.flush()
    P.swing(pv, ax=0.06, ay=0.04, phase=0.3)
    # ---- ana giriş (ön -Y): çıkıntılı giriş yapısı, çift kanatlı kapı, 中央塔 levhası, 人 arması, 天 / 地 afişleri
    yf = -R0
    G.box(red, (0, yf - 2.0, ZB + 7.0), (16.0, 6.0, 14.0), col=True)
    G.box(glass, (0, yf - 5.02, ZB + 3.5), (7.6, 0.06, 7.0))                      # kapı boşluğu (karanlık)
    for sx in (-1, 1):                                                             # kanatlar (aralık)
        G.box(frame, (sx * 1.9, yf - 5.1, ZB + 3.5), (3.6, 0.2, 6.8))
        for zz in (1.2, 3.5, 5.8):
            for xx in (0.6, 1.9, 3.2):
                G.box(p["metal"], (sx * xx, yf - 5.22, ZB + zz), (0.14, 0.06, 0.14))
    for sx in (-1, 1):
        G.box(red_d, (sx * 4.2, yf - 5.2, ZB + 4.0), (0.8, 0.6, 8.0), col=True)
    G.box(red_d, (0, yf - 5.2, ZB + 7.6), (9.2, 0.6, 0.8))
    G.roof(ctx.tile, ctx.rib, 0, yf - 2.0, ZB + 14.0, 16.0, 6.0, 2.4, ov=1.2, kind='hip', col=True)
    G.box(m["sign"], (0, yf - 5.6, ZB + 8.7), (4.6, 0.12, 1.2))
    G.box(frame, (0, yf - 5.55, ZB + 8.7), (4.9, 0.08, 1.45))
    KN.text(ctx.root, "plaque", "中央塔", (0, yf - 5.68, ZB + 8.7), 0.85, m["ink"], face='-Y', depth=0.04, spacing=1.1)
    # 人 arması: giriş üstünde, kule duvarında büyük beyaz daire içinde
    zc = ZB + 11.5
    G.cyl(m["crest_white"], (0, yf - 5.15, zc), 1.9, 0.3, segs=32, axis='Y', col=False)
    G.cyl(red_d, (0, yf - 5.1, zc), 2.1, 0.2, segs=32, axis='Y', col=False)
    KN.text(ctx.root, "crest_hito", "人", (0, yf - 5.32, zc - 0.15), 2.6, m["crest_red"], face='-Y', depth=0.1)
    banner(ctx, "banner_ten", Vector((-6.6, yf - 5.3, ZB + 8.2)), 1.6, 5.2, m["crest_white"], "天", m["ink"], 0.0)
    banner(ctx, "banner_chi", Vector((6.6, yf - 5.3, ZB + 8.2)), 1.6, 5.2, m["crest_white"], "地", m["ink"], 1.4)
    # [F] Merkez Kule etkileşim noktası (kapı önü sahanlığı)
    em = bpy.data.objects.new("interact_merkez_kule", None)
    em.empty_display_type = 'ARROWS'; em.empty_display_size = 1.0
    bpy.context.scene.collection.objects.link(em)
    em.parent = ctx.root; em.location = (0, yf - 6.4, ZB)
    print("INTERACT interact_merkez_kule blender=(0, %.2f, %.2f) godot=(0, %.2f, %.2f)" % (yf - 6.4, ZB, ZB, -(yf - 6.4)))
    # ---- yosun: temel üstünde yosun kartları, temelden sarkan yosun, alt katta tırmanan sarmaşık
    MG = FC._Group(Vector((0, 0, 0)))
    for k in range(200):
        a = rnd.uniform(0, 2 * math.pi)
        if abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < 0.22:
            continue
        rr = rnd.uniform(R0 + 0.4, R0 + 3.0)
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, ZB + 0.03))
        pn = (UP + FC._rv(rnd) * 0.2).normalized()
        up = Vector((-math.sin(a), math.cos(a), 0)); up = (up - pn * up.dot(pn)).normalized()
        wax = up.cross(pn).normalized()
        s = rnd.uniform(1.4, 2.6)
        MG.cards.append((c - up * s * 0.5, up, wax, s, tuple(cc * rnd.uniform(0.75, 1.0) for cc in (0.8, 0.9, 0.7)), 1))
    for k in range(60):                          # alt basamak üstü yosun (dış halka)
        a = rnd.uniform(0, 2 * math.pi)
        if abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < 0.2:
            continue
        rr = rnd.uniform(R0 + 3.2, R0 + 4.4)
        c = Vector((math.cos(a) * rr, math.sin(a) * rr, 1.43))
        up = Vector((-math.sin(a), math.cos(a), 0)); pn = (UP + FC._rv(rnd) * 0.2).normalized()
        up = (up - pn * up.dot(pn)).normalized(); wax = up.cross(pn).normalized()
        s = rnd.uniform(1.0, 1.8)
        MG.cards.append((c - up * s * 0.5, up, wax, s, (0.72, 0.84, 0.62), 1))
    FG._emit_flat(MG)
    MG.mb.build(ctx.root, "moss", [FC.bark_mat("bark_broadleaf", (1, 1, 1)), FC.leaf_mat("fc_moss")], smooth=True)
    hp = []; ip = []
    for k in range(16):
        a = rnd.uniform(0, 2 * math.pi)
        if abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < 0.3:
            continue
        o = Vector((math.cos(a), math.sin(a), 0))
        hp.append([o * (R0 + 4.58) + UP * (1.45 - 1.6 * i / 3) for i in range(4)] if k % 2 else
                  [o * (R0 + 3.08) + UP * (ZB - 1.4 * i / 3) for i in range(4)])
    for k in range(16):
        a = rnd.uniform(0, 2 * math.pi)
        if abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < 0.4:
            continue
        o = Vector((math.cos(a), math.sin(a), 0)); tg = Vector((-o.y, o.x, 0))
        top = rnd.uniform(7.0, 13.0)
        ip.append([o * (R0 + 0.25) + tg * math.sin(i * 0.9) * 0.6 + UP * (ZB + top - (top - 0.2) * i / 6) for i in range(7)])
    FG.hang(ctx.root, "moss_hang", Vector((0, 0, ZB)), hp, rnd, "fc_moss_hang", [(0.85, 0.92, 0.78), (0.74, 0.82, 0.66)],
            seg=1.6, width=1.6, stem_r=0.0, outward=Vector((0, -1, 0)), phase=0.4)
    ivy = FC._Group(Vector((0, 0, 0)))
    m_ivy = FC.leaf_mat("fc_vine")
    for path in ip:                              # duvara yaslanan sarmaşık: duvara paralel kartlar (dışa normal)
        for i in range(len(path) - 1):
            q = path[i]; d = (path[i + 1] - q)
            o = Vector((q.x, q.y, 0)).normalized()
            up = -d.normalized(); wax = up.cross(o).normalized()
            for k in range(2):
                s = rnd.uniform(1.8, 2.4)
                ivy.cards.append((q + o * (0.05 + 0.08 * k) + wax * rnd.uniform(-0.4, 0.4) - up * s * 0.05 + up * 0 , -up * -1, wax, s,
                                  tuple(cc * rnd.uniform(0.8, 1.0) for cc in (0.7, 0.85, 0.62)), 1))
    FG._emit_flat(ivy)
    ivy.mb.build(ctx.root, "ivy", [FC.bark_mat("bark_broadleaf", (1, 1, 1)), m_ivy], smooth=True)
    L.finish(ctx, anim=True, views=((22, 10), (-140, 14), (0, 70)),
             closeups=[((0, -R0 - 4, ZB + 6), 34.0, 0, 8), ((20, -30, 40), 60.0, 30, 12), ((0, -R0, 5), 18.0, 35, 15)])


# ---- konoha_death_forest_fence.py yardımcıları (kopya: o dosya içe aktarılınca kendini kurar)
H = 4.2
def post(x, r=0.065, h=H, base=True):
    G.cyl(steel, (x, 0, h / 2), r, h, segs=8, col=True)
    G.cyl(steel, (x, 0, h + 0.02), r + 0.015, 0.05, segs=8)
    if base:
        G.cyl(p["concrete"], (x, 0, 0.12), 0.22, 0.24, segs=8, col=True)
    for k in range(2):
        G.cyl(rust, (x, 0, rnd.uniform(0.4, h - 0.4)), r + 0.004, rnd.uniform(0.15, 0.4), segs=8, cap=False)


def mesh_panel(g, x0, x1, z0, z1, y=0.0, sp=0.3, w=0.016):
    """Baklava tel örgü: iki yönde çapraz teller (x - z = c ve x + z = c), panel kenarında kesilir."""
    for sgn in (1, -1):
        c0 = (x0 - z1) if sgn > 0 else (x0 + z0)
        c1 = (x1 - z0) if sgn > 0 else (x1 + z1)
        c = c0 + sp / 2
        while c < c1:
            pts = []
            # doğru: x = c + sgn*z  (sgn>0) / x = c - z (sgn<0)
            for z in (z0, z1):
                x = c + z if sgn > 0 else c - z
                pts.append((x, z))
            (xa, za), (xb, zb) = pts
            # dikdörtgene kırp
            def clip(xa, za, xb, zb):
                t0, t1 = 0.0, 1.0
                dx, dz = xb - xa, zb - za
                for pp, q in ((-dx, xa - x0), (dx, x1 - xa), (-dz, za - z0), (dz, z1 - za)):
                    if abs(pp) < 1e-9:
                        if q < 0:
                            return None
                        continue
                    t = q / pp
                    if pp < 0:
                        t0 = max(t0, t)
                    else:
                        t1 = min(t1, t)
                if t0 >= t1:
                    return None
                return (xa + dx * t0, za + dz * t0), (xa + dx * t1, za + dz * t1)
            r = clip(xa, za, xb, zb)
            if r:
                (ax, az), (bx, bz) = r
                if math.hypot(bx - ax, bz - az) > 0.05:
                    g.seg_box(wire, (ax, y + sgn * 0.004, az), (bx, y + sgn * 0.004, bz), w, w, up=(0, 1, 0))
            c += sp


def rails(x0, x1):
    for z in (H - 0.05, H * 0.5):
        G.cyl(steel, ((x0 + x1) / 2, 0, z), 0.035, x1 - x0, segs=6, axis='X')
    G.cyl(wire, ((x0 + x1) / 2, 0, 0.12), 0.012, x1 - x0, segs=4, axis='X')


def barbed(x0, x1, posts):
    """Direk başlarında +Y (orman) yönüne 45° kollar + 3 dikenli tel."""
    for x in posts:
        a = Vector((x, 0.0, H)); b = Vector((x, 0.42, H + 0.42))
        G.seg_box(steel, a, b, 0.05, 0.05, up=(1, 0, 0))
    for k in range(3):
        t = (k + 1) / 3
        y = 0.42 * t; z = H + 0.42 * t
        G.cyl(wire, ((x0 + x1) / 2, y, z), 0.008, x1 - x0, segs=4, axis='X')
        x = x0 + 0.1
        while x < x1:
            G.seg_box(wire, (x, y - 0.035, z - 0.035), (x + 0.02, y + 0.035, z + 0.035), 0.008, 0.008, up=(1, 0, 0))
            x += 0.45


def warn_sign(x, z):
    G.box(steel, (x, -0.08, z), (0.9, 0.03, 0.55))
    G.box(warn, (x, -0.1, z), (0.84, 0.02, 0.49))
    G.box(m["crest_line"], (x, -0.112, z + 0.2), (0.84, 0.01, 0.05))
    KN.text(ctx.root, "warn%d" % int(x * 10), "立入禁止", (x, -0.115, z - 0.04), 0.17, m["crest_line"], face='-Y', depth=0.01, spacing=1.1)
    for dx in (-0.36, 0.36):
        G.box(wire, (x + dx, -0.06, z + 0.2), (0.03, 0.08, 0.03))


def fence_col(x0, x1):
    KN.colonly_box(ctx.root, "fenceCol", ((x0 + x1) / 2, 0, (H + 0.5) / 2), (1, 0, 0), (x1 - x0, 0.1, H + 0.5))


def tag(name, pt, phase, long=0.5):
    pv = BK.pivot(ctx.root, name, pt)
    g = BK.Geo(pv)
    g.box(wire, (0, 0, -0.03), (0.01, 0.01, 0.06))
    g.box(paper, (0, 0, -0.06 - long / 2), (0.12, 0.005, long))
    g.cyl(sealred, (0, -0.005, -0.06 - long * 0.25), 0.04, 0.003, segs=10, axis='Y', cap=False)
    g.box(sealred, (0, -0.005, -0.06 - long * 0.62), (0.018, 0.003, long * 0.4))
    g.flush()
    P.swing(pv, ax=0.15, ay=0.06, phase=phase)



# ====================================================================== numaralı Ölüm Ormanı kapısı
def kanji_num(n):
    d = "〇一二三四五六七八九"
    t, o = divmod(n, 10)
    s = ""
    if t:
        s += ("" if t == 1 else d[t]) + "十"
    if o or not s:
        s += d[o]
    return "第" + s


def gate_numbered(num):
    """konoha_death_forest_fence.py 'gate' modülünün numara parametreli hali: aynı çit / kapı yapısı, büyük numara
    levhası (arap rakamı + 第N kanjisi), çit dibi otları kartlı (küre çalı yok)."""
    global ctx, G, p, m, wp, steel, wire, rust, paper, sealred, warn, rnd, H
    import _konoha_wall_kit as W
    name = "konoha_df_gate_numbered_%d" % num
    ctx = KN.Ctx(name, "orange")
    G, p, m = ctx.G, ctx.p, ctx.m
    wp = W.pal()
    steel = K.mat("M_metal_fence_galv", (0.52, 0.54, 0.55), rough=0.45, metal=0.6)
    wire = K.mat("M_wire_fence", (0.46, 0.48, 0.49), rough=0.5, metal=0.6)
    rust = K.mat("M_metal_rust", (0.50, 0.30, 0.18), rough=0.8)
    paper = K.mat("M_paper_ofuda", (0.93, 0.88, 0.72))
    sealred = K.mat("M_seal_red_ink", (0.75, 0.12, 0.10))
    warn = K.mat("M_sign_warning_paint", (0.92, 0.82, 0.30))
    H = 4.2
    rnd = random.Random(44 + num)
    GW = 4.0
    posts = [-5.0, -2.5]
    for x in posts + [2.5, 5.0]:
        post(x)
    rails(-5.0, -2.1); rails(2.1, 5.0)
    for a, b in ((-5.0, -2.5), (2.5, 5.0)):
        mesh_panel(G, a + 0.07, b - 0.07, 0.12, H - 0.06)
    for x0, x1 in ((-2.5, -2.1), (2.1, 2.5)):
        mesh_panel(G, x0 + 0.04, x1 - 0.04, 0.12, H - 0.06)
    for x in (-GW / 2 - 0.1, GW / 2 + 0.1):
        G.box(steel, (x, 0, (H + 1.3) / 2), (0.22, 0.22, H + 1.3), col=True)
        G.box(p["concrete"], (x, 0, 0.15), (0.5, 0.5, 0.3), col=True)
    G.box(steel, (0, 0, H + 0.55), (GW + 0.4, 0.14, 0.14))
    barbed(-5.0, -2.1, posts + [-2.1]); barbed(2.1, 5.0, [2.1, 2.5, 5.0])
    barbed(-GW / 2, GW / 2, [])
    for s_ in (-1, 1):
        xa, xb = (-GW / 2 + 0.05, -0.03) if s_ < 0 else (0.03, GW / 2 - 0.05)
        cx = (xa + xb) / 2
        for z in (0.12, H - 0.15):
            G.cyl(steel, (cx, 0, z), 0.04, xb - xa, segs=6, axis='X')
        for x in (xa, xb):
            G.cyl(steel, (x, 0, (H - 0.03) / 2 + 0.06), 0.04, H - 0.18, segs=6)
        G.seg_box(steel, (xa, 0, 0.15), (xb, 0, H - 0.18), 0.035, 0.035, up=(0, 1, 0))
        mesh_panel(G, xa + 0.04, xb - 0.04, 0.16, H - 0.19)
        hx = -GW / 2 + 0.02 if s_ < 0 else GW / 2 - 0.02
        for z in (0.6, H - 0.6):
            G.cyl(p["metal"], (hx, 0, z), 0.06, 0.18, segs=8)
        G.box(paper, (s_ * 0.55, -0.03, 2.3), (0.13, 0.005, 0.55), rot=(0, 0.15 * s_, 0))
        G.cyl(sealred, (s_ * 0.55, -0.034, 2.45), 0.04, 0.003, segs=10, axis='Y', cap=False)
    zc = 1.5
    for k in range(9):
        a = 2 * math.pi * k / 9
        G.cyl(p["metal"], (0.16 * math.cos(a), -0.05 + 0.04 * math.sin(a), zc + 0.1 * math.sin(a)), 0.022, 0.012, segs=6,
              axis='Y' if k % 2 else 'X', cap=False)
    G.box(K.mat("M_metal_brass_lock", (0.70, 0.58, 0.30), rough=0.35, metal=0.8), (0.0, -0.09, zc - 0.17), (0.12, 0.05, 0.14))
    for k, dx in enumerate((-0.12, 0.02, 0.15)):
        tag("chaintag%d" % k, (dx, -0.08, zc - 0.05), phase=k * 1.1, long=0.42 + 0.06 * k)
    # büyük numara levhası: iki direk arasında, kapı üstünde (iki yüzlü: orman tarafından da okunur)
    zp = H + 1.55
    G.box(steel, (0, 0, zp), (2.6, 0.08, 1.6), col=True)
    for yy, face in ((-0.05, '-Y'), (0.05, '+Y')):
        G.box(m["crest_white"], (0, yy, zp), (2.45, 0.02, 1.45))
        G.box(m["crest_red"], (0, yy, zp + 0.62), (2.45, 0.025, 0.16))
        sg = -1 if face == '-Y' else 1
        KN.text(ctx.root, "num%s" % face[0].replace('-', 'f').replace('+', 'b'), str(num), (0, yy + sg * 0.012, zp + 0.02), 0.85,
                m["crest_line"], face=face, depth=0.02)
        KN.text(ctx.root, "numk%s" % face[0].replace('-', 'f').replace('+', 'b'), kanji_num(num), (0, yy + sg * 0.012, zp - 0.52), 0.24,
                m["crest_line"], face=face, depth=0.012, spacing=1.15)
    warn_sign(-3.75, 1.9)
    warn_sign(3.75, 1.9)
    # çit dibi otlar (kartlı ot öbekleri; küre yok) + tele tırmanan sarmaşık
    for k, x in enumerate((-4.4, -3.3, 3.2, 4.5)):
        FC.flower_clump(ctx.root, "weeds%d" % k, (x, 0.35, 0.0), 0.55, 0.3, ["white"], 700 + k + num, h=0.6,
                        n_herb=16, n_fl=2, phase=k * 0.9)
    vp = []
    for x in (-4.2, -3.0, 3.4):
        hh = rnd.uniform(1.6, 2.8)
        vp.append([Vector((x + math.sin(i) * 0.15, 0.05, hh - hh * i / 5)) for i in range(6)])
    FG.hang(ctx.root, "ivy", Vector((0, 0.05, 1.5)), vp, rnd, "fc_vine", [(0.62, 0.78, 0.52), (0.52, 0.68, 0.44)], seg=0.9,
            width=0.55, stem_r=0.012, outward=Vector((0, 1, 0)), phase=0.6)
    fence_col(-5.0, 5.0)
    KN.finish(ctx, anim=True, closeups=[((0.0, 0.0, 3.2), 7.0, 12, 6)])

# ====================================================================== orman zemini seti
def floor_set():
    """Parçalar X boyunca dizili, her biri kendi adıyla (oyun ayrı ayrı yerleştirir; parça orijini = adının _o boşluğu):
    fern_a/b (dev eğrelti öbeği), log_a/b (devrik yosunlu kütük, üstünde yürünür), mushroom_a/b (dev mantar, şapkası
    basılır), root_arch_a/b (yerden çıkıp yere giren dev kök kemeri, altından geçilir / üstüne çıkılır)."""
    name = "flora_forest_floor_set"
    ctx = KN.Ctx(name, "dark")
    rnd = random.Random(4404)
    m_bark = FC.bark_mat("bark_broadleaf", (1.0, 1.0, 1.0))
    m_fern = FC.leaf_mat("fc_fern")
    m_moss = FC.leaf_mat("fc_moss")
    stem_m = K.mat("M_mushroom_stem", (0.80, 0.75, 0.62))
    gill_m = K.mat("M_mushroom_gill", (0.50, 0.40, 0.30))
    tris = {}

    def origin(nm, x):
        e = bpy.data.objects.new(nm + "_o", None)
        bpy.context.scene.collection.objects.link(e)
        e.parent = ctx.root; e.location = (x, 0, 0)

    def moss_on(tubes_pts, tubes_r, nm, per=1.0):
        MG = FC._Group(Vector((0, 0, 0)))
        for pts, rr in zip(tubes_pts, tubes_r):
            for i in range(1, len(pts) - 1):
                if rnd.random() > 0.8 * per:
                    continue
                d = (pts[i + 1] - pts[i - 1]).normalized()
                c = pts[i] + UP * rr[i] * 0.93
                pn = (UP + FC._rv(rnd) * 0.25).normalized()
                up = d - pn * d.dot(pn); up.normalize()
                wax = up.cross(pn).normalized()
                sz = rnd.uniform(1.0, 1.6) * max(0.6, rr[i] * 1.4)
                MG.cards.append((c - up * sz * 0.5 + wax * rnd.uniform(-0.2, 0.2) * rr[i], up, wax, sz,
                                 tuple(cc * rnd.uniform(0.8, 1.05) for cc in (0.85, 0.95, 0.75)), 1))
        FG._emit_flat(MG)
        MG.mb.build(ctx.root, nm + "_moss", [m_bark, m_moss], smooth=True)
        return MG.mb.tris()

    # ---- eğrelti öbekleri
    def fern(nm, x, n, L):
        origin(nm, x)
        c = Vector((x, 0, 0))
        g = FC._Group(c)
        for k in range(n):
            a = 2 * math.pi * k / n + rnd.uniform(-0.2, 0.2)
            hor = Vector((math.cos(a), math.sin(a), 0))
            tilt = rnd.uniform(0.55, 1.05) if k % 5 else rnd.uniform(0.15, 0.35)     # birkaç genç dik yaprak
            up = (UP * math.cos(tilt) + hor * math.sin(tilt)).normalized()
            pn = up.cross(Vector((-hor.y, hor.x, 0))).normalized()
            pn = (pn + FC._rv(rnd) * 0.15).normalized()
            wax = up.cross(pn).normalized()
            sz = L * rnd.uniform(0.8, 1.15)
            sh = rnd.uniform(0.75, 1.0)
            g.cards.append((c + hor * 0.08 - UP * 0.05, up, wax, sz, (sh * 0.9, sh, sh * 0.85), 1))
        FC._emit_cards(g, c + UP * L * 0.3, Vector((L, L, L * 0.6)), rnd)
        pv = BK.pivot(ctx.root, nm, c)
        g.mb.build(pv, nm + "_m", [m_bark, m_fern], smooth=True)
        P.swing(pv, ax=0.03, ay=0.025, phase=x * 0.3, harm=2)
        tris[nm] = g.mb.tris()

    fern("fern_a", -26.0, 16, 2.4)
    fern("fern_b", -21.0, 11, 1.7)

    # ---- devrik kütükler (üstü basık: yürünür)
    def log(nm, x, Lg, r):
        origin(nm, x)
        T = FG._Tubes()
        a = rnd.uniform(-0.2, 0.2)
        d = Vector((math.cos(a + 1.5708), math.sin(a + 1.5708), 0))
        ctl = [Vector((x, 0, r * 0.75)) + d * (-Lg / 2 + Lg * i / 5) + UP * (math.sin(i * 1.3) * 0.12) for i in range(6)]
        pts = FC._smooth(ctl, 2)
        rr = [r * (1.0 - 0.18 * i / (len(pts) - 1)) * rnd.uniform(0.95, 1.05) for i in range(len(pts))]
        T.tube(pts, rr, 14, flat=0.25, moss=1.0, rnd=rnd, cap=True)
        T.tube([pts[0], pts[0] - d * 0.2], [rr[0], rr[0] * 0.35], 14, flat=0.25, moss=0.4, rnd=rnd, cap=True)   # kırık dip ucu kapalı
        # kırık uç (çatlak dişler) + iki kırık dal kütüğü
        e = pts[-1]
        for k in range(7):
            aa = 2 * math.pi * k / 7
            off = (Vector((0, 0, 1)) * math.cos(aa) + Vector((-d.y, d.x, 0)) * math.sin(aa)) * rr[-1] * 0.75
            T.tube([e + off, e + off + d * rnd.uniform(0.3, 0.9)], [rr[-1] * 0.28, 0.02], 4, moss=0.3, rnd=rnd)
        for f in (0.3, 0.65):
            q, dq = FC._at(pts, f)
            sd = (Vector((-d.y, d.x, 0)) * rnd.choice((-1, 1)) + UP * 0.6).normalized()
            T.tube([q, q + sd * (r + rnd.uniform(0.6, 1.2))], [r * 0.3, r * 0.18], 7, moss=0.6, rnd=rnd)
        T.mb.build(ctx.root, nm + "-col", [m_bark], smooth=True)
        tris[nm] = T.mb.tris() + moss_on([pts], [rr], nm)
        FC.flower_clump(ctx.root, nm + "_ferns", (x + 0.9, -Lg * 0.2, 0), 0.6, 0.5, ["white"], 900 + int(x), h=0.7,
                        n_herb=14, n_fl=1, phase=x)

    log("log_a", -12.0, 12.0, 0.8)
    log("log_b", -5.0, 7.0, 0.5)

    # ---- dev mantarlar (şapka üstü basılır)
    def mush(nm, x, specs):
        origin(nm, x)
        g = BK.Geo(ctx.root)
        t0 = 0
        for (dx, dy, h, rc, col_) in specs:
            cap_m = K.mat("M_mushroom_cap_%d" % int(col_[0] * 100), col_)
            bx = x + dx
            lean = Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), 0)) * h * 0.25
            sp = [Vector((bx, dy, -0.2)) + lean * (i / 5) ** 2 + UP * (h * i / 5) for i in range(6)]
            g.tube(stem_m, sp, [rc * 0.3, rc * 0.23, rc * 0.2, rc * 0.18, rc * 0.18, rc * 0.2], segs=14, col=True)
            top = sp[-1]
            prof = [(0.0, rc * 0.78), (rc * 0.35, rc * 0.74), (rc * 0.65, rc * 0.6), (rc * 0.86, rc * 0.38),
                    (rc * 0.98, rc * 0.12), (rc * 1.0, -0.02), (rc * 0.9, -0.05), (rc * 0.22, -0.02), (0.0, -0.02)]
            g.lathe(cap_m, top.x, top.y, prof, segs=32, col=True, cz=top.z)
            g.lathe(gill_m, top.x, top.y, [(rc * 0.9, -0.04), (rc * 0.22, -0.14), (rc * 0.22, -0.15), (rc * 0.9, -0.05)],
                    segs=32, cz=top.z)
            for k in range(24):                    # lamel (solungaç) çizgileri
                aa = 2 * math.pi * k / 24
                g.seg_box(gill_m, (top.x + math.cos(aa) * rc * 0.26, top.y + math.sin(aa) * rc * 0.26, top.z - 0.15),
                          (top.x + math.cos(aa) * rc * 0.88, top.y + math.sin(aa) * rc * 0.88, top.z - 0.06), 0.03, 0.05)
            rz = top.z - h * 0.22                   # sap halkası (etek)
            g.lathe(stem_m, top.x - lean.x * 0.2, top.y - lean.y * 0.2, [(rc * 0.19, 0.0), (rc * 0.34, -0.22), (rc * 0.33, -0.26),
                    (rc * 0.18, -0.05)], segs=16, cz=rz)
            for k in range(int(rc * 7)):           # şapkadaki açık benekler
                aa = rnd.uniform(0, 2 * math.pi); rr_ = rnd.uniform(0.15, 0.8) * rc
                zz = top.z + rc * 0.62 * (1 - (rr_ / rc) ** 2) ** 0.8 + 0.01
                g.sphere(stem_m, (top.x + math.cos(aa) * rr_, top.y + math.sin(aa) * rr_, zz), rc * rnd.uniform(0.05, 0.09),
                         segs=6, rings=3, scale=(1, 1, 0.35))
        g.flush()

    mush("mushroom_a", 3.0, [(0, 0, 3.6, 2.2, (0.66, 0.36, 0.22)), (1.8, 1.0, 1.6, 0.9, (0.70, 0.42, 0.26)),
                              (-1.2, 1.4, 1.0, 0.55, (0.62, 0.34, 0.22))])
    mush("mushroom_b", 10.0, [(0, 0, 2.4, 1.5, (0.80, 0.70, 0.50)), (1.2, -0.6, 1.3, 0.8, (0.76, 0.64, 0.46))])

    # ---- kök kemerleri
    def arch(nm, x, span, hgt, r):
        origin(nm, x)
        T = FG._Tubes()
        a = rnd.uniform(-0.3, 0.3)
        d = Vector((math.cos(a), math.sin(a), 0))
        sd = Vector((-d.y, d.x, 0))
        ctl = []
        for i in range(9):
            t = i / 8
            ctl.append(Vector((x, 0, 0)) + d * (span * (t - 0.5)) + sd * math.sin(t * 3.1) * 0.8 +
                       UP * (hgt * math.sin(math.pi * t) ** 0.85 - 0.9 * (1 - math.sin(math.pi * t))))
        pts = FC._smooth(ctl, 2)
        rr = [r * (1.0 + 0.35 * abs(1 - 2 * i / (len(pts) - 1))) * rnd.uniform(0.94, 1.06) for i in range(len(pts))]
        T.tube(pts, rr, 12, flat=0.2, moss=1.0, rnd=rnd)
        # uçlarda toprağa dağılan ince kökler
        for e, sg in ((pts[1], -1), (pts[-2], 1)):
            for k in range(3):
                dd = (d * sg + sd * rnd.uniform(-0.8, 0.8)).normalized()
                q = Vector((e.x, e.y, 0.2))
                T.tube([q, q + dd * 1.6 + UP * 0.1, q + dd * 3.2 - UP * 0.4], [r * 0.4, r * 0.28, 0.06], 6, moss=0.7, rnd=rnd)
        T.mb.build(ctx.root, nm + "-col", [m_bark], smooth=True)
        tris[nm] = T.mb.tris() + moss_on([pts], [rr], nm)
        # kemerden sarkan yosun saçağı
        hp = []
        for f in (0.35, 0.5, 0.62):
            q, _ = FC._at(pts, f)
            rq = rr[int(f * (len(rr) - 1))]
            top = q - UP * rq * 0.8
            Lh = min(rnd.uniform(1.2, 2.4), top.z - 0.3)
            if Lh > 0.5:
                hp.append([top - UP * Lh * i / 3 for i in range(4)])
        if hp:
            FG.hang(ctx.root, nm + "_mosshang", (pts[0] + pts[-1]) / 2 + UP * hgt, hp, rnd, "fc_moss_hang",
                    [(0.85, 0.92, 0.78), (0.74, 0.82, 0.66)], seg=1.4, width=1.4, stem_r=0.0, outward=Vector(sd), phase=x * 0.2)

    arch("root_arch_a", 20.0, 13.0, 5.0, 1.1)
    arch("root_arch_b", 33.0, 9.0, 3.2, 0.8)
    print("FLOOR_TRIS", tris)
    L.finish(ctx, anim=True, views=((25, 18), (-140, 18), (0, 70)),
             closeups=[((-23.5, 0, 1.0), 9.0, 20, 20), ((-8.5, 0, 1.0), 12.0, 30, 22), ((6.5, 0, 2.0), 10.0, 20, 14),
                       ((26.5, 0, 2.5), 22.0, 15, 12)])


if V.startswith("giant_"):
    giant(V[6:])
elif V == "exam_tower":
    exam_tower()
elif V == "floor_set":
    floor_set()
elif V == "gate":
    gate_numbered(int(argv[1]) if len(argv) > 1 else 12)
