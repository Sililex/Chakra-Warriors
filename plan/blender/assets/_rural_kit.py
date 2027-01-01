"""CW04 köy dışı kırsal yapı kitleri (camp, checkpoint, dock, hamlet, inn, monument, onsen, ruin, shrine, tower) için ortak
yardımcılar. asset_kit / _pass_helpers / _prop_anim / _kiri_kit / big_kit üstüne kurulur; onların imzalarını DEĞİŞTİRMEZ.

Kaynak paket: _tmp/cw04/x (kit.csv ölçü + düzen, kirsal_kot.csv / kirsal_nokta.csv üç kot noktası, bolge.csv sanat yönü).
Yerel çerçeve (her kit): orijin = kirsal_kot X,N noktası (orta seviye), Z = yerel kot (kuru ana eşik 0; iskelede su 0).
-Y = kirsal_kot 'yon' yönü (yola / suya bakan ön). Kot noktaları kirsal_nokta'dan: Blender (x, y) = (-sağ, -ileri).

İklim varyantları (kirsal_kot 'stil' -> iklim grubu; kit başına en sık iki grup varyant olur):
  orman  = fire, rivers, waterfall, grass, sound      (sedir ahşap, saman / turuncu kiremit)
  kaya   = earth, stone, lightning                    (kesme taş, arduvaz, alçak eğim)
  kar    = frost, north, iron                         (koyu kütük, 48 derece çatı, çatıda kar)
  kiyi   = water, waves, whirlpool                    (tuzla ağarmış ahşap, mor kiremit, kazık)
  col    = wind                                       (kerpiç, düz çatı + parapet, gölgelik bez; su yalnız kapta)
  sicak  = hotwater                                   (beyaz traverten, kırmızı ahşap, koyu kiremit)
Varyant malzeme ve siluet değiştirir; kapı ve kot noktaları aynı kalır.
"""
import sys, os, math, random
import bpy, bmesh
from mathutils import Vector, Matrix
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK          # Anim (tek iskelet + tek aksiyon), kamera sığdırma, güvenli görüntü sayfası
import big_kit as B

R_MAX, T_STEP, LAND, RAIL_H = 0.16, 0.34, 2.4, 1.05
N = KK.N                         # 240 kare = 4 sn @ 60 FPS
GROUP = {'fire': 'orman', 'rivers': 'orman', 'waterfall': 'orman', 'grass': 'orman', 'sound': 'orman',
         'wind': 'col', 'frost': 'kar', 'north': 'kar', 'iron': 'kar', 'earth': 'kaya', 'stone': 'kaya',
         'lightning': 'kaya', 'water': 'kiyi', 'waves': 'kiyi', 'whirlpool': 'kiyi', 'rain': 'yagmur', 'hotwater': 'sicak'}


def variant(default='orman'):
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = [x for x in a if not x.startswith("--")]
    return a[0] if a else default


def asset_name(tip, v, base):
    return "rural_%s" % tip if v == base else "rural_%s_%s" % (tip, v)


# ------------------------------------------------------------------ palet
_C = {
    'orman': dict(wood=(0.52, 0.36, 0.22), wood_dk=(0.30, 0.21, 0.14), wood_lt=(0.72, 0.58, 0.40), stone=(0.56, 0.54, 0.49),
                  stone_dk=(0.40, 0.38, 0.35), roof=(0.80, 0.44, 0.24), roof_rib=(0.64, 0.32, 0.18), thatch=(0.66, 0.55, 0.34),
                  plaster=(0.90, 0.84, 0.70), cloth_a=(0.86, 0.80, 0.66), cloth_b=(0.27, 0.33, 0.52), cloth_c=(0.74, 0.52, 0.26),
                  gravel=(0.60, 0.57, 0.51), soil=(0.47, 0.38, 0.27), ground=(0.42, 0.55, 0.30), grass=(0.42, 0.58, 0.30)),
    'kaya': dict(wood=(0.47, 0.35, 0.25), wood_dk=(0.28, 0.21, 0.16), wood_lt=(0.66, 0.54, 0.40), stone=(0.62, 0.55, 0.47),
                 stone_dk=(0.44, 0.37, 0.31), roof=(0.38, 0.36, 0.38), roof_rib=(0.28, 0.27, 0.29), thatch=(0.55, 0.48, 0.36),
                 plaster=(0.76, 0.68, 0.56), cloth_a=(0.70, 0.60, 0.42), cloth_b=(0.62, 0.28, 0.20), cloth_c=(0.36, 0.32, 0.27),
                 gravel=(0.62, 0.56, 0.48), soil=(0.52, 0.42, 0.32), ground=(0.58, 0.52, 0.42), grass=(0.50, 0.55, 0.36)),
    'kar': dict(wood=(0.34, 0.25, 0.18), wood_dk=(0.20, 0.15, 0.11), wood_lt=(0.55, 0.45, 0.34), stone=(0.53, 0.55, 0.58),
                stone_dk=(0.36, 0.38, 0.41), roof=(0.26, 0.27, 0.31), roof_rib=(0.18, 0.19, 0.22), thatch=(0.45, 0.40, 0.32),
                plaster=(0.84, 0.84, 0.82), cloth_a=(0.58, 0.57, 0.55), cloth_b=(0.56, 0.17, 0.15), cloth_c=(0.46, 0.34, 0.23),
                gravel=(0.62, 0.64, 0.67), soil=(0.40, 0.36, 0.33), ground=(0.88, 0.91, 0.95), grass=(0.45, 0.50, 0.40)),
    'kiyi': dict(wood=(0.56, 0.52, 0.45), wood_dk=(0.31, 0.29, 0.27), wood_lt=(0.74, 0.70, 0.62), stone=(0.56, 0.59, 0.61),
                 stone_dk=(0.38, 0.41, 0.43), roof=(0.46, 0.35, 0.55), roof_rib=(0.34, 0.25, 0.42), thatch=(0.60, 0.55, 0.42),
                 plaster=(0.82, 0.84, 0.84), cloth_a=(0.90, 0.89, 0.84), cloth_b=(0.24, 0.50, 0.52), cloth_c=(0.30, 0.42, 0.60),
                 gravel=(0.66, 0.64, 0.60), soil=(0.50, 0.46, 0.40), ground=(0.55, 0.58, 0.45), grass=(0.48, 0.58, 0.40)),
    'col': dict(wood=(0.58, 0.45, 0.30), wood_dk=(0.38, 0.28, 0.18), wood_lt=(0.76, 0.64, 0.46), stone=(0.80, 0.66, 0.48),
                stone_dk=(0.64, 0.50, 0.35), roof=(0.80, 0.67, 0.50), roof_rib=(0.68, 0.54, 0.38), thatch=(0.74, 0.62, 0.40),
                plaster=(0.84, 0.70, 0.52), cloth_a=(0.91, 0.83, 0.66), cloth_b=(0.72, 0.34, 0.22), cloth_c=(0.28, 0.46, 0.66),
                gravel=(0.80, 0.70, 0.54), soil=(0.74, 0.60, 0.42), ground=(0.86, 0.74, 0.54), grass=(0.62, 0.58, 0.36)),
    'sicak': dict(wood=(0.62, 0.24, 0.17), wood_dk=(0.30, 0.18, 0.12), wood_lt=(0.74, 0.58, 0.42), stone=(0.88, 0.86, 0.80),
                  stone_dk=(0.70, 0.67, 0.60), roof=(0.30, 0.30, 0.33), roof_rib=(0.21, 0.21, 0.24), thatch=(0.60, 0.52, 0.36),
                  plaster=(0.93, 0.91, 0.86), cloth_a=(0.93, 0.91, 0.87), cloth_b=(0.74, 0.25, 0.14), cloth_c=(0.26, 0.30, 0.48),
                  gravel=(0.84, 0.82, 0.76), soil=(0.60, 0.50, 0.38), ground=(0.46, 0.56, 0.32), grass=(0.44, 0.56, 0.30)),
}
PITCH = {'orman': 30, 'kaya': 20, 'kar': 48, 'kiyi': 27, 'col': 0, 'sicak': 30}


def pal(clim):
    c = _C[clim]
    p = {'clim': clim, 'pitch': PITCH[clim], 'snow': clim == 'kar', 'flat': clim == 'col'}
    for k, rgb in c.items():
        nm = {'wood': 'M_wood', 'wood_dk': 'M_wood_dark', 'wood_lt': 'M_wood_light', 'stone': 'M_stone', 'stone_dk': 'M_stone_dark',
              'roof': 'M_roof_tile', 'roof_rib': 'M_roof_rib', 'thatch': 'M_thatch', 'plaster': 'M_plaster', 'cloth_a': 'M_cloth_canvas',
              'cloth_b': 'M_cloth_dye', 'cloth_c': 'M_cloth_patch', 'gravel': 'M_gravel', 'soil': 'M_soil', 'ground': 'M_ground',
              'grass': 'M_grass'}[k]
        p[k] = K.mat(nm, rgb, rough=0.95 if k.startswith('cloth') or k in ('thatch', 'soil', 'gravel', 'ground', 'grass') else 0.85)
    p['snow'] = K.mat("M_snow", (0.93, 0.95, 0.99), rough=0.7) if clim == 'kar' else None
    p['rope'] = K.mat("M_rope", (0.58, 0.48, 0.34), rough=0.95)
    p['iron'] = K.mat("M_metal_dark", (0.20, 0.21, 0.23), rough=0.5, metal=0.5)
    p['metal'] = K.mat("M_metal", (0.45, 0.47, 0.48), rough=0.45, metal=0.4)
    p['bronze'] = K.mat("M_bronze", (0.55, 0.40, 0.20), rough=0.4, metal=0.7)
    p['oxide'] = K.mat("M_copper_oxide", (0.36, 0.62, 0.54), rough=0.6, metal=0.2)
    p['paper'] = K.mat("M_paper", (0.94, 0.92, 0.84), rough=0.9)
    p['warm'] = K.mat("M_emissive_warm", (1.0, 0.85, 0.6), emit=(1.0, 0.72, 0.4))
    p['ember'] = K.mat("M_ember", (1.0, 0.42, 0.12), emit=(1.0, 0.36, 0.08))
    p['ash'] = K.mat("M_ash", (0.24, 0.22, 0.21), rough=1.0)
    p['char'] = K.mat("M_wood_charred", (0.12, 0.10, 0.09), rough=0.9)
    p['red'] = K.mat("M_cloth_red", (0.70, 0.17, 0.14), rough=0.9)
    p['moss'] = K.mat("M_moss", (0.32, 0.44, 0.22), rough=0.95)
    p['leaf'] = K.mat("M_foliage", (0.26, 0.46, 0.25), rough=0.95)
    p['clay'] = K.mat("M_clay_jar", (0.66, 0.40, 0.26), rough=0.8)
    p['net'] = K.mat("M_net", (0.42, 0.40, 0.30), rough=0.95)
    p['black'] = K.mat("M_lacquer_black", (0.10, 0.09, 0.09), rough=0.4)
    w = K.mat("M_water_anime", (0.36, 0.74, 0.82), rough=0.05)
    w.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.78
    w.surface_render_method = 'BLENDED'
    p['water'] = w
    p['foam'] = K.mat("M_water_foam", (0.96, 0.99, 1.0), rough=0.4)
    p['lime'] = K.mat("M_limescale", (0.93, 0.92, 0.86), rough=0.8)
    KK.lantern_mat_paper_glow(p)
    # görüntü zemini (glb'ye girmez): iklim zemini rengi
    K._mats.pop("_ground", None)
    K.mat("_ground", c['ground'])
    return p


# ------------------------------------------------------------------ temel parçalar
def colonly_box(parent, name, center, size, rot=(0, 0, 0)):
    o = K.box(parent, name, center, size, None, rot=rot)
    o.name = name + "-colonly"
    return o


def block(parent, name, x0, x1, y0, y1, z0, z1, m, col=True):
    return K.box(parent, name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m, col=col)


def stone_face(parent, name, p0, p1, z0, z1, m, m2=None, out=(0, -1), seed=1, bw=0.8, bh=0.38, d=0.06):
    """Duvar / sekinin dış yüzüne kabarık kesme taş sırası (gerçek blok, derz arası boşluk). p0,p1 = yüz çizgisi (x,y)."""
    rnd = random.Random(seed)
    p0 = Vector((p0[0], p0[1])); p1 = Vector((p1[0], p1[1])); L = (p1 - p0).length
    u = (p1 - p0).normalized(); n = Vector(out).normalized()
    rows = max(1, int(round((z1 - z0) / bh))); hh = (z1 - z0) / rows
    yaw = math.atan2(u.y, u.x)
    k = 0
    for r in range(rows):
        s = -(bw * 0.5 if r % 2 else 0.0)
        while s < L - 0.02:
            w = bw * rnd.uniform(0.7, 1.3)
            a = max(s, 0.0); b = min(s + w, L)
            if b - a > 0.12:
                c = p0 + u * ((a + b) / 2) + n * (d * rnd.uniform(0.3, 1.0) * 0.5)
                mm = m if (m2 is None or rnd.random() > 0.3) else m2
                K.box(parent, "%s_%d" % (name, k), (c.x, c.y, z0 + hh * (r + 0.5)), (b - a - 0.04, d, hh - 0.04), mm, rot=(0, 0, yaw))
                k += 1
            s += w


def log(parent, name, p0, p1, r, m, col=True, segs=8, end_m=None):
    o = PH.pipe(parent, name, p0, p1, r, m, segs=segs, col=col)
    if end_m is not None:
        d = (Vector(p1) - Vector(p0)).normalized()
        for i, p in enumerate((p0, p1)):
            q = PH.pipe(parent, "%s_end%d" % (name, i), Vector(p) - d * 0.01 * (1 if i == 0 else -1), Vector(p) + d * 0.01 * (1 if i == 0 else -1), r * 0.92, end_m, segs=segs)
    return o


def rail(parent, tag, pts, P, h=RAIL_H, spacing=1.5, kind='wood', col=True, m=None):
    """Korkuluk: dikmeler + üst tutamak + orta kuşak (1,05 m). pts taban çizgisi (x,y,z). col: korkuluk düzleminde ince katı."""
    pts = [Vector(p) for p in pts]
    m = m or P['wood_dk']
    k = 0
    for a, b in zip(pts[:-1], pts[1:]):
        seg = b - a
        n = max(1, int(math.ceil(Vector((seg.x, seg.y)).length / spacing)))
        for i in range(n + (1 if b is pts[-1] else 0)):
            q = a + seg * (i / n)
            if kind == 'rope':
                PH.pipe(parent, "%s_p%d" % (tag, k), q, q + Vector((0, 0, h + 0.06)), 0.06, m, segs=6)
            else:
                K.box(parent, "%s_p%d" % (tag, k), q + Vector((0, 0, h / 2)), (0.09, 0.09, h), m)
            k += 1
        up = Vector((0, 0, h))
        if kind == 'rope':
            A.sag_rope(parent, "%s_r%d" % (tag, k), a + up, b + up, 0.08, 0.018, P['rope'], n=8, segs=4)
            A.sag_rope(parent, "%s_m%d" % (tag, k), a + up * 0.55, b + up * 0.55, 0.06, 0.016, P['rope'], n=8, segs=4)
        else:
            PH.beam(parent, "%s_t%d" % (tag, k), a + up, b + up, 0.1, 0.06, m)
            PH.beam(parent, "%s_m%d" % (tag, k), a + up * 0.5, b + up * 0.5, 0.06, 0.05, m)
    if col:
        PH.rail_col(parent, tag + "_c", pts, h=h)


def wedge_col(parent, name, w, run, rise, fill, x_off=0.0):
    """Merdiven altı kesintisiz eğik çarpışma kütlesi (yerel +Y'de yükselir): üst yüz (0,0)->(run,rise), altı 'fill' kotuna dolu."""
    pts = [(0.0, 0.0), (run, rise), (run, fill), (0.0, fill)] if fill < -0.001 else [(0.0, 0.0), (run, rise), (run, 0.0)]
    o = K.side_prism(parent, name, pts, x_off - w / 2, x_off + w / 2, None)
    o.name = name + "-colonly"
    return o


def split_risers(n, max_n=12):
    k = int(math.ceil(n / max_n))
    base = n // k; extra = n % k
    return [base + (1 if i < extra else 0) for i in range(k)]


def stairs(parent, name, start, yaw_deg, w, z0, z1, P, kind='stone', rails=(True, True), fill=None, m=None, m_side=None,
           turn='straight', landing=LAND, rail_kind='wood', max_n=12, gap=0.15):
    """Merdiven: rıht <=0,16, basış 0,34, en çok max_n rıhttan sonra 2,4 m düz sahanlık. Yerel +Y yön (yaw_deg Z dönüşü, 0 = +Y).
    kind 'stone' = dolu kütle (fill kotuna), 'wood' = basamak + yan kiriş (altı açık, ince eğik çarpışma).
    turn 'straight' = sahanlıktan düz devam; 'U' = sahanlıkta 180 derece dönüp yanda (+X) geri gelir.
    Döndürür: dict(end=(x,y,z) son basamak üstü + yön, n=rıht, R=rıht yüksekliği, runs=[...])."""
    m = m or (P['stone'] if kind == 'stone' else P['wood'])
    m_side = m_side or (P['stone_dk'] if kind == 'stone' else P['wood_dk'])
    dz = z1 - z0
    n = max(1, int(math.ceil(dz / R_MAX - 1e-6)))
    R = dz / n
    fl = split_risers(n, max_n)
    fill = z0 if fill is None else fill
    yaw = math.radians(yaw_deg)
    fwd = Vector((-math.sin(yaw), math.cos(yaw), 0)); rgt = Vector((math.cos(yaw), math.sin(yaw), 0))
    pos = Vector((start[0], start[1], z0)); d = fwd.copy(); yw = yaw
    runs = []
    for i, m_n in enumerate(fl):
        e = PH.empty(parent, "%s_f%d" % (name, i), tuple(pos), yw)
        run = m_n * T_STEP; rise = m_n * R
        zl = fill - pos.z
        if kind == 'stone':
            PH.stair_mass(e, "%s_f%d_m" % (name, i), m_n, R, T_STEP, -w / 2, w / 2, 0.0, m, fill_to=zl)
            for s in (-1, 1):    # yan kuşak taşı: basamak burunlarından 0,15 yukarıda eğik bordür
                K.side_prism(e, "%s_f%d_cheek%d" % (name, i, s), [(0.0, zl), (0.0, R + 0.15), (run, rise + 0.15), (run, zl)],
                             s * w / 2 - (0.0 if s > 0 else 0.12), s * w / 2 + (0.12 if s > 0 else 0.0), m_side)
            wedge_col(e, "%s_f%d_w" % (name, i), w + 0.24, run, rise, zl)
        else:
            for j in range(m_n):
                K.box(e, "%s_f%d_t%d" % (name, i, j), (0, T_STEP * (j + 0.5), R * (j + 1) - 0.03), (w - 0.1, T_STEP + 0.02, 0.06), m)
            for s in (-1, 1):
                PH.beam(e, "%s_f%d_str%d" % (name, i, s), (s * (w / 2 - 0.04), -0.05, -0.05), (s * (w / 2 - 0.04), run + 0.02, rise - 0.08), 0.08, 0.22, m_side)
            K.ramp_col(e, "%s_f%d_r" % (name, i), -w / 2, w / 2, 0.0, run, 0.0, rise, thick=0.25)
        for s, on in ((-1, rails[0]), (1, rails[1])):
            if on:
                xs = s * (w / 2 - 0.06)
                rail(e, "%s_f%d_rl%d" % (name, i, s), [(xs, 0.1, R), (xs, run - 0.05, rise)], P, kind=rail_kind)
        runs.append(dict(origin=tuple(pos), yaw=yw, run=run, rise=rise, n=m_n))
        pos = pos + d * run + Vector((0, 0, rise))
        if i < len(fl) - 1:
            if turn == 'U':
                # sahanlık: iki kol genişliği + aralık, derinlik w
                lw = 2 * w + gap
                c = pos + d * (w / 2) + rgt * (lw / 2 - w / 2)
                le = PH.empty(parent, "%s_l%d" % (name, i), tuple(c), yw)
                if kind == 'stone':
                    block(le, "%s_l%d_slab" % (name, i), -lw / 2, lw / 2, -w / 2, w / 2, fill - pos.z, 0.0, m)
                else:
                    block(le, "%s_l%d_slab" % (name, i), -lw / 2, lw / 2, -w / 2, w / 2, -0.12, 0.0, m)
                if rails[1]:
                    rail(le, "%s_l%d_rl" % (name, i), [(-lw / 2 + 0.06, -w / 2 + 0.1, 0), (-lw / 2 + 0.06, w / 2 - 0.06, 0), (lw / 2 - 0.06, w / 2 - 0.06, 0),
                                                       (lw / 2 - 0.06, -w / 2 + 0.1, 0)], P, kind=rail_kind)
                pos = pos + rgt * (w + gap)
                d = -d; rgt = -rgt; yw = yw + math.pi
            else:
                le = PH.empty(parent, "%s_l%d" % (name, i), tuple(pos + d * (landing / 2)), yw)
                if kind == 'stone':
                    block(le, "%s_l%d_slab" % (name, i), -w / 2, w / 2, -landing / 2, landing / 2, fill - pos.z, 0.0, m)
                else:
                    block(le, "%s_l%d_slab" % (name, i), -w / 2, w / 2, -landing / 2, landing / 2, -0.12, 0.0, m)
                for s, on in ((-1, rails[0]), (1, rails[1])):
                    if on:
                        xs = s * (w / 2 - 0.06)
                        rail(le, "%s_l%d_rl%d" % (name, i, s), [(xs, -landing / 2, 0), (xs, landing / 2, 0)], P, kind=rail_kind)
                pos = pos + d * landing
    STAIR_LOG.append((name, n, round(R, 3), [r['n'] for r in runs], round(z0, 2), round(z1, 2)))
    return dict(end=tuple(pos), dir=tuple(d), n=n, R=R, runs=runs)


STAIR_LOG = []


# ------------------------------------------------------------------ çatı
def roof(parent, name, x0, x1, y0, y1, z_eave, P, axis='X', pitch=None, ov=0.5, col=True, kind=None, thick=0.14,
         ribs=True, ridge_h=0.22):
    """Beşik çatı (mahya 'axis' boyunca) ya da düz çatı (col iklimi / pitch 0). x0..y1 = duvar dış hattı, ov = saçak taşması.
    Döndürür: mahya kotu. Çatı levhaları kendi şekliyle katı (-col). Kar ikliminde üstte kar örtüsü."""
    pitch = P['pitch'] if pitch is None else pitch
    kind = kind or ('flat' if pitch <= 0.5 else 'tile')
    if kind == 'flat':
        block(parent, name + "_slab", x0 - ov * 0.3, x1 + ov * 0.3, y0 - ov * 0.3, y1 + ov * 0.3, z_eave, z_eave + 0.22, P['plaster'], col=col)
        for i, (a, b, c_, d_) in enumerate(((x0 - ov * 0.3, x1 + ov * 0.3, y0 - ov * 0.3, y0 - ov * 0.3 + 0.25),
                                            (x0 - ov * 0.3, x1 + ov * 0.3, y1 + ov * 0.3 - 0.25, y1 + ov * 0.3),
                                            (x0 - ov * 0.3, x0 - ov * 0.3 + 0.25, y0 - ov * 0.3, y1 + ov * 0.3),
                                            (x1 + ov * 0.3 - 0.25, x1 + ov * 0.3, y0 - ov * 0.3, y1 + ov * 0.3))):
            block(parent, "%s_par%d" % (name, i), a, b, c_, d_, z_eave + 0.22, z_eave + 0.55, P['plaster'], col=col)
        # yağmur oluğu ağzı (ahşap çörten) ve kiriş başları
        for i, x in enumerate((x0 + 0.8, x1 - 0.8)):
            K.box(parent, "%s_spout%d" % (name, i), (x, y0 - ov * 0.3 - 0.25, z_eave + 0.3), (0.14, 0.5, 0.1), P['wood'])
        nb = max(2, int((x1 - x0) / 0.9))
        for i in range(nb + 1):
            x = x0 + 0.3 + (x1 - x0 - 0.6) * i / nb
            K.box(parent, "%s_vg%d" % (name, i), (x, y0 - ov * 0.3 - 0.12, z_eave - 0.1), (0.12, 0.3, 0.12), P['wood_dk'])
        return z_eave + 0.55
    sw = axis == 'Y'
    if sw:
        x0, x1, y0, y1 = y0, y1, x0, x1

    def M(x, y, z):
        return Vector((y, x, z)) if sw else Vector((x, y, z))
    X0, X1 = x0 - ov, x1 + ov
    yc = (y0 + y1) / 2; hy = (y1 - y0) / 2 + ov
    t = math.tan(math.radians(pitch))
    ze = z_eave - ov * t
    zr = z_eave + (hy - ov) * t
    L = math.hypot(hy, zr - ze)
    mt = P['thatch'] if kind == 'thatch' else P['roof']
    th = 0.38 if kind == 'thatch' else thick
    for s in (-1, 1):
        ang = math.atan2(zr - ze, hy)
        c = M((X0 + X1) / 2, yc + s * hy / 2, (ze + zr) / 2 + th / 2 * math.cos(ang))
        rx = -s * ang if not sw else 0
        ry = s * ang if sw else 0
        K.box(parent, "%s_s%d" % (name, s), tuple(c), (X1 - X0, L + 0.05, th) if not sw else (L + 0.05, X1 - X0, th), mt, col=col,
              rot=(rx, ry, 0))
        if P['snow'] is not None:
            c2 = M((X0 + X1) / 2, yc + s * (hy / 2 + 0.05), (ze + zr) / 2 + (th + 0.09) * math.cos(ang))
            K.box(parent, "%s_snow%d" % (name, s), tuple(c2), (X1 - X0 - 0.15, L - 0.25, 0.16) if not sw else (L - 0.25, X1 - X0 - 0.15, 0.16),
                  P['snow'], rot=(rx, ry, 0))
        elif ribs and kind == 'tile':
            nr = max(3, int((X1 - X0) / 0.42))
            for i in range(nr + 1):
                x = X0 + 0.12 + (X1 - X0 - 0.24) * i / nr
                a = M(x, yc + s * hy, ze + th + 0.02)
                b = M(x, yc + s * 0.12, zr + th - 0.01)
                PH.beam(parent, "%s_rb%d_%d" % (name, s, i), a, b, 0.08, 0.06, P['roof_rib'])
        elif ribs and kind == 'slate':
            for i in range(1, 5):
                f = i / 5.0
                a = M(X0 + 0.05, yc + s * hy * (1 - f), ze + (zr - ze) * f + th + 0.02)
                b = M(X1 - 0.05, yc + s * hy * (1 - f), ze + (zr - ze) * f + th + 0.02)
                PH.beam(parent, "%s_sl%d_%d" % (name, s, i), a, b, 0.05, 0.07, P['roof_rib'])
        # saçak tahtası
        PH.beam(parent, "%s_fas%d" % (name, s), M(X0, yc + s * hy, ze - 0.05), M(X1, yc + s * hy, ze - 0.05), 0.12, 0.16, P['wood_dk'])
    mr = P['snow'] if P['snow'] is not None else (P['thatch'] if kind == 'thatch' else P['roof_rib'])
    PH.beam(parent, name + "_ridge", M(X0 - 0.05, yc, zr + th + 0.04), M(X1 + 0.05, yc, zr + th + 0.04), 0.34 if kind != 'thatch' else 0.6,
            ridge_h if kind != 'thatch' else 0.34, mr)
    # alın üçgeni (rüzgâr tahtası) iki uçta
    for xe in (X0 + 0.02, X1 - 0.02):
        for s in (-1, 1):
            PH.beam(parent, "%s_bg%d_%d" % (name, s, int(xe * 10)), M(xe, yc + s * hy, ze + th * 0.5), M(xe, yc, zr + th * 0.8), 0.1, 0.24, P['wood_dk'])
    return zr + th


def gable_wall(parent, name, x0, x1, y, z, rise, m, t=0.2, axis='X'):
    """Beşik çatının alın üçgeni duvarı: taban x0..x1 kotu z, tepe ortada z+rise. axis 'X': duvar X boyunca, y sabit."""
    xc = (x0 + x1) / 2
    if axis == 'X':
        return PH.front_prism(parent, name, [(x0, z), (x1, z), (xc, z + rise)], y - t / 2, y + t / 2, m, col=True)
    return K.side_prism(parent, name, [(x0, z), (x1, z), (xc, z + rise)], y - t / 2, y + t / 2, m, col=True)


def wall(parent, name, x0, x1, y0, y1, z0, z1, m, holes=(), col=True):
    """Kutu duvar; holes = [(u0, u1, h0, h1)] boyunca (uzun eksen) delikler (kapı / pencere): parçalara bölünür."""
    along_x = (x1 - x0) >= (y1 - y0)
    a0, a1 = (x0, x1) if along_x else (y0, y1)
    cuts = sorted(holes)
    segs = []
    u = a0
    for (h0, h1, z_lo, z_hi) in cuts:
        if h0 > u:
            segs.append((u, h0, z0, z1))
        if z_lo > z0:
            segs.append((h0, h1, z0, z_lo))
        if z_hi < z1:
            segs.append((h0, h1, z_hi, z1))
        u = h1
    if u < a1:
        segs.append((u, a1, z0, z1))
    out = []
    for i, (p, q, za, zb) in enumerate(segs):
        if along_x:
            out.append(block(parent, "%s_%d" % (name, i), p, q, y0, y1, za, zb, m, col=col))
        else:
            out.append(block(parent, "%s_%d" % (name, i), x0, x1, p, q, za, zb, m, col=col))
    return out


def frame_post(parent, name, x, y, z0, z1, P, s=0.2, m=None):
    return K.box(parent, name, (x, y, (z0 + z1) / 2), (s, s, z1 - z0), m or P['wood_dk'], col=True)


def door_frame(parent, name, x, y, z0, w, h, P, axis='X', t=0.3, m=None):
    """Kapı kasası (iki dikme + lento) duvar boşluğuna; axis duvarın uzandığı yön."""
    m = m or P['wood_dk']
    for s in (-1, 1):
        c = (x + s * (w / 2 + 0.05), y, z0 + h / 2) if axis == 'X' else (x, y + s * (w / 2 + 0.05), z0 + h / 2)
        K.box(parent, "%s_j%d" % (name, s), c, (0.1, t + 0.04, h) if axis == 'X' else (t + 0.04, 0.1, h), m)
    K.box(parent, name + "_lin", (x, y, z0 + h + 0.06), (w + 0.3, t + 0.06, 0.12) if axis == 'X' else (t + 0.06, w + 0.3, 0.12), m)


# ------------------------------------------------------------------ bitki / taş (düşük üçgen, gerçek 3B)
def bush(parent, name, c, r, P, seed=1, n=3):
    rnd = random.Random(seed)
    for i in range(n):
        q = Vector(c) + Vector((rnd.uniform(-r, r) * 0.6, rnd.uniform(-r, r) * 0.6, 0))
        rr = r * rnd.uniform(0.55, 0.85)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr)
        for v in bm.verts:
            v.co.z *= 0.75
            v.co += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * rr * 0.12
        bmesh.ops.translate(bm, vec=q + Vector((0, 0, rr * 0.6)), verts=bm.verts)
        K.mesh_obj(parent, "%s_%d" % (name, i), bm, P['leaf'] if i % 2 == 0 else P['grass'])


def rock(parent, name, c, r, m, seed=1, flat=0.6, col=True):
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    for v in bm.verts:
        v.co.z *= flat
        v.co *= rnd.uniform(0.82, 1.12)
        if v.co.z < 0:
            v.co.z *= 0.4
    bmesh.ops.translate(bm, vec=Vector(c), verts=bm.verts)
    return K.mesh_obj(parent, name, bm, m, col=col)


def jar(parent, name, c, P, h=0.62, r=0.24, lid=True):
    """Toprak su küpü (lathe) + tahta kapak."""
    x, y, z = c
    prof = [(r * 0.55, 0.0), (r * 0.9, h * 0.18), (r, h * 0.5), (r * 0.8, h * 0.82), (r * 0.52, h * 0.92), (r * 0.58, h)]
    o = A.lathe(parent, name, [(a, b + z) for a, b in prof], P['clay'], segs=12, center=(x, y, 0), col=False)
    if lid:
        K.cyl(parent, name + "_lid", (x, y, z + h + 0.02), r * 0.62, 0.04, P['wood'], segs=10)
    colonly_box(parent, name + "_c", (x, y, z + h / 2), (r * 1.8, r * 1.8, h))
    return o


# ------------------------------------------------------------------ içe aktarılan bitmiş proplar
_imp = [0]
IMPORTS = []


def import_prop(root, asset, prop, loc, rot_z=0.0, scale=1.0, drop=()):
    """_tmp/assets/glb/<prop>.glb içe al, köke bağla (ad eki temiz, -col / -colonly korunur). Animasyon varsa aksiyon
    '<asset>_loop' NLA izine taşınır (glTF'te tek animasyon). drop: adı bu öneklerle başlayan nesneler silinir."""
    import re
    path = os.path.join(K.OUT_GLB, prop + ".glb")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    _imp[0] += 1
    k = _imp[0]
    col = root.users_collection[0]
    holder = bpy.data.objects.new("imp_%s_%d" % (prop, k), None)
    K._link(holder, root)
    shapes = set()
    for o in new:
        if o.type == 'ARMATURE':
            for pb in o.pose.bones:
                if pb.custom_shape is not None:
                    shapes.add(pb.custom_shape)
                    pb.custom_shape = None
    for o in list(new):
        if o in shapes:
            bpy.data.objects.remove(o, do_unlink=True)
            new.remove(o)
    for o in list(new):
        base = re.sub(r"\.\d+$", "", o.name)
        if any(base.startswith(d_) for d_ in drop):
            bpy.data.objects.remove(o, do_unlink=True)
            new.remove(o)
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
        if o.parent is None:
            o.parent = holder
    for o in new:
        base = re.sub(r"\.\d+$", "", o.name)
        mm = re.match(r"^(.*?)(-colonly|-col)$", base)
        o.name = ("%s_i%d%s" % (mm.group(1), k, mm.group(2))) if mm else ("%s_i%d" % (base, k))
    holder.location = loc
    holder.rotation_euler = (0, 0, rot_z)
    holder.scale = (scale, scale, scale)
    for o in new:
        ad = o.animation_data
        if ad is None:
            continue
        act = ad.action
        for t in list(ad.nla_tracks):
            for s in t.strips:
                act = act or s.action
            ad.nla_tracks.remove(t)
        ad.action = None
        if act is not None:
            act.name = "%s_loop_%s_%d" % (asset, prop, k)
            tr = ad.nla_tracks.new(); tr.name = asset + "_loop"
            st = tr.strips.new(asset + "_loop", 0, act)
            st.frame_start = 0
    bpy.context.view_layer.update()
    IMPORTS.append(prop)
    return holder, new


# ------------------------------------------------------------------ hareket: kemikli dalga yardımcıları (KK.Anim üstüne)
def fixed_bone(an, at=(0, 0, 0)):
    """Kıpırdamayan kök kemik: kısmi ağırlıkların geri kalanını alır (armature ağırlığı normalleştirir)."""
    if "fix" not in [b[0] for b in an.bones]:
        an.bone("fix", Vector(at), Vector(at) + Vector((0, 0.3, 0)), roll=(0, 0, 1))
        an.pose(lambda f, ph, out: out.__setitem__("fix", (0.0, 0.0, 0.0)))
    return "fix"


def billow(an, name, obj, centers, normal, radius, amp=0.06, k=1, phase=0.0, edge_fn=None):
    """Gergin bezin (çadır, gölgelik) ortası rüzgârla şişer / söner: merkezlerdeki kemikler normal yönünde kayar.
    edge_fn(p) -> 0..1 (kenarda 0: ip / direk sabit). Ağırlık = edge * gauss(uzaklık)."""
    fx = fixed_bone(an)
    nrm = Vector(normal).normalized()
    bones = []
    for i, c in enumerate(centers):
        bn = "%s_%d" % (name, i)
        an.bone(bn, Vector(c), Vector(c) + nrm * 0.3, roll=(0, 0, 1) if abs(nrm.z) < 0.9 else (0, 1, 0))
        bones.append((bn, Vector(c)))

    def fn(p):
        e = edge_fn(p) if edge_fn else 1.0
        ws = {}
        tot = 0.0
        for bn, c in bones:
            w = e * math.exp(-((p - c).length / radius) ** 2)
            ws[bn] = w; tot += w
        if tot > 1.0:
            for b in ws:
                ws[b] /= tot
            tot = 1.0
        ws[fx] = 1.0 - tot
        return ws
    an.weights(obj, fn)

    def pose(f, ph, out):
        for i, (bn, c) in enumerate(bones):
            # bone yerel Y = normal; loc (0, d, 0)
            d = amp * (0.6 * math.sin(k * ph + phase + i * 1.7) + 0.4 * math.sin(2 * k * ph + phase * 0.5 + i))
            out[bn] = {'loc': (0.0, d, 0.0)}
    an.pose(pose)


def ripple(an, name, obj, x0, x1, y0, y1, z, nx=3, ny=2, amp=0.018, k=1):
    """Su yüzeyi hafif dalgalanır: ızgara kemikler dikey kayar, komşular faz kaymalı; kenar (taş dudak) sabit."""
    fx = fixed_bone(an)
    bones = []
    for i in range(nx):
        for j in range(ny):
            c = Vector((x0 + (x1 - x0) * (i + 0.5) / nx, y0 + (y1 - y0) * (j + 0.5) / ny, z))
            bn = "%s_%d_%d" % (name, i, j)
            an.bone(bn, c, c + Vector((0, 0, 0.3)), roll=(0, 1, 0))
            bones.append((bn, c, i, j))
    rx = (x1 - x0) / nx; ry = (y1 - y0) / ny

    def fn(p):
        ex = min(p.x - x0, x1 - p.x) / max(0.3, 0.25 * (x1 - x0))
        ey = min(p.y - y0, y1 - p.y) / max(0.3, 0.25 * (y1 - y0))
        e = max(0.0, min(1.0, ex, ey))
        ws = {}; tot = 0.0
        for bn, c, i, j in bones:
            w = math.exp(-(((p.x - c.x) / rx) ** 2 + ((p.y - c.y) / ry) ** 2))
            ws[bn] = w; tot += w
        for b in ws:
            ws[b] = ws[b] / tot * e
        ws[fx] = 1.0 - e
        return ws
    an.weights(obj, fn)

    def pose(f, ph, out):
        for bn, c, i, j in bones:
            out[bn] = {'loc': (0.0, amp * math.sin(k * ph - i * 1.9 - j * 1.3), 0.0)}   # kemik yerel Y = dünya +Z
    an.pose(pose)


# ------------------------------------------------------------------ bağlam (glb'ye girmez)
def ctx(name):
    return PH.ctx_root(name)


def figure(cx, name, x, y, z, rot=0.0):
    """1,7 m ölçek figürü (gövde 1,3 + baş): ölçüm için kapı / merdiven / korkuluk yanına."""
    fm = K.mat("_figure", (0.85, 0.35, 0.2))
    K.cyl(cx, name + "_b", (x, y, z + 0.65), 0.2, 1.3, fm, segs=10)
    K.cyl(cx, name + "_h", (x, y, z + 1.48), 0.13, 0.26, fm, segs=10)


def water_plane(cx, x0, x1, y0, y1, z=0.0, bed=-2.5):
    KK.water_ctx(cx.name, x0, x1, y0, y1, z=z, bed=bed)


# ------------------------------------------------------------------ birleştirme + bitiş
def consolidate(root, keep=(), an=None):
    """Durağan görsel parçaları malzeme başına tek nesnede topla (glb'de az düğüm). -col / -colonly / iskelete bağlı /
    içe aktarılmış (imp_) dokunulmaz."""
    groups = {}
    keep = set(keep)
    if an is not None:
        for kind, o, d in an.binds:
            keep.add(o.name)
    for o in list(root.children_recursive):
        if o.type != 'MESH' or o.name.endswith("-col") or o.name.endswith("-colonly"):
            continue
        if o.parent is not None and o.parent.type == 'ARMATURE':
            continue
        if any(m.type == 'ARMATURE' for m in o.modifiers) or o.vertex_groups:
            continue
        anc = o.parent; skip = False
        while anc is not None:
            if anc.name.startswith("imp_") or anc.type == 'ARMATURE':
                skip = True; break
            anc = anc.parent
        if skip or o.name in keep or len(o.data.materials) != 1 or o.data.materials[0] is None:
            continue
        groups.setdefault(o.data.materials[0].name, []).append(o)
    inv = root.matrix_world.inverted()
    bpy.context.view_layer.update()
    for mname, objs in groups.items():
        bm = bmesh.new()
        for o in objs:
            me = o.data.copy()
            me.transform(inv @ o.matrix_world)
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
        for o in objs:
            bpy.data.objects.remove(o, do_unlink=True)
        me = bpy.data.meshes.new("%s_%s" % (root.name, mname))
        bm.to_mesh(me); bm.free()
        me.materials.append(bpy.data.materials[mname])
        o = bpy.data.objects.new("%s_%s" % (root.name, mname), me)
        K._link(o, root)


def tris(root):
    t = 0
    for o in root.children_recursive:
        if o.type == 'MESH' and not o.name.endswith("-colonly"):
            o.data.calc_loop_triangles()
            t += len(o.data.loop_triangles)
    return t


def _glb_check(name):
    import json, struct
    glb = os.path.join(K.OUT_GLB, name + ".glb")
    data = open(glb, "rb").read()
    ln = struct.unpack("<I", data[12:16])[0]
    js = json.loads(data[20:20 + ln])
    acc = js["accessors"]
    anims = []
    for an in js.get("animations", []):
        d = max(acc[s["input"]].get("max", [0])[0] for s in an["samplers"])
        anims.append((an.get("name"), len(an["channels"]), round(d, 3)))
    cols = sum(1 for n in js["nodes"] if n.get("name", "").endswith("-col") or n.get("name", "").endswith("-colonly"))
    t = 0
    for n in js["nodes"]:
        if "mesh" in n and not n.get("name", "").endswith("-colonly"):
            for p in js["meshes"][n["mesh"]]["primitives"]:
                t += acc[p["indices"]]["count"] // 3
    print("GLB_CHECK", name, "anims=%s" % anims, "colnodes=%d" % cols, "glb_tris=%d" % t, "nodes=%d" % len(js["nodes"]))
    return anims, t


def finish(root, name, an, details=(), view=(35, 22), check_frames=(0, 60, 120, 180), zoom=0.85, aim=None, video=True, merge=True):
    """İskelet kur -> tüm aksiyonları '<name>_loop' NLA izine koy -> döngü denetimi -> K.finish (glb + 3 açı + 4 sn video)
    -> glb'yi tek NLA animasyonuyla yeniden yaz -> glb denetimi."""
    if merge:
        consolidate(root, an=an)
    rig = an.build()
    track = name + "_loop"
    for o in root.children_recursive:
        ad = o.animation_data
        if ad is None or ad.action is None:
            continue
        act = ad.action
        ad.action = None
        tr = ad.nla_tracks.new(); tr.name = track
        st = tr.strips.new(track, 0, act); st.frame_start = 0
    sc = bpy.context.scene
    sc.frame_start = 0; sc.frame_end = N - 1

    def snap(f):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        out = []
        for o in root.children_recursive:
            if o.type == 'MESH' and not o.name.endswith("-colonly"):
                ev = o.evaluated_get(dg); me = ev.to_mesh()
                out += [ev.matrix_world @ v.co for v in me.vertices]
                ev.to_mesh_clear()
        return out
    a = snap(0); b = snap(N); q = snap(N // 4)
    d0 = max((p - r).length for p, r in zip(a, b)) if a else 0.0
    mv = max((p - r).length for p, r in zip(a, q)) if a else 0.0
    print("LOOP_CHECK", name, "maxdiff_0_vs_N=%.5f" % d0, "max_move_quarter=%.3f" % mv)
    sc.frame_set(0)
    t = tris(root)
    print("TRIS", name, t, "imports=%s" % IMPORTS)
    print("STAIRS", name, STAIR_LOG)
    if "--fast" in sys.argv:
        video = False
    K.finish(root, name, video=video)
    for tag, cam_loc, aim_, lens in (details or ()):
        detail_shot(root, name, tag, cam_loc, aim_, lens=lens)
    if check_frames and rig is not None and video:
        sc.render.resolution_x, sc.render.resolution_y = 640, 400
        lo, hi = K._bounds(root)
        co, c, dist = K._cam(sc, lo, hi, view[0], view[1], "chk")
        if aim is not None:
            off = co.location - c
            c = Vector(aim); co.location = c + off
        co.location = c + (co.location - c) * zoom
        shots = []
        for f in check_frames:
            sc.frame_set(f)
            p = os.path.join(K.OUT_TMP, "%s_f%03d.png" % (name, f))
            sc.render.filepath = p
            bpy.ops.render.render(write_still=True)
            shots.append(p)
        K._sheet(shots, os.path.join(K.OUT_SHOT, name + "_frames.png"))
    B.export_loop(root, name)
    _glb_check(name)
    return t


def detail_shot(root, name, tag, cam_loc, aim, lens=35, res=(1280, 720)):
    """Ek yakın görüntü (ölçüm için): kamera konumu + hedef. K.finish'ten SONRA çağır (sahne ışığı / zemin kurulu)."""
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("dcam_" + tag); cd.lens = lens
    co = bpy.data.objects.new("dcam_" + tag, cd); sc.collection.objects.link(co)
    co.location = Vector(cam_loc)
    co.rotation_euler = (Vector(aim) - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.eevee.taa_render_samples = 16
    sc.frame_set(0)
    p = os.path.join(K.OUT_SHOT, "%s_%s.png" % (name, tag))
    tmp = os.path.join(K.OUT_TMP, "%s_%s.png" % (name, tag))
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    import shutil, time
    for _ in range(10):
        try:
            shutil.copyfile(tmp, p); break
        except OSError as e:
            print("COPY_RETRY", e); time.sleep(1)
    print("DETAIL", p)
    return p
