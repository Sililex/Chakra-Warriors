"""Sonun Vadisi (lm_valley_of_end) — 01_HARITA §5: iki 80 m "kurucu" taş heykel, arada şelale, batı duvarında 4 kat teras,
nehir tabanı + kuru kıyı, moloz; plato üstünde yukarı dere ve taş köprü.
Kaynak: refs/landmarks/valley_of_end/Valley_of_the_End.png (aşağı akıştan bakış: iki heykel şelalenin iki yanında birbirine
dönük, el mühürü yapan kollar öne, şelale tepesi heykel göğsü hizasında, iki yanda yatay katmanlı yeşil-gri yar duvarları,
heykeller suyun içindeki kaya kaideye basar), Rematch_at_Final_Valley.png (üstten: heykel sırtları yar duvarına yaslı,
şelale iki heykelin arasını tam doldurur, dipte beyaz köpük, nehir aşağı akar).
KANON KURALI: kanon karakter yok -> heykeller "iki kurucu": aynı duruş / ölçek, yüzler aşınmış ve silik, saç / kimlik
ayrıntısı yok, genel samuray-ninja zırhı (katmanlı göğüslük, üç sıra omuz plakası, geniş kollu cüppe, belde kılıç).
Mantık: plato deresi (kuzey, +Y) dudaktan 50 m düşer, dipte köpük + serpinti, havuzdan nehir güneye (-Y) akar;
heykeller kaya kaidede; batı duvar terasları yürünür (-col), kıyı kuru çakıl.
Yön: +Y kuzey (yukarı akış), nehir -Y'ye akar. Orijin: havuz su yüzü ortası (su z=0).
  blender -b --python lm_valley_of_end.py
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
NAME = "lm_valley_of_end"
K.reset()
root = K.root(NAME)
M = W.Mats()
# kaynakta yar / kaya yeşilimsi gri: Mats kaya tonlarını o yöne çek
for m, tint in ((M.rock, (0.72, 0.76, 0.66)), (M.wet, (0.42, 0.50, 0.47))):
    for nd in m.node_tree.nodes:
        if nd.type == 'MIX':
            nd.inputs[7].default_value = (*[K._lin(c) for c in tint], 1)

STONE = (0.74, 0.80, 0.68); STONE2 = (0.64, 0.71, 0.61); STONE_HI = (0.95, 1.0, 0.92); MOSS = (0.50, 0.66, 0.40); GRASS = (0.58, 0.76, 0.40)
BANDS = ((0.78, 0.84, 0.72), (0.72, 0.78, 0.66), (0.82, 0.86, 0.74), (0.74, 0.80, 0.70), (0.80, 0.84, 0.70), (0.70, 0.76, 0.64))
SOIL = (0.62, 0.58, 0.46)
WL = 0.0
LIP_Y, LIP_Z = 60.0, 50.0
WALL_X = 48.0


# =========================================================================================== yar duvarları
def wall(side):
    """side -1 batı (4 teras), +1 doğu. FacetWall: yerel x = duvar boyu, ön yüz -Y; sonra döndürülür."""
    Wd, H, D = 300.0, 68.0, (74.0 if side < 0 else 44.0)   # batı: 4 teras x 7 m geri çekilme sırtı delmesin
    rnd = random.Random(31 if side < 0 else 57)
    w = C.FacetWall(Wd, H, D, seed=7, vseed=11 + side, dx=3.0, ds=2.0, edge=0.6, lip_h=6.0, lip_d=3.0)
    w.top_rows = [(3.0, 1.0), (8.0, 2.4), (15.0, 3.6)]
    w.back_rise = 6.0
    # katmanlar (kaynak: yatay kalın taş bantları, aralarında içe çekik ince oyuk)
    bands = []
    z = -3.0
    while z < H - 3:
        th = rnd.uniform(4.0, 8.5)
        bands.append((z, z + th, rnd.uniform(0.2, 0.5), BANDS[len(bands) % len(BANDS)] if rnd.random() < 0.7 else rnd.choice(BANDS)))
        z += th
        w.extra_s += [z - 0.7, z]
    terr = [14.0, 27.0, 40.0, 53.0] if side < 0 else []
    for t in terr:
        w.extra_s += [t, t + 0.8]

    def band_at(s):
        for b in bands:
            if s <= b[1]:
                return b
        return bands[-1]

    def bandprof(s):
        z0, z1, a, _ = band_at(s)
        u = (s - z0) / max(0.1, z1 - z0)
        return -a * min(1.0, u / 0.12, (1 - u) / 0.12)       # taş bandı öne kabarık, sınırda içe pah

    cells = C.scatter_cells(rnd, -Wd / 2 - 6, Wd / 2 + 6, -3.0, H, 9.0, 12.0)
    ff = C.facet_field([(cx, cs, rnd.uniform(-1.6, 1.6), rnd.uniform(-0.5, 0.5), rnd.uniform(-0.04, 0.04)) for cx, cs in cells], 0.012, kz=0.6)

    def widen(x):
        # aşağı akışta (güney) vadi genişler
        xs = x if side < 0 else -x
        return 18.0 * C.ss(-10.0, -140.0, xs)

    # kaynak: yarlar dikey sütun kayalar (10-18 m), önü yuvarlak kabarık, aralarında derin dikey yarık, tepeleri yuvarlak
    cb = [-Wd / 2 - 20.0]
    while cb[-1] < Wd / 2 + 20:
        cb.append(cb[-1] + rnd.uniform(10.0, 18.0))
    import bisect

    def colu(x):
        i = max(1, min(len(cb) - 1, bisect.bisect_right(cb, x)))
        a, b = cb[i - 1], cb[i]
        return 2.0 * (x - a) / (b - a) - 1.0, i

    def col_d(x, s):
        u, i = colu(x)
        amp = 2.2 + 1.2 * ((i * 7) % 3) / 2.0
        return -amp * (1.0 - u * u) ** 0.6 + 1.4 * C.ss(0.8, 1.0, abs(u))

    def terr_d(s):
        return sum(7.0 * C.ss(t, t + 0.8, s) for t in terr)
    dep = lambda x, s: 0.06 * s + bandprof(s) + 0.5 * ff(x, s) + widen(x) + terr_d(s) + col_d(x, s)
    w.dep_sh = dep
    w.dep_var = dep
    kn = rnd.uniform(0, 50)
    w.warp_var = lambda x, s: 0.8 * noise.noise(V((x * 0.03, s * 0.02, kn)))
    w.top_var = lambda x: H - 1.5 + 2.0 * noise.noise(V((x * 0.02, kn, 0.4))) + 3.5 * math.sqrt(max(0.0, 1.0 - colu(x)[0] ** 2))
    w.top_sh = w.top_var
    for i in range(9):
        cx = rnd.uniform(-130, 130)
        w.cracks.append(dict(pts=C.crack_path(rnd, cx, rnd.uniform(-2, 20), rnd.uniform(20, 45), rnd.uniform(70, 110), jag=10),
                             w=1.4, dep=1.8, rw=0.3))

    m, mg = WM[0], WM[1]

    def fn(c, n):
        reg, x, s = w.param(c)
        if reg in ("top", "back"):
            return (1, C.mul(GRASS if n.z > 0.6 else SOIL, C.shade(n, up=1.0, hi=0.95, mid=0.86, lo=0.76, down=0.7)))
        b = band_at(s)
        col = b[3]
        tt = noise.noise(V((x * 0.03, s * 0.04, kn)))
        col = tuple(min(1.0, q * (1 + 0.10 * tt)) for q in col)
        if n.z > 0.55:                                   # raf / basamak üstü: yeşil (kaynak: katman üstlerinde ot)
            if any(t - 0.2 < s < t + 1.2 for t in terr) or s > H - 8:
                return (1, C.mul(GRASS, 1.0))
            if n.z > 0.8 and tt > 0.15:
                return (1, C.mul(C.mixc(GRASS, col, 0.35), 0.95))   # yalnız seyrek ot öbekleri
            return (0, C.mul(col, 1.1))
        u = (s - b[0]) / max(0.1, b[1] - b[0])
        if u < 0.12:
            col = C.mul(col, 0.86)                       # bant altı oyuğu koyu (katman çizgisi)
        k = C.shade_facet(n, up=1.12, down=0.6, steps=((0.55, 1.12), (0.25, 1.0), (-0.10, 0.86), (-9, 0.68)))
        if w.crack_near(x, s) < 0.7:
            k *= 0.74
        cu = abs(colu(x)[0])
        if cu > 0.82:
            k *= 0.62                                    # sütunlar arası dikey yarık
        k *= 0.80 + 0.20 * C.ss(-3.0, 6.0, s)
        return (0, C.mul(col, k))
    rz = math.pi / 2 if side < 0 else -math.pi / 2
    o = L.obj(root, "wall_%s" % ("w" if side < 0 else "e"), w.build_bm(), [m, mg], fn, tile=8.0, rot_z=rz,
              loc=(side * WALL_X, 0, 0), suffix="-col")
    mk = WM[2]
    cr = w.crack_ribbons(root, "wall_%s_cracks" % ("w" if side < 0 else "e"), mk, col=(0.22, 0.26, 0.24))
    if cr is not None:
        R = Matrix.Rotation(rz, 4, 'Z')
        cr.data.transform(Matrix.Translation(V((side * WALL_X, 0, 0))) @ R)
    return o, w, widen


WM = (F.tex_vc_mat("M_lm_voe_cliff", "flora_rock_streak", (1, 1, 1), normal=False),
      F.tex_vc_mat("M_lm_voe_cliff_top", "flora_rock", (1, 1, 1), normal=False), F.vc_only_mat("M_lm_voe_crack", (1, 1, 1)))
wall_w = wall(-1)
wall_e = wall(1)


def wall_x(side, y):
    """duvar ön yüzünün yaklaşık x'i (zemin / kaya yerleşimi için)."""
    wd = wall_w[2] if side < 0 else wall_e[2]
    xl = y if side < 0 else -y
    return side * (WALL_X + wd(xl))


# =========================================================================================== şelale uçurumu + plato
TIERS = [{'y': LIP_Y, 'z': LIP_Z, 'w': 38.0, 'rec': 5.0, 'cd': 3.0}]
cl = W.Cliff(TIERS, z0=-9.0, back=92.0, X=66.0, s=4.0, seed=33, wing=(0.0, 0.0), bulge=0.0, amp=3.2, step=2.4)
cl.pool_wl = WL
cl.build(root, M, "fall_cliff")
TH = 7.0
hw = TIERS[0]['w'] * 0.55
W.fall_sheet(root, M, "fall", cl, 0, -hw, hw, WL - 1.0, TH, spread=0.08, ncol=30, nrow=30, fold=0.16, seed=5)
W.strands(root, M, "fall_strand", cl, 0, [-hw - 1.4, hw + 1.2], WL - 1.0, TH, 3.0, seed=9)
y_imp = LIP_Y - TH - 0.6
W.foam_ring(root, M, "foam", (0, y_imp, 0), hw * 1.15, 9.0, WL, 4.0, n_ang=48, seed=3)
W.mist(root, M, "mist_base", (0, y_imp - 3.0, WL), 22.0, 10.0, 34.0, 4.0, n=9, seed=8)
W.channel_water(root, M, "upper_river", cl, 0, 150.0, LIP_Y + 1.2, 4.0, nx=10, ny=14)
W.bank_rocks(root, M, "lip_rock", cl, 0, LIP_Y + 2.0, LIP_Y + 40.0, 8, seed=12, size=(0.8, 1.4))


# =========================================================================================== nehir tabanı + kuru kıyı
def cxr(y):
    return 5.0 * math.sin(y * 0.018 + 0.6) * C.ss(30, -40, y)


def hwr(y):
    return 22.0 + 4.0 * math.sin(y * 0.031)


def zf(x, y):
    u = abs(x - cxr(y)) / hwr(y)
    z = -3.2 * (1 - C.ss(0.55, 1.0, u))
    z = z if u < 1 else 0.5 + 1.6 * C.ss(1.0, 1.9, u)
    # şelale dibi havuzu (y ~ 30-60)
    e = math.sqrt((x / 36.0) ** 2 + ((y - 40.0) / 24.0) ** 2)
    if e < 1.0:
        z = min(z, -7.0 * (1 - C.ss(0.4, 1.0, e)) + 1.2 * C.ss(0.7, 1.0, e))
    z += 0.35 * noise.noise(V((x * 0.08, y * 0.08, 3.3)))
    return z


X0, X1, Y0, Y1, ST = -74.0, 74.0, -150.0, 64.0, 2.5
nx, ny = int((X1 - X0) / ST), int((Y1 - Y0) / ST)
bm = bmesh.new()
G = [[bm.verts.new((X0 + i * ST, Y0 + j * ST, zf(X0 + i * ST, Y0 + j * ST))) for i in range(nx + 1)] for j in range(ny + 1)]
wet = []
for j in range(ny):
    for i in range(nx):
        f = bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
        zs = [v.co.z for v in f.verts]
        if min(zs) < WL:
            wet.append((i, j))


def bed_fn(c, n):
    if c.z < WL - 0.15:
        return (0, (0.78, 0.84, 0.86))
    if c.z < WL + 0.45:
        return (1, (0.86, 0.84, 0.80))
    if c.z < 1.6:
        return (2, (1.0, 0.98, 0.94) if noise.noise(c * 0.2) > -0.2 else (0.92, 0.90, 0.84))
    return (3, (1.0, 1.0, 1.0))
L.obj(root, "river_bed", bm, [M.bed, M.dirt_wet, M.pebble, M.grass], bed_fn, tile=6.0, suffix="-col")
# su yüzü: her satırda kıyının gerçek sıfır çizgisini bulan şerit (2 m basamak yok), doku düzensiz seyrek akış çizgileri
def river_tex():
    import numpy as np
    R = 512
    base = W._pnoise(R, 2.0, 2.0, 31)
    streak = W._pnoise(R, 16.0, 1.6, 32) * 0.6 + W._pnoise(R, 40.0, 3.0, 33) * 0.4
    streak = streak.ravel().argsort().argsort().reshape(streak.shape) / (streak.size - 1.0)
    gate = W._pnoise(R, 3.0, 4.0, 34)
    deep = np.array((0.36, 0.62, 0.74)); light = np.array((0.52, 0.78, 0.86)); wht = np.array((0.94, 0.98, 1.0))
    t = W._ss(0.35, 0.75, base)[..., None]
    rgb = deep * (1 - t) + light * t
    w_ = (W._ss(0.955, 0.975, streak) * W._ss(0.45, 0.6, gate))[..., None]
    rgb = rgb * (1 - w_) + wht * w_
    a = 0.80 + 0.15 * w_[..., 0]
    W._save_rgba("lm_river", rgb, a)
river_tex()
m_riv, mp_riv = W.flow_mat("M_lm_voe_river", "lm_river", 'BLEND', rough=0.15)
M.flows.append((mp_riv, 1))


def shore(y, sgn):
    """y satırında merkezden sgn yönünde zf'nin 0'ı geçtiği x (kaba adım + ikiye bölme)."""
    xc = 0.0 if y > 14 else cxr(y)
    x0 = xc
    x = xc
    while abs(x - xc) < 80:
        x1 = x + sgn * 0.6
        if zf(x1, y) > WL:
            a, b = x, x1
            for _ in range(14):
                m_ = (a + b) / 2
                if zf(m_, y) > WL:
                    b = m_
                else:
                    a = m_
            return b
        x = x1
    return x


bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
rows = []
y = Y0
th = 0.17
while y <= 62.0:
    xl, xr = shore(y, -1) - 1.2, shore(y, 1) + 1.2
    rows.append([bm.verts.new((xl + (xr - xl) * k / 16, y, WL)) for k in range(17)])
    y += 2.0
for r0, r1 in zip(rows[:-1], rows[1:]):
    for k in range(16):
        f = bm.faces.new((r0[k], r0[k + 1], r1[k + 1], r1[k]))
        for l in f.loops:
            c = l.vert.co
            wob = 0.04 * noise.noise(V((c.x * 0.05, c.y * 0.05, 9.0)))
            l[uvl].uv = ((c.x * math.cos(th) - c.y * math.sin(th)) / 34.0 + wob, -(c.x * math.sin(th) + c.y * math.cos(th)) / 26.0)
me = bpy.data.meshes.new("river_water"); bm.to_mesh(me); bm.free()
me.materials.append(m_riv)
K._link(bpy.data.objects.new("river_water", me), root)
# akıntı köpüğü: havuz çıkışı ve kayaların arkasında (köpük halkası, küçük)
W.foam_ring(root, M, "foam_out", (cxr(8.0), 8.0, 0), 14.0, 6.0, WL, 2.0, n_ang=30, seed=7)


# =========================================================================================== heykeller
# Kaynak karesi (Valley_of_the_End.png): iki figür birbirine dönük (profil), ayaklar hafif açık, kaya kaidede; önü açık uzun
# cüppe (altında geniş hakama), sıra sıra lamel göğüslük (satırlar arası oluk), üç kat kavisli omuz plakası, belde kuşak +
# kalça plakaları, bir el yüz hizasında iki parmak dik mühür, öbür el kalçada kılıç kabzasında, yenler yumuşak kıvrımla sarkar.
# Yöntem: her parça kaba kafes (loft / boru) -> Catmull-Clark (subsurf) uygulanır -> tek gövde; renk köşe başına
# (oyuk / kıvrım koyuluğu + yağmur izi + üst yüzde yosun), tek taş dokusu, yumuşak gölgeleme. Çarpışma = kaba kafes (-colonly).
# Kanon kuralı: yüz genel insan yüzü (alın kemeri, elmacık, çene, burun), saç / kimlik ayrıntısı yok.
FRONT = math.pi / 2


def arc_pts(cx, cy, rx, ry, a0, a1, n, z, fn=None):
    out = []
    for k in range(n):
        a = a0 + (a1 - a0) * k / (n - 1)
        m = fn(a) if fn else 1.0
        out.append(V((cx + rx * m * math.cos(a), cy + ry * m * math.sin(a), z)))
    return out


def shell_sec(cx, cy, rx, ry, a0, a1, n, z, t, fn=None):
    return arc_pts(cx, cy, rx, ry, a0, a1, n, z, fn) + arc_pts(cx, cy, rx - t, ry - t, a0, a1, n, z, fn)[::-1]


def fold(amp, k, ph):
    return lambda a: 1 + amp * (abs(math.sin(k * a / 2 + ph)) - 0.6)


def subsurf_mesh(bm, level, crease=0.85, ang=38.0):
    """kafes kenarları keskin açılıysa kırışık (crease): plaka / kapak hatları korunur, yalnız köşeler yuvarlanır."""
    bm.normal_update()
    cl = bm.edges.layers.float.get("crease_edge") or bm.edges.layers.float.new("crease_edge")
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(ang):
            e[cl] = crease
    me = bpy.data.meshes.new("_ss"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("_ss", me)
    bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new("s", 'SUBSURF'); md.levels = level; md.render_levels = level
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True); bpy.data.meshes.remove(me)
    return me2


def statue_parts(seed):
    """[(bm, subsurf seviyesi)] yerel: yüz +Y, taban z=0, boy 80 m (baş 10.7 m = 1/7.5)."""
    parts = []

    def P(level=1):
        b = bmesh.new(); parts.append((b, level)); return b
    # --- ayaklar: sandalet tabanı + ayak sırtı, hakama bacakları (bilekten kalçaya genişler)
    for sx in (-1, 1):
        fx = sx * 5.4
        b = P(1)
        L.loft(b, [[V((fx + 2.5 * math.cos(a), 2.2 + 5.2 * math.sin(a) * (1.0 if math.sin(a) > 0 else 0.6), z))
                    for a in [2 * math.pi * k / 10 for k in range(10)]] for z in (0.0, 1.0, 2.6)])
        b = P(1)
        L.loft(b, [L.ring((fx + sx * 0.5 * t_, 0.6, z), rx, ry, 12, fold(0.10, 4, seed + sx))
                   for t_, z, rx, ry in ((0.0, 1.8, 2.2, 2.4), (0.15, 4.5, 2.9, 3.1), (0.4, 11.0, 3.8, 4.1),
                                         (0.7, 19.0, 4.6, 4.9), (1.0, 28.0, 5.2, 5.4))])
    # --- önü açık uzun cüppe (C kesit), etek kıvrımlı, yukarıda gövdeye kapanır
    b = P(1)
    rings = []
    for z, rx, ry, h_ in ((7.0, 14.6, 10.6, 0.80), (12.0, 13.6, 9.8, 0.66), (19.0, 12.3, 8.9, 0.50), (26.0, 11.1, 8.0, 0.36),
                          (32.0, 10.0, 7.2, 0.26), (37.0, 9.8, 7.0, 0.20)):
        amp = 0.05 + 0.06 * (37.0 - z) / 30.0
        rings.append(shell_sec(0, -0.5, rx, ry, FRONT + h_, FRONT + 2 * math.pi - h_, 22, z, 0.8, fold(amp, 11, seed * 0.7)))
    for k, p in enumerate(rings[0]):
        p.z += 0.7 * math.sin(k * 0.8 + seed)
    L.loft(b, rings)
    # --- gövde çekirdeği: kalça -> geniş göğüs -> omuz -> trapez -> boyun dibi
    b = P(1)
    L.loft(b, [L.ring((0, 0.0, z), rx, ry, 20) for z, rx, ry in
               ((31.0, 9.2, 6.6), (40.0, 9.8, 7.2), (50.0, 11.4, 8.0), (57.0, 12.2, 7.8), (61.0, 12.4, 7.0),
                (63.6, 9.0, 5.8), (65.2, 5.0, 4.2), (66.2, 3.5, 3.4))])
    # --- lamel göğüslük: 6 sıra bağımsız şerit (sıralar arası oluk), dikey plaka çizgileri hafif oyuk
    cols = 10
    def groove(a):
        u = (a / (2 * math.pi) * cols) % 1.0
        return 1.0 - 0.045 * math.exp(-((u - 0.5) / 0.08) ** 2)
    zr = 34.0
    for row in range(6):
        z0, z1 = zr, zr + 4.0
        b = P(1)
        def pr(z):
            t_ = (z - 31.0) / 30.0
            return 9.4 + 2.9 * math.sin(math.pi * min(1.0, t_ * 0.95)), 7.0 + 1.3 * math.sin(math.pi * min(1.0, t_ * 0.95))
        rx, ry = pr((z0 + z1) / 2)
        L.loft(b, [L.ring((0, 0.0, z0 + 0.05), rx - 0.2, ry - 0.2, 20, groove), L.ring((0, 0.0, z0 + 0.5), rx + 0.85, ry + 0.85, 20, groove),
                   L.ring((0, 0.0, z1 - 0.5), rx + 0.45, ry + 0.45, 20, groove), L.ring((0, 0.0, z1 + 0.25), rx - 0.1, ry - 0.1, 20, groove)])
        zr = z1
    # --- kuşak (kalın) + önde düğüm
    b = P(1)
    L.loft(b, [L.ring((0, -0.1, z), rx, ry, 20) for z, rx, ry in ((30.2, 10.0, 7.3), (31.0, 10.5, 7.8), (33.4, 10.5, 7.8), (34.2, 10.0, 7.3))])
    b = P(1)
    L.loft(b, [L.ring((1.5, 7.9, z), 1.6, 0.9, 8) for z in (29.0, 31.8, 34.0)])
    # --- kalça plakaları (kusazuri): 2 sıra x 5 kavisli plaka, önde açıklık
    for row, (z1, z0, rr) in enumerate(((30.5, 24.0, 10.9), (26.0, 19.5, 11.6))):
        n = 5
        span = 2 * math.pi - 1.4
        for k in range(n):
            a0 = FRONT + 0.7 + k * span / n + 0.04
            a1 = a0 + span / n - 0.08
            b = P(1)
            L.loft(b, [shell_sec(0, -0.4, rr + 1.0, (rr + 1.0) * 0.74, a0, a1, 4, z0, 0.7),
                       shell_sec(0, -0.4, rr + 0.3, (rr + 0.3) * 0.74, a0, a1, 4, (z0 + z1) / 2, 0.7),
                       shell_sec(0, -0.4, rr, rr * 0.74, a0, a1, 4, z1, 0.7)])
    # --- yaka: kalın, yüksek, öne doğru V açılır
    b = P(1)
    L.loft(b, [shell_sec(0, 0.4, r, r * 0.9, FRONT + 0.45, FRONT + 2 * math.pi - 0.45, 12, z, 1.2)
               for z, r in ((61.0, 7.6), (65.0, 6.6), (68.2, 5.6))])
    # --- boyun (kısa, trapezden çıkar)
    b = P(1)
    L.loft(b, [L.ring((0, 0.5 + 0.2 * k, z), r, r * 0.95, 10) for k, (z, r) in enumerate(((64.5, 4.4), (67.6, 3.9), (70.2, 3.4)))])
    # --- baş (1/7.5 boy): kafatası yuvarlak, alt kesitler köşeli çene (süperelips)
    b = P(1)
    hs = [(69.2, 1.9, 1.4, 2.2, 3.0), (70.0, 3.1, 2.7, 1.7, 3.4), (71.2, 3.6, 3.5, 1.1, 3.0), (72.6, 3.9, 4.1, 0.6, 2.6),
          (74.0, 4.0, 4.4, 0.45, 2.3), (75.4, 4.1, 4.6, 0.35, 2.2), (76.8, 4.15, 4.7, 0.1, 2.1), (78.2, 3.85, 4.4, -0.2, 2.0),
          (79.3, 3.0, 3.5, -0.35, 2.0), (80.0, 1.5, 1.8, -0.4, 2.0)]
    rings = []
    for z, rx, ry, cy, pe in hs:
        def sup(a, pe=pe):
            c, s_ = abs(math.cos(a)), abs(math.sin(a))
            return (c ** pe + s_ ** pe) ** (-1.0 / pe) if pe != 2.0 else 1.0
        rings.append(L.ring((0, 0.6 + cy, z), rx, ry, 20, sup))
    L.loft(b, rings)
    HF = lambda z: 0.6 + dict((h[0], h[3] + h[2]) for h in hs).get(z, 0)
    # burun: elmas kesitli kama, kökü kaş arasında, ucu öne
    b = P(1)
    L.loft(b, [[V((0, y0 - 0.9, z)), V((w, y0, z)), V((0, y0 + d, z)), V((-w, y0, z))]
               for z, y0, w, d in ((75.3, 5.15, 0.55, 0.15), (74.2, 5.10, 0.60, 0.65), (72.9, 5.0, 0.78, 1.25), (72.2, 4.9, 0.85, 1.0),
                                  (71.85, 4.85, 0.55, 0.4))][::-1])     # alttan üste (dışa bakan sarım)
    # kaş kemeri: alın önünde yay
    b = P(1)
    L.tube(b, [(4.15 * 0.99 * math.cos(FRONT + t), 0.95 + 4.6 * 0.99 * math.sin(FRONT + t), 75.7 + 0.15 * abs(t))
               for t in (-0.9, -0.45, 0.0, 0.45, 0.9)], [0.2, 0.38, 0.34, 0.38, 0.2], segs=6)
    # elmacık + çene ucu
    for sx in (-1, 1):
        b = P(1)
        a = FRONT - sx * 0.72
        L.loft(b, [L.ring((3.85 * math.cos(a), 1.2 + 4.1 * math.sin(a), z), r, r * 1.3, 8) for z, r in ((72.4, 0.35), (73.2, 0.75), (74.0, 0.3))])
    b = P(1)
    L.loft(b, [L.ring((0, 4.0, z), rx, 0.7, 8) for z, rx in ((69.0, 0.6), (69.6, 1.2), (70.4, 0.8))])
    # dudak çizgisi: ağız hizasında hafif kabarık üst dudak
    b = P(1)
    L.tube(b, [(-0.9, 5.0, 71.0), (0.0, 5.25, 71.1), (0.9, 5.0, 71.0)], [0.22, 0.3, 0.22], segs=6)
    # kulaklar
    for sx in (-1, 1):
        b = P(1)
        L.loft(b, [L.ring((sx * 3.95, 0.6, z), r, r * 1.4, 8) for z, r in ((72.6, 0.2), (73.1, 0.42), (74.5, 0.45), (75.1, 0.22))])
    # --- omuz plakaları (sode): 3 kat kavisli plaka, alt kenar dışa açılır; omuzlar kalçadan belirgin geniş
    for sx in (-1, 1):
        cx = sx * 12.6
        ac = 0.0 if sx > 0 else math.pi
        for r_ in range(3):
            z1 = 63.0 - r_ * 4.0; z0 = z1 - 4.6
            rx0 = 5.4 + 0.6 * r_
            b = P(1)
            L.loft(b, [shell_sec(cx + sx * 0.7 * r_, 0.3, rx0 + 1.1, rx0 * 1.25 + 1.1, ac - 1.45, ac + 1.45, 6, z0, 0.8),
                       shell_sec(cx + sx * 0.7 * r_, 0.3, rx0 + 0.4, rx0 * 1.25 + 0.4, ac - 1.45, ac + 1.45, 6, (z0 + z1) / 2, 0.8),
                       shell_sec(cx + sx * 0.7 * r_, 0.3, rx0, rx0 * 1.25, ac - 1.45, ac + 1.45, 6, z1, 0.8)])
        b = P(1)        # üst kol
        L.tube(b, [(sx * 12.0, 0.2, 62.0), (sx * 13.2, 0.6, 54.0), (sx * 13.6, 1.4, 46.5)], [4.0, 3.6, 3.2], segs=10)
    # --- mühür kolu (+X): dirsek -> ön kol göğüs önünde yukarı -> el yüz hizasında
    b = P(1)
    L.tube(b, [(13.6, 1.4, 46.5), (12.2, 5.0, 50.5), (9.2, 8.6, 56.5), (6.6, 10.4, 61.5)], [3.2, 3.0, 2.6, 2.2], segs=10)
    HX, HY = 5.6, 11.0
    b = P(1)            # avuç + bilek (yan duran el: avuç -X'e, parmaklar yukarı)
    L.loft(b, [L.ring((HX, HY, z), rx, ry, 8) for z, rx, ry in ((61.0, 1.7, 2.0), (62.6, 1.6, 2.5), (65.2, 1.4, 2.6), (66.4, 1.1, 2.2))])
    # işaret + orta parmak dik, yan yana (y ekseninde ayrık), boğumlu
    for dy, top in ((-0.95, 73.6), (0.75, 73.0)):
        b = P(1)
        zs = [65.6, 67.6, 68.2, 70.4, 71.0, top]
        rs = [0.88, 0.78, 0.84, 0.72, 0.76, 0.58]
        L.tube(b, [(HX - 0.1 - 0.05 * i, HY + dy * (1 + 0.02 * i), z) for i, z in enumerate(zs)], rs, segs=8)
    # yüzük + serçe parmak avuca kıvrık
    for dy in (1.4, 2.4):
        b = P(1)
        L.tube(b, [(HX, HY + dy * 0.6, 65.8), (HX - 1.0, HY + dy * 0.6, 67.2), (HX - 1.8, HY + dy * 0.55, 66.2), (HX - 1.6, HY + dy * 0.5, 64.8)],
               [0.62, 0.58, 0.55, 0.5], segs=8)
    b = P(1)            # başparmak kıvrık parmakların üstünde
    L.tube(b, [(HX + 0.4, HY - 1.6, 62.8), (HX - 0.6, HY - 1.0, 64.6), (HX - 1.6, HY + 0.6, 65.6), (HX - 1.8, HY + 1.6, 65.9)],
           [0.75, 0.68, 0.62, 0.55], segs=8)
    # --- kılıç kolu (-X): ön kol kalçaya iner, yumruk kabzada
    b = P(1)
    L.tube(b, [(-13.6, 1.4, 46.5), (-12.6, 4.4, 41.6), (-9.8, 7.0, 37.6)], [3.2, 2.8, 2.4], segs=10)
    b = P(1)
    L.loft(b, [L.ring((-8.6, 8.0, z), rx, rx * 1.15, 8) for z, rx in ((34.4, 1.6), (35.6, 2.3), (37.6, 2.3), (38.8, 1.6))])
    b = P(1)            # kabza + tsuba + kın
    L.tube(b, [(-7.4, 13.6, 38.6), (-8.8, 5.0, 35.0)], [0.8, 0.8], segs=8)
    L.loft(b, [L.ring((-8.9, 4.5, 34.8), 1.9, 1.9, 8), L.ring((-9.0, 3.9, 34.6), 1.9, 1.9, 8)])
    L.tube(b, [(-9.1, 3.6, 34.5), (-10.8, -6.0, 30.4), (-12.6, -16.5, 26.0)], [1.15, 1.1, 0.95], segs=8)
    # --- yenler (kaynak: kaldırılan kolun yeni ön koldan perde gibi dize kadar sarkar; kılıç kolununki dirsekten)
    b = P(1)
    L.loft(b, [L.ring((cx_, cy_, z), rx, ry, 14, fold(a_, 7, seed))
               for cx_, cy_, z, rx, ry, a_ in ((13.0, 5.2, 24.5, 1.0, 4.6, 0.16), (13.4, 5.0, 26.5, 1.8, 6.0, 0.18),
                                              (13.4, 5.2, 34.0, 2.3, 6.8, 0.16), (12.8, 5.8, 43.0, 2.6, 6.6, 0.12),
                                              (11.4, 7.0, 51.0, 2.6, 5.4, 0.08), (9.4, 8.6, 57.0, 2.4, 3.8, 0.05),
                                              (7.6, 9.8, 60.0, 2.4, 2.6, 0.03))])
    b = P(1)
    L.loft(b, [L.ring((-cx_, cy_, z), rx, ry, 14, fold(a_, 6, seed + 2))
               for cx_, cy_, z, rx, ry, a_ in ((14.6, 1.8, 24.5, 1.6, 5.4, 0.16), (14.8, 1.8, 26.5, 2.6, 6.4, 0.16),
                                              (15.0, 2.0, 33.0, 3.4, 6.6, 0.12), (14.8, 2.4, 40.0, 3.6, 5.6, 0.08),
                                              (14.0, 2.6, 46.0, 2.6, 3.6, 0.04))])
    return parts


m_st = F.tex_vc_mat("M_lm_voe_statue", "flora_rock_streak", (1, 1, 1), normal=False)


def build_statue(name, seed, rz, loc, mirror):
    parts = statue_parts(seed)
    cage = bmesh.new()
    full = bmesh.new()
    for b, lvl in parts:
        tmp = bpy.data.meshes.new("_c"); b.to_mesh(tmp); cage.from_mesh(tmp); bpy.data.meshes.remove(tmp)
        nf = len(b.faces)
        me2 = subsurf_mesh(b, lvl)
        full.from_mesh(me2); bpy.data.meshes.remove(me2)
    R = Matrix.Translation(V(loc)) @ Matrix.Rotation(rz, 4, 'Z') @ (Matrix.Scale(-1, 4, V((1, 0, 0))) if mirror else Matrix.Identity(4))
    out = []
    for bm, suf in ((full, ""), (cage, "-colonly")):
        bm.transform(R)
        if mirror:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        # kafes sarımı yapı gereği dışa bakar (ccw halkalar); recalc iç içe kabuklarda ters çeviriyordu
        bm.normal_update()
        me = bpy.data.meshes.new(name + suf)
        if suf == "":
            # köşe rengi: oyuk koyuluğu (komşuların normal düzlemine göre konumu), 3 yumuşatma geçişi
            cav = {}
            for v in bm.verts:
                s = 0.0
                for e in v.link_edges:
                    d = e.other_vert(v).co - v.co
                    if d.length > 1e-6:
                        s += v.normal.dot(d.normalized())
                cav[v] = s / max(1, len(v.link_edges))
            for _ in range(3):
                cav = {v: 0.5 * cav[v] + 0.5 * sum(cav[e.other_vert(v)] for e in v.link_edges) / max(1, len(v.link_edges)) for v in bm.verts}
            vcol = {}
            for v in bm.verts:
                c = v.co
                t = noise.noise(V((c.x * 0.07, c.y * 0.07, c.z * 0.05 + seed)))
                col = C.mixc(STONE, STONE2, 0.5 + 0.5 * t)
                occ = C.ss(0.02, 0.22, cav[v])                       # içbükey -> koyu
                k = 1.0 - 0.42 * occ
                col = C.mixc(col, STONE_HI, 0.55 * C.ss(0.03, 0.2, -cav[v]))   # dışbükey kenar açık ton
                rain = noise.noise(V((c.x * 0.45, c.y * 0.45, c.z * 0.025 + seed * 3)))
                k *= 1.0 - 0.10 * C.ss(0.25, 0.55, rain)             # dikey yağmur izleri
                k *= 0.72 + 0.28 * C.ss(1.0, 12.0, c.z - loc[2])     # ayak dibi nemli
                nz = v.normal.z
                mo = C.ss(0.55, 0.85, nz) * C.ss(-0.1, 0.3, noise.noise(c * 0.2 + V((seed, 0, 0)))) * 0.75
                mo = max(mo, occ * 0.35 * C.ss(0.0, 0.5, nz + 0.3))  # oyuklarda biraz yosun
                col = C.mixc(col, MOSS, mo)
                vcol[v] = C.mul(col, k)
            uvl = bm.loops.layers.uv.new("UVMap")
            cl = bm.loops.layers.color.new("Col")
            for f in bm.faces:
                n = f.normal
                ax = max(range(3), key=lambda i: abs(n[i]))
                for l in f.loops:
                    c = l.vert.co
                    uv = (c.x, c.y) if ax == 2 else ((c.x, c.z) if ax == 1 else (c.y, c.z))
                    l[uvl].uv = (uv[0] / 13.0, uv[1] / 13.0)
                    col = vcol[l.vert]
                    l[cl] = (K._lin(col[0]), K._lin(col[1]), K._lin(col[2]), 1.0)
        bm.to_mesh(me); bm.free()
        if suf == "":
            me.materials.append(m_st)
            for p in me.polygons:
                p.use_smooth = True
        o = bpy.data.objects.new(name + suf, me)
        K._link(o, root)
        out.append(o)
    return out


ST_Y = 44.0
for side in (-1, 1):
    sx = side * 33.0
    # kaya kaide: şelale kenarında, sudan çıkan düz tepeli taş blok (ayaklar üstünde)
    bm = F.rock_bm((30.0, 26.0, 13.0), 40 + side, cuts=9, sub=2, amp=0.12, flare=1.12, bury=0.0, cut_hi=0.86)
    zt = max(v.co.z for v in bm.verts)
    for v in bm.verts:
        if v.co.z > zt - 1.2:
            v.co.z = zt
    bmesh.ops.translate(bm, vec=(sx + side * 1.0, ST_Y, 3.2 - zt), verts=bm.verts)
    L.obj(root, "plinth_%d" % side, bm, [M.boulder, M.moss], L.stone_fn((0.70, 0.78, 0.70), (0.52, 0.64, 0.42), moss_dot=0.8, dark_z=(-2, 2)),
          tile=4.0, suffix="-col")
    # batı heykeli doğuya, doğu heykeli batıya bakar (kaynak: profil), 12 derece aşağı akışa dönük
    rz = -math.radians(95) if side < 0 else math.radians(95)   # kaynak: karşıdakine bakar, 5 derece aşağı akışa
    build_statue("statue_%s" % ("w" if side < 0 else "e"), 5 if side < 0 else 9, rz, (sx, ST_Y, 3.0), side < 0)


# =========================================================================================== moloz, kıyı kayaları
rnd = random.Random(77)
k = 0
for i in range(24):
    y = rnd.uniform(-145, 30)
    side = rnd.choice((-1, 1))
    xw = wall_x(side, y)
    kind = rnd.random()
    if kind < 0.45:          # duvar dibi moloz yığını (iri)
        x = xw - side * rnd.uniform(1, 8)
        sz = rnd.uniform(3.0, 7.5)
    elif kind < 0.85:        # kuru kıyıda dağınık
        x = cxr(y) + side * rnd.uniform(hwr(y) * 0.9, hwr(y) * 1.6)
        sz = rnd.uniform(1.2, 3.5)
    else:                    # suyun içinde ıslak kaya
        x = cxr(y) + side * rnd.uniform(0.2, 0.8) * hwr(y)
        sz = rnd.uniform(1.5, 4.0)
    if side * x > side * xw - 0.5:
        continue
    z = zf(x, y)
    N.rock_obj(root, "rubble%d" % k, (sz * 1.3, sz, sz * 0.75), 100 + k, (x, y, z), rnd.uniform(0, 6.28),
               M.boulder if z < 0.5 else M.boulder_dry, M.moss, tile=sz * 1.5, sink=0.3, moss_dot=0.7)
    k += 1
# şelale dibinin kenarında büyük düşmüş bloklar
for i, (x, y, sz) in enumerate(((-22, 26, 6.0), (24, 22, 5.0), (-40, 8, 7.0), (41, -10, 6.5), (-36, -60, 5.5), (37, -95, 6.0))):
    N.rock_obj(root, "block%d" % i, (sz * 1.4, sz, sz * 0.9), 300 + i, (x, y, zf(x, y)), i * 1.3, M.boulder, M.moss,
               tile=sz * 1.4, sink=0.25, moss_dot=0.7)


# =========================================================================================== plato üstü taş köprü (yukarı dere üstünde)
mb = K.mat_tex("M_lm_voe_bridge_stone", "M_stone", tint=(0.80, 0.84, 0.78))
bm = bmesh.new()
BY = 128.0
span = 22.0
xs = [-30.0 + 60.0 * i / 48 for i in range(49)]


def zlo(x):
    u = abs(x) / span
    return LIP_Z - 3.0 if u >= 1 else LIP_Z - 2.0 + 5.5 * math.sqrt(max(0.0, 1 - u * u))


def zhi(x):
    return LIP_Z + 5.0 - 4.5 * (x / 30.0) ** 2
L.arch_solid(bm, xs, zlo, zhi, BY - 3.0, BY + 3.0)
for sy in (-1, 1):
    L.arch_solid(bm, xs, lambda x: zhi(x) - 0.01, lambda x: zhi(x) + 1.0, BY + sy * 3.0 - 0.45, BY + sy * 3.0 + 0.45)
L.obj(root, "plateau_bridge", bm, [mb], None, tile=2.4, suffix="-col")


# =========================================================================================== yar tepelerinde ağaçlar (onaylı flora glb'leri)
# Kaynak: yarların üst kenarı boyunca sık yeşil ağaç örtüsü. Yeni tür yok: flora_akcaagac / flora_egik_cam içe aktarılır,
# iskelet kaldırılır (durağan), gövde çarpışması (-colonly) korunur. Uzaktakiler lod1.
def import_tree(fname):
    before = set(bpy.data.objects)
    acts = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=os.path.join(K.OUT_GLB, fname + ".glb"))
    new = [o for o in bpy.data.objects if o not in before]
    out = {"mesh": None, "lod1": None, "col": []}
    for o in new:
        if o.type != 'MESH':
            continue
        for md in list(o.modifiers):
            o.modifiers.remove(md)
        mw = o.matrix_world.copy()
        if o.name.endswith("_mesh"):
            out["mesh"] = (o.data, mw)
        elif o.name.endswith("_lod1"):
            out["lod1"] = (o.data, mw)
        elif o.name.endswith("-colonly"):
            out["col"].append((o.data, mw))
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    for a in list(bpy.data.actions):
        if a not in acts:
            bpy.data.actions.remove(a)
    return out


TREES = [import_tree(n) for n in ("flora_mese_A", "flora_mese_B", "flora_egik_cam_A", "flora_mese_C")]
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
rnd = random.Random(404)
spots = []
tries = 0
while len(spots) < 30 and tries < 3000:
    tries += 1
    side = rnd.choice((-1, 1))
    y = rnd.uniform(-145, 150)
    x = side * rnd.uniform(56, 96) if side > 0 else -rnd.uniform(84, 128)
    ok, loc, nrm, _, ob, _ = bpy.context.scene.ray_cast(dg, V((x, y, 120.0)), V((0, 0, -1)))
    if not ok or not ob.name.startswith("wall_") or loc.z < 58.0 or abs(nrm.z) < 0.8:
        continue
    if any((loc - s[0]).length < 10.0 for s in spots):
        continue
    # yar kenarına yakın olanlar önce (vadiden görünen sıra)
    edge = abs(x) - (WALL_X + 18.0 * C.ss(-10.0, -140.0, -y * side) + (28.0 if side < 0 else 0.0))
    if edge > 30 and rnd.random() < 0.6:
        continue
    spots.append((loc.copy(), edge))
spots.sort(key=lambda s: s[1])
for i, (p, edge) in enumerate(spots):
    t = TREES[i % len(TREES)]
    full = i < 12 and i % 4 in (0, 2)
    data, mw = t["mesh"] if full or t["lod1"] is None else t["lod1"]
    sc = rnd.uniform(1.2, 1.7)
    R = Matrix.Translation(p - V((0, 0, 0.4))) @ Matrix.Rotation(rnd.uniform(0, 6.28), 4, 'Z') @ Matrix.Scale(sc, 4)
    o = bpy.data.objects.new("tree%d" % i, data)
    o.matrix_world = R @ mw
    K._link(o, root)
    for j, (cd, cmw) in enumerate(t["col"]):
        oc = bpy.data.objects.new("tree%d_trunk%d-colonly" % (i, j), cd)
        oc.matrix_world = R @ cmw
        K._link(oc, root)
print("LM_TREES", len(spots))


L.finish(root, NAME, M, views=((0, 10), (38, 26), (8, 62)), ground=-10.0,
         closeups=(("statues", (0, ST_Y, 45.0), (0.0, -150.0, 6.0), 30),
                   ("statue_w", (-33.0, ST_Y, 50.0), (55.0, -70.0, 0.0), 35),
                   ("terraces", (-50.0, -40.0, 30.0), (60.0, -50.0, 10.0), 30)))
