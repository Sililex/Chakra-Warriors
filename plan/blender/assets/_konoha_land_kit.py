"""Konoha çevre düzenleme (bahçe duvarı, çit, çit-çalı, park, hokora, teras saksısı, sokak merdiveni) ortak parçaları.
_konoha_new_kit (Ctx, palet, salınım) + _konoha_wall_kit (taş / bitki paleti, rampa, resheet) üstüne kurulur; onlara dokunmaz.

Kaynak: refs/konoha_kat/Barrier_around_Narutos_House.png (beyaz sıvalı alçak bahçe duvarı + kırmızı-turuncu kiremit
başlık, duvar arkasında yuvarlak çalılar), refs/konoha/Naka_Shrine.png (kırmızı torii, gri ayak kılıfı, tablet, kalın
kasagi), refs/konoha/_sheet.jpg + refs/konoha_kat/_sheet.jpg (köy arası yuvarlak koyu yeşil ağaç kümeleri),
konoha_hill_access (onaylı taş merdiven dili + taş fener tōrō).
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, "..")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import bpy, bmesh
from mathutils import Vector
import asset_kit as K
import big_kit as BK
import konoha_shop_parts as P
import _konoha_house_kit as H
import _konoha_wall_kit as W
import _konoha_new_kit as KN

UP = Vector((0, 0, 1))


def mats():
    """Ortak ek malzemeler (Ctx kurulduktan sonra çağır)."""
    w = W.pal()
    q = dict(
        stone_w=w["stone_w"], stone_w2=w["stone_w2"], stone_d=w["stone_d"], pave=w["pave"],
        grass=w["grass"], grass_d=w["grass_d"], soil=w["soil"], shrub=w["shrub"], shrub_l=w["shrub_l"],
        bark=w["bark"], glow=K.mat("M_lantern_glow_paper", (1.0, 0.90, 0.70), emit=(1.0, 0.78, 0.45)),
        rope=w["rope"],
        gravel=K.mat("M_sand_gravel_path", (0.84, 0.80, 0.70)),
        hedge=K.mat("M_foliage_hedge", (0.24, 0.42, 0.20)),
        hedge_l=K.mat("M_foliage_hedge_light", (0.34, 0.52, 0.24)),
        maple=K.mat("M_foliage_maple", (0.42, 0.62, 0.26)),
        maple_l=K.mat("M_foliage_maple_light", (0.56, 0.72, 0.32)),
        maple_r=K.mat("M_foliage_maple_red", (0.80, 0.30, 0.16)),
        maple_rl=K.mat("M_foliage_maple_orange", (0.92, 0.50, 0.20)),
        sakura=K.mat("M_foliage_sakura", (0.96, 0.56, 0.66)),
        sakura_l=K.mat("M_foliage_sakura_light", (0.98, 0.70, 0.78)),
        bark_s=K.mat("M_bark_sakura", (0.32, 0.23, 0.21)),
        fl_pink=K.mat("M_flower_pink", (0.95, 0.52, 0.66)),
        fl_white=K.mat("M_flower_white", (0.97, 0.96, 0.92)),
        fl_yellow=K.mat("M_flower_yellow", (0.98, 0.82, 0.25)),
        fl_red=K.mat("M_flower_red", (0.88, 0.20, 0.18)),
        fl_blue=K.mat("M_flower_blue", (0.45, 0.52, 0.88)),
        fl_purple=K.mat("M_flower_purple", (0.62, 0.40, 0.78)),
        stem=K.mat("M_leaf_stem", (0.30, 0.50, 0.22)),
    )
    q["glow"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.0
    return q


# ------------------------------------------------------------------ taş fener (tōrō) — konoha_hill_access ile aynı dil
def toro(G, p, q, c, s=1.0, col=True):
    x, y, z = c
    G.box(p["stone_dk"], (x, y, z + 0.1 * s), (0.7 * s, 0.7 * s, 0.2 * s), col=col)
    G.cyl(p["stone"], (x, y, z + 0.65 * s), 0.13 * s, 0.9 * s, segs=8, col=col)
    G.box(p["stone_dk"], (x, y, z + 1.15 * s), (0.6 * s, 0.6 * s, 0.12 * s))
    G.box(p["stone"], (x, y, z + 1.45 * s), (0.44 * s, 0.44 * s, 0.48 * s))
    for (dx, dy, sx, sy) in ((0, -0.225, 0.22, 0.02), (0, 0.225, 0.22, 0.02), (-0.225, 0, 0.02, 0.22), (0.225, 0, 0.02, 0.22)):
        G.box(q["glow"], (x + dx * s, y + dy * s, z + 1.46 * s), (sx * s, sy * s, 0.26 * s))
    G.hull(p["stone_dk"], [Vector((x + a * 0.42 * s, y + b * 0.42 * s, z + 1.72 * s)) for a in (-1, 1) for b in (-1, 1)] +
           [Vector((x + a * 0.42 * s, y + b * 0.42 * s, z + 1.78 * s)) for a in (-1, 1) for b in (-1, 1)] +
           [Vector((x, y, z + 2.02 * s))])
    G.sphere(p["stone"], (x, y, z + 2.1 * s), 0.08 * s, segs=8, rings=5)


# ------------------------------------------------------------------ salınan gruplar
def sway(root, name, loc, build, amp=0.015, phase=0.0, ax=None, ay=None, az=0.0, rot0=None):
    """Pivot (loc) + yerel Geo ile parça kur, hafif rüzgâr salınımı (2 sn kusursuz döngü). rot0: salınım tabanı açısı."""
    pv = BK.pivot(root, name, loc)
    if rot0 is not None:
        pv.rotation_euler = rot0
    g = BK.Geo(pv)
    build(g)
    g.flush()
    P.swing(pv, ax=amp if ax is None else ax, ay=amp * 0.8 if ay is None else ay, az=az, phase=phase)
    return pv


def tree(G, root, p, q, base, h, kind, seed, phase=0.0, amp=0.012):
    """Park ağacı -> kartlı yapısal ağaç (_flora_cards; küre taç YASAK, kullanıcı 2026-12-15).
    kind: maple (yeşil momiji), maple_red, sakura, small (genç momiji)."""
    import _flora_cards as FC
    k = {"maple": "maple_green", "maple_red": "maple_red", "sakura": "sakura", "small": "maple_young"}[kind]
    FC.tree(root, "tree_%d" % seed, k, seed, base=base, h=h, phase=phase)
    return Vector(base) + Vector((0, 0, h * 0.6))


def shrub_sway(root, p, q, base, r, seed, phase=0.0, flowers=None, amp=0.02, n=None, kind=None):
    """Çalı -> kartlı yapısal çalı (gövdeler + sürgün uçlarında yaprak kartı, çiçekliyse açelya kartları); her gövde salınır.
    r: eski yarıçap ölçüsü (boy ~ 1.6 r)."""
    import _flora_cards as FC
    k = kind or ("shrub_azalea" if flowers else "shrub_box")
    FC.tree(root, "shrub_%d" % seed, k, seed, base=base, h=max(0.45, r * 1.6), phase=phase)
    return None


def flower_patch(root, q, c, rx, ry, n, cols, seed, phase=0.0, h=0.42, amp=0.035):
    """Çiçek öbeği -> kartlı (_flora_cards.flower_clump): ot yaprağı kitlesi + çok sayıda küçük çiçekli sap kartı.
    cols: q çiçek malzemeleri (renk adına çevrilir)."""
    import _flora_cards as FC
    nm = {id(q[k]): k[3:] for k in ("fl_red", "fl_yellow", "fl_purple", "fl_pink", "fl_blue", "fl_white") if k in q}
    names = [nm.get(id(m), "white") for m in cols]
    return FC.flower_clump(root, "flowers_%d" % seed, c, rx, ry, names, seed, h=h, phase=phase, amp=amp)


def bench(G, p, c, yaw, L=1.8, back=True, legs="stone"):
    """Park bankı: taş ayaklar + ahşap çıtalı oturak (+ arkalık). yaw: oturanın baktığı yön açısı (0 = -Y)."""
    c = Vector(c)
    xa = Vector((math.cos(yaw), math.sin(yaw), 0)); fw = Vector((math.sin(yaw), -math.cos(yaw), 0))   # fw = bakış yönü
    for s in (-1, 1):
        q = c + xa * (s * (L / 2 - 0.2))
        G.obox(p["stone"] if legs == "stone" else p["wood_dk"], q + UP * 0.2, xa, fw, (0.14, 0.42, 0.4), col=True)
    for k in range(3):
        G.obox(p["wood"], c + UP * 0.43 + fw * (-0.14 + 0.14 * k), xa, fw, (L, 0.12, 0.05), col=True)
    if back:
        for s in (-1, 1):
            q = c + xa * (s * (L / 2 - 0.2)) - fw * 0.22
            G.obox(p["wood_dk"], q + UP * 0.62, xa, fw, (0.07, 0.06, 0.45))
        for k in range(2):
            G.obox(p["wood"], c - fw * 0.24 + UP * (0.62 + 0.16 * k), xa, fw, (L, 0.04, 0.1), col=True)


def hedge_seg(G, q, a, b, h, t, seed, bumps=True, col=True, flowers=None, nfl=0, res=0.28, amp=0.13, K_=12):
    """Budanmış çit -> kartlardan (_flora_cards.hedge): budanmış yüzeyde dışa taşan yaprak kartı halısı + koyu iç gövde
    (çarpışma), çiçekliyse açelya kartları, üstte salınan serbest sürgünler."""
    import _flora_cards as FC
    bloom = ("fc_leaf_azalea", [(1.0, 1.0, 1.0), (0.92, 0.9, 0.92)], 0.18) if flowers else None
    return FC.hedge(G.root, "hedge_%d" % seed, a, b, h, t, seed, col=col, bloom=bloom, dens=52.0 * min(1.0, 0.22 / res))


def plinth_stones(G, m, m_core, x0, x1, y0, y1, z0, z1, rnd, row=0.22, blen=(0.4, 0.7), proud=0.02, faces=('-Y', '+Y', '-X', '+X')):
    """Taş kaide: çekirdek kutu (çarpışmalı) + yüzlerde hafif kabarık taş bloklar (gerçek geometri)."""
    G.box(m_core, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), col=True)
    rows = max(1, int(round((z1 - z0) / row)))
    bh = (z1 - z0) / rows
    for f in faces:
        if f in ('-Y', '+Y'):
            u0, u1 = x0, x1; fy = y0 if f == '-Y' else y1; sg = -1 if f == '-Y' else 1
        else:
            u0, u1 = y0, y1; fy = x0 if f == '-X' else x1; sg = -1 if f == '-X' else 1
        for r_ in range(rows):
            u = u0 - (blen[0] * 0.5 if r_ % 2 else 0.0)
            while u < u1:
                w = rnd.uniform(*blen)
                a_, b_ = max(u, u0), min(u + w, u1)
                if b_ - a_ > 0.06:
                    zc = z0 + bh * (r_ + 0.5)
                    dd = proud * rnd.uniform(0.5, 1.0)
                    if f in ('-Y', '+Y'):
                        G.box(m, ((a_ + b_) / 2, fy + sg * dd / 2, zc), (b_ - a_ - 0.025, dd + 0.01, bh - 0.025))
                    else:
                        G.box(m, (fy + sg * dd / 2, (a_ + b_) / 2, zc), (dd + 0.01, b_ - a_ - 0.025, bh - 0.025))
                u += w


def tile_cap(G, tile, rib, ridge, x0, x1, yc, width, z_eave, rise, pitch=0.15, col=True, end_disc=True, rib_w=None):
    """Duvar başlığı: X boyunca uzanan küçük beşik kiremit (gerçek sıra çubukları + yuvarlak mahya)."""
    D = width / 2
    G.hull(tile, [(x0, yc - D, z_eave - 0.05), (x1, yc - D, z_eave - 0.05), (x0, yc + D, z_eave - 0.05), (x1, yc + D, z_eave - 0.05),
                  (x0, yc - D, z_eave), (x1, yc - D, z_eave), (x0, yc + D, z_eave), (x1, yc + D, z_eave),
                  (x0, yc, z_eave + rise), (x1, yc, z_eave + rise)], col=col)
    n = max(2, int((x1 - x0) / pitch))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        for s in (-1, 1):
            G._rib(rib, Vector((x, yc + s * 0.03, z_eave + rise - 0.01)), Vector((x, yc + s * (D + 0.015), z_eave - 0.01)), rib_w or pitch * 0.72, 0.045)
    G.cyl(ridge, ((x0 + x1) / 2, yc, z_eave + rise + 0.02), 0.055, x1 - x0 + 0.02, segs=8, axis='X')
    if end_disc:
        for x in (x0 - 0.01, x1 + 0.01):
            G.cyl(ridge, (x, yc, z_eave + rise + 0.02), 0.075, 0.03, segs=10, axis='X')
    # saçak alt kenarı (koyu gölge şeridi)
    for s in (-1, 1):
        G.box(rib, ((x0 + x1) / 2, yc + s * (D - 0.01), z_eave - 0.04), (x1 - x0, 0.03, 0.05))


# ------------------------------------------------------------------ çıktı
def finish(ctx, anim=False, views=None, closeups=(), ground_z=0.0, resheet=True, previews=()):
    """KN.finish eşdeğeri; ek olarak: zemin düzlemi ground_z'ye (sarkan sarmaşık görüntüde gömülmesin), uzun / yüksek
    parçada W.resheet ile açılar sığdırılarak yeniden çekim."""
    ctx.G.flush()
    if anim:
        P.bake_loop(ctx.name)
    P.clear_outputs(ctx.name)
    orig = K._scene_for_render

    def _sfr(r):
        out = orig(r)
        for o in bpy.data.objects:
            if o.name.startswith("_scale"):
                o.location.z += ground_z
        return out
    K._scene_for_render = _sfr
    views = views or ((35, 22), (-120, 18), (10, 62))
    K.finish(ctx.root, ctx.name, video=anim, views=views)
    K._scene_for_render = orig
    P.check_glb(ctx.name)
    H.report_tris(ctx.root)
    lo, hi = K._bounds(ctx.root)
    print("LAND_STATS", ctx.name, "lo=(%.2f,%.2f,%.2f)" % tuple(lo), "hi=(%.2f,%.2f,%.2f)" % tuple(hi))
    if resheet:
        sp = os.path.join(K.OUT_SHOT, ctx.name + ".png")
        if os.path.exists(sp):
            os.remove(sp)
        bpy.context.scene.frame_set(1)
        W.resheet(ctx.root, ctx.name, views)
    for i, (tgt, dist, yaw, pit) in enumerate(closeups):
        P.closeup(ctx.name, tgt, dist, yaw, pit, tag="close%d" % i)
