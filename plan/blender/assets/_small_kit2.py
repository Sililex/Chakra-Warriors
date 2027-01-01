"""Küçük köy kiti 2: TANI / NAMI / UZUSHIO / TETSU assetleri için ortak yardımcılar.
asset_kit / _pass_helpers / _prop_anim / _kiri_kit / _rural_kit / big_kit üstüne kurulur; onların imzalarını DEĞİŞTİRMEZ.

Kaynak: _tmp/cw02/x/cities2.txt son sütun (mimari tarif), plan/DUNYA_PLANI.md §8-9, refs/villages_small/<koy>/ (Narutopedia).
Birim metre, Z yukarı; kök orijini = ön kapı / yol önü zemini (0). -Y = ön (yol / su yönü asset başında yazılı).
Hareket tek iskelet + tek aksiyon (<asset>_loop, 240 kare = 4 sn @ 60 FPS) -> RK.finish.
"""
import sys, os, math, random
import bpy, bmesh
from mathutils import Vector, Matrix
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _rural_kit as RK
import big_kit as B

N = KK.N
R_MAX, T_STEP, LAND, RAIL_H = 0.16, 0.34, 2.4, 1.1


# ------------------------------------------------------------------ kurulum + köy paletleri
def setup(name, clim):
    K.reset()
    root = K.root(name)
    P = RK.pal(clim)
    an = KK.Anim(root, name)
    cx = RK.ctx(name)
    RK.STAIR_LOG.clear()
    return root, P, an, cx


def village(P, v):
    """Köy malzemeleri (yeni adlarla; RK.pal önbelleği ezilmez)."""
    M = K.mat
    if v == 'tani':
        # vadi taşı: sıcak gri-bej kesme taş, koyu ceviz ahşap, kurşuni kiremit (sıcak rüzgâr, alçak eğim)
        P['stone'] = M("M_tani_stone", (0.70, 0.63, 0.52)); P['stone_dk'] = M("M_tani_stone_dark", (0.50, 0.45, 0.38))
        P['mortar'] = M("M_tani_mortar", (0.80, 0.76, 0.66))
        P['wood'] = M("M_tani_wood", (0.50, 0.33, 0.20)); P['wood_dk'] = M("M_tani_wood_dark", (0.30, 0.20, 0.13))
        P['wood_lt'] = M("M_tani_wood_light", (0.70, 0.52, 0.33))
        P['roof'] = M("M_tani_roof", (0.42, 0.40, 0.40)); P['roof_rib'] = M("M_tani_roof_rib", (0.30, 0.29, 0.30))
        P['rock'] = M("M_tani_cliff", (0.62, 0.52, 0.42)); P['rock_dk'] = M("M_tani_cliff_dark", (0.46, 0.38, 0.31))
        P['glass'] = M("M_window_dark", (0.16, 0.18, 0.20), rough=0.3)
        P['shoji'] = M("M_shoji", (0.93, 0.90, 0.80), emit=(0.55, 0.45, 0.30))
        P['shoji'].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.35
    elif v == 'nami':
        # solmuş mavi kaplama (iki ton + ağarmış), eski kahve kiremit, yeni kırmızı yamalar
        P['blue'] = M("M_nami_board_blue", (0.47, 0.62, 0.70)); P['blue2'] = M("M_nami_board_blue_faded", (0.60, 0.70, 0.74))
        P['blue3'] = M("M_nami_board_blue_dark", (0.34, 0.47, 0.57))
        P['roof'] = M("M_nami_roof_old", (0.52, 0.40, 0.34)); P['roof_rib'] = M("M_nami_roof_old_rib", (0.42, 0.32, 0.27))
        P['patch'] = M("M_nami_roof_patch_red", (0.76, 0.24, 0.17)); P['patch2'] = M("M_nami_roof_patch_red2", (0.66, 0.20, 0.15))
        P['wood'] = M("M_nami_wood", (0.55, 0.50, 0.43)); P['wood_dk'] = M("M_nami_wood_dark", (0.33, 0.29, 0.25))
        P['wood_lt'] = M("M_nami_wood_light", (0.72, 0.68, 0.60)); P['pile'] = M("M_nami_pile_wet", (0.27, 0.23, 0.19), rough=0.6)
        P['concrete'] = M("M_nami_concrete", (0.74, 0.74, 0.70)); P['concrete_dk'] = M("M_nami_concrete_dark", (0.56, 0.57, 0.55))
        P['glass'] = M("M_window_dark", (0.16, 0.18, 0.20), rough=0.3)
        P['white'] = M("M_nami_white", (0.92, 0.92, 0.88))
        P['fish'] = M("M_nami_fish", (0.62, 0.66, 0.70), rough=0.4, metal=0.2)
        P['salt'] = M("M_nami_salt", (0.84, 0.86, 0.82))
    elif v == 'uzushio':
        # koyu taş çekirdek, kireç dış kat (iki ton), kiremit kırığı, kırmızı girdap; kanon harabe tonu sıcak turuncu-bej
        P['core'] = M("M_uzu_core", (0.32, 0.29, 0.29)); P['core2'] = M("M_uzu_core_rubble", (0.40, 0.36, 0.34))
        P['lime'] = M("M_uzu_lime_sand", (0.84, 0.60, 0.40)); P['lime2'] = M("M_uzu_lime_sand_dk", (0.72, 0.48, 0.32))
        P['tile'] = M("M_uzu_tile", (0.70, 0.34, 0.22)); P['tile_dk'] = M("M_uzu_tile_dark", (0.50, 0.24, 0.17))
        P['red'] = M("M_uzu_spiral_red", (0.72, 0.17, 0.13)); P['red_dk'] = M("M_uzu_red_dark", (0.48, 0.13, 0.11))
        P['wood'] = M("M_uzu_wood_grey", (0.46, 0.40, 0.34)); P['wood_dk'] = M("M_uzu_wood_old", (0.28, 0.24, 0.21))
        P['salt'] = M("M_uzu_salt", (0.92, 0.91, 0.86))
        P['mask'] = M("M_uzu_mask", (0.90, 0.88, 0.82), rough=0.5); P['mask_dk'] = M("M_uzu_mask_dark", (0.14, 0.12, 0.12))
        P['horn'] = M("M_uzu_mask_horn", (0.78, 0.66, 0.42), rough=0.5)
        P['ivy'] = M("M_uzu_ivy", (0.30, 0.42, 0.22), rough=0.95)
        P['cloth_t'] = M("M_uzu_cloth_torn", (0.62, 0.22, 0.18), rough=0.95)
        P['cloth_g'] = M("M_uzu_cloth_grey", (0.70, 0.66, 0.58), rough=0.95)
    elif v == 'tetsu':
        P['granite'] = M("M_tetsu_granite", (0.60, 0.60, 0.62)); P['granite_dk'] = M("M_tetsu_granite_dark", (0.42, 0.43, 0.46))
        P['beam'] = M("M_tetsu_beam_charcoal", (0.15, 0.15, 0.16)); P['beam2'] = M("M_tetsu_beam_charcoal2", (0.22, 0.21, 0.21))
        P['plaster'] = M("M_tetsu_plaster", (0.88, 0.88, 0.86)); P['roof'] = M("M_tetsu_roof", (0.20, 0.21, 0.24))
        P['roof_rib'] = M("M_tetsu_roof_rib", (0.14, 0.15, 0.17))
        P['snow'] = M("M_snow", (0.93, 0.95, 0.99), rough=0.7)
        P['snow_sh'] = M("M_snow_blue", (0.80, 0.86, 0.95), rough=0.7)
        P['ice'] = M("M_ice", (0.78, 0.90, 0.98), rough=0.15)
        P['glass'] = M("M_window_dark", (0.16, 0.18, 0.20), rough=0.3)
        P['shoji'] = M("M_shoji_warm", (0.95, 0.90, 0.78), emit=(1.0, 0.78, 0.50))
        P['shoji'].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.8
        P['bronze'] = M("M_bronze_bell", (0.50, 0.38, 0.22), rough=0.35, metal=0.8)
        P['banner'] = M("M_tetsu_banner", (0.82, 0.80, 0.76), rough=0.95)
        P['banner2'] = M("M_tetsu_banner_dark", (0.18, 0.19, 0.24), rough=0.95)
        K._mats.pop("_ground", None); K.mat("_ground", (0.88, 0.91, 0.95))
    return P


# ------------------------------------------------------------------ yardımcı geometri
def obj_from_bm(parent, name, bm, m, col=False, smooth=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K.mesh_obj(parent, name, bm, m, col=col, smooth=smooth)


def colonly(parent, name, center, size, rot=(0, 0, 0)):
    return RK.colonly_box(parent, name, center, size, rot=rot)


def pile(parent, name, x, y, z_top, bed, r, m, moss=None, wl=0.0, segs=6):
    """Kazık: tabana (bed) iner, suya girer; su çizgisinde yosun / midye bandı."""
    K.cyl(parent, name, (x, y, (z_top + bed) / 2), r, z_top - bed, m, segs=segs, col=True)
    if moss is not None:
        K.cyl(parent, name + "_wl", (x, y, wl + 0.05), r + 0.015, 0.45, moss, segs=segs, cap=False)


def xbrace(parent, name, a, b, z0, z1, m, w=0.1, h=0.16):
    """İki kazık arasında çapraz bağ (X)."""
    a = Vector(a); b = Vector(b)
    PH.beam(parent, name + "_a", (a.x, a.y, z0), (b.x, b.y, z1), w, h, m)
    PH.beam(parent, name + "_b", (a.x, a.y, z1), (b.x, b.y, z0), w, h, m)


def deck(parent, tag, x0, x1, y0, y1, z, ms, along='X', step=0.3, t=0.08, col=True, seed=1, gap=0.02):
    """Kalas döşeme (along yönünde uzun kalaslar) + tek çarpışma levhası. ms: malzeme listesi (yamalı ton)."""
    rnd = random.Random(seed)
    if along == 'X':
        n = max(1, int(round((y1 - y0) / step)))
        for i in range(n):
            a = y0 + (y1 - y0) * i / n; b = y0 + (y1 - y0) * (i + 1) / n
            K.box(parent, "%s_pl%d" % (tag, i), ((x0 + x1) / 2 + rnd.uniform(-0.04, 0.04), (a + b) / 2, z - t / 2 + rnd.uniform(-0.008, 0.008)),
                  (x1 - x0 + rnd.uniform(-0.05, 0.05), b - a - gap, t), ms[rnd.randrange(len(ms))])
    else:
        n = max(1, int(round((x1 - x0) / step)))
        for i in range(n):
            a = x0 + (x1 - x0) * i / n; b = x0 + (x1 - x0) * (i + 1) / n
            K.box(parent, "%s_pl%d" % (tag, i), ((a + b) / 2, (y0 + y1) / 2 + rnd.uniform(-0.04, 0.04), z - t / 2 + rnd.uniform(-0.008, 0.008)),
                  (b - a - gap, y1 - y0 + rnd.uniform(-0.05, 0.05), t), ms[rnd.randrange(len(ms))])
    if col:
        colonly(parent, tag + "_walk", ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.1), (x1 - x0, y1 - y0, 0.2))


def boards(parent, name, p0, p1, z0, z1, ms, out, board=0.24, t=0.035, seed=1, holes=(), lap=0.012, pieces=(1.4, 3.2)):
    """Yatay bindirme tahta kaplama (gerçek 3B şeritler) duvar dış çizgisi p0->p1 boyunca; out = dışa normal (x,y).
    holes = [(u0, u1, z0, z1)] kapı / pencere (u: p0'dan uzaklık). Tahtalar parça parça (yama tonları)."""
    rnd = random.Random(seed)
    p0 = Vector((p0[0], p0[1])); p1 = Vector((p1[0], p1[1])); L = (p1 - p0).length
    u = (p1 - p0).normalized(); n = Vector(out).normalized()
    yaw = math.atan2(u.y, u.x)
    rows = max(1, int(round((z1 - z0) / board))); bh = (z1 - z0) / rows
    k = 0
    for r in range(rows):
        za = z0 + r * bh; zb = za + bh
        # bu sıradaki delik aralıkları
        cuts = [(h0, h1) for (h0, h1, hz0, hz1) in holes if za < hz1 - 0.02 and zb > hz0 + 0.02]
        s = 0.0
        while s < L - 0.05:
            e = min(L, s + rnd.uniform(*pieces))
            segs = [(s, e)]
            for (h0, h1) in cuts:
                nxt = []
                for (a, b) in segs:
                    if b <= h0 or a >= h1:
                        nxt.append((a, b))
                    else:
                        if a < h0: nxt.append((a, h0))
                        if b > h1: nxt.append((h1, b))
                segs = nxt
            for (a, b) in segs:
                if b - a < 0.08:
                    continue
                c = p0 + u * ((a + b) / 2) + n * (t / 2 + lap * 0.5)
                K.box(parent, "%s_%d" % (name, k), (c.x, c.y, (za + zb) / 2 + 0.01), (b - a - 0.01, t, bh + 0.03), ms[rnd.randrange(len(ms))],
                      rot=(-0.06, 0, yaw) if abs(u.x) > abs(u.y) else (0.06 * 0, 0, yaw))
                k += 1
            s = e
    return k


def window(parent, name, c, w, h, face, P, frame_m=None, glass_m=None, depth=0.12, bars=2, sill=True):
    """Duvar yüzüne pencere: koyu cam + çerçeve + kafes çubukları. face: '-Y','+Y','-X','+X' (dış yön)."""
    fm = frame_m or P['wood_dk']; gm = glass_m or P['glass']
    x, y, z = c
    ax = face[1]; sg = 1 if face[0] == '+' else -1
    if ax == 'Y':
        K.box(parent, name + "_g", (x, y, z), (w, 0.04, h), gm)
        for i, (dx, sx) in enumerate(((-w / 2, 0.08), (w / 2, 0.08))):
            K.box(parent, "%s_fv%d" % (name, i), (x + dx, y + sg * 0.04, z), (sx, depth, h + 0.16), fm)
        for i, dz in enumerate((-h / 2, h / 2)):
            K.box(parent, "%s_fh%d" % (name, i), (x, y + sg * 0.04, z + dz), (w + 0.16, depth, 0.08), fm)
        for i in range(bars):
            K.box(parent, "%s_b%d" % (name, i), (x - w / 2 + w * (i + 1) / (bars + 1), y + sg * 0.04, z), (0.035, 0.05, h), fm)
        if sill:
            K.box(parent, name + "_s", (x, y + sg * 0.1, z - h / 2 - 0.07), (w + 0.3, 0.18, 0.06), fm)
    else:
        K.box(parent, name + "_g", (x, y, z), (0.04, w, h), gm)
        for i, dy in enumerate((-w / 2, w / 2)):
            K.box(parent, "%s_fv%d" % (name, i), (x + sg * 0.04, y + dy, z), (depth, 0.08, h + 0.16), fm)
        for i, dz in enumerate((-h / 2, h / 2)):
            K.box(parent, "%s_fh%d" % (name, i), (x + sg * 0.04, y, z + dz), (depth, w + 0.16, 0.08), fm)
        for i in range(bars):
            K.box(parent, "%s_b%d" % (name, i), (x + sg * 0.04, y - w / 2 + w * (i + 1) / (bars + 1), z), (0.05, 0.035, h), fm)
        if sill:
            K.box(parent, name + "_s", (x + sg * 0.1, y, z - h / 2 - 0.07), (0.18, w + 0.3, 0.06), fm)


def door(parent, name, c, w, h, face, P, leaf_m=None, frame_m=None):
    """Kapalı ahşap kapı (giriş etkileşim noktası) + kasa; c = eşik ortası (dış yüz)."""
    lm = leaf_m or P['wood']; fm = frame_m or P['wood_dk']
    x, y, z = c
    ax = face[1]; sg = 1 if face[0] == '+' else -1
    if ax == 'Y':
        K.box(parent, name + "_leaf", (x, y - sg * 0.04, z + h / 2), (w, 0.06, h), lm)
        for i in range(3):
            K.box(parent, "%s_rib%d" % (name, i), (x, y, z + h * (0.2 + 0.3 * i)), (w - 0.1, 0.03, 0.08), fm)
        for s in (-1, 1):
            K.box(parent, "%s_j%d" % (name, s), (x + s * (w / 2 + 0.06), y + sg * 0.02, z + h / 2), (0.12, 0.16, h), fm)
        K.box(parent, name + "_lin", (x, y + sg * 0.02, z + h + 0.07), (w + 0.4, 0.18, 0.14), fm)
    else:
        K.box(parent, name + "_leaf", (x - sg * 0.04, y, z + h / 2), (0.06, w, h), lm)
        for i in range(3):
            K.box(parent, "%s_rib%d" % (name, i), (x, y, z + h * (0.2 + 0.3 * i)), (0.03, w - 0.1, 0.08), fm)
        for s in (-1, 1):
            K.box(parent, "%s_j%d" % (name, s), (x + sg * 0.02, y + s * (w / 2 + 0.06), z + h / 2), (0.16, 0.12, h), fm)
        K.box(parent, name + "_lin", (x + sg * 0.02, y, z + h + 0.07), (0.18, w + 0.4, 0.14), fm)


def rock_mass(parent, name, c, size, m, seed=1, sub=2, rough=0.18, flat_top=None, col=True, bottom=None):
    """Düzensiz kaya kütlesi (ikosfer, gürültülü, ölçekli). flat_top: üstü bu kotta düzlenir (yürünen kaya).
    bottom: altı bu kota kadar uzar (havada kaya yok)."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    for v in bm.verts:
        p = v.co
        d = 1.0 + rough * (math.sin(3.1 * p.x + ph[0]) * math.sin(2.7 * p.y + ph[1]) + 0.6 * math.sin(4.3 * p.z + ph[2]) * math.cos(3.7 * p.x + ph[3])
                           + 0.4 * math.sin(6.1 * p.y + ph[4]))
        v.co = Vector((p.x * size[0] / 2 * d, p.y * size[1] / 2 * d, p.z * size[2] / 2 * d)) + Vector(c)
    if flat_top is not None:
        for v in bm.verts:
            if v.co.z > flat_top:
                v.co.z = flat_top + (v.co.z - flat_top) * 0.04
    if bottom is not None:
        for v in bm.verts:
            if v.co.z < c[2]:
                t = (c[2] - v.co.z) / (size[2] / 2)
                v.co.z = c[2] - (c[2] - bottom) * min(1.0, t * 1.05)
    return obj_from_bm(parent, name, bm, m, col=col)


def rubble(parent, name, center, spread, n, seed, mats, z=0.0, size=(0.12, 0.45), shards=None, nshard=0, flat=0.55):
    """Yerde yatan moloz: her taş tabanı z'de (havada taş yok), yassı; kiremit kırıkları düz yatar."""
    rnd = random.Random(seed)
    cx, cy = center[0], center[1]
    sx, sy = (spread, spread) if not isinstance(spread, tuple) else spread
    out = []
    for i in range(n):
        r = rnd.uniform(*size)
        q = (cx + rnd.uniform(-sx, sx), cy + rnd.uniform(-sy, sy))
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
        sxr, syr = rnd.uniform(0.8, 1.4), rnd.uniform(0.7, 1.2)
        for v in bm.verts:
            v.co.x *= sxr; v.co.y *= syr; v.co.z *= flat
            v.co += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.5, 0.5))) * r * 0.15
        zmin = min(v.co.z for v in bm.verts)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rnd.uniform(0, 6.28), 3, 'Z'), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(q[0], q[1], z - zmin - r * 0.12), verts=bm.verts)   # biraz gömülü
        out.append(obj_from_bm(parent, "%s_%d" % (name, i), bm, mats[rnd.randrange(len(mats))]))
    for i in range(nshard):
        q = (cx + rnd.uniform(-sx, sx), cy + rnd.uniform(-sy, sy))
        w = rnd.uniform(0.18, 0.32)
        K.box(parent, "%s_sh%d" % (name, i), (q[0], q[1], z + 0.02), (w, w * 1.3, 0.035), shards[rnd.randrange(len(shards))],
              rot=(rnd.uniform(-0.08, 0.08), rnd.uniform(-0.08, 0.08), rnd.uniform(0, 3.14)))
    return out


# ------------------------------------------------------------------ yıkık duvar (kapalı kırık yüzler, çekirdek + kireç kat)
def _wall_piece(bm, M, u0, u1, zb_fn, zt_fn, w0, w1, n):
    """Yerel (u, w, z) prizması: alt z = zb_fn(u), üst z = zt_fn(u), kalınlık w0..w1; M = dünya dönüşümü."""
    us = [u0 + (u1 - u0) * i / n for i in range(n + 1)]
    prof = [(u, zb_fn(u)) for u in us] + [(u, zt_fn(u)) for u in reversed(us)]
    f_ = [bm.verts.new(M @ Vector((u, w0, z))) for u, z in prof]
    b_ = [bm.verts.new(M @ Vector((u, w1, z))) for u, z in prof]
    m = len(prof)
    bm.faces.new(f_[::-1]); bm.faces.new(b_)
    for i in range(m):
        j = (i + 1) % m
        bm.faces.new([f_[i], f_[j], b_[j], b_[i]])


def ruin_wall(parent, name, p0, p1, z0, top, t, P, holes=(), seed=1, coat=('lime', 'lime2'), coat_t=0.05, coat_sides=(1, -1),
              core='core', shards=True, col=True, coat_drop=(0.15, 0.7), patch=(0.6, 1.6), missing=0.22):
    """Yıkık duvar: koyu taş çekirdek (kalınlık t) + iki yüzde kireç dış kat; üst kenar 'top' profili [(u, z), ...] (kırık).
    Kireç kat panel panel, üstü çekirdekten aşağıda kırık (katman görünür), bazı paneller düşmüş (çekirdek açıkta).
    holes = [(u0, u1, z0, z1)] kapı / pencere gözleri. Kırık yüzler kapalı prizma. Döndürür: (çekirdek nesneleri, üst fn)."""
    rnd = random.Random(seed)
    p0 = Vector(p0[:2]); p1 = Vector(p1[:2]); L = (p1 - p0).length
    u = (p1 - p0).normalized(); yaw = math.atan2(u.y, u.x)
    M = Matrix.Translation(Vector((p0.x, p0.y, 0))) @ Matrix.Rotation(yaw, 4, 'Z')
    top = sorted(top)

    def zt(x):
        if x <= top[0][0]: return top[0][1]
        for (a, za), (b, zb) in zip(top[:-1], top[1:]):
            if a <= x <= b:
                return za + (zb - za) * (x - a) / max(1e-6, b - a)
        return top[-1][1]
    # kesim noktaları: deliklerin kenarları + profil kırıkları
    brk = sorted(set([0.0, L] + [h[0] for h in holes] + [h[1] for h in holes]))
    objs = []
    bm = bmesh.new()
    for a, b in zip(brk[:-1], brk[1:]):
        if b - a < 0.02:
            continue
        mid = (a + b) / 2
        hin = [h for h in holes if h[0] <= mid <= h[1]]
        n = max(2, int((b - a) / 0.35))
        if hin:
            h = hin[0]
            if h[2] > z0 + 0.02:
                _wall_piece(bm, M, a, b, lambda x: z0, lambda x, hz=h[2]: hz, -t / 2, t / 2, 1)
            if zt(mid) > h[3] + 0.12:
                _wall_piece(bm, M, a, b, lambda x, hz=h[3]: hz, zt, -t / 2, t / 2, n)
        else:
            _wall_piece(bm, M, a, b, lambda x: z0, zt, -t / 2, t / 2, n)
    objs.append(obj_from_bm(parent, name + "_core", bm, P[core], col=col))
    # kireç kat: paneller
    for side in coat_sides:
        s = 0.0; k = 0
        bm = bmesh.new()
        while s < L - 0.1:
            e = min(L, s + rnd.uniform(*patch))
            if rnd.random() > missing:
                drop = rnd.uniform(*coat_drop)
                lo = z0 + (rnd.uniform(0.0, 0.5) if rnd.random() < 0.25 else 0.0)
                brk2 = sorted(set([s, e] + [h[0] for h in holes if s < h[0] < e] + [h[1] for h in holes if s < h[1] < e]))
                for a, b in zip(brk2[:-1], brk2[1:]):
                    mid = (a + b) / 2
                    hin = [h for h in holes if h[0] <= mid <= h[1]]
                    jit = [rnd.uniform(-0.12, 0.12) for _ in range(12)]
                    ztop = lambda x, d=drop, jit=jit, a=a, b=b: zt(x) - d - 0.1 * jit[int((x - a) / max(1e-6, b - a) * 10.99)]
                    n = max(2, int((b - a) / 0.3))
                    w0, w1 = (t / 2, t / 2 + coat_t) if side > 0 else (-t / 2 - coat_t, -t / 2)
                    if hin:
                        h = hin[0]
                        if h[2] > lo + 0.05:
                            _wall_piece(bm, M, a, b, lambda x, lo=lo: lo, lambda x, hz=h[2]: min(hz, zt(x) - 0.05), w0, w1, 1)
                        if ztop(mid) > h[3] + 0.15:
                            _wall_piece(bm, M, a, b, lambda x, hz=h[3]: hz, ztop, w0, w1, n)
                    elif ztop(mid) > lo + 0.2:
                        _wall_piece(bm, M, a, b, lambda x, lo=lo: lo, ztop, w0, w1, n)
            s = e; k += 1
        objs.append(obj_from_bm(parent, "%s_coat%d" % (name, side), bm, P[coat[0] if side > 0 else coat[1]]))
    # kırık üstte kalan kiremit / saçak taşı sırası (yalnız üst kenar yüksek kalan yerlerde)
    if shards:
        bm = bmesh.new()
        for i in range(int(L / 0.32)):
            x = 0.16 + i * 0.32
            if zt(x) > z0 + 2.6 and rnd.random() < 0.35:
                c = M @ Vector((x, rnd.uniform(-0.05, 0.05), zt(x) + 0.03))
                bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(yaw + rnd.uniform(-0.3, 0.3), 4, 'Z') @
                                      Matrix.Rotation(rnd.uniform(-0.25, 0.25), 4, 'X') @ Matrix.Diagonal(Vector((0.26, 0.2, 0.05, 1))))
        if bm.verts:
            objs.append(obj_from_bm(parent, name + "_tilebits", bm, P['tile']))
        else:
            bm.free()
    return objs, zt


def lintel(parent, name, p0, p1, u0, u1, z, t, m, d=0.22):
    """Delik üstü taş lento (duvar boyunca)."""
    p0 = Vector(p0[:2]); p1 = Vector(p1[:2]); u = (p1 - p0).normalized(); yaw = math.atan2(u.y, u.x)
    c = p0 + u * ((u0 + u1) / 2)
    K.box(parent, name, (c.x, c.y, z + d / 2), (u1 - u0 + 0.5, t + 0.1, d), m, rot=(0, 0, yaw))


# ------------------------------------------------------------------ girdap (うず) kabartma
def spiral(parent, name, c, ax_u, ax_v, ax_n, r_out, turns, w, depth, m, r_in=0.05, n=None, arms=1, phase=0.0, taper=True):
    """Yüzeye kabartma girdap şeridi: arşimet sarmalı, gerçek kalınlık (depth, ax_n yönünde dışa)."""
    c = Vector(c); U = Vector(ax_u).normalized(); V = Vector(ax_v).normalized(); Nn = Vector(ax_n).normalized()
    n = n or int(28 * turns)
    bm = bmesh.new()
    for arm in range(arms):
        rings = []
        for i in range(n + 1):
            t = i / n
            ang = phase + 2 * math.pi * turns * t + 2 * math.pi * arm / arms
            r = r_in + (r_out - r_in) * t
            ww = w * (0.45 + 0.55 * t) if taper else w
            d = U * math.cos(ang) + V * math.sin(ang)
            p = c + d * r
            rings.append([bm.verts.new(p - d * ww / 2), bm.verts.new(p + d * ww / 2),
                          bm.verts.new(p + d * ww / 2 + Nn * depth), bm.verts.new(p - d * ww / 2 + Nn * depth)])
        for i in range(n):
            a, b = rings[i], rings[i + 1]
            for k in range(4):
                bm.faces.new([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]])
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    return obj_from_bm(parent, name, bm, m)


# ------------------------------------------------------------------ kalın kar çatı, köşeleri kalkık (Tetsu)
def curl_roof(parent, name, x0, x1, y0, y1, z_eave, pitch, ov, P, curl=0.55, cz=2.2, thick=0.32, kind='hip', snow=0.3, lee=0.25,
              snow_inset=0.25, nx=26, ny=18, col=True, m=None, ms=None, gable_frac=0.0):
    """Kalın çatı kabuğu: kalça (hip) ya da kırma-beşik (irimoya: gable_frac>0, mahya uçlarında küçük alın) yüzey ızgarası,
    saçak köşeleri yukarı kıvrık (curl, köşeden cz metrede söner); üstte rüzgâraltında (+Y) kalınlaşan kar örtüsü.
    Döndürür: mahya kotu (kar dahil)."""
    m = m or P['roof']; ms = ms or P.get('snow')
    X0, X1, Y0, Y1 = x0 - ov, x1 + ov, y0 - ov, y1 + ov
    tp = math.tan(math.radians(pitch))
    ze = z_eave - ov * tp
    hx = (X1 - X0) / 2; hy = (Y1 - Y0) / 2
    ridge_axis_x = hx >= hy

    def h(x, y):
        dx = min(x - X0, X1 - x); dy = min(y - Y0, Y1 - y)
        if kind == 'hip':
            d = min(dx, dy)
        else:   # beşik: yalnız uzun kenarlara eğim
            d = dy if ridge_axis_x else dx
        if gable_frac > 0 and kind == 'hip':
            # irimoya: kalça yüksekliği sınırlı, üstü beşik
            short = hy if ridge_axis_x else hx
            d = min(d, short) if (dx if ridge_axis_x else dy) > short * gable_frac else d
        base = ze + tp * d
        # köşe kıvrımı
        qx = max(0.0, 1.0 - dx / cz); qy = max(0.0, 1.0 - dy / cz)
        corner = qx * qy
        edge = max(0.0, 1.0 - min(dx, dy) / (cz * 0.8))
        lift = curl * (corner ** 1.5) * edge
        # tüm saçakta hafif içbükey (Japon eğrisi)
        sag = 0.12 * curl * max(0.0, 1.0 - min(dx, dy) / 1.2) * (1.0 - corner)
        return base + lift - sag * 0.3

    def surf(z_off_fn, X0_, X1_, Y0_, Y1_, nx_, ny_):
        g = []
        for j in range(ny_ + 1):
            y = Y0_ + (Y1_ - Y0_) * j / ny_
            row = []
            for i in range(nx_ + 1):
                x = X0_ + (X1_ - X0_) * i / nx_
                row.append((x, y, h(x, y) + z_off_fn(x, y)))
            g.append(row)
        return g

    def shell(nm, top_g, bot_g, mat, col_):
        bm = bmesh.new()
        T = [[bm.verts.new(p) for p in row] for row in top_g]
        Bt = [[bm.verts.new(p) for p in row] for row in bot_g]
        ny_ = len(T) - 1; nx_ = len(T[0]) - 1
        for j in range(ny_):
            for i in range(nx_):
                bm.faces.new([T[j][i], T[j][i + 1], T[j + 1][i + 1], T[j + 1][i]])
                bm.faces.new([Bt[j][i], Bt[j + 1][i], Bt[j + 1][i + 1], Bt[j][i + 1]])
        ring_t = [T[0][i] for i in range(nx_ + 1)] + [T[j][nx_] for j in range(1, ny_ + 1)] + [T[ny_][i] for i in range(nx_ - 1, -1, -1)] + \
                 [T[j][0] for j in range(ny_ - 1, 0, -1)]
        ring_b = [Bt[0][i] for i in range(nx_ + 1)] + [Bt[j][nx_] for j in range(1, ny_ + 1)] + [Bt[ny_][i] for i in range(nx_ - 1, -1, -1)] + \
                 [Bt[j][0] for j in range(ny_ - 1, 0, -1)]
        for k in range(len(ring_t)):
            l = (k + 1) % len(ring_t)
            bm.faces.new([ring_t[k], ring_b[k], ring_b[l], ring_t[l]])
        return obj_from_bm(parent, nm, bm, mat, col=col_, smooth=False)

    def ring_surf(z_off_fn, X0_, X1_, Y0_, Y1_):
        """Kalça çatı: eşmerkezli dikdörtgen halkalar (köşeler mahya çizgisinde) -> mahya / kırma çizgileri tam kenar, testere yok."""
        dmax = min(X1_ - X0_, Y1_ - Y0_) / 2 * 0.995
        nr = max(5, int(dmax / 0.7))
        nsx = max(3, int((X1_ - X0_) / 1.4)); nsy = max(3, int((Y1_ - Y0_) / 1.4))
        rows = []
        for k in range(nr + 1):
            d = dmax * k / nr
            xa, xb, ya, yb = X0_ + d, X1_ - d, Y0_ + d, Y1_ - d
            pts = [(xa + (xb - xa) * i / nsx, ya) for i in range(nsx)] + [(xb, ya + (yb - ya) * i / nsy) for i in range(nsy)] + \
                  [(xb - (xb - xa) * i / nsx, yb) for i in range(nsx)] + [(xa, yb - (yb - ya) * i / nsy) for i in range(nsy)]
            rows.append([(x, y, h(x, y) + z_off_fn(x, y)) for x, y in pts])
        return rows

    def ring_shell(nm, top_r, bot_r, mat, col_):
        bm = bmesh.new()
        T = [[bm.verts.new(p) for p in row] for row in top_r]
        Bt = [[bm.verts.new(p) for p in row] for row in bot_r]
        n_ = len(T[0])
        for j in range(len(T) - 1):
            for i in range(n_):
                i2 = (i + 1) % n_
                bm.faces.new([T[j][i], T[j][i2], T[j + 1][i2], T[j + 1][i]])
                bm.faces.new([Bt[j][i], Bt[j + 1][i], Bt[j + 1][i2], Bt[j][i2]])
        for (rt, rb) in ((T[0], Bt[0]), (T[-1], Bt[-1])):
            for i in range(n_):
                i2 = (i + 1) % n_
                bm.faces.new([rt[i], rb[i], rb[i2], rt[i2]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return obj_from_bm(parent, nm, bm, mat, col=col_, smooth=False)

    use_ring = (kind == 'hip')
    if use_ring:
        top = ring_surf(lambda x, y: thick, X0, X1, Y0, Y1)
        bot = ring_surf(lambda x, y: 0.0, X0, X1, Y0, Y1)
        o = ring_shell(name, top, bot, m, col)
    else:
        top = surf(lambda x, y: thick, X0, X1, Y0, Y1, nx, ny)
        bot = surf(lambda x, y: 0.0, X0, X1, Y0, Y1, nx, ny)
        o = shell(name, top, bot, m, col)
    # saçak alnı (kalın kesit, koyu) + mahya
    zr = max(p[2] for row in top for p in row)
    if ms is not None and snow > 0:
        si = snow_inset
        yc = (Y0 + Y1) / 2; xc = (X0 + X1) / 2

        def depth(x, y):
            dx = min(x - X0, X1 - x); dy = min(y - Y0, Y1 - y)
            e = min(1.0, min(dx, dy) / 0.9)
            leeside = (y - yc) / hy if ridge_axis_x else (y - yc) / hy * 0.6
            return thick + 0.03 + (snow + lee * max(0.0, leeside)) * (0.35 + 0.65 * e)
        if use_ring:
            stop = ring_surf(depth, X0 + si, X1 - si, Y0 + si, Y1 - si)
            sbot = ring_surf(lambda x, y: thick - 0.02, X0 + si, X1 - si, Y0 + si, Y1 - si)
            ring_shell(name + "_snow", stop, sbot, ms, False)
        else:
            stop = surf(depth, X0 + si, X1 - si, Y0 + si, Y1 - si, nx, ny)
            sbot = surf(lambda x, y: thick - 0.02, X0 + si, X1 - si, Y0 + si, Y1 - si, nx, ny)
            shell(name + "_snow", stop, sbot, ms, False)
        zr = max(p[2] for row in stop for p in row)
    return zr, h


# ------------------------------------------------------------------ oyma korkuluk (Tani balkonu)
def carved_rail(parent, name, p0, p1, z, P, h=RAIL_H, m=None, panel=1.15, seed=1):
    """Oyma ahşap korkuluk: dikmeler + üst / alt kuşak + her panelde açık oyma (çember + baklava + yaprak dilimleri, gerçek 3B)."""
    m = m or P['wood_dk']; mc = P.get('wood_lt', m)
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0; L = Vector((d.x, d.y)).length; u = Vector((d.x, d.y, 0)).normalized(); yaw = math.atan2(u.y, u.x)
    n = max(1, int(round(L / panel)))
    for i in range(n + 1):
        q = p0 + d * (i / n)
        K.box(parent, "%s_p%d" % (name, i), (q.x, q.y, z + h / 2), (0.11, 0.11, h + 0.06), m)
        K.box(parent, "%s_pc%d" % (name, i), (q.x, q.y, z + h + 0.07), (0.15, 0.15, 0.08), m)
    for zz, hh in ((z + h - 0.04, 0.08), (z + 0.12, 0.07)):
        PH.beam(parent, "%s_r%d" % (name, int(zz * 100)), (p0.x, p0.y, zz), (p1.x, p1.y, zz), 0.1, hh, m)
    PH.beam(parent, name + "_mid", (p0.x, p0.y, z + 0.62), (p1.x, p1.y, z + 0.62), 0.06, 0.05, m)
    # paneller: alt kuşak ile orta kuşak arasında oyma
    for i in range(n):
        a = p0 + d * (i / n); b = p0 + d * ((i + 1) / n)
        c = (a + b) / 2
        pw = L / n - 0.16
        ph_ = 0.4; zc = z + 0.37
        # çerçeve içinde çember (12 segment halka) + dört baklava + ortada göz
        bm = bmesh.new()
        r = min(pw, ph_) * 0.42
        seg = 8
        for k in range(seg):
            a0 = 2 * math.pi * k / seg; a1 = 2 * math.pi * (k + 1) / seg
            for rr in ((r, r - 0.04),):
                pass
            q = [Vector((math.cos(a0) * r, 0, math.sin(a0) * r)), Vector((math.cos(a1) * r, 0, math.sin(a1) * r)),
                 Vector((math.cos(a1) * (r - 0.04), 0, math.sin(a1) * (r - 0.04))), Vector((math.cos(a0) * (r - 0.04), 0, math.sin(a0) * (r - 0.04)))]
            vf = [bm.verts.new(p + Vector((0, -0.025, 0))) for p in q]
            vb = [bm.verts.new(p + Vector((0, 0.025, 0))) for p in q]
            bm.faces.new(vf); bm.faces.new(vb[::-1])
            for e in range(4):
                bm.faces.new([vf[e], vb[e], vb[(e + 1) % 4], vf[(e + 1) % 4]])
        for k in range(4):   # baklavalar (köşelere doğru)
            ang = math.pi / 4 + k * math.pi / 2
            ctr = Vector((math.cos(ang) * (pw / 2 - 0.08), 0, math.sin(ang) * (ph_ / 2 - 0.07)))
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(ctr) @ Matrix.Rotation(math.pi / 4, 4, 'Y') @ Matrix.Diagonal(Vector((0.08, 0.05, 0.08, 1))))
        # yatay yaprak dilimleri (çemberin iki yanına)
        for s in (-1, 1):
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((s * (r + 0.1), 0, 0))) @ Matrix.Diagonal(Vector((0.18, 0.05, 0.05, 1))))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal(Vector((0.07, 0.05, 0.07, 1))))
        # dikey bağ çubukları (çemberi kuşaklara bağlar: oyma havada durmasın)
        for s in (-1, 1):
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((0, 0, s * (r + (ph_ / 2 - r) / 2)))) @ Matrix.Diagonal(Vector((0.05, 0.05, ph_ / 2 - r + 0.02, 1))))
        for s in (-1, 1):
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector((s * (pw / 2 + 0.01), 0, 0))) @ Matrix.Diagonal(Vector((0.05, 0.05, ph_, 1))))
        bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector((c.x, c.y, zc))) @ Matrix.Rotation(yaw, 4, 'Z'), verts=bm.verts)
        obj_from_bm(parent, "%s_pan%d" % (name, i), bm, mc)
    PH.rail_col(parent, name + "_c", [Vector((p0.x, p0.y, z)), Vector((p1.x, p1.y, z))], h=h)


# ------------------------------------------------------------------ helezon merdiven (dış, kule çevresinde)
def helix_stair(parent, name, cx, cy, r_in, r_out, z0, z1, a0, P, m=None, m_side=None, max_n=12, landing=LAND, rails=True,
                sign=1, post_m=None):
    """Kule dışında helezon merdiven: rıht <=0,16, basış 0,34 (yürüme çizgisi = orta yarıçap), her <=12 rıhtta 2,4 m düz
    sahanlık (yay boyu). Basamaklar duvara gömülü konsol taş; dış kenarda 1,1 m korkuluk; altında kesintisiz helezon rampa
    (-colonly). Döndürür: (bitiş açısı, rıht sayısı, R)."""
    m = m or P['stone']; ms = m_side or P['stone_dk']; pm = post_m or P['wood_dk']
    rm = (r_in + r_out) / 2
    n = int(math.ceil((z1 - z0) / R_MAX - 1e-6)); R = (z1 - z0) / n
    dA = T_STEP / rm * sign
    dL = landing / rm * sign
    fl = RK.split_risers(n, max_n)
    a = a0; z = z0
    path = []     # (açı, kot) yürüme çizgisi örnekleri (rampa + korkuluk)
    path.append((a, z))
    bm = bmesh.new()
    for fi, m_n in enumerate(fl):
        for j in range(m_n):
            z_top = z + R
            aa, ab = a, a + dA
            pts = []
            for rr in (r_in - 0.15, r_out):
                pass
            # basamak: halka dilimi prizması, üst z_top, kalınlık 0,22 (konsol)
            seg = 3
            ring = []
            for k in range(seg + 1):
                t = aa + (ab - aa) * k / seg
                ring.append((math.cos(t), math.sin(t)))
            poly = [(cx + (r_in - 0.2) * c, cy + (r_in - 0.2) * s) for c, s in ring] + [(cx + r_out * c, cy + r_out * s) for c, s in reversed(ring)]
            vb = [bm.verts.new((x, y, z_top - 0.24)) for x, y in poly]
            vt = [bm.verts.new((x, y, z_top)) for x, y in poly]
            bm.faces.new(vb[::-1]); bm.faces.new(vt)
            for e in range(len(poly)):
                f = (e + 1) % len(poly)
                bm.faces.new([vb[e], vb[f], vt[f], vt[e]])
            a = ab; z = z_top
            path.append((a, z))
        if fi < len(fl) - 1:
            # sahanlık: düz yay dilimi
            aa, ab = a, a + dL
            seg = 8
            ring = [(math.cos(aa + (ab - aa) * k / seg), math.sin(aa + (ab - aa) * k / seg)) for k in range(seg + 1)]
            poly = [(cx + (r_in - 0.2) * c, cy + (r_in - 0.2) * s) for c, s in ring] + [(cx + r_out * c, cy + r_out * s) for c, s in reversed(ring)]
            vb = [bm.verts.new((x, y, z - 0.3)) for x, y in poly]
            vt = [bm.verts.new((x, y, z)) for x, y in poly]
            bm.faces.new(vb[::-1]); bm.faces.new(vt)
            for e in range(len(poly)):
                f = (e + 1) % len(poly)
                bm.faces.new([vb[e], vb[f], vt[f], vt[e]])
            for k in range(1, seg + 1):
                path.append((aa + (ab - aa) * k / seg, z))
            a = ab
    obj_from_bm(parent, name + "_steps", bm, m, col=True)
    # rampa (-colonly): yürüme çizgisi boyunca ince helezon şerit
    bm = bmesh.new()
    prev = None
    for (aa, zz) in path:
        c, s = math.cos(aa), math.sin(aa)
        v = [bm.verts.new((cx + r_in * c, cy + r_in * s, zz)), bm.verts.new((cx + r_out * c, cy + r_out * s, zz)),
             bm.verts.new((cx + r_out * c, cy + r_out * s, zz - 0.25)), bm.verts.new((cx + r_in * c, cy + r_in * s, zz - 0.25))]
        if prev:
            for e in range(4):
                bm.faces.new([prev[e], prev[(e + 1) % 4], v[(e + 1) % 4], v[e]])
        else:
            bm.faces.new(v[::-1])
        prev = v
    bm.faces.new(prev)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + "_ramp"); bm.to_mesh(me); bm.free()
    K._link(bpy.data.objects.new(name + "_ramp-colonly", me), parent)
    # korkuluk: dış kenar, dikmeler ~1,1 m arayla + üst tutamak boru + orta kuşak
    if rails:
        rr = r_out - 0.06
        top_pts = []; mid_pts = []; col_pts = []
        acc = 0.0; lastp = None; k = 0
        for (aa, zz) in path:
            p = Vector((cx + rr * math.cos(aa), cy + rr * math.sin(aa), zz))
            top_pts.append(p + Vector((0, 0, RAIL_H))); mid_pts.append(p + Vector((0, 0, 0.55)))
            col_pts.append(p)
            if lastp is not None:
                acc += (p - lastp).length
            if lastp is None or acc > 1.1:
                K.box(parent, "%s_post%d" % (name, k), (p.x, p.y, zz + RAIL_H / 2), (0.08, 0.08, RAIL_H), pm); k += 1; acc = 0.0
            lastp = p
        A.tube(parent, name + "_hand", top_pts, 0.04, pm, segs=6)
        A.tube(parent, name + "_midr", mid_pts, 0.025, pm, segs=5)
        PH.rail_col(parent, name + "_rc", col_pts, h=RAIL_H)
    RK.STAIR_LOG.append((name, n, round(R, 3), fl, round(z0, 2), round(z1, 2)))
    return a, n, R


# ------------------------------------------------------------------ yırtık bez (Uzushio) + bayrak
def torn_cloth(parent, name, w, h, nu, nv, m, origin, seed=1, tear=0.45, holes=2, thick=0.006):
    """Asılı yırtık bez: alt kenar dişli (sütun sütun farklı boy), içinde birkaç delik."""
    rnd = random.Random(seed)
    cut = [rnd.uniform(1.0 - tear, 1.0) for _ in range(nu)]
    hole_set = set()
    for _ in range(holes):
        hi = rnd.randrange(1, nu - 1); hj = rnd.randrange(1, max(2, nv - 2))
        hole_set.add((hi, hj))

    def fn(uu, vv):
        i = min(nu - 1, int(uu * nu)); j = min(nv - 1, int(vv * nv))
        if vv > cut[i] or (i, j) in hole_set:
            return -1
        return 0
    return A.cloth(parent, name, w, h, nu, nv, [m], mat_fn=fn, thick=thick, origin=origin)


def rotate_z(an, name, pivot, objs, turns=1, sign=1):
    """Dönen parça (fener mercek davulu): Z ekseninde N karede tam tur(lar) -> kusursuz döngü."""
    pv = Vector(pivot)
    an.bone(name, pv, pv + Vector((0, 0, 0.5)), None, roll=(0, 1, 0))
    for o in objs:
        an.binds.append(("rigid", o, name))

    def pose(f, ph, out, name=name):
        # kemik yerel Y = dünya +Z: kemik ekseni etrafında dönüş = rotation_euler Y
        out[name] = (0.0, sign * turns * ph, 0.0)
    an.pose(pose)
    return name


def bob(an, name, pivot, objs, heave=0.06, roll=2.5, pitch=1.2, k=(1, 1, 2), phase=0.0):
    """Suda yüzen gövde: inip kalkar + yalpalar (kemik ekseni +Z)."""
    pv = Vector(pivot)
    an.bone(name, pv, pv + Vector((0, 0, 0.5)), None, roll=(0, 1, 0))
    for o in objs:
        an.binds.append(("rigid", o, name))

    def pose(f, ph, out, name=name):
        # kemik yerel: Y = dünya Z, X = dünya X, Z = dünya -Y  (roll (0,1,0) -> kemik Z ~ dünya +Y)
        out[name] = {'rot': (math.radians(pitch) * math.sin(k[1] * ph + phase + 1.1), 0.0, math.radians(roll) * math.sin(k[0] * ph + phase)),
                     'loc': (0.0, heave * math.sin(k[2] * ph + phase * 2), 0.0)}
    an.pose(pose)
    return name


def foam_ring(parent, an, name, x, y, r, P, wl=0.0, k=2, phase=0.0, amp=0.05, segs=10):
    """Kazık / ayak dibinde köpük halkası: dalga gelince kabarır, çekilince incelir (gerçek ince halka, kart değil)."""
    bm = bmesh.new()
    rings = []
    for rr, zz in ((r * 0.98, 0.0), (r * 1.25, 0.035), (r * 1.6, 0.0)):
        rings.append([bm.verts.new((x + rr * math.cos(2 * math.pi * q / segs), y + rr * math.sin(2 * math.pi * q / segs), wl + zz)) for q in range(segs)])
    for a in range(2):
        for q in range(segs):
            bm.faces.new([rings[a][q], rings[a][(q + 1) % segs], rings[a + 1][(q + 1) % segs], rings[a + 1][q]])
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.012)
    o = obj_from_bm(parent, name, bm, P['foam'])
    pv = Vector((x, y, wl))
    an.rigid(name, pv, [o])          # kemik dünya eksenli (kuyruk +Y): 'mat' pozu doğrudan konum + ölçek

    def pose(f, ph, out, name=name):
        w = math.sin(k * ph + phase)
        s = 1.0 + 0.22 * w
        out[name] = {'mat': Matrix.Translation(pv + Vector((0, 0, amp * w))), 'scale': (s, s, max(0.4, 0.9 + 0.3 * w))}
    an.pose(pose)
    return o


def hang(an, parent, name, top, objs, amp=(6.0, 3.0), k=(1, 1), phase=0.0, length=0.4):
    """Asılı katı parça salınımı (KK.Anim.sway kısayolu)."""
    return an.sway(name, top, objs, amp=amp, k=k, phase=(phase, phase + 1.3), length=length)


def snow_drift(parent, name, p0, p1, z, depth, height, m, out=(0, 1), seed=1, n=6):
    """Duvar dibinde rüzgâraltı kar birikintisi (duvara yaslı yumuşak kama; dış yönü 'out')."""
    rnd = random.Random(seed)
    p0 = Vector(p0[:2]); p1 = Vector(p1[:2]); u = (p1 - p0); L = u.length; u.normalize(); o = Vector(out).normalized()
    bm = bmesh.new()
    nu = max(3, int(L / 0.6)); nv = 4
    grid = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            t = i / nu; s = j / nv
            hh = height * (1 - s) ** 1.6 * (0.75 + 0.25 * math.sin(t * 9 + seed)) * min(1.0, 6 * t, 6 * (1 - t))
            q = p0 + u * (L * t) + o * (depth * s * (0.85 + 0.15 * math.sin(t * 7 + seed)))
            row.append(bm.verts.new((q.x, q.y, z + hh)))
        grid.append(row)
    base = [[bm.verts.new((v.co.x, v.co.y, z - 0.02)) for v in row] for row in grid]
    for j in range(nv):
        for i in range(nu):
            bm.faces.new([grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]])
            bm.faces.new([base[j][i], base[j + 1][i], base[j + 1][i + 1], base[j][i + 1]])
    # kenarlar
    def edge(a, b):
        for k in range(len(a) - 1):
            bm.faces.new([a[k], b[k], b[k + 1], a[k + 1]])
    edge([grid[0][i] for i in range(nu + 1)], [base[0][i] for i in range(nu + 1)])
    edge([grid[nv][i] for i in range(nu + 1)], [base[nv][i] for i in range(nu + 1)])
    edge([grid[j][0] for j in range(nv + 1)], [base[j][0] for j in range(nv + 1)])
    edge([grid[j][nu] for j in range(nv + 1)], [base[j][nu] for j in range(nv + 1)])
    return obj_from_bm(parent, name, bm, m, smooth=True)


def oni_mask(parent, name, c, yaw, P, s=0.32, seed=1):
    """Uzumaki maske odası maskesi (kanon: boynuzlu, farklı yüz ifadeli oni maskeleri): oval yüz kabuğu + iki boynuz +
    göz / kaş / ağız oyukları (koyu) + askı çivisi. c = duvar yüzündeki merkez, yaw = duvar dış normal yönü (Z açısı)."""
    rnd = random.Random(seed)
    objs = []
    M = Matrix.Translation(Vector(c)) @ Matrix.Rotation(yaw, 4, 'Z')
    # yüz: yarım elipsoid (duvardan dışa +X yerel)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=1.0)
    for v in bm.verts:
        v.co = Vector((max(v.co.x, -0.05) * 0.10 * s / 0.32 * 1.0, v.co.y * s * 0.42, v.co.z * s * 0.55))
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    objs.append(obj_from_bm(parent, name + "_face", bm, P['mask'], smooth=True))
    bm = bmesh.new()
    for sd in (-1, 1):
        # boynuz
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.035 * s / 0.32, radius2=0.004, depth=0.16 * s / 0.32,
                              matrix=M @ Matrix.Translation(Vector((0.02, sd * s * 0.22, s * 0.52))) @ Matrix.Rotation(sd * -0.45, 4, 'X'))
    objs.append(obj_from_bm(parent, name + "_horn", bm, P['horn']))
    bm = bmesh.new()
    mood = rnd.choice(("angry", "sad", "laugh", "calm"))
    for sd in (-1, 1):
        ey = sd * s * 0.15; ez = s * 0.12
        bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Translation(Vector((s * 0.285, ey, ez))) @
                              Matrix.Rotation(sd * (0.35 if mood == "angry" else (-0.3 if mood == "sad" else 0.0)), 4, 'X') @ Matrix.Diagonal(Vector((0.02, s * 0.14, s * 0.05, 1))))
        bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Translation(Vector((s * 0.262, ey * 1.1, ez + s * 0.12))) @
                              Matrix.Rotation(sd * (0.5 if mood == "angry" else -0.4), 4, 'X') @ Matrix.Diagonal(Vector((0.02, s * 0.16, s * 0.03, 1))))
    mw = s * (0.28 if mood == "laugh" else 0.2)
    bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Translation(Vector((s * 0.272, 0, -s * 0.25))) @ Matrix.Diagonal(Vector((0.02, mw, s * (0.09 if mood == "laugh" else 0.04), 1))))
    bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Translation(Vector((s * 0.3, 0, -s * 0.04))) @ Matrix.Diagonal(Vector((0.03, s * 0.05, s * 0.12, 1))))
    objs.append(obj_from_bm(parent, name + "_feat", bm, P['mask_dk']))
    return objs


def coursed(parent, name, p0, p1, z0, z1, m, m2=None, out=(0, -1), holes=(), bw=1.0, bh=0.48, d=0.06, seed=1, frac2=0.3):
    """Kesme taş sıraları (RK.stone_face gibi) + delik (kapı / pencere) atlaması. holes = [(u0, u1, z0, z1)] (u: p0'dan)."""
    rnd = random.Random(seed)
    p0 = Vector((p0[0], p0[1])); p1 = Vector((p1[0], p1[1])); L = (p1 - p0).length
    u = (p1 - p0).normalized(); n = Vector(out).normalized(); yaw = math.atan2(u.y, u.x)
    rows = max(1, int(round((z1 - z0) / bh))); hh = (z1 - z0) / rows
    bm = bmesh.new(); bm2 = bmesh.new()
    for r in range(rows):
        za = z0 + hh * r; zb = za + hh
        cuts = [(h0, h1) for (h0, h1, hz0, hz1) in holes if za < hz1 - 0.02 and zb > hz0 + 0.02]
        s = -(bw * 0.5 if r % 2 else 0.0)
        while s < L - 0.02:
            w = bw * rnd.uniform(0.7, 1.3)
            segs = [(max(s, 0.0), min(s + w, L))]
            for (h0, h1) in cuts:
                nx_ = []
                for (a, b) in segs:
                    if b <= h0 or a >= h1: nx_.append((a, b))
                    else:
                        if a < h0: nx_.append((a, h0))
                        if b > h1: nx_.append((h1, b))
                segs = nx_
            for (a, b) in segs:
                if b - a > 0.12:
                    c = p0 + u * ((a + b) / 2) + n * (d * rnd.uniform(0.3, 1.0) * 0.5)
                    tgt = bm2 if (m2 is not None and rnd.random() < frac2) else bm
                    bmesh.ops.create_cube(tgt, size=1.0, matrix=Matrix.Translation(Vector((c.x, c.y, (za + zb) / 2))) @ Matrix.Rotation(yaw, 4, 'Z') @
                                          Matrix.Diagonal(Vector((b - a - 0.04, d, hh - 0.04, 1))))
            s += w
    o = obj_from_bm(parent, name, bm, m)
    if m2 is not None and bm2.verts:
        obj_from_bm(parent, name + "_b", bm2, m2)
    else:
        bm2.free()
    return o


def quoins(parent, name, x, y, z0, z1, m, sx=(1, 1), size=0.62, h=0.42):
    """Köşe taşları (dönüşümlü uzun / kısa), köşe (x, y), sx = köşeden içe yönler (x işareti, y işareti)."""
    n = int((z1 - z0) / h)
    for i in range(n):
        lx = size if i % 2 == 0 else size * 0.55; ly = size * 0.55 if i % 2 == 0 else size
        K.box(parent, "%s_%d" % (name, i), (x - sx[0] * (lx / 2 - 0.05), y - sx[1] * (ly / 2 - 0.05), z0 + h * (i + 0.5)),
              (lx + 0.04, ly + 0.04, h - 0.04), m)


def lantern(an, parent, name, top, P, r=0.16, h=0.4, phase=0.0, amp=(4.0, 3.0), segs=10, ribs=6):
    """Düşük üçgenli kâğıt fener (A.chochin, az dilim) + içte ışık çekirdeği + salınım (KK.hang_lantern ile aynı düzen)."""
    objs = A.chochin(parent, name, top, h, r, P["paper"], P["iron"], ribs=ribs, segs=segs)
    x, y, z = top
    objs.append(K.cyl(parent, name + "_core", (x, y, z - 0.035 - h * 0.09 - h * 0.41), r * 0.35, h * 0.4, P["warm"], segs=6))
    o = KK.merge(parent, name, objs)
    an.sway(name, top, [o], amp=amp, k=(1, 1), phase=(phase, phase + 1.1))
    return o


def small_boat(parent, an, name, loc, yaw, P, length=4.2, beam=1.15, wl=0.0, phase=0.0, m=None, oar=True):
    """Küçük ahşap sandal (içi oyuk tekne gövdesi + oturak + kürek); suda yüzer (bob). loc = su çizgisi ortası."""
    m = m or P['wood']
    sx = beam / 1.16; sy = length / 1.16
    prof = [(0.0, -0.18), (0.42, -0.12), (0.55, 0.12), (0.58, 0.28), (0.52, 0.28), (0.47, 0.1), (0.35, -0.05), (0.0, -0.09)]
    hull = A.lathe(parent, name + "_hull", prof, m, segs=10, center=(0, 0, 0))
    hull.scale = (sx, sy, 1.0)
    hull.rotation_euler = (0, 0, yaw)
    hull.location = (loc[0], loc[1], wl)
    bpy.context.view_layer.update()
    objs = [hull]
    c = Matrix.Translation(Vector((loc[0], loc[1], wl))) @ Matrix.Rotation(yaw, 4, 'Z')
    for i, yy in enumerate((-0.25, 0.25)):
        p = c @ Vector((0, yy * length, 0.18))
        objs.append(K.box(parent, "%s_seat%d" % (name, i), tuple(p), (beam * 0.82, 0.22, 0.05), P['wood_dk'], rot=(0, 0, yaw)))
    if oar:
        p = c @ Vector((0.12, -0.05 * length, 0.27))
        objs.append(K.box(parent, name + "_oar", tuple(p), (0.06, length * 0.62, 0.04), P['wood_lt'], rot=(0, 0, yaw)))
    bob(an, name, (loc[0], loc[1], wl), objs, heave=0.04, roll=3.0, pitch=1.5, phase=phase)
    return objs


def roof_patches(parent, name, xc, half_w, y0, y1, z_eave, pitch, ov, th, mats, seed=1, n=5, axis='Y', rib_m=None):
    """Beşik çatı (RK.roof ile aynı geometri) üstüne yenilenmiş kiremit yamaları: eğime oturan levha + kendi oluk çizgileri.
    axis 'Y': mahya Y boyunca, xc = mahya x'i, half_w = duvar yarı genişliği; y0..y1 mahya boyunca aralık."""
    rnd = random.Random(seed)
    t = math.tan(math.radians(pitch)); ang = math.atan(t)
    zr = z_eave + half_w * t
    for i in range(n):
        s = rnd.choice((-1, 1))
        d = rnd.uniform(0.7, half_w + ov - 0.9)          # mahyadan yatay uzaklık (yama ortası)
        w = rnd.uniform(0.9, 1.6); L = rnd.uniform(1.0, 2.2)
        yy = rnd.uniform(y0 + L / 2, y1 - L / 2)
        z = zr - d * t + th / math.cos(ang) + 0.1
        m = mats[i % len(mats)]
        if axis == 'Y':
            K.box(parent, "%s_%d" % (name, i), (xc + s * d, yy, z), (w, L, 0.05), m, rot=(0, s * ang, 0))
            if rib_m is not None:
                for k in range(int(L / 0.42)):
                    q = yy - L / 2 + 0.2 + k * 0.42
                    K.box(parent, "%s_%d_r%d" % (name, i, k), (xc + s * d, q, z + 0.045), (w, 0.07, 0.05), rib_m, rot=(0, s * ang, 0))
        else:
            K.box(parent, "%s_%d" % (name, i), (yy, xc + s * d, z), (L, w, 0.05), m, rot=(-s * ang, 0, 0))
            if rib_m is not None:
                for k in range(int(L / 0.42)):
                    q = yy - L / 2 + 0.2 + k * 0.42
                    K.box(parent, "%s_%d_r%d" % (name, i, k), (q, xc + s * d, z + 0.045), (0.07, w, 0.05), rib_m, rot=(-s * ang, 0, 0))


def fishing_boat(parent, name, c, yaw, P, length=6.5, beam=2.0, z=0.0, cabin=True, m_hull=None, m_band=None):
    """Kanon Dalga Ülkesi balıkçı teknesi (ahşap gövde, renkli şerit, küçük kamara, direk). Döndürür: nesne listesi.
    c = omurga altı ortası (x, y), z = omurga altı kotu."""
    mh = m_hull or P['wood']; mb = m_band or P.get('blue', P['wood_dk'])
    M = Matrix.Translation(Vector((c[0], c[1], z))) @ Matrix.Rotation(yaw, 4, 'Z')
    objs = []
    # gövde: boyuna kesitler (12) -> loft; her kesit U profil, uçlarda daralır, baş yükselir
    bm = bmesh.new()
    nL = 12; prof_n = 7
    rings = []
    for i in range(nL + 1):
        t = i / nL
        yy = (t - 0.5) * length
        wfac = math.sin(math.pi * min(1.0, max(0.0, t * 1.08 - 0.04))) ** 0.6
        wfac = max(0.06, wfac)
        sheer = 1.1 + 0.35 * max(0.0, (t - 0.6) / 0.4) ** 2 + 0.1 * max(0.0, (0.25 - t) / 0.25)
        ring = []
        for k in range(prof_n):
            a = math.pi * k / (prof_n - 1)                 # 0..pi: sancak güverte kenarı -> omurga -> iskele
            x = -math.cos(a) * beam / 2 * wfac
            zz = sheer - math.sin(a) * (sheer - 0.0) * (0.75 + 0.25 * wfac)
            ring.append(bm.verts.new(M @ Vector((x, yy, zz))))
        rings.append(ring)
    for i in range(nL):
        for k in range(prof_n - 1):
            bm.faces.new([rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]])
    # güverte (üst kapak)
    for i in range(nL):
        bm.faces.new([rings[i][0], rings[i + 1][0], rings[i + 1][-1], rings[i][-1]])
    bm.faces.new([r for r in rings[0]]); bm.faces.new([r for r in rings[-1]][::-1])
    objs.append(obj_from_bm(parent, name + "_hull", bm, mh, smooth=False))
    # renkli üst şerit (iki yan) + omurga
    bm = bmesh.new()
    for i in range(1, nL):
        t = i / nL; yy = (t - 0.5) * length
        wfac = max(0.06, math.sin(math.pi * min(1.0, max(0.0, t * 1.08 - 0.04))) ** 0.6)
        sheer = 1.1 + 0.35 * max(0.0, (t - 0.6) / 0.4) ** 2 + 0.1 * max(0.0, (0.25 - t) / 0.25)
        for sd in (-1, 1):
            bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Translation(Vector((sd * beam / 2 * wfac, yy, sheer - 0.12))) @
                                  Matrix.Diagonal(Vector((0.06, length / nL + 0.02, 0.2, 1))))
    obj = obj_from_bm(parent, name + "_band", bm, mb)
    objs.append(obj)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Translation(Vector((0, 0, 0.05))) @ Matrix.Diagonal(Vector((0.14, length * 0.9, 0.14, 1))))
    objs.append(obj_from_bm(parent, name + "_keel", bm, P['wood_dk']))
    if cabin:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Translation(Vector((0, -length * 0.18, 1.55))) @ Matrix.Diagonal(Vector((beam * 0.62, length * 0.22, 0.95, 1))))
        objs.append(obj_from_bm(parent, name + "_cabin", bm, P.get('white', P['wood_lt'])))
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Translation(Vector((0, -length * 0.18, 2.07))) @ Matrix.Diagonal(Vector((beam * 0.74, length * 0.27, 0.08, 1))))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.06, radius2=0.04, depth=3.0, matrix=M @ Matrix.Translation(Vector((0, length * 0.12, 2.6))))
        objs.append(obj_from_bm(parent, name + "_cabtop", bm, P['wood_dk']))
        bm = bmesh.new()
        for sd in (-1, 1):
            bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Translation(Vector((sd * beam * 0.31, -length * 0.14, 1.7))) @ Matrix.Diagonal(Vector((0.02, 0.4, 0.3, 1))))
        objs.append(obj_from_bm(parent, name + "_cabwin", bm, P['glass']))
    return objs


def ivy(parent, an, name, top, P, n=6, drop=0.5, out=(0, -1), phase=0.0, m=None):
    """Duvar tepesinden sarkan sarmaşık: gövde tüp + yaprak kartları (kalın kutu), rüzgârda salınır (strand)."""
    m = m or P['ivy']
    top = Vector(top); o = Vector((out[0], out[1], 0)) * 0.04
    pts = [top + o * k + Vector((0.08 * math.sin(k * 1.7 + phase), 0.08 * math.cos(k * 1.3 + phase), 0)) * (out[1] != 0 and 1 or 0)
           + Vector((0, 0, -drop * k)) for k in range(n + 1)]
    v = A.tube(parent, name + "_v", pts, 0.045, m, segs=5)
    leaves = [v]
    for k in range(1, n + 1):
        sgn = (-1) ** k
        lat = Vector((-out[1], out[0], 0)) * 0.08 * sgn
        leaves.append(K.box(parent, "%s_l%d" % (name, k), tuple(pts[k] + lat + o), (0.17 if out[0] == 0 else 0.04, 0.04 if out[0] == 0 else 0.17, 0.13), m,
                            rot=(0, 0.5 * sgn, 0) if out[0] == 0 else (0.5 * sgn, 0, 0)))
    ob = KK.merge(parent, name, leaves)
    an.strand(name + "_", ob, pts, nb=3, amp=5.0, k=1, lag=0.7, phase=phase)
    return ob


def broken_ring(parent, name, cx, cy, r_in, r_out, z0, top_fn, m, segs=32, a0=0.0, a1=2 * math.pi, col=True, bot_fn=None):
    """Kırık tepeli halka duvar (kule / sarnıç): açı a için üst kot top_fn(a) (<= z0+0,05 ise o dilim yok = yıkık gedik).
    Her dilim kapalı prizma (kırık yüzler kapalı). bot_fn(a) alt kot (varsayılan z0)."""
    bm = bmesh.new()
    full = abs((a1 - a0) - 2 * math.pi) < 1e-6
    for i in range(segs):
        aa = a0 + (a1 - a0) * i / segs; ab = a0 + (a1 - a0) * (i + 1) / segs
        am = (aa + ab) / 2
        zt = top_fn(am); zb = bot_fn(am) if bot_fn else z0
        if zt <= zb + 0.05:
            continue
        za, zb2 = zt, zt
        vs = []
        for a in (aa, ab):
            ca, sa = math.cos(a), math.sin(a)
            vs.append([bm.verts.new((cx + r_in * ca, cy + r_in * sa, zb)), bm.verts.new((cx + r_out * ca, cy + r_out * sa, zb)),
                       bm.verts.new((cx + r_out * ca, cy + r_out * sa, zt)), bm.verts.new((cx + r_in * ca, cy + r_in * sa, zt))])
        a_, b_ = vs
        for k in range(4):
            bm.faces.new([a_[k], a_[(k + 1) % 4], b_[(k + 1) % 4], b_[k]])
        bm.faces.new(a_[::-1]); bm.faces.new(b_)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(parent, name, bm, m, col=col)


def tetsu_wall(parent, name, x0, x1, y0, y1, z0, z1, P, holes=(), step=1.8, wins=()):
    """Tetsu duvarı: beyaz sıva dolgu + kömür karası ahşap iskelet (dikmeler, taban/başlık/ara kuşak), delikler absolute u.
    wins = [(u0, u1, z0, z1)] ışıklı shoji pencere (delik + sıcak ışık paneli + kafes)."""
    along_x = (x1 - x0) >= (y1 - y0)
    a0, a1 = (x0, x1) if along_x else (y0, y1)
    t = (y1 - y0) if along_x else (x1 - x0)
    c = ((y0 + y1) / 2) if along_x else ((x0 + x1) / 2)
    RK.wall(parent, name, x0, x1, y0, y1, z0, z1, P['plaster'], holes=list(holes) + list(wins))
    bm_ = P['beam']

    def at(u, v_off, z):
        return (u, c + v_off, z) if along_x else (c + v_off, u, z)
    for sd in (-1, 1):
        off = sd * (t / 2 + 0.03)
        n = max(1, int(round((a1 - a0) / step)))
        for k in range(n + 1):
            u = a0 + (a1 - a0) * k / n
            if any(h0 - 0.05 < u < h1 + 0.05 for (h0, h1, _, _) in list(holes) + list(wins)):
                continue
            K.box(parent, "%s_p%d_%d" % (name, sd, k), at(u, off, (z0 + z1) / 2), (0.2, 0.08, z1 - z0) if along_x else (0.08, 0.2, z1 - z0), bm_)
        for zz, hh in ((z0 + 0.1, 0.2), (z1 - 0.1, 0.22)):
            K.box(parent, "%s_b%d_%d" % (name, sd, int(zz * 10)), at((a0 + a1) / 2, off, zz), (a1 - a0, 0.08, hh) if along_x else (0.08, a1 - a0, hh), bm_)
        for (u0, u1, h0, h1) in wins:
            K.box(parent, "%s_wl%d_%d" % (name, sd, int(u0 * 10)), at((u0 + u1) / 2, sd * (t / 2 - 0.05) * 0 + off * 0.2, (h0 + h1) / 2),
                  (u1 - u0, 0.04, h1 - h0) if along_x else (0.04, u1 - u0, h1 - h0), P['shoji'])
            nb = max(2, int((u1 - u0) / 0.45))
            for q in range(1, nb):
                u = u0 + (u1 - u0) * q / nb
                K.box(parent, "%s_wb%d_%d_%d" % (name, sd, int(u0 * 10), q), at(u, off, (h0 + h1) / 2), (0.04, 0.05, h1 - h0) if along_x else (0.05, 0.04, h1 - h0), bm_)
            K.box(parent, "%s_wh%d_%d" % (name, sd, int(u0 * 10)), at((u0 + u1) / 2, off, (h0 + h1) / 2), (u1 - u0, 0.05, 0.04) if along_x else (0.05, u1 - u0, 0.04), bm_)


def strata_cliff(parent, name, x0, x1, y0, y1, z_bot, z_top, ms, seed=1, jag=(True, True, True, True), out=1.6,
                 layer_h=(0.8, 1.5), fallen=6, wl=0.0, col=True):
    """Tabakalı, köşeli kıyı kayalığı: üst üste yatay tabakalar (her biri düzensiz çokgen prizma, kırık yüzlü kenar),
    alttakiler suya doğru daha çok taşar (döküntü şevi), üst tabaka z_top'ta düz kesik (yapı oturur). jag = (-X, +X, -Y, +Y)
    kenarları kırıklı / dışa taşar; kapalı kenar düz (karaya devam). Dipte su çizgisinde devrik köşeli bloklar.
    ms = malzeme listesi (tabaka tonları sırayla)."""
    rnd = random.Random(seed)
    zs = [z_bot]
    while zs[-1] < z_top - 0.01:
        zs.append(min(z_top, zs[-1] + rnd.uniform(*layer_h)))
    if z_top - zs[-2] < layer_h[0] * 0.5 and len(zs) > 2:
        zs.pop(-2)
    nL = len(zs) - 1
    objs = []

    def edge_pts(a, b, nrm, on, p):
        L = (b - a).length
        n = max(2, int(L / 1.7))
        pts = []
        for i in range(n):
            t = i / n
            q = a + (b - a) * t
            if on:
                q = q + nrm * (p + (rnd.uniform(0.0, 0.75) if i > 0 else rnd.uniform(0.0, 0.3)))
                q = q + (b - a).normalized() * rnd.uniform(-0.25, 0.25) * (1 if i > 0 else 0)
            pts.append(q)
        return pts
    for k in range(nL):
        t = k / max(1, nL - 1)
        p = out * (1.0 - t) ** 1.3 + rnd.uniform(-0.15, 0.35) - (0.25 if k == nL - 1 else 0.0)
        p = max(-0.3, p)
        c = [Vector((x0, y0, 0)), Vector((x1, y0, 0)), Vector((x1, y1, 0)), Vector((x0, y1, 0))]
        sides = [(c[0], c[1], Vector((0, -1, 0)), jag[2]), (c[1], c[2], Vector((1, 0, 0)), jag[1]),
                 (c[2], c[3], Vector((0, 1, 0)), jag[3]), (c[3], c[0], Vector((-1, 0, 0)), jag[0])]
        poly = []
        for (a, b, nrm, on) in sides:
            poly += edge_pts(a, b, nrm, on, p)
        za, zb = zs[k], zs[k + 1]
        o = K.poly_prism(parent, "%s_L%d" % (name, k), [(q.x, q.y) for q in poly], za, zb, ms[k % len(ms)], col=col)
        objs.append(o)
        # tabaka arası gölge çizgisi (ince koyu derz, biraz içeride)
    # devrik bloklar (su çizgisinde, tabanı z_bot'a gömülü)
    edges = [(i, s) for i, s in enumerate(jag) if s]
    for f in range(fallen if edges else 0):
        i, _ = edges[f % len(edges)]
        if i in (0, 1):
            x = (x0 - out - rnd.uniform(0.3, 1.8)) if i == 0 else (x1 + out + rnd.uniform(0.3, 1.8))
            y = rnd.uniform(y0 + 1, y1 - 1)
        else:
            y = (y0 - out - rnd.uniform(0.3, 1.8)) if i == 2 else (y1 + out + rnd.uniform(0.3, 1.8))
            x = rnd.uniform(x0 + 1, x1 - 1)
        s_ = (rnd.uniform(1.4, 2.8), rnd.uniform(1.0, 2.2), rnd.uniform(0.9, 1.8))
        zc = wl + rnd.uniform(-0.4, 0.5)
        hgt = zc - z_bot + s_[2] / 2
        objs.append(K.box(parent, "%s_fb%d" % (name, f), (x, y, z_bot + hgt / 2), (s_[0], s_[1], hgt), ms[(f + 1) % len(ms)],
                          rot=(rnd.uniform(-0.25, 0.25), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 3.1)), col=col))
    return objs
