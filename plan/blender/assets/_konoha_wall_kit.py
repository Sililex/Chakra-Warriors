"""Konoha sur / Hokage kayalığı / nehir kıyısı ortak parçaları (asset_kit + big_kit üstüne; onların imzalarına dokunmaz).

Kaynak: _tmp/plan_ref/konoha.jpg (genel bakış: daire sur, kayalık), refs/konoha_kat/konoha_wall_Zero_Hour.png (sur: düz sıvalı
yüksek duvar, koyu dikey derz kirişleri, üstte korkuluklu yürüme yolu, köşede sekizgen kule + basamaklı kiremit başlık),
konoha_gate.py (sur kesiti 2,4 m kalın, krem sıva + koyu ahşap kirişler + taş taban; kırmızı boya), refs/konoha/_sheet.jpg
(Hokage kayalığı: açık okra / bej granit, dikey çatlak ve sütunlu yüz, tepede koyu yeşil ağaç kümeleri).

Sur kesiti (yerel: sur X boyunca, DIŞ = -Y, İÇ = +Y; zemin z=0):
  gövde y -1,2..1,2 (kapının sur koluyla aynı kalınlık), taş taban 1,2 m, krem sıva, 4 m'de bir koyu dikme,
  kırmızı-turuncu silme (DECK-0,62..DECK-0,28), yürüme yolu DECK = 11,52 m (72 rıht x 0,16 ile merdivenle ulaşılır),
  yol y -0,8..2,1 (içe 0,9 m ahşap konsollu taşma), dışta 1,15 m mazgallı göğüs duvarı + kırmızı-turuncu başlık, içte ahşap korkuluk.
"""
import math, random, bisect
import bpy, bmesh
from mathutils import Vector, Matrix, noise
import asset_kit as K
import big_kit as BK
import _pass_helpers as PH

UP = Vector((0, 0, 1))
R_MAX, TREAD, LAND = 0.16, 0.34, 1.6
WT = 2.4
DECK = 11.52
PAR_H = 1.15
WALK_Y0, WALK_Y1 = -0.8, 2.1


def setup(name):
    K.reset()
    root = K.root(name)
    return root, BK.Geo(root)


def pal():
    p = dict(
        wall=K.mat("M_plaster_cream", (0.92, 0.86, 0.72)),
        stain=K.mat("M_plaster_stain", (0.84, 0.77, 0.63)),
        beam=K.mat("M_wood_dark", (0.36, 0.26, 0.19)),
        wood=K.mat("M_wood", (0.52, 0.38, 0.25)),
        red=K.mat("M_paint_red_orange", (0.82, 0.36, 0.20)),
        red_d=K.mat("M_paint_red_dark", (0.56, 0.17, 0.13)),
        rail_red=K.mat("M_paint_red", (0.74, 0.18, 0.17)),
        stone=K.mat("M_stone", (0.66, 0.63, 0.57)),
        stone_d=K.mat("M_stone_dark", (0.55, 0.52, 0.47)),
        stone_w=K.mat("M_stone_warm", (0.76, 0.68, 0.56)),
        stone_w2=K.mat("M_stone_warm_b", (0.68, 0.60, 0.49)),
        pave=K.mat("M_stone_paving", (0.73, 0.68, 0.59)),
        roof=K.mat("M_roof_tile_orange", (0.82, 0.43, 0.22)),
        rib=K.mat("M_roof_rib_orange", (0.66, 0.32, 0.17)),
        roof_g=K.mat("M_roof_tile_green", (0.38, 0.56, 0.40)),
        rib_g=K.mat("M_roof_rib_green", (0.27, 0.42, 0.30)),
        metal=K.mat("M_metal_dark", (0.28, 0.28, 0.30), rough=0.5, metal=0.6),
        tank=K.mat("M_tank", (0.80, 0.80, 0.76), rough=0.55, metal=0.2),
        pipe=K.mat("M_metal_pipe", (0.48, 0.52, 0.52), rough=0.45, metal=0.35),
        rock=K.mat("M_cliff_ochre", (0.80, 0.66, 0.47)),
        rock_b=K.mat("M_cliff_ochre_b", (0.71, 0.56, 0.39)),
        rock_l=K.mat("M_cliff_ochre_light", (0.89, 0.79, 0.61)),
        crack=K.mat("M_cliff_crack", (0.42, 0.31, 0.22)),
        moss=K.mat("M_cliff_moss", (0.44, 0.55, 0.29)),
        grass=K.mat("M_grass_turf", (0.42, 0.60, 0.29)),
        grass_d=K.mat("M_grass_turf_dark", (0.33, 0.50, 0.24)),
        soil=K.mat("M_soil", (0.50, 0.40, 0.28)),
        pine=K.mat("M_foliage_pine", (0.20, 0.36, 0.22)),
        pine_l=K.mat("M_foliage_pine_light", (0.32, 0.50, 0.28)),
        shrub=K.mat("M_foliage_shrub", (0.30, 0.47, 0.25)),
        shrub_l=K.mat("M_foliage_shrub_light", (0.45, 0.60, 0.30)),
        bark=K.mat("M_bark_pine", (0.42, 0.31, 0.24)),
        warm=K.mat("M_lantern_glow", (1.0, 0.86, 0.62), emit=(1.0, 0.72, 0.40)),
        dark=K.mat("M_window_dark", (0.10, 0.09, 0.08), rough=1.0),
        paper=K.mat("M_paper", (0.95, 0.92, 0.82)),
        rope=K.mat("M_rope", (0.58, 0.49, 0.35)),
        wet=K.mat("M_wet_band", (0.36, 0.37, 0.34)),
        plank=K.mat("M_wood_plank", (0.60, 0.46, 0.31)),
    )
    p["warm"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.2
    return p


# ------------------------------------------------------------------ çarpışma yardımcıları
def ramp(root, name, a, b, width, thick=0.3):
    """a -> b eğik yürüme rampası (-colonly). a, b basamak burnu çizgisi orta noktaları."""
    a = Vector(a); b = Vector(b)
    d = Vector((b.x - a.x, b.y - a.y, 0)).normalized()
    sv = UP.cross(d) * (width / 2)
    bm = bmesh.new()
    pts = [a - sv, a + sv, b + sv, b - sv]
    v = [bm.verts.new(q) for q in pts] + [bm.verts.new(q - Vector((0, 0, thick))) for q in pts]
    for f in [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]:
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return K._link(bpy.data.objects.new(name + "-colonly", me), root)


def rail_col(root, name, a, b, h=1.1, t=0.1):
    PH.rail_col(root, name, [tuple(a), tuple(b)], h=h, t=t)


def wood_rail(G, root, name, a, b, h, m_post, m_rail=None, step=1.8, post=0.12, col=True, caps=None):
    """Dikmeli ahşap korkuluk a -> b (zemin noktaları, eğimli olabilir): dikmeler + üst kayıt (kasagi) + orta kayıt."""
    m_rail = m_rail or m_post
    a = Vector(a); b = Vector(b)
    L = (b - a).length
    n = max(1, int(math.ceil(L / step)))
    for i in range(n + 1):
        q = a + (b - a) * (i / n)
        G.box(m_post, (q.x, q.y, q.z + h / 2), (post, post, h))
        if caps is not None and i in (0, n):
            G.sphere(caps, (q.x, q.y, q.z + h + 0.1), 0.09, segs=10, rings=6, scale=(1, 1, 1.4))
    G.seg_box(m_rail, a + Vector((0, 0, h + 0.03)), b + Vector((0, 0, h + 0.03)), 0.14, 0.07)
    G.seg_box(m_rail, a + Vector((0, 0, h * 0.52)), b + Vector((0, 0, h * 0.52)), 0.07, 0.06)
    if col:
        rail_col(root, name, a, b, h=h)


def flight(G, root, name, start, d, n, R, width, m, m_nose=None, under=0.35, fill_to=None, T=TREAD, col=True):
    """Düz merdiven kolu. start = ilk rıhtın dibi (orta), d = yatay çıkış yönü. Basamaklar taş blok; fill_to verilirse
    alt dolgu o kota kadar (dolu kütle), yoksa basamak altı 'under' kalınlıkta testere dişi döşeme. Eğik rampa -colonly.
    Döndürür: üst kenar noktası (son basamak arka kenarı, üst kot)."""
    s0 = Vector(start); d = Vector(d).normalized()
    sv = UP.cross(d)
    for i in range(n):
        zt = s0.z + (i + 1) * R
        c = s0 + d * (T * (i + 0.5))
        zb = fill_to if fill_to is not None else zt - R - under
        G.obox(m, (c.x, c.y, (zt + zb) / 2), d, sv, (T + 0.012, width, zt - zb), col=col)
        if m_nose is not None:
            q = c - d * (T / 2 - 0.035)
            G.obox(m_nose, (q.x, q.y, zt - 0.025), d, sv, (0.07, width + 0.01, 0.05))
    top = s0 + d * (T * n) + Vector((0, 0, n * R))
    ramp(root, name + "_ramp", s0 + Vector((0, 0, R * 0.5)), top + Vector((0, 0, 0.02)), width)
    return top


def ashlar(G, mats, run, pc, sgn, u0, u1, zlo, zhi, rnd, row=0.5, blen=(0.8, 1.5), proud=0.035, gap=0.035):
    """Kesme taş örgü: run 'X' -> y=pc yüzünde (sgn = yüzün dışa baktığı yön), 'Y' -> x=pc. zlo(u)/zhi(u) = örgü alt/üst
    sınırı (eğimli olabilir); sınırı aşan taş konmaz (üst şerit korkuluk / başlıkla örtülür)."""
    zmin = min(zlo(u0), zlo(u1)); zmax = max(zhi(u0), zhi(u1), zhi((u0 + u1) / 2))
    nrow = int(math.ceil((zmax - zmin) / row))
    for r_ in range(nrow):
        za = zmin + r_ * row; zb = za + row
        u = u0 - (rnd.uniform(0.2, 0.7) if r_ % 2 else 0.0)
        while u < u1:
            L = rnd.uniform(*blen)
            ua = max(u, u0); ub = min(u + L, u1)
            u += L
            if ub - ua < 0.25:
                continue
            if za < min(zlo(ua), zlo(ub)) - 0.01 or zb > min(zhi(ua), zhi(ub)) + 0.01:
                continue
            if za < max(zlo(ua), zlo(ub)) - row:
                continue
            m = mats[rnd.randrange(len(mats))]
            d = proud * rnd.uniform(0.5, 1.0)
            if run == 'X':
                G.box(m, ((ua + ub) / 2, pc + sgn * d / 2, (za + zb) / 2), (ub - ua - gap, d + 0.02, row - gap))
            else:
                G.box(m, (pc + sgn * d / 2, (ua + ub) / 2, (za + zb) / 2), (d + 0.02, ub - ua - gap, row - gap))


def holes_wall(G, m, run, pc, t, u0, u1, z0, z1, holes, col=True):
    """Delikli düz duvar: run 'X' (y=pc düzleminde X boyunca) ya da 'Y'. holes = [(ua, ub, za, zb)].
    Duvar delik sınırlarından dikey şeritlere bölünür, her şerit deliksiz aralıklarda kutu olur (gerçek açıklık)."""
    xs = sorted(set([u0, u1] + [h[0] for h in holes] + [h[1] for h in holes]))
    for i in range(len(xs) - 1):
        ua, ub = xs[i], xs[i + 1]
        if ub - ua < 1e-4:
            continue
        um = (ua + ub) / 2
        hs = sorted([(h[2], h[3]) for h in holes if h[0] < um < h[1]])
        z = z0
        for za, zb in hs + [(z1, z1)]:
            if za - z > 1e-4:
                if run == 'X':
                    G.box(m, ((ua + ub) / 2, pc, (z + za) / 2), (ub - ua, t, za - z), col=col)
                else:
                    G.box(m, (pc, (ua + ub) / 2, (z + za) / 2), (t, ub - ua, za - z), col=col)
            z = max(z, zb)


def panel_holes(G, m, c, xa, t, w, z0, z1, holes, col=True):
    """Yönlü delikli pano: c = pano alt orta (x,y), xa = pano yatay yönü; holes = [(ua, ub, za, zb)] yerel (u merkezden)."""
    c = Vector((c[0], c[1], 0)); xa = Vector(xa).normalized()
    ya = UP.cross(xa)
    us = sorted(set([-w / 2, w / 2] + [h[0] for h in holes] + [h[1] for h in holes]))
    for i in range(len(us) - 1):
        ua, ub = us[i], us[i + 1]
        if ub - ua < 1e-4:
            continue
        um = (ua + ub) / 2
        hs = sorted([(h[2], h[3]) for h in holes if h[0] < um < h[1]])
        z = z0
        for za, zb in hs + [(z1, z1)]:
            if za - z > 1e-4:
                q = c + xa * um
                G.obox(m, (q.x, q.y, (z + za) / 2), xa, ya, (ub - ua, t, za - z), col=col)
            z = max(z, zb)


def frame_hole(G, m, c, xa, t, u0, u1, z0, z1, fw=0.09, bars=0, m_bar=None, sill=None):
    """Açıklığın içine dört kenar çerçeve (+ istenirse dikey kafes çubukları, denizlik)."""
    c = Vector((c[0], c[1], 0)); xa = Vector(xa).normalized(); ya = UP.cross(xa)
    def bx(ua, ub, za, zb, dep, mm):
        q = c + xa * ((ua + ub) / 2)
        G.obox(mm, (q.x, q.y, (za + zb) / 2), xa, ya, (ub - ua, dep, zb - za))
    bx(u0, u1, z0, z0 + fw, t + 0.06, m); bx(u0, u1, z1 - fw, z1, t + 0.06, m)
    bx(u0, u0 + fw, z0, z1, t + 0.06, m); bx(u1 - fw, u1, z0, z1, t + 0.06, m)
    for k in range(bars):
        u = u0 + (u1 - u0) * (k + 1) / (bars + 1)
        bx(u - 0.03, u + 0.03, z0, z1, 0.06, m_bar or m)
    if sill is not None:
        bx(u0 - 0.1, u1 + 0.1, z0 - 0.08, z0 + 0.02, t + 0.22, sill)


# ------------------------------------------------------------------ sur bölmesi
def wall_bay(G, root, p, x0, x1, g0, g1, deck, deck_prev=None, rnd=None, name="bay", loop_at=(), inner_rail=True,
             parapet=True, stains=True, brackets=True):
    """x0..x1 arası sur parçası. Zemin x0'da g0, x1'de g1 (doğrusal). deck = yürüme yolu kotu. deck_prev verilir ve
    deck'ten küçükse bölmenin başında 5 basamak (0,34 basış) yolu deck_prev'den deck'e çıkarır (basamaklı yokuş suru).
    loop_at = mazgal deliklerinin x'leri."""
    rnd = rnd or random.Random(1)
    gx = lambda x: g0 + (g1 - g0) * (x - x0) / (x1 - x0)
    stair = deck_prev is not None and deck - deck_prev > 0.05
    nst = int(round((deck - deck_prev) / 0.1334)) if stair else 0
    Rst = (deck - deck_prev) / nst if stair else 0.0
    sx = x0 + nst * TREAD if stair else x0
    Lc = deck - 0.62
    Lp = (deck_prev - 0.62) if stair else Lc
    hy = WT / 2
    # taş taban + sıvalı gövde (zemine 1 m gömülü)
    G.yprism(p["stone_d"], [(x0, g0 - 1.0), (x1, g1 - 1.0), (x1, g1 + 1.2), (x0, g0 + 1.2)], -hy - 0.18, hy + 0.18, col=True)
    G.yprism(p["stone"], [(x0, g0 + 1.2), (x1, g1 + 1.2), (x1, g1 + 1.36), (x0, g0 + 1.36)], -hy - 0.1, hy + 0.1)
    top = [(x1, Lc)] + ([(sx, Lc), (sx, Lp), (x0, Lp)] if stair else [(x0, Lc)])
    G.yprism(p["wall"], [(x0, g0 - 1.0), (x1, g1 - 1.0)] + top, -hy, hy, col=True)
    # koyu dikmeler (iki yüz) + üst kuşak
    xm = (x0 + x1) / 2
    for sy in (-1, 1):
        z_lo = gx(xm) + 1.36
        G.box(p["beam"], (xm, sy * (hy + 0.04), (z_lo + Lc - 0.24) / 2), (0.3, 0.08, Lc - 0.24 - z_lo))
        for (xa, xb, L) in ([(x0, sx, Lp), (sx, x1, Lc)] if stair else [(x0, x1, Lc)]):
            if xb - xa > 0.01:
                G.box(p["beam"], ((xa + xb) / 2, sy * (hy + 0.04), L - 0.13), (xb - xa, 0.08, 0.2))
    # kırmızı-turuncu silme
    for (xa, xb, L) in ([(x0, sx, Lp), (sx, x1, Lc)] if stair else [(x0, x1, Lc)]):
        if xb - xa > 0.01:
            G.box(p["red"], ((xa + xb) / 2, 0.0, L + 0.17), (xb - xa, WT + 0.32, 0.34), col=True)
            G.box(p["red_d"], ((xa + xb) / 2, 0.0, L + 0.02), (xb - xa, WT + 0.36, 0.06))
    # yürüme yolu: taban döşeme + taş levhalar; basamaklı kısımda basamak blokları
    yc = (WALK_Y0 + WALK_Y1) / 2; ww = WALK_Y1 - WALK_Y0
    if stair:
        for i in range(nst):
            zt = deck_prev + (i + 1) * Rst
            xa = x0 + i * TREAD
            G.box(p["pave"], (xa + TREAD / 2, yc, (zt + deck_prev - 0.32) / 2), (TREAD + 0.01, ww, zt - deck_prev + 0.32), col=True)
            G.box(p["stone_d"], (xa + 0.035, yc, zt - 0.025), (0.07, ww + 0.01, 0.05))
        ramp(root, name + "_st", (x0, yc, deck_prev + Rst * 0.5), (sx, yc, deck + 0.02), ww)
    if x1 - sx > 0.01:
        G.box(p["stone_d"], ((sx + x1) / 2, yc, deck - 0.19), (x1 - sx, ww, 0.24), col=True)
        nt = max(1, int(round((x1 - sx) / 1.0)))
        tw = (x1 - sx) / nt
        rows = [(WALK_Y0, 0.2), (0.2, 1.15), (1.15, WALK_Y1)]
        for i in range(nt):
            for r_, (ya, yb) in enumerate(rows):
                off = 0.5 * tw if r_ == 1 else 0.0
                xa = sx + i * tw + off; xb = min(x1, xa + tw)
                if r_ == 1 and i == 0:
                    G.box(p["pave"], ((sx + sx + off) / 2, (ya + yb) / 2, deck - 0.04), (off - 0.03, yb - ya - 0.03, 0.08), col=True)
                if xb - xa > 0.05:
                    G.box(p["pave"], ((xa + xb) / 2, (ya + yb) / 2, deck - 0.04), (xb - xa - 0.03, yb - ya - 0.03, 0.08), col=True)
    # dış göğüs duvarı (mazgallı) + kırmızı-turuncu başlık
    if parapet:
        ztop = deck + PAR_H
        zb = (deck_prev if stair else deck) - 0.35
        holes = [(u - 0.15, u + 0.15, deck + 0.5, deck + 0.8) for u in loop_at if x0 + 0.3 < u < x1 - 0.3]
        holes_wall(G, p["wall"], 'X', -hy + 0.2, 0.4, x0, x1, zb, ztop, holes, col=True)
        for (ua, ub, za, zb2) in holes:
            for sy in (-1, 1):
                G.box(p["beam"], ((ua + ub) / 2, -hy + 0.2, za if sy < 0 else zb2), (ub - ua + 0.08, 0.42, 0.04))
        G.box(p["red"], ((x0 + x1) / 2, -hy + 0.2, ztop + 0.07), (x1 - x0, 0.56, 0.14), col=True)
        G.box(p["red_d"], ((x0 + x1) / 2, -hy + 0.2, ztop + 0.16), (x1 - x0, 0.36, 0.05))
    # iç korkuluk + taşma konsolları
    if inner_rail:
        yr = WALK_Y1 - 0.08
        if stair:
            wood_rail(G, root, name + "_ra", (x0, yr, deck_prev), (sx, yr, deck), 1.0, p["beam"], p["wood"], step=1.8)
        if x1 - sx > 0.05:
            wood_rail(G, root, name + "_rb", (sx, yr, deck), (x1, yr, deck), 1.0, p["beam"], p["wood"], step=2.0)
    if brackets:
        G.box(p["beam"], ((x0 + x1) / 2, WALK_Y1 - 0.06, deck - 0.43), (x1 - x0, 0.14, 0.26))
        u = x0 + 1.0
        while u < x1 - 0.2:
            dl = deck_prev if (stair and u < sx) else deck
            G.seg_box(p["beam"], (u, hy + 0.02, dl - 1.75), (u, WALK_Y1 - 0.1, dl - 0.42), 0.16, 0.16, up=(1, 0, 0))
            G.box(p["beam"], (u, (hy + WALK_Y1) / 2, dl - 0.46), (0.18, WALK_Y1 - hy, 0.16))
            u += 2.0
    # yağmur lekeleri (dış ve iç yüzde ince gerçek katman)
    if stains:
        for sy, nn in ((-1, 3), (1, 1)):
            for _ in range(nn):
                x = rnd.uniform(x0 + 0.3, x1 - 0.3)
                if abs(x - xm) < 0.35:
                    continue
                h = rnd.uniform(1.2, 4.5); w = rnd.uniform(0.12, 0.45)
                L = Lp if (stair and x < sx) else Lc
                yy = sy * (hy + 0.004); zt = L - 0.28
                G.hull(p["stain"], [(x - w / 2, yy - 0.006, zt), (x + w / 2, yy - 0.006, zt), (x - w / 2, yy + 0.006, zt), (x + w / 2, yy + 0.006, zt),
                                    (x - w * 0.12, yy - 0.006, zt - h), (x + w * 0.12, yy - 0.006, zt - h), (x - w * 0.12, yy + 0.006, zt - h), (x + w * 0.12, yy + 0.006, zt - h)])


def bend(root, R):
    """Düz kurulmuş suru R yarıçaplı halkaya bük (merkez +Y yönünde, (0, R)). Her mesh köşesi x -> yay açısı."""
    for o in root.children_recursive:
        if o.type != 'MESH':
            continue
        for v in o.data.vertices:
            x, y, z = v.co
            th = x / R
            r = R - y
            v.co = Vector((r * math.sin(th), R - r * math.cos(th), z))
        o.data.update()


# ------------------------------------------------------------------ granit kayalık (Hokage kayası)
def smoothstep(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


class Cliff:
    """Dik granit yüzü (-Y'ye bakar, x -W/2..W/2, z zb..H, kütle y'de D'ye kadar).
    yf(x,z) = ön yüz derinliği: dikey sütunlar (sütun başına geri çekilme) + dikey çizgili gürültü + yatay raflar
    (rafın üstü geri, altı ileri) + çatlaklar (dar derin oluk) + eğim (batter) + tepe kenarı yuvarlaması.
    tile=True: x kenarlarında ortak profil g(z) = batter*z (yan yana dizilen modüller dikişsiz).
    notches = [(xa, xb, za, zb, y_abs)]: dikdörtgen oyuk (yarık / niş), içinde yüz y_abs'a çekilir.
    flat = (xa, xb, y): düzlenmiş yüz bölgesi (merdiven evi önü)."""

    def __init__(self, W, H, D, seed, zb=-3.0, batter=0.07, ledges=None, n_cracks=6, notches=(), flat=None, tile=True,
                 xres=0.5, zres=1.0, edge_blend=5.0, top_round=4.0, top_amp=0.5):
        self.W, self.H, self.D, self.zb = W, H, D, zb
        self.batter, self.tile, self.notches, self.flat = batter, tile, list(notches), flat
        self.edge_blend, self.top_round, self.top_amp = edge_blend, top_round, top_amp
        self.xres, self.zres = xres, zres
        rnd = random.Random(seed)
        self.rnd = rnd
        self.s = seed * 0.37 + 0.11
        # dikey sütunlar
        xb = [-W / 2 - 6.0]
        while xb[-1] < W / 2 + 6.0:
            xb.append(xb[-1] + rnd.uniform(1.6, 4.8))
        self.col_b = xb
        self.col_off = [rnd.uniform(-0.8, 0.8) for _ in xb]
        # her sütun dikeyde bloklara bölünür (granit eklem yüzeyleri): blok sınırında küçük basamak
        self.col_zb = []
        for _ in xb:
            zz = [zb - 1.0]; oo = [0.0]
            while zz[-1] < H:
                zz.append(zz[-1] + rnd.uniform(5.0, 16.0)); oo.append(rnd.uniform(-0.55, 0.55))
            self.col_zb.append((zz, oo))
        self.col_tone = [rnd.random() for _ in xb]
        # raflar
        if ledges is None:
            ledges = []
            z = rnd.uniform(6, 10)
            while z < H - 8:
                xa = rnd.uniform(-W / 2, W / 2 - 8); L = rnd.uniform(7, W * 0.7)
                ledges.append((z, rnd.uniform(0.9, 2.2), xa, min(W / 2, xa + L)))
                z += rnd.uniform(7, 13)
        self.ledges = ledges
        # çatlaklar
        self.cracks = []
        for k in range(n_cracks):
            xc = rnd.uniform(-W / 2 + 3, W / 2 - 3)
            za = rnd.uniform(zb, H * 0.5); zt = min(H + 1, za + rnd.uniform(H * 0.3, H))
            self.cracks.append((xc, rnd.uniform(0.6, 2.2), rnd.uniform(0.35, 0.7), rnd.uniform(0.9, 2.0), za, zt, k))

    def colidx(self, x):
        return max(0, min(len(self.col_b) - 1, bisect.bisect_right(self.col_b, x) - 1))

    def crack_xc(self, c, z):
        xc, amp, w, dep, za, zt, k = c
        return xc + amp * noise.noise(Vector((z * 0.06, self.s + k * 3.1, 0.5)))

    def crackf(self, x, z):
        f = 0.0
        for c in self.cracks:
            xc, amp, w, dep, za, zt, k = c
            if not (za < z < zt):
                continue
            taper = smoothstep(za, za + 3, z) * (1 - smoothstep(zt - 3, zt, z))
            dx = abs(x - self.crack_xc(c, z))
            if dx < w:
                f = max(f, (1 - (dx / w) ** 2) * taper * dep)
        return f

    def g(self, z):
        H, tr = self.H, self.top_round
        y = self.batter * z
        if z > H - tr:
            y += ((z - (H - tr)) / tr) ** 2 * 1.2
        return y

    def yf(self, x, z):
        W = self.W; s = self.s
        ci = self.colidx(x)
        y = self.col_off[ci] * (1.0 + 0.35 * noise.noise(Vector((x * 0.05, z * 0.03, s))))
        zz, oo = self.col_zb[ci]
        y += oo[max(0, bisect.bisect_right(zz, z) - 1)]
        y += 0.25 * noise.noise(Vector((x * 0.9, z * 0.05, s + 1.0)))
        y += 0.2 * noise.noise(Vector((x * 0.35, z * 0.35, s + 5.0)))
        y += 1.3 * noise.noise(Vector((x * 0.05, z * 0.05, s + 2.0)))
        for (zl, d, xa, xb) in self.ledges:
            m = smoothstep(xa - 1.5, xa + 1.0, x) * (1 - smoothstep(xb - 1.0, xb + 1.5, x))
            y += (d / 2 if z > zl else -d / 2) * m
        y += self.crackf(x, z)
        y += self.g(z)
        if self.tile:
            w = smoothstep(0.0, self.edge_blend, W / 2 - abs(x))
            y = self.g(z) + (y - self.g(z)) * w
        if self.flat is not None:
            xa, xb, yv = self.flat
            w = smoothstep(xa - 2.0, xa, x) * (1 - smoothstep(xb, xb + 2.0, x))
            y = y + (yv - y) * w
        for (xa, xb, za, zb, ya) in self.notches:
            if xa < x < xb and za < z < zb:
                y = max(y, ya)
        return y

    def build(self, root, p, name, col=True, top_noise=True):
        W, H, D, zb = self.W, self.H, self.D, self.zb
        xs = [-W / 2 + i * self.xres for i in range(int(round(W / self.xres)) + 1)]
        zs = [zb + j * self.zres for j in range(int(math.ceil((H - zb) / self.zres)))] + [H]
        ex_x, ex_z = [], []
        for (zl, d, xa, xb) in self.ledges:
            ex_z += [zl, zl + 0.05]
        for (xa, xb, za, zb_, ya) in self.notches:
            ex_x += [xa, xa + 0.03, xb - 0.03, xb]
            if za > zb:
                ex_z += [za, za + 0.03]
            if zb_ < H:
                ex_z += [zb_ - 0.03, zb_]
        xs = sorted(set(round(v, 4) for v in xs + [v for v in ex_x if -W / 2 < v < W / 2]))
        zs = sorted(set(round(v, 4) for v in zs + [v for v in ex_z if zb < v < H]))
        # yakın değerleri ayıkla
        def thin(a, eps=0.02):
            out = [a[0]]
            for v in a[1:]:
                if v - out[-1] > eps:
                    out.append(v)
            if out[-1] != a[-1]:
                out[-1] = a[-1]
            return out
        xs = thin(xs); zs = thin(zs)
        self.xs, self.zs = xs, zs
        bm = bmesh.new()
        F = [[bm.verts.new((x, self.yf(x, z), z)) for z in zs] for x in xs]
        nk = 10
        T = []
        for i, x in enumerate(xs):
            yt = F[i][-1].co.y
            row = [F[i][-1]]
            for k in range(1, nk + 1):
                y = yt + (D - yt) * k / nk
                zz = H
                if top_noise:
                    ew = smoothstep(0.0, 4.0, W / 2 - abs(x))
                    zz += self.top_amp * noise.noise(Vector((x * 0.15, y * 0.15, self.s + 7))) * ew * min(1.0, (y - yt) / 3.0)
                row.append(bm.verts.new((x, y, zz)))
            T.append(row)
        nx, nz = len(xs), len(zs)
        faces = []
        for i in range(nx - 1):
            for j in range(nz - 1):
                faces.append((bm.faces.new((F[i][j], F[i + 1][j], F[i + 1][j + 1], F[i][j + 1])), 'front'))
            for k in range(nk):
                faces.append((bm.faces.new((T[i][k], T[i + 1][k], T[i + 1][k + 1], T[i][k + 1])), 'top'))
        # yanlar + arka
        for side, i, sg in (('L', 0, -1), ('R', nx - 1, 1)):
            x = xs[i]
            B = [bm.verts.new((x, D, z)) for z in zs]
            for j in range(nz - 1):
                q = (F[i][j], F[i][j + 1], B[j + 1], B[j])
                if sg > 0:
                    q = tuple(reversed(q))
                faces.append((bm.faces.new(q), 'side'))
        bk = [bm.verts.new(q) for q in ((W / 2, D, zb), (-W / 2, D, zb), (-W / 2, D, H), (W / 2, D, H))]
        faces.append((bm.faces.new(bk), 'side'))
        # malzeme
        mats = [p["rock"], p["rock_b"], p["rock_l"], p["crack"], p["moss"]]
        for f, kind in faces:
            c = f.calc_center_median()
            n = f.normal
            mi = 0
            if kind == 'top':
                mi = 4
            elif kind == 'side':
                mi = 1
            else:
                cf = self.crackf(c.x, c.z)
                if n.z > 0.55:
                    mi = 4 if noise.noise(Vector((c.x * 0.3, c.z * 0.3, self.s + 4))) > 0.05 else 2
                elif cf > 0.45:
                    mi = 3
                elif n.z > 0.3:
                    mi = 2
                else:
                    t = self.col_tone[self.colidx(c.x)] + 0.35 * noise.noise(Vector((c.x * 0.4, c.z * 0.02, self.s + 9)))
                    mi = 1 if t > 0.62 else 0
            f.material_index = mi
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me); bm.free()
        for m in mats:
            me.materials.append(m)
        for poly in me.polygons:
            poly.use_smooth = False
        o = bpy.data.objects.new(name + ("-col" if col else ""), me)
        K._link(o, root)
        self.obj = o
        return o

    def ledge_spots(self, step=(2.5, 6.0), min_depth=0.7):
        """Raf üstlerinde bitki yerleri: (x, y, z, raf derinliği)."""
        out = []
        for (zl, d, xa, xb) in self.ledges:
            x = xa + self.rnd.uniform(0.5, 2.0)
            while x < xb - 0.5:
                if abs(x) < self.W / 2 - 1.5:
                    y0 = self.yf(x, zl); y1 = self.yf(x, zl + 0.05)
                    if y1 - y0 > min_depth:
                        out.append((x, (y0 + y1) / 2, zl, y1 - y0))
                x += self.rnd.uniform(*step)
        return out

    def crack_spots(self, n_per=2):
        out = []
        for c in self.cracks:
            xc, amp, w, dep, za, zt, k = c
            for _ in range(n_per):
                z = self.rnd.uniform(za + 3, max(za + 3.5, zt - 3))
                if z > self.H - 2:
                    continue
                x = self.crack_xc(c, z)
                if abs(x) > self.W / 2 - 1.5:
                    continue
                out.append((x, self.yf(x, z) - 0.15, z))
        return out


# ------------------------------------------------------------------ bitki (gerçek geometri)
def pine(G, p, base, h, seed, lean=(0.0, -0.35), col=False):
    """Kaya çatlağı / kenar çamı: eğik kıvrık gövde + yatay yassı iğne yastıkları (Japon kara çamı silueti)."""
    rnd = random.Random(seed)
    b = Vector(base)
    lx, ly = lean
    top = b + Vector((lx * h + rnd.uniform(-0.3, 0.3), ly * h, h))
    mid = b + Vector((lx * h * 0.25 + rnd.uniform(-0.4, 0.4), ly * h * 0.6, h * 0.5))
    pts = [b - Vector((0, 0, 0.4)), b + (mid - b) * 0.5 + Vector((rnd.uniform(-0.2, 0.2), 0, 0)), mid, mid + (top - mid) * 0.5, top]
    r0 = 0.08 + 0.025 * h
    G.tube(p["bark"], pts, [r0 * 1.2, r0, r0 * 0.8, r0 * 0.55, r0 * 0.3], segs=7)
    npads = 3 + int(h > 5) + rnd.randint(0, 1)
    for k in range(npads):
        t = 0.45 + 0.55 * k / max(1, npads - 1)
        q = b + (top - b) * t
        a = rnd.uniform(0, 2 * math.pi)
        rr = (1.0 - 0.45 * t) * h * 0.28 + 0.4
        c = q + Vector((math.cos(a) * rr * 0.6, math.sin(a) * rr * 0.6 + ly * 0.6, 0.1))
        if k < npads - 1:
            G.seg_box(p["bark"], q, c, 0.07 + 0.01 * h, 0.07 + 0.01 * h)
        G.sphere(p["pine"], c, rr, segs=10, rings=5, scale=(1.0, 0.85, 0.34))
        G.sphere(p["pine_l"], c + Vector((rr * 0.1, -rr * 0.12, rr * 0.16)), rr * 0.72, segs=9, rings=4, scale=(1.0, 0.85, 0.3))
    if col:
        G.cyl(p["bark"], (b.x, b.y, b.z + h * 0.3), r0, h * 0.6, segs=6, col=True)


def shrub(G, p, base, r, seed, n=None):
    rnd = random.Random(seed)
    b = Vector(base)
    n = n or rnd.randint(3, 5)
    for k in range(n):
        a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(0, r * 0.6)
        rr = r * rnd.uniform(0.45, 0.8)
        c = b + Vector((math.cos(a) * d, math.sin(a) * d, rr * 0.45))
        G.sphere(p["shrub"] if k % 2 == 0 else p["shrub_l"], c, rr, segs=8, rings=5, scale=(1.0, 1.0, 0.7))


def boulder(G, m, c, s, seed, col=True, flat=0.75):
    rnd = random.Random(seed)
    c = Vector(c)
    pts = []
    for k in range(12):
        v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.6, 1.0)))
        pts.append(c + Vector((v.x * s, v.y * s * rnd.uniform(0.75, 1.1), v.z * s * flat)))
    G.hull(m, pts, col=col)


def grass_tufts(G, p, c, r, n, seed, h=0.35):
    """Çimen tutamı kümeleri: ince sivri dikey kamalar (gerçek geometri)."""
    rnd = random.Random(seed)
    for k in range(n):
        a = rnd.uniform(0, 2 * math.pi); d = r * math.sqrt(rnd.random())
        q = Vector((c[0] + math.cos(a) * d, c[1] + math.sin(a) * d, c[2]))
        hh = h * rnd.uniform(0.6, 1.3)
        G.cyl(p["grass_d"] if k % 2 else p["grass"], (q.x, q.y, q.z + hh / 2), 0.09, hh, segs=4, r2=0.0, smooth=False)


# ------------------------------------------------------------------ çatı yardımcıları
def oct_ribs(G, m, cx, cy, Ae, ze, At, zt, n_per=7, a0=0.0, w=0.12, h=0.07):
    """Sekizgen kırma çatının her yüzüne yüz eğimi boyunca kiremit sıraları (yüz düzleminde)."""
    half_e = Ae * math.tan(math.pi / 8); half_t = At * math.tan(math.pi / 8)
    for k in range(8):
        ph = a0 + k * math.pi / 4
        nrm = Vector((math.cos(ph), math.sin(ph), 0)); tg = Vector((-math.sin(ph), math.cos(ph), 0))
        for i in range(n_per):
            u = -1 + 2 * (i + 0.5) / n_per
            p0 = Vector((cx, cy, ze)) + nrm * Ae + tg * (u * half_e * 0.92)
            p1 = Vector((cx, cy, zt)) + nrm * At + tg * (u * half_t * 0.92)
            G._rib(m, p0, p1, w, h)


def oct_hips(G, m, cx, cy, Re, ze, Rt, zt, a0=math.pi / 8, w=0.2, h=0.16):
    for k in range(8):
        a = a0 + k * math.pi / 4
        u = Vector((math.cos(a), math.sin(a), 0))
        G.seg_box(m, Vector((cx, cy, ze + 0.06)) + u * Re, Vector((cx, cy, zt + 0.06)) + u * Rt, w, h)


def finish(root, name, views=None, video=True):
    BK.bevel_big(root, 0.025)
    for o in root.children_recursive:      # büyük kaya / zemin meshlerinde pah yok (üçgen sayısı)
        if o.type == 'MESH' and len(o.data.polygons) > 3000:
            for md in list(o.modifiers):
                if md.type == 'BEVEL':
                    o.modifiers.remove(md)
    BK.eval_tris(root)
    lo, hi = K._bounds(root)
    print("KW_STATS", name, "size=%.1fx%.1fx%.1f" % tuple(hi - lo), "lo=(%.1f,%.1f,%.1f)" % tuple(lo), "hi=(%.1f,%.1f,%.1f)" % tuple(hi))
    if views is None:
        views = ((35, 22), (-120, 18), (10, 62))
    if PREVIEW[0] and not getattr(K, "_kw_wrapped", False):
        orig = K._scene_for_render

        def _sfr(r):
            out = orig(r)
            for o in bpy.data.objects:
                if o.name.startswith("_scale_ground"):
                    o.hide_render = True
            return out
        K._scene_for_render = _sfr
        K._kw_wrapped = True
    K.finish(root, name, video=video, views=views)
    resheet(root, name, views)


def preview_cliff(offset, glb="konoha_cliff_module_a"):
    """Yalnız görüntü için: kayalık modülünü ayrı koleksiyona al (glb'ye girmez), offset'e taşı."""
    import os
    col = bpy.data.collections.new("_preview")
    bpy.context.scene.collection.children.link(col)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(K.OUT_GLB, glb + ".glb"))
    for o in [o for o in bpy.data.objects if o not in before]:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
        if o.parent is None:
            o.location = Vector(o.location) + Vector(offset)
    PREVIEW[0] = True


PREVIEW = [False]


def resheet(root, name, views, res=(1280, 720), lens=35):
    """K.finish kamerası uzun / yüksek parçada üst-alt kırpar; aynı açılardan dikey + yatay sığdırarak yeniden çek
    ve sayfanın üstüne yaz."""
    import os
    sc = bpy.context.scene
    if PREVIEW[0]:
        for o in bpy.data.objects:
            if o.name.startswith("_scale_ground"):
                o.hide_render = True
        sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.62, 0.86, 1)
    lo, hi = K._bounds(root)
    c = (lo + hi) / 2
    pts = [Vector((a, b, cc)) for a in (lo.x, hi.x) for b in (lo.y, hi.y) for cc in (lo.z, hi.z)]
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.eevee.taa_render_samples = 16
    shots = []
    for i, (yw, pt) in enumerate(views):
        cd = bpy.data.cameras.new("rs%d" % i); cd.lens = lens; cd.sensor_fit = 'HORIZONTAL'
        co = bpy.data.objects.new("rs%d" % i, cd); sc.collection.objects.link(co)
        yaw = math.radians(yw); pit = math.radians(pt)
        dvec = Vector((math.sin(yaw) * math.cos(pit), -math.cos(yaw) * math.cos(pit), math.sin(pit)))
        fx = math.atan(18.0 / lens); fy = math.atan(18.0 * res[1] / res[0] / lens)
        q = dvec.to_track_quat('Z', 'Y')
        rmat = q.to_matrix()
        right = rmat.col[0]; upv = rmat.col[1]
        need = 0.0
        for pp in pts:
            v = pp - c
            dz = v.dot(dvec)
            need = max(need, dz + abs(v.dot(right)) / math.tan(fx) * 1.08, dz + abs(v.dot(upv)) / math.tan(fy) * 1.08)
        co.location = c + dvec * need
        co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler()
        cd.clip_end = need * 4
        sc.camera = co
        pth = os.path.join(K.OUT_TMP, "%s_rs%d.png" % (name, i))
        sc.render.filepath = pth
        bpy.ops.render.render(write_still=True)
        shots.append(pth)
    K._sheet(shots, os.path.join(K.OUT_SHOT, name + ".png"))


# ------------------------------------------------------------------ Hokage kayalığı modülü
CLIFF_W, CLIFF_H, CLIFF_D, CLIFF_BATTER = 40.0, 70.0, 24.0, 0.07


def cliff_module(name, seed, n_pines=(5, 9), n_cracks=7, views=((20, 10), (-35, 18), (0, 55)), video=True):
    """70 m granit kayalık modülü (40 m genişlik). Yan yana dizilir: x = ±20 kenarlarında yüz profili ortak
    (y = 0,07 z + tepe yuvarlaması) -> a/b/c hangi sırayla dizilirse dizilsin dikişsiz. Tepe z=70 düz kaya (üstüne
    konoha_cliff_top oturur). Raflarda ve çatlak ağızlarında çam + çalı (gerçek geometri)."""
    root, G = setup(name)
    p = pal()
    rnd = random.Random(seed * 7 + 3)
    C = Cliff(CLIFF_W, CLIFF_H, CLIFF_D, seed, zb=-3.0, batter=CLIFF_BATTER, n_cracks=n_cracks, xres=0.5, zres=1.0)
    C.build(root, p, name + "_rock")
    spots = C.ledge_spots()
    rnd.shuffle(spots)
    npine = rnd.randint(*n_pines)
    for k, (x, y, z, dep) in enumerate(spots):
        if k < npine and dep > 1.0:
            pine(G, p, (x, y, z), rnd.uniform(3.5, 7.0), seed * 100 + k, lean=(rnd.uniform(-0.15, 0.15), -rnd.uniform(0.15, 0.4)))
        else:
            shrub(G, p, (x, y, z), rnd.uniform(0.6, 1.3), seed * 100 + k)
    for k, (x, y, z) in enumerate(C.crack_spots(2)):
        if rnd.random() < 0.35:
            pine(G, p, (x, y + 0.4, z), rnd.uniform(2.2, 4.0), seed * 300 + k, lean=(rnd.uniform(-0.2, 0.2), -0.55))
        else:
            shrub(G, p, (x, y + 0.3, z), rnd.uniform(0.4, 0.8), seed * 300 + k)
    for k in range(rnd.randint(5, 9)):      # taban: düşmüş kaya blokları
        x = rnd.uniform(-CLIFF_W / 2 + 2, CLIFF_W / 2 - 2)
        s = rnd.uniform(0.6, 2.2)
        boulder(G, p["rock_b"] if k % 2 else p["rock"], (x, C.yf(x, 0.5) - s * 0.9 - rnd.uniform(0, 2), s * 0.35), s, seed * 50 + k)
    G.flush()
    print("CLIFF_LIP", name, "edge y at top = %.2f" % C.yf(-CLIFF_W / 2, CLIFF_H))
    finish(root, name, views=views, video=video)
    closeup(name, (0, 6, 28), (-16, -34, 6), "close")
    return C


def closeup(name, aim, offset, tag="close", lens=35, res=(1280, 720)):
    import os
    sc = bpy.context.scene
    cd = bpy.data.cameras.new(tag); cd.lens = lens; cd.clip_end = 2000
    co = bpy.data.objects.new(tag, cd); sc.collection.objects.link(co)
    aim = Vector(aim); co.location = aim + Vector(offset)
    co.rotation_euler = (aim - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co; sc.frame_set(1)
    sc.render.resolution_x, sc.render.resolution_y = res
    pth = os.path.join(K.OUT_SHOT, "%s_%s.png" % (name, tag))
    sc.render.filepath = pth
    bpy.ops.render.render(write_still=True)
    print("CLOSEUP", pth)


def round_tree(G, p, base, h, seed, col=True):
    """Kayalık tepesinin yuvarlak taçlı geniş yapraklı ağacı (anime: koyu yeşil top kümeler)."""
    rnd = random.Random(seed)
    b = Vector(base)
    top = b + Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), h * 0.62))
    r0 = 0.12 + 0.03 * h
    G.tube(p["bark"], [b - Vector((0, 0, 0.4)), b + (top - b) * 0.5, top], [r0 * 1.3, r0, r0 * 0.6], segs=7)
    cr = h * 0.32
    for k in range(rnd.randint(4, 6)):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(0.2, 0.75) * cr
        c = top + Vector((math.cos(a) * d, math.sin(a) * d, rnd.uniform(-0.1, 0.6) * cr))
        rr = cr * rnd.uniform(0.55, 0.85)
        G.seg_box(p["bark"], top - Vector((0, 0, 0.3)), c, r0 * 0.7, r0 * 0.7)
        G.sphere(p["shrub"] if k % 3 else p["pine"], c, rr, segs=10, rings=6, scale=(1, 1, 0.8))
        G.sphere(p["shrub_l"], c + Vector((0.1 * rr, -0.15 * rr, 0.3 * rr)), rr * 0.6, segs=8, rings=5, scale=(1, 1, 0.7))
    if col:
        G.cyl(p["bark"], (b.x, b.y, b.z + h * 0.3), r0, h * 0.6, segs=6, col=True)


def preview_box(c, s, rgb, name="pv"):
    """Yalnız görüntü için düz renkli kutu (su yüzü, kıyı toprağı); glb'ye girmez."""
    col = bpy.data.collections.get("_preview")
    if col is None:
        col = bpy.data.collections.new("_preview")
        bpy.context.scene.collection.children.link(col)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(s), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(c), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new("_pv_" + name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*(K._lin(v) for v in rgb), 1)
    b.inputs["Roughness"].default_value = 0.3 if "water" in name else 0.9
    me.materials.append(m)
    o = bpy.data.objects.new("_pv_" + name, me)
    col.objects.link(o)
    PREVIEW[0] = True
    return o
