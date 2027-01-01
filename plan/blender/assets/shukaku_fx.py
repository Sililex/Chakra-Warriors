"""Shukaku teknik efektleri - her teknik kendi Blender agi + kendi boyali dokusu (hazir efekt yok).

Her efekt parcasi TEK agdir; hareket sekil anahtari dizisidir (ornek kareler arasi dogrusal gecis = kare kare ag animasyonu).
glTF'te morph hedefi + agirlik animasyonu olarak cikar (Godot: blend shape animasyonu, tek cizim cagrisi).
Kaynaklar refs/shukaku/skills (Narutopedia) + kaynak bulunamayanlar icin <teknik>_story.md (once yazilan sahne anlatimi).

Calistir:  blender -b --python plan/blender/assets/shukaku_fx.py -- build [ad]   (efektler + glb + json)
           blender -b --python plan/blender/assets/shukaku_fx.py -- render [ad]  (model + efekt kare seritleri)
           python plan/blender/assets/shukaku_fx.py compose                       (kaynak | model sayfalari)
Eksen: Blender Z yukari, +Y ileri (agiz / atis yonu); glTF'te +Y yukari, -Z ileri. Birim metre. Kare hizi 30.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
FXDIR = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "shukaku", "fx")
TMP = os.path.join(ROOT_DIR, "_tmp", "shukaku", "fx")
REFS = os.path.join(ROOT_DIR, "refs", "shukaku", "skills")
REFS0 = os.path.join(ROOT_DIR, "refs", "shukaku")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "shukaku")
BLEND = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "shukaku", "shukaku.blend")
FPS = 30

try:
    import bpy, bmesh
    from mathutils import Vector, Matrix, Quaternion
    HAVE_BPY = True
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gedo_mazo as G
except ImportError:
    HAVE_BPY = False


def V(*a):
    return Vector(a)


def ss(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def win(f, a, b):
    """kare f'nin [a,b] icindeki 0..1 konumu (disinda kirpilir)"""
    return max(0.0, min(1.0, (f - a) / max(1e-6, b - a)))


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


# ====================================================================== dokular (numpy boyama, her teknik kendi)
def save_png(path, arr):
    import numpy as np
    H_, W_ = arr.shape[:2]
    img = bpy.data.images.new(os.path.basename(path), W_, H_, alpha=True)
    img.pixels.foreach_set(arr.astype(np.float32).ravel())
    img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    bpy.data.images.remove(img)
    return path


def _noise2(x, y, sc, seed):
    import numpy as np
    X = x * sc + seed * 13.1; Y = y * sc + seed * 7.7
    i0 = np.floor(X); j0 = np.floor(Y); fx = X - i0; fy = Y - j0
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)

    def h(i, j):
        v = np.sin(i * 127.1 + j * 311.7 + seed * 3.3) * 43758.5453
        return v - np.floor(v)
    # periyodik (doku dikissiz): kafes sc'ye gore sarilir
    P = int(round(sc))
    hh = lambda i, j: h(np.mod(i, P), np.mod(j, P))
    return (hh(i0, j0) * (1 - fx) * (1 - fy) + hh(i0 + 1, j0) * fx * (1 - fy) + hh(i0, j0 + 1) * (1 - fx) * fy + hh(i0 + 1, j0 + 1) * fx * fy)


def tex_sand(name, base, dark, light, seed=1, streak=0.0, streak_sc=24, T=512, ink=None):
    """kum: 3 ton boyali (acik / orta / koyu), tane benekleri, istege bagli akis cizgileri (v yonunde), istege bagli murekkep izi"""
    import numpy as np
    y, x = np.meshgrid(np.arange(T) / T, np.arange(T) / T, indexing='ij')
    n1 = _noise2(x, y, 10, seed) * 0.55 + _noise2(x, y, 24, seed + 1) * 0.45
    tone = np.where(n1 > 0.66, 2, np.where(n1 < 0.31, 0, 1))
    col = np.where((tone == 0)[..., None], np.array(dark), np.where((tone == 2)[..., None], np.array(light), np.array(base)))
    g = _noise2(x, y, 128, seed + 2)
    col = col * (0.93 + 0.12 * g)[..., None]
    sp = _noise2(x, y, 200, seed + 3)
    col = np.where((sp > 0.86)[..., None], col * 0.72, col)
    if streak > 0:
        w = _noise2(x * 0.15, y, 8, seed + 4)
        s_ = np.abs(np.sin((x * streak_sc + w * 3.0) * math.pi))
        line = (s_ < 0.07 * streak) & (_noise2(x, y, 10, seed + 5) > 0.35)
        col = np.where(line[..., None], np.array(dark) * 0.75, col)
    if ink is not None:   # Shukaku murekkep izi (lacivert alev cizgisi)
        w = _noise2(x, y, 6, seed + 6)
        s_ = np.abs(np.sin((y * 10 + w * 2.5 + x * 2) * math.pi))
        line = (s_ < 0.05) & (_noise2(x, y, 5, seed + 7) > 0.55)
        col = np.where(line[..., None], np.array(ink), col)
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = np.clip(col, 0, 1)
    return save_png(os.path.join(TMP, "tex", name + ".png"), img)


def tex_wind(name, tint=(0.88, 0.95, 1.0), seed=3, T=256, lines=9):
    """hava: u boyunca akan ince beyaz-mavi cizgiler, uclar saydam (alfa)"""
    import numpy as np
    y, x = np.meshgrid(np.arange(T) / T, np.arange(T) / T, indexing='ij')
    w = _noise2(x, y, 4, seed)
    s_ = np.abs(np.sin((y * lines + w * 0.8) * math.pi))
    core = np.clip(1 - s_ / 0.35, 0, 1) ** 1.5
    fade = np.sin(np.clip(x, 0, 1) * math.pi) ** 0.7 * np.sin(np.clip(y, 0, 1) * math.pi) ** 0.5
    br = _noise2(x, y, 8, seed + 1)
    a = core * fade * (0.55 + 0.45 * br)
    col = np.array(tint)[None, None, :] * (0.85 + 0.15 * core[..., None])
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = col; img[..., 3] = np.clip(a * 1.2, 0, 1)
    return save_png(os.path.join(TMP, "tex", name + ".png"), img)


def tex_chakra(name, dark=(0.07, 0.02, 0.12), hi=(0.55, 0.25, 0.85), seed=5, T=256):
    """bijudama cekirdegi: koyu mor-siyah, icinde kivrilan acik mor girdap cizgileri"""
    import numpy as np
    y, x = np.meshgrid(np.arange(T) / T, np.arange(T) / T, indexing='ij')
    w = _noise2(x, y, 4, seed) * 2 + _noise2(x, y, 9, seed + 1)
    s_ = np.abs(np.sin((x * 6 + y * 3 + w) * math.pi))
    sw = np.clip(1 - s_ / 0.18, 0, 1)
    col = np.array(dark) * (1 - sw[..., None]) + np.array(hi) * sw[..., None] * 0.8
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = col
    return save_png(os.path.join(TMP, "tex", name + ".png"), img)


def tex_flat(name, rgb, T=8):
    import numpy as np
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = np.array(rgb)
    return save_png(os.path.join(TMP, "tex", name + ".png"), img)


def mat(name, tex, emit=0.0, alpha=False, rough=0.95):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.1
    im = bpy.data.images.load(tex, check_existing=True)
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = im
    nt.links.new(n.outputs["Color"], b.inputs["Base Color"])
    if emit > 0:
        nt.links.new(n.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(n.outputs["Alpha"], b.inputs["Alpha"])
        m.blend_method = 'BLEND'
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
        m.use_backface_culling = False
    return m


def tex_orb(name, base, hi, T=128):
    """chakra topcugu (Bijudama_1): dolu renk + ust-solda parlak vurgu lekesi + alt kenarda koyu ton (2-3 ton toon)"""
    import numpy as np
    y, x = np.meshgrid((np.arange(T) + 0.5) / T, (np.arange(T) + 0.5) / T, indexing='ij')
    col = np.ones((T, T, 3)) * np.array(base)
    lat = y
    col = np.where((lat < 0.32)[..., None], np.array(base) * 0.62, col)
    spot = ((x - 0.62) ** 2 * 4 + (y - 0.74) ** 2 * 9) < 0.06
    col = np.where(spot[..., None], np.array(hi), col)
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = col
    return save_png(os.path.join(TMP, "tex", name + ".png"), img)


RIM_SHUKAKU = (0.95, 0.35, 0.95)


def mat_rim(name, tex, rim=RIM_SHUKAKU, emit=1.2, rim_strength=3.0):
    """bijudama topu: kendi dokusu + malzemenin icinde fresnel kenar isigi (pembe-mor). Ayri kabuk ag yok.
    glTF bu dugumu tasimaz: oyunda ayni kenar isigi topun kendi malzemesinde (rim_color, shukaku_fx.json) uygulanmali."""
    m = mat(name, tex, emit=emit)
    nt = m.node_tree; N = nt.nodes; L = nt.links
    out = N["Material Output"]; b = N["Principled BSDF"]
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].color = (0, 0, 0, 1); ramp.color_ramp.elements[1].position = 0.45
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    L.new(lw.outputs["Facing"], ramp.inputs[0])
    em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (lin(rim[0]), lin(rim[1]), lin(rim[2]), 1); em.inputs[1].default_value = rim_strength
    mix = N.new("ShaderNodeMixShader")
    L.new(ramp.outputs[0], mix.inputs[0]); L.new(b.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs[0])
    m["rim_color"] = list(rim)
    return m


# ====================================================================== ag sablonlari
def t_ico(r=1.0, sub=1, seed=0, jit=0.25, stretch=(1, 1, 1)):
    """duzensiz kum topagi / kaya: ikosfer + ruzgarli girinti"""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    rnd = random.Random(seed)
    vs = []
    for v in bm.verts:
        d = v.co.normalized()
        k = 1 + rnd.uniform(-jit, jit)
        vs.append(V(d.x * r * k * stretch[0], d.y * r * k * stretch[1], d.z * r * k * stretch[2]))
    idx = {v: i for i, v in enumerate(bm.verts)}
    fs = []; uvs = []
    for f in bm.faces:
        fs.append(tuple(idx[v] for v in f.verts))
        uv = []
        for v in f.verts:
            d = v.co.normalized()
            uv.append((0.5 + math.atan2(d.y, d.x) / (2 * math.pi) + rnd.random() * 0.0, 0.5 + math.asin(max(-1, min(1, d.z))) / math.pi))
        uvs.append(uv)
    bm.free()
    return vs, fs, uvs


def t_grid(nu, nv):
    """izgara topolojisi (konumu poz islevi verir), UV u in 0..1, v in 0..1"""
    vs = [V(0, 0, 0)] * ((nu + 1) * (nv + 1))
    fs = []; uvs = []
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            fs.append((a, a + 1, a + nu + 2, a + nu + 1))
            uvs.append([(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)])
    return vs, fs, uvs


def t_star(R=4.5, r_in=1.3, th=0.8, pts=4, seg=6):
    """dort koseli kum yildizi (Suna Shuriken): kavisli kenarli, ortasi kalin, uclari ince"""
    vs = []; fs = []; uvs = []
    ring = []
    n = pts * seg * 2
    for i in range(n):
        a = 2 * math.pi * i / n
        k = (i % (seg * 2)) / (seg * 2)
        rr = r_in + (R - r_in) * (1 - abs(1 - 2 * k)) ** 2.2
        a2 = a + 0.25 * math.sin(k * math.pi) * (1 - k)      # egri kanat (donme yonune kivrik)
        ring.append((rr * math.cos(a2), rr * math.sin(a2)))
    top = len(vs); vs.append(V(0, 0, th * 0.5))
    bot = len(vs); vs.append(V(0, 0, -th * 0.5))
    rs = []
    for (x, y) in ring:
        tk = th * 0.5 * (1 - math.hypot(x, y) / R * 0.85)
        rs.append((len(vs), len(vs) + 1))
        vs.append(V(x, y, tk)); vs.append(V(x, y, -tk))
    for i in range(n):
        a, b = rs[i], rs[(i + 1) % n]
        x0, y0 = ring[i]; x1, y1 = ring[(i + 1) % n]
        u0 = (0.5 + x0 / (2 * R), 0.5 + y0 / (2 * R)); u1 = (0.5 + x1 / (2 * R), 0.5 + y1 / (2 * R))
        fs.append((top, a[0], b[0])); uvs.append([(0.5, 0.5), u0, u1])
        fs.append((bot, b[1], a[1])); uvs.append([(0.5, 0.5), u1, u0])
        fs.append((a[0], a[1], b[1], b[0])); uvs.append([u0, u0, u1, u1])
    return vs, fs, uvs


def t_sphere(r=1.0, nu=24, nv=12):
    bm = bmesh.new(); bm.loops.layers.uv.new("UVMap")
    bmesh.ops.create_uvsphere(bm, u_segments=nu, v_segments=nv, radius=r, calc_uvs=True)
    idx = {v: i for i, v in enumerate(bm.verts)}
    uvl = bm.loops.layers.uv.active
    vs = [v.co.copy() for v in bm.verts]
    fs = []; uvs = []
    for f in bm.faces:
        fs.append(tuple(idx[v] for v in f.verts)); uvs.append([tuple(l[uvl].uv) for l in f.loops])
    bm.free()
    return vs, fs, uvs


def xf(vs, loc, rot=None, scale=1.0):
    """sablon koselerini donustur"""
    if rot is None:
        if isinstance(scale, (int, float)):
            return [loc + v * scale for v in vs]
        return [loc + V(v.x * scale[0], v.y * scale[1], v.z * scale[2]) for v in vs]
    m = rot.to_matrix()
    if isinstance(scale, (int, float)):
        return [loc + m @ (v * scale) for v in vs]
    return [loc + m @ V(v.x * scale[0], v.y * scale[1], v.z * scale[2]) for v in vs]


def ribbon_pts(path, widths, up=None, cross=False):
    """yol noktalarindan serit koseleri (nu = len(path)-1, nv = 1). cross: ikinci serit 90 derece (iki serit tek sablonda degil, ayri eklenir)"""
    out = [None] * (len(path) * 2)
    n = len(path)
    for i in range(n):
        a = path[max(0, i - 1)]; b = path[min(n - 1, i + 1)]
        T = (b - a)
        if T.length < 1e-6:
            T = V(0, 1, 0)
        T.normalize()
        u = up if up is not None else V(0, 0, 1)
        s = T.cross(u)
        if s.length < 1e-4:
            s = T.cross(V(1, 0, 0))
        s.normalize()
        if cross:
            s = s.cross(T).normalized()
        w = widths[i]
        out[i] = path[i] - s * w
        out[i + n] = path[i] + s * w
    return out


def ribbon_topo(n):
    """ribbon_pts sirasina uygun topoloji: ilk n kose bir kenar, sonraki n diger kenar"""
    fs = []; uvs = []
    for i in range(n - 1):
        fs.append((i, i + 1, n + i + 1, n + i))
        uvs.append([(i / (n - 1), 0), ((i + 1) / (n - 1), 0), ((i + 1) / (n - 1), 1), (i / (n - 1), 1)])
    return [V(0, 0, 0)] * (2 * n), fs, uvs


# ====================================================================== sekil anahtari dizisi (kare kare ag animasyonu)
class Seq:
    def __init__(self, name, n, step=2):
        self.name = name; self.n = n; self.step = step
        self.items = []
        self.mats = []

    def mat_index(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def add(self, tmpl, fn, m):
        """tmpl = (vs, fs, uvs); fn(kare) -> kose listesi (sablon sirasinda)"""
        self.items.append((tmpl, fn, self.mat_index(m)))

    def times(self):
        ts = list(range(0, self.n + 1, self.step))
        if ts[-1] != self.n:
            ts.append(self.n)
        return ts

    def build(self, col, loop=False):
        ts = self.times()
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
        offs = []
        for (vs, fs, uvs), fn, mi in self.items:
            o = len(bm.verts); offs.append(o)
            p0 = fn(ts[0])
            vv = [bm.verts.new(p) for p in p0]
            for f, uv in zip(fs, uvs):
                try:
                    face = bm.faces.new([vv[i] for i in f])
                except ValueError:
                    continue
                face.material_index = mi
                for lp, u in zip(face.loops, uv):
                    lp[uvl].uv = u
        me = bpy.data.meshes.new(self.name); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(self.name, me); col.objects.link(ob)
        for m in self.mats:
            me.materials.append(m)
        for p in me.polygons:
            p.use_smooth = True
        ob.shape_key_add(name="Basis")
        keys = []
        for t in ts:
            k = ob.shape_key_add(name="f%03d" % t)
            co = []
            for (vs, fs, uvs), fn, mi in self.items:
                for p in fn(t):
                    co.extend((p.x, p.y, p.z))
            k.data.foreach_set("co", co)
            keys.append(k)
        # agirlik: kare t_i'de anahtar i = 1, komsularda 0 (dogrusal) -> toplam her an 1
        sk = me.shape_keys
        sk.animation_data_create()
        act = bpy.data.actions.new(self.name)
        sk.animation_data.action = act
        for i, k in enumerate(keys):
            fr = set([ts[i]])
            if i > 0:
                fr.add(ts[i - 1])
            if i + 1 < len(ts):
                fr.add(ts[i + 1])
            for f in sorted(fr):
                k.value = 1.0 if f == ts[i] else 0.0
                k.keyframe_insert("value", frame=f)
            k.value = 1.0 if i == 0 else 0.0
        for fc in act.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
        tr = sk.animation_data.nla_tracks.new(); tr.name = self.name
        tr.strips.new(self.name, 0, act)
        ob["fx_frames"] = self.n
        ob["fx_loop"] = loop
        return ob


# ====================================================================== efekt tanimlari
FX = {}   # ad -> (kurucu, bilgi)
INFO = {}


def fx(name, **info):
    def deco(fn):
        FX[name] = (fn, info)
        return fn
    return deco


def rnd_dir(rnd, cone=1.0, fwd=None):
    fwd = fwd if fwd is not None else V(0, 1, 0)
    while True:
        d = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))
        if 0.05 < d.length <= 1:
            d.normalize()
            if d.dot(fwd) >= math.cos(cone):
                return d


# ---------------------------------------------------------------- BIJUDAMA (Shukaku's_Tailed_Beast_Ball, Bijudama_1, Tailed_Beast_Balls)
@fx("bijudama_charge", skill="bijudama", anchor="mouth", start="bijudama aksiyonu kare 0", loop=False,
    notes="kirmizi + mavi chakra topcuklari sarmal cizerek agiza toplanir (0-64), mor-siyah top buyur (8-60, r 9 m), sikisir (64-72, r 3.6), yutulur (72-80)")
def fx_bijudama_charge(col):
    n = 96
    sq = Seq("shukaku_bijudama_charge", n)
    rnd = random.Random(21)
    m_r = mat("M_bjd_red", tex_orb("bjd_red", (0.62, 0.04, 0.07), (1.0, 0.55, 0.55)), emit=1.4)
    m_b = mat("M_bjd_blue", tex_orb("bjd_blue", (0.20, 0.52, 1.0), (0.85, 0.95, 1.0)), emit=1.6)
    m_c = mat_rim("M_bjd_core", tex_chakra("bjd_core"))
    m_w = mat("M_bjd_wisp", tex_wind("bjd_wisp", tint=(0.6, 0.35, 0.95), seed=8, lines=4), emit=1.5, alpha=True)
    # Bijudama_1: ~60 kirmizi (koyu, kucuk) + mavi (acik, daha cok) chakra topu, top yaricapinin ~1/6-1/4'u, ortaya toplanir
    for i in range(64):
        r0 = rnd.uniform(16, 36); d = rnd_dir(rnd, 2.2, V(0, 1, 0.2).normalized())
        t0 = rnd.uniform(2, 48); dur = rnd.uniform(12, 20)
        spin = rnd.uniform(1.0, 2.2) * rnd.choice((-1, 1))
        sz = rnd.uniform(1.3, 2.4) if i % 3 else rnd.uniform(1.0, 1.8)
        tm = t_ico(1.0, 2, seed=i, jit=0.02)
        ax = d.cross(V(0, 0, 1)).normalized() if abs(d.z) < 0.95 else V(1, 0, 0)

        def fn(f, d=d, r0=r0, t0=t0, dur=dur, spin=spin, sz=sz, tm=tm, ax=ax):
            k = win(f, t0, t0 + dur)
            if f < t0 - 6 or k >= 1:
                return xf(tm[0], V(0, 1.5, 0), scale=0.001)
            appear = win(f, t0 - 6, t0)
            r = r0 * (1 - k ** 1.6)
            q = Quaternion(ax, spin * k * math.pi)
            p = q @ (d * r) + V(0, 1.5 + 2.0 * k, 0)
            return xf(tm[0], p, scale=sz * appear * (1 - 0.6 * k))
        sq.add(tm, fn, m_b if i % 3 else m_r)
    # cekirdek
    tm = t_sphere(1.0, 32, 16)
    rnd2 = [random.Random(k).uniform(0, 6.28) for k in range(4)]

    def core(f):
        g = ss(win(f, 8, 60)) * 9.0
        g = g * (1 - 0.6 * ss(win(f, 64, 72)))
        g = g * (1 - ss(win(f, 72, 80)))
        out = []
        for v in tm[0]:
            w = 1 + 0.07 * math.sin(v.x * 3 + f * 0.5 + rnd2[0]) * math.sin(v.z * 4 + f * 0.35) + 0.05 * math.sin(v.y * 5 - f * 0.6)
            p = v * g * w
            out.append(Quaternion(V(0.3, 0.2, 1).normalized(), f * 0.09) @ p + V(0, 4.0 + 7.0 * g / 9.0, 0) * (1 - ss(win(f, 72, 80))))
        return out
    sq.add(tm, core, m_c)
    # mor chakra seritleri (sarmal toplanan izler)
    for i in range(20):
        a0 = rnd.uniform(0, 6.28); el = rnd.uniform(-0.6, 0.8); r0 = rnd.uniform(16, 26); t0 = rnd.uniform(6, 44)
        tmr = ribbon_topo(12)

        def fn(f, a0=a0, el=el, r0=r0, t0=t0):
            k = win(f, t0, t0 + 20)
            path = []; ws = []
            for j in range(12):
                u = j / 11
                kk = max(0.0, k - 0.35 * u)
                r = r0 * (1 - kk) + 0.3
                a = a0 + 2.4 * kk
                path.append(V(math.cos(a) * math.cos(el) * r, 4.0 + math.sin(a) * math.cos(el) * r * 0.6, math.sin(el) * r))
                ws.append(0.5 * math.sin(math.pi * u) * math.sin(math.pi * k) + 0.001)
            return ribbon_pts(path, ws)
        sq.add(tmr, fn, m_w)
    return sq.build(col)


@fx("bijudama_shot", skill="bijudama", anchor="mouth -> hedef", start="bijudama aksiyonu kare 95 (atis)", loop=True,
    notes="ucan top dongusu: r 9 m mor-siyah cekirdek + yorungede kirmizi/mavi topcuklar + arkada mor iz seritleri. Oneri hiz 120 m/s, carpma yaricapi 45 m")
def fx_bijudama_shot(col):
    n = 20
    sq = Seq("shukaku_bijudama_shot", n, step=2)
    rnd = random.Random(23)
    m_c = mat_rim("M_bjds_core", tex_chakra("bjds_core", seed=9), emit=1.4)
    m_r = mat("M_bjds_red", tex_orb("bjds_red", (0.62, 0.04, 0.07), (1.0, 0.55, 0.55)), emit=1.4)
    m_b = mat("M_bjds_blue", tex_orb("bjds_blue", (0.20, 0.52, 1.0), (0.85, 0.95, 1.0)), emit=1.6)
    m_w = mat("M_bjds_trail", tex_wind("bjds_trail", tint=(0.55, 0.3, 0.9), seed=11, lines=5), emit=1.6, alpha=True)
    tm = t_sphere(1.0, 32, 16)

    def core(f):
        ph = 2 * math.pi * f / n
        out = []
        for v in tm[0]:
            w = 1 + 0.06 * math.sin(v.x * 3 + ph) * math.sin(v.z * 4 + 2 * ph) + 0.04 * math.sin(v.y * 6 - ph)
            out.append(Quaternion(V(0, 1, 0), ph) @ (v * 9.0 * w))
        return out
    sq.add(tm, core, m_c)
    for i in range(16):
        tmi = t_ico(1, 2, seed=50 + i, jit=0.02)
        ax = rnd_dir(rnd, 3.2); r = rnd.uniform(10.5, 13.5); ph0 = rnd.uniform(0, 6.28); sz = rnd.uniform(0.8, 1.6)
        b1 = ax.cross(V(0, 0, 1)).normalized() if abs(ax.z) < 0.9 else V(1, 0, 0); b2 = ax.cross(b1)

        def fn(f, ax=ax, r=r, ph0=ph0, sz=sz, b1=b1, b2=b2, tmi=tmi):
            a = ph0 + 2 * math.pi * f / n
            return xf(tmi[0], (b1 * math.cos(a) + b2 * math.sin(a)) * r, scale=sz)
        sq.add(tmi, fn, m_r if i % 2 else m_b)
    for i in range(8):
        a0 = 2 * math.pi * i / 8; tmr = ribbon_topo(10)

        def fn(f, a0=a0):
            path = []; ws = []
            for j in range(10):
                u = j / 9
                a = a0 + 2 * math.pi * f / n - u * 1.6
                r = 7.8 * (1 - 0.6 * u)
                path.append(V(math.cos(a) * r, -u * 40 - 3, math.sin(a) * r))
                ws.append(2.2 * (1 - u) + 0.05)
            return ribbon_pts(path, ws, up=V(0, 1, 0), cross=True)
        sq.add(tmr, fn, m_w)
    return sq.build(col, loop=True)


def tex_band(name, c_a, c_b, seed=1, T=256, alpha=(1.0, 1.0), sc=5):
    """2 ton boyali yumru dokusu: c_a / c_b toon bantlari (yumusak olmayan sinir), istege bagli alfa (kenar yuvarlak kirpintili)"""
    import numpy as np
    y, x = np.meshgrid(np.arange(T) / T, np.arange(T) / T, indexing='ij')
    n = _noise2(x, y, sc, seed) * 0.65 + _noise2(x, y, sc * 3, seed + 1) * 0.35
    t = (n > 0.5).astype(np.float32)[..., None]
    col = np.array(c_a) * (1 - t) + np.array(c_b) * t
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = col
    a0, a1 = alpha
    img[..., 3] = np.where(n > 0.42, a1, a0)
    return save_png(os.path.join(TMP, "tex", name + ".png"), img)


@fx("bijudama_blast", skill="bijudama", anchor="carpma noktasi (yer)", start="top hedefe carptiginda", loop=False,
    notes="kaynak: refs/shukaku/skills/bijudama_blast_* (anime patlama kareleri). 0-3 dort kollu parlama yildizi; 2-24 top kendi renginde "
          "kubbe olur (ic krem-beyaz isik yumrulari, orta pembe-mor, dis koyu mor yari saydam yumrular; R 48 m), 24-45 kaynar, 45-70 soner; "
          "yerde 110 m'ye acilan sok halkasi + kubbe cevresinde Saturn halkasi; 10-80 kum-toz kabarmalari disa ve yukari; 30-75 toz sutunu "
          "mantar gibi yukselir; 140 kaya parcasi; 40'tan sonra 38 m krater. Hasar yaricapi oneri 45 m")
def fx_bijudama_blast(col):
    n = 90
    sq = Seq("shukaku_bijudama_blast", n)
    rnd = random.Random(31)
    m_core = mat("M_bjdb_core", tex_band("bjdb_core", (1.0, 0.96, 0.88), (1.0, 0.88, 0.80), seed=12), emit=2.2)
    m_mid = mat("M_bjdb_mid", tex_band("bjdb_mid", (0.95, 0.55, 0.88), (0.72, 0.36, 0.84), seed=13, alpha=(0.3, 0.6)), emit=1.6, alpha=True)
    m_rim = mat("M_bjdb_rim", tex_band("bjdb_rim", (0.42, 0.16, 0.60), (0.26, 0.08, 0.40), seed=14, alpha=(0.15, 0.5)), emit=1.0, alpha=True)
    m_fl = mat("M_bjdb_flash", tex_wind("bjdb_flash", tint=(1.0, 0.95, 0.9), seed=15, lines=1), emit=3.0, alpha=True)
    m_sh = mat("M_bjdb_shock", tex_wind("bjdb_shock", tint=(0.98, 0.85, 0.98), seed=16, lines=3), emit=1.5, alpha=True)
    m_d = mat("M_bjdb_dust", tex_sand("bjdb_dust", (0.66, 0.55, 0.40), (0.46, 0.37, 0.27), (0.76, 0.66, 0.50), seed=17))
    m_col = mat("M_bjdb_column", tex_sand("bjdb_column", (0.52, 0.46, 0.50), (0.36, 0.31, 0.36), (0.66, 0.60, 0.62), seed=18))
    m_rk = mat("M_bjdb_rock", tex_sand("bjdb_rock", (0.45, 0.40, 0.36), (0.28, 0.25, 0.23), (0.58, 0.53, 0.47), seed=19))
    m_cr = mat("M_bjdb_crater", tex_sand("bjdb_crater", (0.30, 0.26, 0.24), (0.20, 0.17, 0.16), (0.42, 0.37, 0.33), seed=20, streak=1.0, streak_sc=14))
    R = 48.0

    def grow(f):
        return 1 - (1 - win(f, 2, 24)) ** 2.4

    def fade(f):
        return 1 - ss(win(f, 45, 72))
    # parlama yildizi (2-3 kare)
    for k in range(4):
        tmr = ribbon_topo(9)
        a = k * math.pi / 2 + math.pi / 4 * (k % 2) * 0.0

        def fn(f, a=a, k=k):
            e = (1 - win(f, 0, 4)) if f <= 4 else 0.0
            Ln = (60 if k % 2 == 0 else 38) * (0.6 + 0.4 * win(f, 0, 2))
            d = V(math.cos(a), 0, math.sin(a)) if k % 2 == 0 else V(math.cos(a), 0, math.sin(a))
            path = [V(0, 0, 14) + d * (Ln * (j / 8 - 0.5) * 2) for j in range(9)]
            return ribbon_pts(path, [3.0 * e * (1 - abs(j / 4 - 1)) ** 2.5 + 0.001 for j in range(9)], up=V(0, 1, 0))
        sq.add(tmr, fn, m_fl)
    # kubbe yumrulari: 3 kat (cekirdek / orta / dis)
    tiers = ((18, 0.42, (15, 21), m_core, 0.0), (18, 0.82, (9, 13), m_mid, 0.05), (26, 1.0, (7, 11), m_rim, 0.12))
    for ti, (cnt, rf, rr_, m, lag) in enumerate(tiers):
        for i in range(cnt):
            d = rnd_dir(rnd, 1.5, V(0, 0, 1)); d.z = abs(d.z) * 0.85 + 0.1; d.normalize()
            rr = rnd.uniform(*rr_); ph = rnd.uniform(0, 6.28)
            tm = t_ico(1, 2, seed=100 + ti * 50 + i, jit=0.05)

            def fn(f, d=d, rr=rr, ph=ph, tm=tm, rf=rf, lag=lag, ti=ti):
                g = grow(f - lag * 20)
                fd = fade(f - ti * 4) if ti else (1 - ss(win(f, 34, 56)))
                boil = 1 + 0.08 * math.sin(f * 0.35 + ph)
                s_ = rr * (0.12 + 0.88 * g) * boil * fd + 0.001
                c = d * (R * rf * g * (0.85 + 0.15 * fd)) + V(0, 0, -6 * (1 - fd))
                return xf(tm[0], c, Quaternion(V(0, 0, 1), f * 0.01 + ph), s_)
            sq.add(tm, fn, m)
    # yerde sok halkasi + kubbe cevresinde Saturn halkasi (duz, cizgili, saydam)
    for (z0, r0, r1, f0, f1, w0) in ((0.6, 10, 115, 3, 30, 9.0), (18.0, 30, 80, 6, 26, 4.0)):
        tg = t_grid(48, 1)

        def ring(f, z0=z0, r0=r0, r1=r1, f0=f0, f1=f1, w0=w0):
            k = 1 - (1 - win(f, f0, f1)) ** 2
            e = (1 - ss(win(f, f1 - 8, f1 + 4))) * (1 if f >= f0 else 0)
            rr = r0 + (r1 - r0) * k; w = w0 * e + 0.001
            out = []
            for j in range(2):
                for i in range(49):
                    a = 2 * math.pi * i / 48
                    q = rr + (j - 0.5) * w
                    out.append(V(math.cos(a) * q, math.sin(a) * q, z0 + (j - 0.5) * w * 0.15))
            return out
        sq.add(tg, ring, m_sh)
    # kum-toz kabarmalari (yer halkasi)
    for i in range(70):
        a = 2 * math.pi * i / 70 + rnd.uniform(-0.04, 0.04); rmax = rnd.uniform(70, 95); sz = rnd.uniform(6, 11)
        tm = t_ico(1, 2, seed=400 + i, jit=0.22)

        def fn(f, a=a, rmax=rmax, sz=sz, tm=tm):
            k = 1 - (1 - win(f, 8, 70)) ** 2.0
            r = 20 + (rmax - 20) * k
            s_ = sz * (0.3 + 0.9 * ss(win(f, 8, 26))) * (1 - ss(win(f, 66, 90))) + 0.001
            return xf(tm[0], V(math.cos(a) * r, math.sin(a) * r, s_ * 0.5 + 9 * k), scale=(s_ * 1.3, s_ * 1.3, s_ * 0.85))
        sq.add(tm, fn, m_d)
    # toz sutunu + mantar sapkasi
    for i in range(26):
        u = i / 25; a = rnd.uniform(0, 6.28); off = rnd.uniform(0, 10); sz = rnd.uniform(9, 14) * (1.3 if u > 0.75 else 1.0)
        tm = t_ico(1, 2, seed=600 + i, jit=0.2)

        def fn(f, u=u, a=a, off=off, sz=sz, tm=tm):
            k = ss(win(f, 28 + 10 * u, 70))
            h = 15 + 70 * u * k
            spread = off + (28 * k if u > 0.75 else 0)
            s_ = sz * k * (1 - ss(win(f, 74, 90))) + 0.001
            return xf(tm[0], V(math.cos(a) * spread, math.sin(a) * spread, h), scale=s_)
        sq.add(tm, fn, m_col)
    # kayalar
    for i in range(140):
        d = rnd_dir(rnd, 1.2, V(0, 0, 1)); sp = rnd.uniform(25, 70); sz = rnd.uniform(0.6, 2.8)
        tm = t_ico(1, 0, seed=200 + i, jit=0.35, stretch=(1, rnd.uniform(0.6, 1.3), rnd.uniform(0.5, 0.9)))
        ax = rnd_dir(rnd, 3.2); spin = rnd.uniform(4, 12); t0 = rnd.uniform(4, 10)

        def fn(f, d=d, sp=sp, sz=sz, tm=tm, ax=ax, spin=spin, t0=t0):
            t = max(0.0, (f - t0) / FPS)
            p = d * sp * t + V(0, 0, -9.8 * 0.5 * t * t) + V(0, 0, 2)
            if p.z < sz * 0.5:
                p.z = sz * 0.5
            vis = 1.0 if f >= t0 else 0.001
            return xf(tm[0], p, Quaternion(ax, spin * t), sz * vis * (1 - ss(win(f, 74, 90))) + 0.001)
        sq.add(tm, fn, m_rk)
    # krater (yerde koyu oyuk izi, kalici)
    tg = t_grid(40, 8)

    def crater(f):
        k = ss(win(f, 30, 50))
        out = []
        for j in range(9):
            v = j / 8
            for i in range(41):
                a = 2 * math.pi * i / 40
                r = 38 * v * (0.3 + 0.7 * k) + 0.01
                z = 0.12 + (1.6 * math.exp(-((v - 0.92) / 0.07) ** 2)) * k
                out.append(V(math.cos(a) * r * (1 + 0.04 * math.sin(a * 7)), math.sin(a) * r, z if k > 0.01 else -0.5))
        return out
    sq.add(tg, crater, m_cr)
    return sq.build(col)


# ---------------------------------------------------------------- RENKUDAN (Drilling_Air_Bullet, Shukaku's_Wind_Release)
@fx("renkudan_muzzle", skill="renkudan", anchor="mouth", start="sk_renkudan kare 13 / cast kare 11", loop=False,
    notes="agiz onunde genisleyen halka: 30 kisa ruzgar cizgisi + 3 sarmal (Drilling_Air_Bullet'teki agiz halkasi)")
def fx_renkudan_muzzle(col):
    n = 14
    sq = Seq("shukaku_renkudan_muzzle", n, step=1)
    m_w = mat("M_rku_ring", tex_wind("rku_ring", seed=21, lines=7), emit=1.3, alpha=True)
    rnd = random.Random(41)
    for i in range(30):
        a = 2 * math.pi * i / 30 + rnd.uniform(-0.05, 0.05); tmr = ribbon_topo(6)

        def fn(f, a=a):
            k = 1 - (1 - f / n) ** 2
            r = 6 + 20 * k
            path = [V(math.cos(a + 0.5 * u) * r, 2 + 10 * k + u * 5, math.sin(a + 0.5 * u) * r) for u in [j / 5 for j in range(6)]]
            return ribbon_pts(path, [1.6 * (1 - k) * math.sin(math.pi * j / 5) + 0.001 for j in range(6)], up=V(0, 1, 0))
        sq.add(tmr, fn, m_w)
    for i in range(3):
        a0 = 2 * math.pi * i / 3; tmr = ribbon_topo(16)

        def fn(f, a0=a0):
            k = f / n
            path = [V(math.cos(a0 + u * 5 + k * 3) * 6.0 * (1 - 0.3 * u), u * 30 * (0.4 + 0.6 * k), math.sin(a0 + u * 5 + k * 3) * 6.0 * (1 - 0.3 * u)) for u in [j / 15 for j in range(16)]]
            return ribbon_pts(path, [1.2 * (1 - k) + 0.001] * 16, up=V(0, 1, 0), cross=True)
        sq.add(tmr, fn, m_w)
    return sq.build(col)


@fx("renkudan_bullet", skill="renkudan", anchor="mouth -> hedef", start="sk_renkudan kare 13", loop=True,
    notes="sikistirilmis hava mermisi dongusu: 3 kat donen sarmal hava seridi (r 9 m, boy 34 m) + arkasinda savrulan kum tozu. Oneri hiz 90 m/s, carpma yaricapi 14 m")
def fx_renkudan_bullet(col):
    n = 12
    sq = Seq("shukaku_renkudan_bullet", n, step=1)
    m_w = mat("M_rku_bullet", tex_wind("rku_bullet", seed=22, lines=5), emit=1.5, alpha=True)
    m_d = mat("M_rku_dust", tex_sand("rku_dust", (0.80, 0.71, 0.56), (0.62, 0.53, 0.41), (0.9, 0.83, 0.70), seed=23))
    for layer, (r, nst, tw) in enumerate(((3.5, 5, 6.0), (6.5, 7, 4.0), (9.0, 9, 2.6))):
        for i in range(nst):
            a0 = 2 * math.pi * i / nst; tmr = ribbon_topo(14)

            def fn(f, a0=a0, r=r, tw=tw, layer=layer):
                ph = 2 * math.pi * f / n * (1 if layer % 2 == 0 else -1)
                path = []
                for j in range(14):
                    u = j / 13
                    rr = r * math.sin(math.pi * (0.1 + 0.9 * u)) ** 0.6
                    a = a0 + ph + u * tw
                    path.append(V(math.cos(a) * rr, 14 - u * 34, math.sin(a) * rr))
                return ribbon_pts(path, [0.9 + 0.6 * math.sin(math.pi * j / 13) for j in range(14)], up=V(0, 1, 0), cross=True)
            sq.add(tmr, fn, m_w)
    rnd = random.Random(42)
    for i in range(14):
        a0 = rnd.uniform(0, 6.28); y0 = rnd.uniform(0, 1); sz = rnd.uniform(0.4, 0.9)
        tm = t_ico(1, 1, seed=500 + i, jit=0.3)

        def fn(f, a0=a0, y0=y0, sz=sz, tm=tm):
            u = (y0 + f / n) % 1.0
            a = a0 + u * 6
            r = 3.5 + 3 * u
            return xf(tm[0], V(math.cos(a) * r, -6 - u * 18, math.sin(a) * r), scale=sz * math.sin(math.pi * u) + 0.001)
        sq.add(tm, fn, m_d)
    return sq.build(col, loop=True)


@fx("renkudan_impact", skill="renkudan", anchor="carpma noktasi", start="mermi carptiginda", loop=False,
    notes="patlama: 44 isinsal hava cizgisi + yerden kopan kum topaklari + toprak parcasi; savurma yonu +Y")
def fx_renkudan_impact(col):
    n = 30
    sq = Seq("shukaku_renkudan_impact", n, step=1)
    rnd = random.Random(43)
    m_w = mat("M_rki_burst", tex_wind("rki_burst", seed=24, lines=6), emit=1.4, alpha=True)
    m_d = mat("M_rki_dust", tex_sand("rki_dust", (0.78, 0.68, 0.53), (0.58, 0.49, 0.38), (0.88, 0.80, 0.67), seed=25))
    m_r = mat("M_rki_clod", tex_sand("rki_clod", (0.50, 0.42, 0.33), (0.34, 0.28, 0.22), (0.62, 0.54, 0.43), seed=26))
    for i in range(44):
        d = rnd_dir(rnd, 1.3, V(0, 0.3, 1).normalized()); ln = rnd.uniform(10, 22); tmr = ribbon_topo(6)

        def fn(f, d=d, ln=ln):
            k = 1 - (1 - win(f, 0, 12)) ** 2; fade = 1 - ss(win(f, 8, 20))
            path = [d * (2 + ln * k * (0.3 + 0.7 * u)) + V(0, 0, 2) for u in [j / 5 for j in range(6)]]
            return ribbon_pts(path, [0.9 * fade * math.sin(math.pi * j / 5) + 0.001 for j in range(6)], up=d.cross(V(0, 0, 1)) if abs(d.z) < 0.95 else V(1, 0, 0))
        sq.add(tmr, fn, m_w)
    for i in range(46):
        d = rnd_dir(rnd, 1.1, V(0, 0.5, 0.8).normalized()); sp = rnd.uniform(10, 30); sz = rnd.uniform(1.0, 3.2)
        tm = t_ico(1, 1, seed=600 + i, jit=0.3)

        def fn(f, d=d, sp=sp, sz=sz, tm=tm):
            t = f / FPS
            p = d * sp * t + V(0, 0, -9.8 * 0.5 * t * t + 1)
            p.z = max(p.z, sz * 0.4)
            return xf(tm[0], p, scale=sz * (0.4 + 0.6 * ss(win(f, 0, 5))) * (1 - ss(win(f, 18, 30))) + 0.001)
        sq.add(tm, fn, m_d)
    for i in range(20):
        d = rnd_dir(rnd, 0.9, V(0, 0.4, 0.9).normalized()); sp = rnd.uniform(15, 32); sz = rnd.uniform(0.5, 1.4)
        tm = t_ico(1, 0, seed=700 + i, jit=0.4); ax = rnd_dir(rnd, 3.2)

        def fn(f, d=d, sp=sp, sz=sz, tm=tm, ax=ax):
            t = f / FPS
            p = d * sp * t + V(0, 0, -9.8 * 0.5 * t * t + 1); p.z = max(p.z, sz * 0.5)
            return xf(tm[0], p, Quaternion(ax, 8 * t), sz)
        sq.add(tm, fn, m_r)
    return sq.build(col)


# ---------------------------------------------------------------- RENKUDAN RENSHA (kaynak yok -> renkudan_rensha_story.md)
@fx("renkudan_rensha_bullet", skill="renkudan_rensha", anchor="mouth -> hedef", start="sk_renkudan_rensha kareler 10,18,26,34,42", loop=True,
    notes="kumlu matkap mermisi: iki ip kum burgu + ince hava kilifi, boy 20 m, r 2.5 m. Oneri hiz 110 m/s, carpma yaricapi 10 m (5 adet)")
def fx_rensha_bullet(col):
    n = 10
    sq = Seq("shukaku_rensha_bullet", n, step=1)
    m_s = mat("M_rns_sand", tex_sand("rns_sand", (0.78, 0.66, 0.48), (0.55, 0.45, 0.33), (0.90, 0.80, 0.64), seed=31, streak=1.0, streak_sc=12))
    m_w = mat("M_rns_air", tex_wind("rns_air", tint=(0.95, 0.92, 0.85), seed=32, lines=3), emit=1.0, alpha=True)
    for k in range(2):
        tmr = ribbon_topo(24)

        def fn(f, k=k):
            ph = 2 * math.pi * f / n * 2 + k * math.pi
            path = []
            for j in range(24):
                u = j / 23
                r = 2.5 * math.sin(math.pi * min(1, 0.15 + u)) ** 0.5 * (1 - 0.7 * u)
                a = ph + u * 10
                path.append(V(math.cos(a) * r, 6 - u * 20, math.sin(a) * r))
            return ribbon_pts(path, [0.9 * (1 - 0.6 * j / 23) for j in range(24)], up=V(0, 1, 0))
        sq.add(tmr, fn, m_s)
    tm = t_ico(1, 1, seed=800, jit=0.15, stretch=(1, 2.2, 1))

    def tipf(f):
        return xf(tm[0], V(0, 5.5, 0), Quaternion(V(0, 1, 0), 2 * math.pi * f / n * 2), (1.6, 1.6, 1.6))
    sq.add(tm, tipf, m_s)
    for i in range(4):
        a0 = 2 * math.pi * i / 4; tmr = ribbon_topo(10)

        def fn(f, a0=a0):
            path = [V(math.cos(a0 - 2 * math.pi * f / n) * 3.4, 7 - u * 18, math.sin(a0 - 2 * math.pi * f / n) * 3.4) for u in [j / 9 for j in range(10)]]
            return ribbon_pts(path, [0.6] * 10, up=V(0, 1, 0), cross=True)
        sq.add(tmr, fn, m_w)
    return sq.build(col, loop=True)


@fx("renkudan_rensha_muzzle", skill="renkudan_rensha", anchor="mouth", start="her atista", loop=False,
    notes="her atista agizdan puskuren kum halkasi (topaklar), hava halkasi yok: tek mermiden ayrilir")
def fx_rensha_muzzle(col):
    n = 12
    sq = Seq("shukaku_rensha_muzzle", n, step=1)
    rnd = random.Random(51)
    m_s = mat("M_rnm_sand", tex_sand("rnm_sand", (0.80, 0.69, 0.52), (0.58, 0.48, 0.36), (0.92, 0.84, 0.70), seed=33))
    for i in range(36):
        a = 2 * math.pi * i / 36; sz = rnd.uniform(0.6, 1.4); tm = t_ico(1, 1, seed=900 + i, jit=0.3)

        def fn(f, a=a, sz=sz, tm=tm):
            k = 1 - (1 - f / n) ** 2
            r = 2 + 9 * k
            return xf(tm[0], V(math.cos(a) * r, 2 + 6 * k, math.sin(a) * r - 2 * k * k), scale=sz * (1 - k * 0.8) + 0.001)
        sq.add(tm, fn, m_s)
    return sq.build(col)


@fx("renkudan_rensha_impact", skill="renkudan_rensha", anchor="carpma noktasi", start="her mermi carpisinda", loop=False,
    notes="matkap yere gomulur: one-yukari koni gibi savrulan kum topaklari + yerde 18 m oyuk cizgisi")
def fx_rensha_impact(col):
    n = 28
    sq = Seq("shukaku_rensha_impact", n, step=1)
    rnd = random.Random(52)
    m_s = mat("M_rni_sand", tex_sand("rni_sand", (0.76, 0.65, 0.49), (0.52, 0.43, 0.32), (0.88, 0.79, 0.64), seed=34))
    m_g = mat("M_rni_gouge", tex_sand("rni_gouge", (0.42, 0.35, 0.27), (0.30, 0.25, 0.19), (0.52, 0.44, 0.34), seed=35, streak=1.0, streak_sc=10))
    for i in range(60):
        d = rnd_dir(rnd, 0.55, V(0, 0.75, 0.66).normalized()); sp = rnd.uniform(14, 34); sz = rnd.uniform(0.6, 2.0)
        tm = t_ico(1, 1, seed=1000 + i, jit=0.3)

        def fn(f, d=d, sp=sp, sz=sz, tm=tm):
            t = f / FPS
            p = d * sp * t + V(0, 0, -9.8 * 0.5 * t * t); p.z = max(p.z, sz * 0.3)
            return xf(tm[0], p, scale=sz * (1 - ss(win(f, 18, 28))) + 0.001)
        sq.add(tm, fn, m_s)
    tg = t_grid(12, 4)

    def gouge(f):
        k = ss(win(f, 0, 6))
        out = []
        for j in range(5):
            for i in range(13):
                u = i / 12; v = j / 4
                w = (v - 0.5) * 6 * (1 - 0.6 * u)
                out.append(V(w, u * 18 * k, 0.08 + 0.4 * abs(v - 0.5) * 2))
        return out
    sq.add(tg, gouge, m_g)
    return sq.build(col)


# ---------------------------------------------------------------- SABAKU TAISO (Quicksand_Waterfall_Flow)
@fx("sabaku_taiso_wave", skill="sabaku_taiso", anchor="Shukaku onu (kok + 20 m ileri), yerde", start="sk_sabaku_taiso kare 22 / rear kare 25", loop=False,
    notes="110 m genis, 38 m yuksek kum dalgasi duvari 150 m one akar (75 kare); tepede parmak gibi akan saçak + kopan topaklar, yerde akis cizgileri. Vurus seridi: dalga onu (yerel y = 8 + 150*k)")
def fx_sabaku_taiso(col):
    n = 75
    sq = Seq("shukaku_sabaku_taiso_wave", n)
    rnd = random.Random(61)
    m_s = mat("M_tai_sand", tex_sand("tai_sand", (0.74, 0.62, 0.45), (0.48, 0.38, 0.27), (0.86, 0.76, 0.60), seed=41, streak=1.3, streak_sc=30))
    m_c = mat("M_tai_clump", tex_sand("tai_clump", (0.80, 0.68, 0.50), (0.56, 0.45, 0.33), (0.90, 0.81, 0.66), seed=42))
    NU, NV = 64, 22
    tg = t_grid(NU, NV)
    hx = [random.Random(i).uniform(-1, 1) for i in range(NU + 1)]

    def front_of(f):
        return 8 + 150 * (1 - (1 - f / n) ** 1.6)

    def height_of(f):
        return 38 * ss(win(f, 0, 14)) * (1 - 0.85 * ss(win(f, 58, 75)))

    def wave(f):
        yf = front_of(f); H = height_of(f)
        out = []
        for j in range(NV + 1):
            v = j / NV                       # 0 = arka zemin, 1 = tepe ve sarkan on yuz
            for i in range(NU + 1):
                u = i / NU
                x = (u - 0.5) * 110
                edge = math.sin(math.pi * u) ** 0.35
                hv = H * edge * (1 + 0.12 * hx[i] + 0.08 * math.sin(u * 17 + f * 0.2))
                fy = yf + 4 * hx[(i * 7) % (NU + 1)] + 3 * math.sin(u * 9 + f * 0.15)
                L = 34
                if v < 0.7:
                    w = v / 0.7
                    y = fy - L * (1 - w)
                    z = hv * (w ** 1.4)
                else:   # tepe one kivrilir ve asagi saçaklanir
                    w = (v - 0.7) / 0.3
                    a = w * math.pi * 0.95
                    rr = hv * 0.22
                    y = fy + math.sin(a) * rr * 1.3
                    z = hv - rr + math.cos(a) * rr - w * w * hv * 0.25 * (0.6 + 0.4 * math.sin(u * 40 + f * 0.3))
                out.append(V(x, y, max(0.0, z)))
        return out
    sq.add(tg, wave, m_s)
    for i in range(130):
        u = rnd.uniform(0.05, 0.95); t0 = rnd.uniform(8, 60); life = rnd.uniform(10, 18); sz = rnd.uniform(0.8, 2.4)
        tm = t_ico(1, 1, seed=1100 + i, jit=0.3); vy = rnd.uniform(6, 16); vz = rnd.uniform(4, 12)

        def fn(f, u=u, t0=t0, life=life, sz=sz, tm=tm, vy=vy, vz=vz):
            if f < t0 or f > t0 + life:
                return xf(tm[0], V((u - 0.5) * 110, 0, 0), scale=0.001)
            t = (f - t0) / FPS
            p = V((u - 0.5) * 110, front_of(t0) + 2 + vy * t + (front_of(f) - front_of(t0)) * 0.5, height_of(t0) * math.sin(math.pi * u) ** 0.35 + vz * t - 4.9 * t * t)
            p.z = max(p.z, 0.5)
            return xf(tm[0], p, scale=sz * math.sin(math.pi * (f - t0) / life) + 0.001)
        sq.add(tm, fn, m_c)
    return sq.build(col)


# ---------------------------------------------------------------- RYUSA BAKURYU: SABAKU SOSO (Waterfall_Funeral + Quicksand_Waterfall_Flow)
@fx("ryusa_soso", skill="ryusa_soso", anchor="hedef alan merkezi (yer)", start="sk_ryusa_soso kare 18 / rear kare 25", loop=False,
    notes="0-50: yer 70 m yaricapli kum seline doner (disa akan 6 m kabarik kenar, iceride girdap dalgalari, merkez coker); 56-84: 8 kum sutunu kalkip merkeze kapanir (Soso: gomup ezme); 84-105 yavasca coker, kum alan kalir")
def fx_ryusa_soso(col):
    n = 105
    sq = Seq("shukaku_ryusa_soso", n, step=3)
    m_s = mat("M_rys_flood", tex_sand("rys_flood", (0.76, 0.64, 0.46), (0.52, 0.42, 0.30), (0.88, 0.79, 0.62), seed=51, streak=1.0, streak_sc=20))
    m_p = mat("M_rys_pillar", tex_sand("rys_pillar", (0.72, 0.60, 0.43), (0.46, 0.37, 0.26), (0.84, 0.74, 0.58), seed=52, streak=1.4, streak_sc=14))
    NR, NA = 28, 72
    tg = t_grid(NA, NR)

    def flood(f):
        R = 70 * (1 - (1 - win(f, 0, 50)) ** 2) + 0.5
        out = []
        for j in range(NR + 1):
            v = j / NR
            r = R * v
            for i in range(NA + 1):
                a = 2 * math.pi * i / NA
                rim = 6 * math.exp(-((v - 0.93) / 0.07) ** 2) * (1 - ss(win(f, 50, 70)))
                swirl = 0.8 * math.sin(a * 5 + v * 12 - f * 0.25) * v
                sink = -0.35 * (1 - v) ** 2 * ss(win(f, 20, 50))   # merkez yere cok (zeminin altina inmez)
                z = 0.4 + rim + swirl + sink * (1 - ss(win(f, 90, 105)) * 0.5)
                aa = a + 0.6 * (1 - v) * f / n
                out.append(V(math.cos(aa) * r, math.sin(aa) * r, max(0.25, z * (0.2 + 0.8 * ss(win(f, 0, 8))))))
        return out
    sq.add(tg, flood, m_s)
    for k in range(8):
        a0 = 2 * math.pi * k / 8 + 0.2
        tp = t_grid(10, 14)

        def pillar(f, a0=a0):
            rise = ss(win(f, 54, 70)); close = ss(win(f, 66, 80)); fall = ss(win(f, 86, 105))
            H = 46 * rise * (1 - 0.9 * fall) + 0.01
            out = []
            for j in range(15):
                v = j / 14
                bend = close * v ** 1.5 * 1.05
                rr = 24 * (1 - bend * 0.95)
                c = V(math.cos(a0) * rr, math.sin(a0) * rr, H * v * (1 - 0.35 * bend))
                w = 7.5 * (1 - 0.65 * v) + 0.2
                tang = V(-math.sin(a0), math.cos(a0), 0)
                rad = V(math.cos(a0), math.sin(a0), 0)
                for i in range(11):
                    t = 2 * math.pi * i / 10
                    wob = 1 + 0.12 * math.sin(t * 3 + v * 8 + f * 0.3)
                    out.append(c + (tang * math.cos(t) * w + rad * math.sin(t) * w * 0.7) * wob)
            return out
        sq.add(tp, pillar, m_p)
    return sq.build(col)


# ---------------------------------------------------------------- SUNA NO TATE (Shield_of_Sand)
@fx("suna_tate", skill="suna_tate", anchor="Shukaku koku (yer)", start="sk_suna_tate kare 8 / guard kare 10", loop=False,
    notes="onde 150 derecelik egri kum duvari (r 27 m, 46 m yuksek, tepesi dikenli), 8-20 yukselir, 36'ya kadar durur, 36-50 tepeden dokulerek coker. Mermi yutma yuzeyi: yerel r = 27 m yay")
def fx_suna_tate(col):
    n = 50
    sq = Seq("shukaku_suna_tate", n)
    rnd = random.Random(71)
    m_s = mat("M_tat_wall", tex_sand("tat_wall", (0.79, 0.67, 0.50), (0.55, 0.44, 0.32), (0.90, 0.81, 0.66), seed=61, streak=1.6, streak_sc=40))
    m_g = mat("M_tat_grain", tex_sand("tat_grain", (0.82, 0.70, 0.52), (0.60, 0.50, 0.37), (0.92, 0.84, 0.70), seed=62))
    NU, NV = 56, 20
    tg = t_grid(NU, NV)
    spike = [rnd.uniform(0.0, 1.0) for _ in range(NU + 1)]

    def wall(f):
        rise = ss(win(f, 6, 20)); fall = ss(win(f, 36, 50))
        H = 46 * rise * (1 - 0.92 * fall)
        out = []
        for j in range(NV + 1):
            v = j / NV
            for i in range(NU + 1):
                u = i / NU
                a = math.radians(-75 + 150 * u)
                top = 1 + (0.22 * spike[i] if j == NV else 0.0)
                r = 27 + 3.5 * math.sin(math.pi * v) - 4 * v * v + 0.6 * math.sin(u * 30 + v * 10 + f * 0.4)
                th = 2.2 * (1 - v)
                z = H * v * top * (1 - 0.15 * (1 - math.sin(math.pi * u)))
                out.append(V(math.sin(a) * r, math.cos(a) * r, z))
        return out
    sq.add(tg, wall, m_s)
    for i in range(70):
        u = rnd.uniform(0, 1); t0 = rnd.uniform(12, 46); sz = rnd.uniform(0.5, 1.4); tm = t_ico(1, 0, seed=1300 + i, jit=0.3)

        def fn(f, u=u, t0=t0, sz=sz, tm=tm):
            a = math.radians(-75 + 150 * u)
            if f < t0:
                return xf(tm[0], V(0, 0, 0), scale=0.001)
            t = (f - t0) / FPS
            z0 = 46 * ss(win(t0, 6, 20)) * (1 - 0.92 * ss(win(t0, 36, 50)))
            z = z0 - 4.9 * t * t
            if z < 0.3:
                return xf(tm[0], V(0, 0, 0), scale=0.001)
            r = 25 + 3 * t
            return xf(tm[0], V(math.sin(a) * r, math.cos(a) * r, z), scale=sz)
        sq.add(tm, fn, m_g)
    return sq.build(col)


# ---------------------------------------------------------------- FUTON SASANDAN (kaynak yok -> story)
@fx("suna_sasandan", skill="suna_sasandan", anchor="mouth", start="sk_suna_sasandan kare 11 / cast kare 11", loop=False,
    notes="agizdan 18 derece koni: 90 sertlesmis kum sacmasi (90 m/s, 72 m menzil) + kisa kum izleri + agizda kum bulutu; 20-24'te yere carpma tozlari. Hasar seridi koni 18 derece, 75 m")
def fx_suna_sasandan(col):
    n = 26
    sq = Seq("shukaku_suna_sasandan", n, step=1)
    rnd = random.Random(81)
    m_p = mat("M_ssd_pellet", tex_sand("ssd_pellet", (0.62, 0.52, 0.38), (0.40, 0.33, 0.24), (0.74, 0.64, 0.49), seed=71))
    m_t = mat("M_ssd_trail", tex_wind("ssd_trail", tint=(0.86, 0.76, 0.58), seed=72, lines=3), emit=0.3, alpha=True)
    m_c = mat("M_ssd_cloud", tex_sand("ssd_cloud", (0.82, 0.72, 0.56), (0.62, 0.52, 0.40), (0.92, 0.85, 0.72), seed=73))
    for i in range(90):
        d = rnd_dir(rnd, math.radians(18), V(0, 1, -0.08).normalized()); sp = rnd.uniform(75, 100); t0 = rnd.uniform(0, 4)
        sz = rnd.uniform(0.35, 0.8); tm = t_ico(1, 0, seed=1400 + i, jit=0.35); tmr = ribbon_topo(4)

        def pos(f, d=d, sp=sp, t0=t0):
            t = max(0.0, (f - t0) / FPS)
            p = d * sp * t + V(0, 1.5, 0)
            p.z += 37.4 - max(0.3, 37.4 - 4.9 * t * t * 3)   # dusus (agiz ~37 m)
            return p, t

        def fn(f, pos=pos, sz=sz, tm=tm, t0=t0):
            p, t = pos(f)
            vis = 1 if f >= t0 and (p.length < 80) else 0.001
            return xf(tm[0], p, scale=sz * vis)

        def tr(f, pos=pos, d=d, t0=t0):
            p, t = pos(f)
            vis = 1 if f >= t0 and p.length < 80 else 0.0
            path = [p - d * 6 * u for u in (0, 0.33, 0.66, 1.0)]
            return ribbon_pts(path, [0.4 * vis + 0.001, 0.3 * vis + 0.001, 0.15 * vis + 0.001, 0.001], up=V(0, 0, 1), cross=True)
        sq.add(tm, fn, m_p); sq.add(tmr, tr, m_t)
    for i in range(24):
        d = rnd_dir(rnd, 0.6); sz = rnd.uniform(1.0, 2.2); tm = t_ico(1, 1, seed=1500 + i, jit=0.3)

        def fn(f, d=d, sz=sz, tm=tm):
            k = 1 - (1 - win(f, 0, 14)) ** 2
            return xf(tm[0], d * 6 * k + V(0, 3 + 5 * k, 0), scale=sz * (1 - ss(win(f, 8, 18))) + 0.001)
        sq.add(tm, fn, m_c)
    return sq.build(col)


# ---------------------------------------------------------------- SUNA SHURIKEN (Sand_Shuriken)
@fx("suna_shuriken", skill="suna_shuriken", anchor="el (hand.R / hand.L) -> hedef", start="sk_suna_shuriken kare 12 (her elden 3)", loop=True,
    notes="tek kum yildizi dongusu: 4 kavisli kanat, 9 m cap, hizla doner (10 karede tam tur) + kanat uclarindan kum izi. Oyun 6 tane, egri yolla ucurur; oneri hiz 70 m/s, carpma yaricapi 6 m")
def fx_suna_shuriken(col):
    n = 10
    sq = Seq("shukaku_suna_shuriken", n, step=1)
    m_s = mat("M_shu_star", tex_sand("shu_star", (0.80, 0.68, 0.50), (0.55, 0.44, 0.31), (0.92, 0.83, 0.68), seed=81, streak=1.2, streak_sc=16))
    m_t = mat("M_shu_trail", tex_wind("shu_trail", tint=(0.88, 0.78, 0.60), seed=82, lines=2), emit=0.3, alpha=True)
    tm = t_star()

    def star(f):
        q = Quaternion(V(0, 0, 1), -2 * math.pi * f / n)
        return xf(tm[0], V(0, 0, 0), Quaternion(V(1, 0, 0), math.radians(15)) @ q, 1.0)
    sq.add(tm, star, m_s)
    for k in range(4):
        tmr = ribbon_topo(10)

        def tr(f, k=k):
            path = []
            for j in range(10):
                u = j / 9
                a = 2 * math.pi * k / 4 - 2 * math.pi * f / n + u * 1.3
                path.append(Quaternion(V(1, 0, 0), math.radians(15)) @ V(math.cos(a) * 4.3, math.sin(a) * 4.3, 0) + V(0, -u * 5, 0))
            return ribbon_pts(path, [0.5 * (1 - j / 9) + 0.001 for j in range(10)], up=V(0, 0, 1))
        sq.add(tmr, tr, m_t)
    return sq.build(col, loop=True)


@fx("suna_shuriken_launch", skill="suna_shuriken", anchor="el", start="sk_suna_shuriken kare 8", loop=False,
    notes="avucta kumun toplanip yildiza sikismasi: 30 tane topak elin cevresinden merkeze cekilir (8-12), sonra savrulur")
def fx_suna_shuriken_launch(col):
    n = 14
    sq = Seq("shukaku_suna_shuriken_launch", n, step=1)
    rnd = random.Random(91)
    m_s = mat("M_shl_sand", tex_sand("shl_sand", (0.82, 0.70, 0.52), (0.58, 0.47, 0.34), (0.93, 0.85, 0.70), seed=83))
    for i in range(30):
        d = rnd_dir(rnd, 3.2); r0 = rnd.uniform(6, 12); sz = rnd.uniform(0.5, 1.1); tm = t_ico(1, 0, seed=1600 + i, jit=0.3)

        def fn(f, d=d, r0=r0, sz=sz, tm=tm):
            k = ss(win(f, 0, 9)); out_ = win(f, 9, 14)
            p = d * r0 * (1 - k) + d * 14 * out_ + V(0, 10 * out_, 0)
            return xf(tm[0], p, scale=sz * (1 - 0.7 * out_) + 0.001)
        sq.add(tm, fn, m_s)
    return sq.build(col)


# ---------------------------------------------------------------- SABAKU KYU (Sand_Coffin; dev kum eli: story)
@fx("sabaku_kyu", skill="sabaku_kyu", anchor="hedef (yer)", start="sk_sabaku_kyu kare 12 / rear kare 25", loop=False,
    notes="yerden 30 m'lik kum eli: 0-14 yukselir (avuc yukari, parmaklar acik), 22-28 yumruk kapanir (hedef avucta), 28-48 sikar (titrer, kum sizar), 48-60 cokup dokulur. Yakalama yaricapi 9 m, avuc merkezi yerel (0, 0, 14)")
def fx_sabaku_kyu(col):
    n = 60
    sq = Seq("shukaku_sabaku_kyu", n, step=2)
    rnd = random.Random(101)
    m_h = mat("M_kyu_hand", tex_sand("kyu_hand", (0.77, 0.65, 0.48), (0.52, 0.42, 0.30), (0.88, 0.79, 0.63), seed=91, streak=1.2, streak_sc=18))
    m_g = mat("M_kyu_pour", tex_wind("kyu_pour", tint=(0.84, 0.72, 0.54), seed=92, lines=4), emit=0.2, alpha=True)
    m_c = mat("M_kyu_grain", tex_sand("kyu_grain", (0.80, 0.68, 0.50), (0.56, 0.45, 0.33), (0.90, 0.82, 0.66), seed=93))

    def hand_state(f):
        rise = ss(win(f, 0, 14)); close = ss(win(f, 22, 28)); fall = ss(win(f, 48, 60))
        trem = 0.4 * math.sin(f * 2.2) * (1 if 28 <= f <= 48 else 0)
        return rise, close, fall, trem
    # bilek + avuc (tup)
    tw = t_grid(14, 12)

    def wrist(f):
        rise, close, fall, trem = hand_state(f)
        out = []
        base = -30 * (1 - rise) - 26 * fall
        for j in range(13):
            v = j / 12
            z = base + v * 16
            w = 6.5 + 2.5 * v + 1.2 * math.sin(v * 9 + f * 0.3)
            for i in range(15):
                a = 2 * math.pi * i / 14
                out.append(V(math.cos(a) * w + trem, math.sin(a) * w * 0.8, z))
        return out
    sq.add(tw, wrist, m_h)
    # parmaklar: 4 + basparmak, kemik zinciri gibi bukulur
    fingers = [(-4.6, 0.5, 13, 1.7), (-1.6, 1.0, 15, 1.9), (1.6, 1.0, 14, 1.9), (4.4, 0.5, 11.5, 1.6), (7.5, -3.5, 9, 1.9)]
    for fi, (fx_, fy_, ln, rr) in enumerate(fingers):
        tf = t_grid(10, 10)

        def fing(f, fx_=fx_, fy_=fy_, ln=ln, rr=rr, fi=fi):
            rise, close, fall, trem = hand_state(f)
            base = -30 * (1 - rise) - 26 * fall + 16
            open_ = 1 - close
            out = []
            pts = []
            p = V(fx_ + trem, fy_, base)
            d = V(0.15 * fx_ / 5, -0.25 * open_, 1).normalized() if fi < 4 else V(0.6, -0.5, 0.8).normalized()
            seg = ln / 10
            for j in range(11):
                pts.append(p.copy())
                bend = math.radians(-14 * close - 2 * open_) if fi < 4 else math.radians(-12 * close)
                ax = V(1, 0, 0) if fi < 4 else V(0.4, 0.6, 0).normalized()
                d = Quaternion(ax, bend) @ d
                p = p + d * seg
            for j in range(11):
                v = j / 10
                c = pts[j]
                T = (pts[min(10, j + 1)] - pts[max(0, j - 1)]).normalized()
                s1 = T.cross(V(0, 1, 0)).normalized() if abs(T.y) < 0.95 else V(1, 0, 0)
                s2 = T.cross(s1)
                w = rr * (1 - 0.75 * v ** 2) + 0.08
                for i in range(11):
                    a = 2 * math.pi * i / 10
                    out.append(c + (s1 * math.cos(a) + s2 * math.sin(a)) * w)
            return out
        sq.add(tf, fing, m_h)
    # akan kum seritleri ve taneler
    for i in range(12):
        a = rnd.uniform(0, 6.28); tmr = ribbon_topo(8); r = rnd.uniform(5, 9)

        def pour(f, a=a, r=r):
            rise, close, fall, trem = hand_state(f)
            top = (-30 * (1 - rise) - 26 * fall) + 20 + 4 * close
            vis = (0.2 + 0.8 * ss(win(f, 10, 20))) * (1 - ss(win(f, 54, 60)))
            path = [V(math.cos(a) * (r + u * 2), math.sin(a) * (r + u * 2) * 0.8, top - u * (top + 1)) for u in [j / 7 for j in range(8)]]
            return ribbon_pts(path, [0.8 * vis + 0.001] * 8, up=V(math.cos(a), math.sin(a), 0), cross=True)
        sq.add(tmr, pour, m_g)
    for i in range(40):
        a = rnd.uniform(0, 6.28); t0 = rnd.uniform(14, 52); sz = rnd.uniform(0.4, 1.0); tm = t_ico(1, 0, seed=1700 + i, jit=0.3)

        def gr(f, a=a, t0=t0, sz=sz, tm=tm):
            if f < t0:
                return xf(tm[0], V(0, 0, 0), scale=0.001)
            t = (f - t0) / FPS
            z = 26 - 4.9 * t * t * 4
            if z < 0:
                return xf(tm[0], V(0, 0, 0), scale=0.001)
            return xf(tm[0], V(math.cos(a) * 9, math.sin(a) * 7, z), scale=sz)
        sq.add(tm, gr, m_c)
    return sq.build(col)


# ---------------------------------------------------------------- TANUKI NEIRI (story: canavarda uyanis)
@fx("tanuki_neiri", skill="tanuki_neiri", anchor="Shukaku koku (yer)", start="sk_tanuki_neiri kare 30", loop=False,
    notes="uyku muhru cozulurken: yerde catlak halka (30-40), lanet murekkebi desenli kum-chakra seritleri govde cevresinde sarmal yukselir (34-56), kare 40'ta disa patlama dalgasi; 14 sn guc artisi oyunda")
def fx_tanuki_neiri(col):
    n = 64
    sq = Seq("shukaku_tanuki_neiri", n, step=2)
    rnd = random.Random(111)
    m_v = mat("M_tnr_vortex", tex_sand("tnr_vortex", (0.84, 0.72, 0.50), (0.60, 0.48, 0.32), (0.95, 0.86, 0.66), seed=101, streak=1.0, streak_sc=8,
                                       ink=(0.16, 0.18, 0.42)), emit=0.4)
    m_k = mat("M_tnr_crack", tex_sand("tnr_crack", (0.30, 0.25, 0.20), (0.15, 0.13, 0.11), (0.40, 0.33, 0.26), seed=102))
    m_g = mat("M_tnr_grain", tex_sand("tnr_grain", (0.86, 0.75, 0.55), (0.62, 0.50, 0.35), (0.96, 0.88, 0.70), seed=103))
    for k in range(28):
        a0 = 2 * math.pi * k / 28 + rnd.uniform(-0.1, 0.1); r0 = rnd.uniform(22, 30); h = rnd.uniform(40, 62); t0 = rnd.uniform(30, 40)
        tmr = ribbon_topo(16)

        def fn(f, a0=a0, r0=r0, h=h, t0=t0):
            k_ = ss(win(f, t0, t0 + 18)); burst = ss(win(f, 40, 56)); fade = 1 - ss(win(f, 52, 64))
            path = []
            for j in range(16):
                u = j / 15
                a = a0 + u * 2.6 + f * 0.12
                r = r0 * (1 + 0.5 * burst) * (1 - 0.25 * u)
                path.append(V(math.cos(a) * r, math.sin(a) * r, h * u * k_))
            return ribbon_pts(path, [1.6 * fade * math.sin(math.pi * j / 15) * k_ + 0.001 for j in range(16)], up=V(0, 0, 1),
                              cross=False)
        sq.add(tmr, fn, m_v)
    for k in range(18):
        a0 = 2 * math.pi * k / 18 + rnd.uniform(-0.1, 0.1); L = rnd.uniform(18, 34); tmr = ribbon_topo(7)
        jag = [rnd.uniform(-0.12, 0.12) for _ in range(7)]

        def fn(f, a0=a0, L=L, jag=jag):
            k_ = ss(win(f, 30, 40))
            path = [V(math.cos(a0 + jag[j]) * (18 + L * k_ * j / 6), math.sin(a0 + jag[j]) * (18 + L * k_ * j / 6), 0.12) for j in range(7)]
            return ribbon_pts(path, [0.9 * (1 - j / 6) * k_ + 0.001 for j in range(7)], up=V(0, 0, 1))
        sq.add(tmr, fn, m_k)
    for i in range(80):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(18, 32); t0 = rnd.uniform(32, 46); sz = rnd.uniform(0.4, 1.2); tm = t_ico(1, 0, seed=1800 + i, jit=0.3)

        def fn(f, a=a, r=r, t0=t0, sz=sz, tm=tm):
            if f < t0:
                return xf(tm[0], V(0, 0, 0), scale=0.001)
            t = (f - t0) / FPS
            aa = a + t * 1.5
            return xf(tm[0], V(math.cos(aa) * (r + 10 * t), math.sin(aa) * (r + 10 * t), 18 * t), scale=sz * (1 - ss(win(f, 54, 64))) + 0.001)
        sq.add(tm, fn, m_g)
    return sq.build(col)


# ---------------------------------------------------------------- SUNA SHIGURE (Suna_Shigure)
@fx("suna_shigure_launch", skill="suna_shigure", anchor="Shukaku koku", start="sk_suna_shigure kare 12", loop=False,
    notes="kollarin yukari savrulusuyla kum sutunu gokyuzune puskurur (12-28), 90 m yukarida dagilir")
def fx_suna_shigure_launch(col):
    n = 30
    sq = Seq("shukaku_suna_shigure_launch", n, step=1)
    rnd = random.Random(121)
    m_s = mat("M_shg_up", tex_sand("shg_up", (0.80, 0.68, 0.50), (0.56, 0.45, 0.32), (0.91, 0.83, 0.67), seed=111, streak=1.0, streak_sc=10))
    for i in range(70):
        side = 1 if i % 2 else -1
        x0 = side * rnd.uniform(14, 22); y0 = rnd.uniform(2, 10); sp = rnd.uniform(60, 95); t0 = rnd.uniform(0, 10); sz = rnd.uniform(0.8, 1.8)
        tm = t_ico(1, 1, seed=1900 + i, jit=0.3, stretch=(0.7, 0.7, 1.6))
        dx = rnd.uniform(-0.15, 0.15)

        def fn(f, x0=x0, y0=y0, sp=sp, t0=t0, sz=sz, tm=tm, dx=dx):
            if f < t0:
                return xf(tm[0], V(x0, y0, 10), scale=0.001)
            t = (f - t0) / FPS
            return xf(tm[0], V(x0 + dx * sp * t, y0 + 0.2 * sp * t, 20 + sp * t), scale=sz * (1 - ss(win(f, 22, 30))) + 0.001)
        sq.add(tm, fn, m_s)
    return sq.build(col)


@fx("suna_shigure_rain", skill="suna_shigure", anchor="hedef alan merkezi (yer)", start="sk_suna_shigure kare 30", loop=False,
    notes="25 m yaricapta 160 sert kum tanesi 60 m'den yagar (0-50), her biri yerde kucuk toz kabarcigi birakir; alan yavaslatma oyunda")
def fx_suna_shigure_rain(col):
    n = 60
    sq = Seq("shukaku_suna_shigure_rain", n, step=2)
    rnd = random.Random(131)
    m_p = mat("M_shr_drop", tex_sand("shr_drop", (0.70, 0.59, 0.43), (0.47, 0.38, 0.27), (0.82, 0.72, 0.56), seed=121))
    m_t = mat("M_shr_streak", tex_wind("shr_streak", tint=(0.86, 0.75, 0.56), seed=122, lines=2), emit=0.2, alpha=True)
    m_d = mat("M_shr_puff", tex_sand("shr_puff", (0.82, 0.72, 0.56), (0.62, 0.52, 0.40), (0.92, 0.85, 0.72), seed=123))
    for i in range(160):
        a = rnd.uniform(0, 6.28); r = 25 * math.sqrt(rnd.random()); t0 = rnd.uniform(0, 34); sz = rnd.uniform(0.3, 0.7)
        p0 = V(math.cos(a) * r, math.sin(a) * r, 0)
        tm = t_ico(1, 0, seed=2000 + i, jit=0.25, stretch=(0.8, 0.8, 1.8)); tmr = ribbon_topo(3); tmp = t_ico(1, 0, seed=2200 + i, jit=0.35)

        def z_of(f, t0=t0):
            t = (f - t0) / FPS
            return 60 - 40 * t - 4.9 * t * t

        def drop(f, p0=p0, t0=t0, sz=sz, tm=tm, z_of=z_of):
            if f < t0 or z_of(f) < 0:
                return xf(tm[0], p0, scale=0.001)
            return xf(tm[0], p0 + V(0, 0, z_of(f)), scale=sz)

        def streak(f, p0=p0, t0=t0, z_of=z_of):
            vis = 1.0 if (f >= t0 and z_of(f) >= 0) else 0.0
            z = max(0.0, z_of(f)) if f >= t0 else 60
            return ribbon_pts([p0 + V(0, 0, z), p0 + V(0, 0, z + 4), p0 + V(0, 0, z + 9)], [0.25 * vis + 0.001, 0.15 * vis + 0.001, 0.001], up=V(1, 0, 0), cross=True)

        def puff(f, p0=p0, t0=t0, tmp=tmp, z_of=z_of):
            # yere degdigi kare
            tl = t0 + FPS * (-40 + math.sqrt(1600 + 4 * 4.9 * 60)) / (2 * 4.9)
            k = win(f, tl, tl + 10)
            s = 1.6 * math.sin(math.pi * k) if f >= tl else 0.001
            return xf(tmp[0], p0 + V(0, 0, 0.4 + k), scale=(s + 0.001, s + 0.001, s * 0.5 + 0.001))
        sq.add(tm, drop, m_p); sq.add(tmr, streak, m_t); sq.add(tmp, puff, m_d)
    return sq.build(col)


# ====================================================================== disa aktarma + bilgi
def export_obj(ob, path):
    bpy.context.view_layer.update()
    print("EXPSEL", ob.name, ob.visible_get(), ob.hide_viewport, ob.hide_select)
    for o in bpy.context.view_layer.objects:
        o.select_set(o == ob)
    bpy.context.view_layer.objects.active = ob
    loc = ob.location.copy(); ob.location = (0, 0, 0)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_yup=True,
                              export_animations=True, export_morph=True, export_morph_normal=False, export_animation_mode='ACTIONS',
                              export_force_sampling=True, export_frame_step=1)
    ob.location = loc


def build(only=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for d in (FXDIR, TMP, os.path.join(TMP, "tex")):
        os.makedirs(d, exist_ok=True)
    sc = bpy.context.scene; sc.render.fps = FPS
    col = bpy.data.collections.new("fx"); sc.collection.children.link(col)
    info_path = os.path.join(FXDIR, "shukaku_fx.json")
    allinfo = json.load(open(info_path, encoding="utf8")) if os.path.exists(info_path) else {}
    for name, (fn, info) in FX.items():
        if only and name not in only.split(","):
            continue
        ob = fn(col)
        p = os.path.join(FXDIR, "shukaku_%s.glb" % name)
        export_obj(ob, p)
        nv = len(ob.data.vertices); nt = sum(len(pp.vertices) - 2 for pp in ob.data.polygons)
        nk = len(ob.data.shape_keys.key_blocks) - 1
        d = dict(info); d.update({"glb": os.path.relpath(p, os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "shukaku")).replace("\\", "/"),
                                  "frames": ob["fx_frames"], "sec": round(ob["fx_frames"] / FPS, 3), "verts": nv, "tris": nt, "morph_keys": nk,
                                  "materials": [m.name for m in ob.data.materials],
                                  "rim_color": ([[round(float(c), 3) for c in m["rim_color"]] for m in ob.data.materials if "rim_color" in m][:1] or [None])[0]})
        allinfo[name] = d
        print("FX_OK", name, nv, nt, nk)
    with open(info_path, "w", encoding="utf8") as fh:
        json.dump(allinfo, fh, indent=1, ensure_ascii=False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(TMP, "fx.blend"))


# ====================================================================== goruntu: model + efekt
# her efekt: (aksiyon, efekt basi karesi [aksiyon icinde], yer: 'mouth' | 'hand.R' | 'ground0' | ('target', y), kare listesi [efekt karesi], kamera)
SHOW = {
    "bijudama_charge": ("bijudama", 0, "mouth", (10, 30, 50, 66, 76), "q34"),
    "bijudama_shot": ("bijudama", 95, ("mouth_fly", 40), (0, 6, 12), "q34"),
    "bijudama_blast": (None, 0, ("target", 150), (2, 10, 20, 36, 60), "far"),
    "renkudan_muzzle": ("sk_renkudan", 13, "mouth", (1, 4, 8, 12), "q34"),
    "renkudan_bullet": ("sk_renkudan", 13, ("mouth_fly", 30), (0, 4, 8), "q34"),
    "renkudan_impact": (None, 0, ("target", 110), (2, 6, 12, 20, 28), "far"),
    "renkudan_rensha_bullet": ("sk_renkudan_rensha", 26, ("mouth_fly", 30), (0, 3, 6), "q34"),
    "renkudan_rensha_muzzle": ("sk_renkudan_rensha", 26, "mouth", (1, 4, 8), "q34"),
    "renkudan_rensha_impact": (None, 0, ("target", 100), (2, 8, 16, 24), "far"),
    "sabaku_taiso_wave": ("sk_sabaku_taiso", 22, ("ground", 20), (4, 16, 30, 50, 70), "wide"),
    "ryusa_soso": (None, 0, ("target", 120), (10, 30, 50, 66, 78, 100), "far_high"),
    "suna_tate": ("sk_suna_tate", 8, ("ground", 0), (4, 12, 24, 40), "q34_wide"),
    "suna_sasandan": ("sk_suna_sasandan", 11, "mouth", (2, 8, 14, 20), "wide"),
    "suna_shuriken": ("sk_suna_shuriken", 12, ("hand_fly", 25), (0, 3, 6), "q34"),
    "suna_shuriken_launch": ("sk_suna_shuriken", 4, "hand.R", (2, 6, 9, 12), "q34"),
    "sabaku_kyu": (None, 0, ("target", 90), (6, 14, 26, 38, 56), "far"),
    "tanuki_neiri": ("sk_tanuki_neiri", 0, ("ground", 0), (30, 36, 42, 50, 58), "q34_wide"),
    "suna_shigure_launch": ("sk_suna_shigure", 12, ("ground", 0), (4, 10, 16, 24), "q34_wide"),
    "suna_shigure_rain": (None, 0, ("target", 100), (6, 16, 28, 40, 54), "far"),
}


def render(only=None):
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sys.argv = [sys.argv[0]]
    import shukaku as S
    arm = bpy.data.objects["Shukaku_rig"]
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    S.toonify()                      # once modelin toon malzemeleri, efektler kendi malzemeleriyle sonra kurulur
    sc, co = G.render_setup()
    sc.render.resolution_x, sc.render.resolution_y = 800, 600
    sc.eevee.taa_render_samples = 8
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.30, 0.50, 0.78, 1)
    S.matte_ground()   # anime gok mavisi (ruzgar beyazi okunsun)
    col = bpy.data.collections.new("fx"); sc.collection.children.link(col)
    os.makedirs(os.path.join(TMP, "tex"), exist_ok=True)
    os.makedirs(os.path.join(TMP, "render"), exist_ok=True)
    objs = {}
    for name, (fn, info) in FX.items():
        if only and name not in only.split(","):
            continue
        objs[name] = fn(col)
        objs[name].hide_render = True
    fxm = set(m for o in objs.values() for m in o.data.materials)
    for m in fxm:        # kum malzemeleri: ayni 2 ton toon isik (alfa / isikli olanlar degil)
        if not m.name.startswith("M_") or m.blend_method == 'BLEND' or not m.use_nodes:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if b is None or b.inputs["Emission Strength"].default_value > 0:
            continue
        nt = m.node_tree; N = nt.nodes; L = nt.links
        src = [l.from_socket for l in nt.links if l.to_socket == b.inputs["Base Color"]]
        if not src:
            continue
        src = src[0]
        dif = N.new("ShaderNodeBsdfDiffuse"); s2r = N.new("ShaderNodeShaderToRGB"); L.new(dif.outputs[0], s2r.inputs[0])
        ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = 'CONSTANT'
        ramp.color_ramp.elements[0].color = (0.62, 0.58, 0.62, 1); ramp.color_ramp.elements[1].position = 0.2
        L.new(s2r.outputs[0], ramp.inputs[0])
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        L.new(src, mx.inputs[6]); L.new(ramp.outputs[0], mx.inputs[7])
        em = N.new("ShaderNodeEmission"); L.new(mx.outputs[2], em.inputs[0]); L.new(em.outputs[0], N["Material Output"].inputs[0])
    camp = {"q34": ((-100, 120, 40), (0, 30, 26)), "far": ((-120, -20, 60), (0, 80, 10)), "wide": ((-150, 40, 50), (0, 60, 20)),
            "far_high": ((-110, -10, 110), (0, 110, 0)), "q34_wide": ((-120, 110, 50), (0, 10, 22))}
    for name, ob in objs.items():
        act, f0, where, frames, cam = SHOW[name]
        ob.hide_render = False
        for fe in frames:
            if act:
                n_act = int(bpy.data.actions[act].frame_range[1])
                S.set_action(arm, act, min(f0 + fe, n_act))
            else:
                S.set_action(arm, "idle", 0)
            pose = {pb.name: (pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy()) for pb in arm.pose.bones}
            arm.animation_data.action = None
            for pb in arm.pose.bones:
                q, l, s_ = pose[pb.name]; pb.rotation_quaternion = q; pb.location = l; pb.scale = s_
            sc.frame_set(fe)                     # efekt kendi karesinde, model donmus pozda
            mw = arm.matrix_world
            mouth = mw @ arm.pose.bones["mouth"].tail
            hand = mw @ arm.pose.bones["hand.R"].tail
            fwd = V(0, 1, 0)
            if where == "mouth":
                ob.location = mouth
            elif where == "hand.R":
                ob.location = hand
            elif where[0] == "mouth_fly":
                ob.location = mouth + fwd * (where[1] + 90.0 * fe / FPS)
            elif where[0] == "hand_fly":
                ob.location = hand + fwd * (where[1] + 60.0 * fe / FPS) + V(0, 0, 4)
            else:
                ob.location = V(0, where[1], 0)
            bpy.context.view_layer.update()
            cl, ct = camp[cam]
            if cam in ("far", "far_high"):
                ty = where[1]
                cl, ct = ((-85, ty - 85, 50), (0, ty, 12)) if cam == "far" else ((-120, ty - 120, 110), (0, ty, 0))
            G.shoot(sc, co, os.path.join(TMP, "render", "%s_%03d.png" % (name, fe)), cl, ct, 30)
        ob.hide_render = True
    print("FX_RENDER_OK")


def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(FXDIR, "shukaku_fx.json"), encoding="utf8"))
    REF = {"bijudama": ["Shukaku's_Tailed_Beast_Ball.png@0", "Bijudama_1.png", "bijudama_blast_flash_star.png", "bijudama_blast_dome_ring3.png", "bijudama_blast_dome_dust.png"],
           "renkudan": ["Drilling_Air_Bullet.png", "Shukaku's_Wind_Release.png@0"], "renkudan_rensha": ["Drilling_Air_Bullet.png"],
           "sabaku_taiso": ["Quicksand_Waterfall_Flow.png"], "ryusa_soso": ["Waterfall_Funeral.png", "Quicksand_Waterfall_Flow.png"],
           "suna_tate": ["Shield_of_Sand.png"], "suna_sasandan": [], "suna_shuriken": ["Sand_Shuriken.png"], "sabaku_kyu": ["Sand_Coffin.png"],
           "tanuki_neiri": ["Play_Possom_Jutsu.png"], "suna_shigure": ["Suna_Shigure.png"]}

    def fit(p, w, h):
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h))
        bg = Image.new("RGB", (w, h), (30, 30, 30)); bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
        return bg
    skills = {}
    for name, d in info.items():
        skills.setdefault(d["skill"], []).append(name)
    for sk, parts in skills.items():
        refs = []
        for r in REF.get(sk, []):
            p = os.path.join(REFS0 if r.endswith("@0") else REFS, r.replace("@0", ""))
            if os.path.exists(p):
                refs.append(p)
        story = os.path.join(FXDIR, "%s_story.md" % sk)
        rows = []
        for nm in parts:
            fr = SHOW[nm][3]
            rows.append([(os.path.join(TMP, "render", "%s_%03d.png" % (nm, f)), "%s kare %d" % (nm, f)) for f in fr])
        W, H = 400, 300
        cols = max([len(r) for r in rows] + [max(1, len(refs))])
        sh = Image.new("RGB", (W * cols, (H + 22) * (len(rows) + 1)), (16, 16, 16)); d_ = ImageDraw.Draw(sh)
        for i, p in enumerate(refs[:cols]):
            d_.text((i * W + 4, 4), "KAYNAK: " + os.path.basename(p), fill=(255, 255, 0)); sh.paste(fit(p, W, H), (i * W, 22))
        if not refs:
            txt = open(story, encoding="utf8").read()[:900] if os.path.exists(story) else "kaynak yok"
            d_.text((6, 6), "KAYNAK YOK - kendi sahne anlatimindan (%s_story.md):\n" % sk + txt.replace("**", ""), fill=(255, 255, 0))
        for r_, row in enumerate(rows):
            for i, (p, lab) in enumerate(row):
                x = i * W; y = (r_ + 1) * (H + 22)
                d_.text((x + 4, y + 4), "MODEL: " + lab, fill=(255, 255, 255))
                if os.path.exists(p):
                    sh.paste(fit(p, W, H), (x, y + 22))
        out = os.path.join(SHOTS, "shukaku_teknik_%s.png" % sk)
        sh.save(out); print("SHEET", out)


if __name__ == "__main__":
    if not HAVE_BPY:
        compose()
    else:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build"]
        if argv[0] == "build":
            build(argv[1] if len(argv) > 1 else None)
        elif argv[0] == "render":
            render(argv[1] if len(argv) > 1 else None)
