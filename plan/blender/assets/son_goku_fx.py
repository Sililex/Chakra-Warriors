"""Son Goku (Yonbi) teknik efektleri - her teknik kendi Blender agi + kendi boyali dokusu (hazir / ortak efekt yok).

Her efekt TEK agdir; hareket sekil anahtari dizisidir (glTF morph hedefi + agirlik animasyonu; Godot: blend shape animasyonu).
LAV KURALI: lav asla ates turevi degil -> sari-turuncu yapiskan parlayan akis + koyu sogumus kaya kabugu parcalari; alev dili yok.
Kaynaklar refs/bijuu/son_goku/skills (Narutopedia: Lava_Release_Fiery_Rock_Bullet, Shakugary_gan_no_Jutsu, Kakazan, Youton_Shakuryuuhougan,
Lava_Release_Chakra_Mode, Shakugaik_ken, Great_Blazing_Eruption, Son's_Tailed_Beast_Ball); kaynak bulunamayanlar icin <teknik>_story.md.

Calistir:  blender -b --python plan/blender/assets/son_goku_fx.py -- build [ad,ad]
           blender -b --python plan/blender/assets/son_goku_fx.py -- render [ad,ad]
           python plan/blender/assets/son_goku_fx.py compose
Eksen: Blender Z yukari, +Y ileri (agiz / atis yonu); glTF'te +Y yukari, -Z ileri. Birim metre. Kare hizi 30.
Olcek: canavar bas tepesi 51.7 m (son_goku_info.json), agiz ~ (0, 24.5, 39.3).
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
FXDIR = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "son_goku", "fx")
TMP = os.path.join(ROOT_DIR, "_tmp", "son_goku", "fx")
REFS = os.path.join(ROOT_DIR, "refs", "bijuu", "son_goku", "skills")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-17", "son_goku")
BLEND = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "son_goku", "son_goku.blend")
FPS = 30
GR = 26.0          # stilize yercekimi (m/s^2): dev olcekte agir ama akici yay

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
    return max(0.0, min(1.0, (f - a) / max(1e-6, b - a)))


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


# ====================================================================== dokular (numpy, her teknik kendi parametreleriyle)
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
    P = int(round(sc))

    def h(i, j):
        i = np.mod(i, P); j = np.mod(j, P)
        v = np.sin(i * 127.1 + j * 311.7 + seed * 3.3) * 43758.5453
        return v - np.floor(v)
    return (h(i0, j0) * (1 - fx) * (1 - fy) + h(i0 + 1, j0) * fx * (1 - fy) + h(i0, j0 + 1) * (1 - fx) * fy + h(i0 + 1, j0 + 1) * fx * fy)


def _voronoi2(x, y, n, seed):
    """periyodik 2B Voronoi (F1, F2), n x n hucre"""
    import numpy as np
    X = x * n; Y = y * n
    i0 = np.floor(X); j0 = np.floor(Y)
    F1 = np.full(x.shape, 9.0); F2 = np.full(x.shape, 9.0)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            ci = i0 + di; cj = j0 + dj
            hi = np.mod(ci, n); hj = np.mod(cj, n)
            hs = np.sin(hi * 127.1 + hj * 311.7 + seed * 7.3) * 43758.5453
            jx = hs - np.floor(hs); hs2 = np.sin(hi * 269.5 + hj * 183.3 + seed * 2.9) * 24634.63
            jy = hs2 - np.floor(hs2)
            px = ci + 0.1 + 0.8 * jx; py = cj + 0.1 + 0.8 * jy
            d = np.hypot(X - px, Y - py)
            F2 = np.where(d < F1, F1, np.minimum(F2, d)); F1 = np.minimum(F1, d)
    return F1, F2


def grid(T):
    import numpy as np
    y, x = np.meshgrid((np.arange(T) + 0.5) / T, (np.arange(T) + 0.5) / T, indexing='ij')
    return x, y


def out_img(name, col, alpha=None):
    import numpy as np
    T = col.shape[0]
    img = np.ones((T, T, 4), dtype=np.float32); img[..., :3] = np.clip(col, 0, 1)
    if alpha is not None:
        img[..., 3] = np.clip(alpha, 0, 1)
    return save_png(os.path.join(TMP, "tex", name + ".png"), img)


LAVA_HOT = (1.0, 0.86, 0.32)
LAVA_MID = (1.0, 0.52, 0.08)
LAVA_DEEP = (0.86, 0.24, 0.04)
CRUST = (0.15, 0.08, 0.06)
CRUST_L = (0.27, 0.15, 0.10)


def tex_crust_rock(name, cells=6, seam=0.10, crust=(CRUST, CRUST_L), glow=(LAVA_HOT, LAVA_MID), seed=1, holes=0.0, T=512):
    """sogumus kaya kabugu hucreleri + aralarinda parlayan lav dikisleri (Lava_Release_Fiery_Rock_Bullet). holes: Kakazan bombasi gozenekleri"""
    import numpy as np
    x, y = grid(T)
    F1, F2 = _voronoi2(x, y, cells, seed)
    e = F2 - F1
    nz = _noise2(x, y, 8, seed + 1)
    sm = np.clip(1 - e / seam, 0, 1)
    col = np.where((nz > 0.5)[..., None], np.array(crust[1]), np.array(crust[0])) * (0.85 + 0.3 * _noise2(x, y, 32, seed + 2))[..., None]
    # hucre ici: kenara yakin kizil (isinan kabuk) bandi
    warm = np.clip(1 - e / (seam * 2.6), 0, 1) * (1 - sm)
    col = col * (1 - warm[..., None] * 0.7) + np.array(LAVA_DEEP) * 0.7 * warm[..., None]
    gl = np.array(glow[1]) * (1 - sm[..., None] ** 2) + np.array(glow[0]) * sm[..., None] ** 2
    col = np.where((sm > 0.25)[..., None], gl, col)
    if holes > 0:
        F1h, _ = _voronoi2(x, y, cells * 4, seed + 9)
        hole = (F1h < 0.16 * holes) & (sm < 0.25)
        col = np.where(hole[..., None], np.array(LAVA_MID) * 0.8, col)
    return out_img(name, col)


def tex_molten(name, crust_amt=0.25, streak=8, hot=LAVA_HOT, mid=LAVA_MID, deep=LAVA_DEEP, seed=2, T=512, alpha_edge=False):
    """akan lav: v yonunde uzayan sari-turuncu bantlar (3 ton) + yuzen koyu kabuk lekeleri (crust_amt)"""
    import numpy as np
    x, y = grid(T)
    w = _noise2(x, y, 4, seed) * 1.6
    b = np.sin((x * streak + w) * math.pi * 2) * 0.5 + 0.5
    n2 = _noise2(x, y, 12, seed + 1)
    t = b * 0.6 + n2 * 0.4
    col = np.where((t > 0.66)[..., None], np.array(hot), np.where((t > 0.36)[..., None], np.array(mid), np.array(deep)))
    if crust_amt > 0:
        F1, F2 = _voronoi2(x, y, 10, seed + 3)
        cn = _noise2(x, y, 6, seed + 4)
        plate = (cn < crust_amt * 1.4) & (F2 - F1 > 0.07)
        col = np.where(plate[..., None], np.array(CRUST) * (0.9 + 0.4 * n2)[..., None], col)
        rim = (cn < crust_amt * 1.4) & (F2 - F1 <= 0.07)
        col = np.where(rim[..., None], np.array(deep), col)
    a = None
    if alpha_edge:
        a = np.clip(np.sin(np.clip(y, 0, 1) * math.pi) * 3.0, 0, 1)
    return out_img(name, col, a)


def tex_crack(name, seed=3, T=256, core=LAVA_HOT, edge=LAVA_DEEP, char=(0.12, 0.08, 0.07)):
    """yer yarigi seridi: v = 0..1 enine. ortada parlak lav, yanlarda kizil, kenarda kararmis toprak (opak)"""
    import numpy as np
    x, y = grid(T)
    d = np.abs(y - 0.5) * 2 + 0.25 * (_noise2(x, y, 16, seed) - 0.5)
    col = np.where((d < 0.28)[..., None], np.array(core), np.where((d < 0.55)[..., None], np.array(edge), np.array(char)))
    col = np.where(((d >= 0.55) & (_noise2(x, y, 40, seed + 1) > 0.7))[..., None], np.array(char) * 1.8, col)
    return out_img(name, col)


def tex_rock(name, base=(0.22, 0.17, 0.15), dark=(0.12, 0.09, 0.08), ember=(0.95, 0.4, 0.06), ember_amt=0.06, seed=4, T=256):
    """koyu bazalt / sogumus kaya: 2 ton + ince kizil catlak"""
    import numpy as np
    x, y = grid(T)
    n = _noise2(x, y, 8, seed) * 0.6 + _noise2(x, y, 24, seed + 1) * 0.4
    col = np.where((n > 0.5)[..., None], np.array(base), np.array(dark))
    F1, F2 = _voronoi2(x, y, 5, seed + 2)
    cr = (F2 - F1) < ember_amt
    col = np.where(cr[..., None], np.array(ember), col)
    return out_img(name, col)


def tex_streak(name, tint=LAVA_MID, hot=LAVA_HOT, seed=5, T=256, lines=3):
    """sicak iz seridi (u = boy, v = en): ortasi parlak, kenari saydam; uca dogru sonen"""
    import numpy as np
    x, y = grid(T)
    w = _noise2(x, y, 4, seed)
    d = np.abs(y - 0.5) * 2
    core = np.clip(1 - d / 0.45, 0, 1)
    br = np.abs(np.sin((y * lines + w) * math.pi))
    col = np.array(tint) * (1 - core[..., None]) + np.array(hot) * core[..., None]
    a = np.clip((1 - d) * 1.6, 0, 1) * (0.6 + 0.4 * br) * np.clip(x * 4, 0, 1)
    return out_img(name, col, a)


def tex_chakra(name, dark=(0.06, 0.02, 0.09), hi=(0.42, 0.16, 0.62), seed=5, T=256):
    """bijudama cekirdegi: mor-siyah, kivrilan koyu mor girdap"""
    import numpy as np
    x, y = grid(T)
    w = _noise2(x, y, 4, seed) * 2 + _noise2(x, y, 9, seed + 1)
    s_ = np.abs(np.sin((x * 5 + y * 3 + w) * math.pi))
    sw = np.clip(1 - s_ / 0.2, 0, 1)
    col = np.array(dark) * (1 - sw[..., None]) + np.array(hi) * sw[..., None] * 0.7
    return out_img(name, col)


def tex_orb(name, base, hi, T=128):
    import numpy as np
    x, y = grid(T)
    col = np.ones((T, T, 3)) * np.array(base)
    col = np.where((y < 0.3)[..., None], np.array(base) * 0.6, col)
    spot = ((x - 0.6) ** 2 * 4 + (y - 0.75) ** 2 * 9) < 0.05
    col = np.where(spot[..., None], np.array(hi), col)
    return out_img(name, col)


def tex_band(name, c_a, c_b, seed=1, T=256, alpha=None, sc=5):
    import numpy as np
    x, y = grid(T)
    n = _noise2(x, y, sc, seed) * 0.65 + _noise2(x, y, sc * 3, seed + 1) * 0.35
    col = np.where((n > 0.5)[..., None], np.array(c_a), np.array(c_b))
    a = None
    if alpha is not None:
        a = np.where(n > 0.5, alpha[1], alpha[0])
    return out_img(name, col, a)


def tex_wisp(name, tint, seed=3, T=256, lines=4):
    import numpy as np
    x, y = grid(T)
    w = _noise2(x, y, 4, seed)
    s_ = np.abs(np.sin((y * lines + w * 0.8) * math.pi))
    core = np.clip(1 - s_ / 0.35, 0, 1) ** 1.5
    fade = np.sin(np.clip(x, 0, 1) * math.pi) ** 0.7 * np.sin(np.clip(y, 0, 1) * math.pi) ** 0.5
    a = core * fade * (0.55 + 0.45 * _noise2(x, y, 8, seed + 1))
    col = np.array(tint)[None, None, :] * (0.85 + 0.15 * core[..., None])
    return out_img(name, col, a * 1.2)


def mat(name, tex, emit=0.0, alpha=False, rough=0.9):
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


RIM = (1.0, 0.42, 0.12)


def mat_rim(name, tex, rim=RIM, emit=1.0, rim_strength=3.0):
    """bijudama topu: kendi dokusu + fresnel kenar isigi (turuncu-lav). glTF tasimaz: oyunda rim_color (json) ile uygulanir."""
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
            uv.append((0.5 + math.atan2(d.y, d.x) / (2 * math.pi), 0.5 + math.asin(max(-1, min(1, d.z))) / math.pi))
        # dikis: ucgen u araligi > 0.5 ise duzelt
        us = [u for u, _ in uv]
        if max(us) - min(us) > 0.5:
            uv = [((u + 1.0) if u < 0.5 else u, v_) for u, v_ in uv]
        uvs.append(uv)
    bm.free()
    return vs, fs, uvs


def t_grid(nu, nv):
    vs = [V(0, 0, 0)] * ((nu + 1) * (nv + 1))
    fs = []; uvs = []
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            fs.append((a, a + 1, a + nu + 2, a + nu + 1))
            uvs.append([(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)])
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


def t_tube(nr, ns):
    """tup izgarasi: (ns+1) halka x (nr+1) kose (u dikisi icin tekrar), fn konumlari verir"""
    vs = [V(0, 0, 0)] * ((ns + 1) * (nr + 1))
    fs = []; uvs = []
    for j in range(ns):
        for i in range(nr):
            a = j * (nr + 1) + i
            fs.append((a, a + 1, a + nr + 2, a + nr + 1))
            uvs.append([(i / nr, j / ns), ((i + 1) / nr, j / ns), ((i + 1) / nr, (j + 1) / ns), (i / nr, (j + 1) / ns)])
    return vs, fs, uvs


def tube_pts(path, radii, nr, wob=None):
    """yol + yaricap -> t_tube sirasinda koseler"""
    out = []
    n = len(path)
    for j in range(n):
        a = path[max(0, j - 1)]; b = path[min(n - 1, j + 1)]
        T = (b - a)
        if T.length < 1e-6:
            T = V(0, 0, 1)
        T.normalize()
        ref = V(0, 0, 1) if abs(T.z) < 0.9 else V(1, 0, 0)
        N1 = (ref - T * ref.dot(T)).normalized(); B1 = T.cross(N1)
        for i in range(nr + 1):
            ang = 2 * math.pi * i / nr
            r = radii[j] * (wob(j, i) if wob else 1.0)
            out.append(path[j] + (N1 * math.cos(ang) + B1 * math.sin(ang)) * r)
    return out


def t_disk(nr, nring):
    """kutupsal disk: merkez + nring halka (UV duz izdusum)"""
    vs = [V(0, 0, 0)] * (1 + nr * nring)
    fs = []; uvs = []
    for i in range(nr):
        a0 = 2 * math.pi * i / nr; a1 = 2 * math.pi * (i + 1) / nr
        fs.append((0, 1 + i, 1 + (i + 1) % nr))
        uvs.append([(0.5, 0.5), (0.5 + 0.5 / nring * math.cos(a0), 0.5 + 0.5 / nring * math.sin(a0)), (0.5 + 0.5 / nring * math.cos(a1), 0.5 + 0.5 / nring * math.sin(a1))])
    for k in range(nring - 1):
        for i in range(nr):
            a = 1 + k * nr + i; b = 1 + k * nr + (i + 1) % nr
            c = 1 + (k + 1) * nr + (i + 1) % nr; d = 1 + (k + 1) * nr + i
            fs.append((a, d, c, b))
            a0 = 2 * math.pi * i / nr; a1 = 2 * math.pi * (i + 1) / nr
            r0 = (k + 1) / nring * 0.5; r1 = (k + 2) / nring * 0.5
            uvs.append([(0.5 + r0 * math.cos(a0), 0.5 + r0 * math.sin(a0)), (0.5 + r1 * math.cos(a0), 0.5 + r1 * math.sin(a0)),
                        (0.5 + r1 * math.cos(a1), 0.5 + r1 * math.sin(a1)), (0.5 + r0 * math.cos(a1), 0.5 + r0 * math.sin(a1))])
    return vs, fs, uvs


def disk_pts(c, nr, nring, rfun, zfun):
    out = [c + V(0, 0, zfun(0, 0))]
    for k in range(nring):
        u = (k + 1) / nring
        for i in range(nr):
            a = 2 * math.pi * i / nr
            r = rfun(u, a)
            out.append(c + V(math.cos(a) * r, math.sin(a) * r, zfun(u, a)))
    return out


def xf(vs, loc, rot=None, scale=1.0):
    m = rot.to_matrix() if rot is not None else None
    out = []
    for v in vs:
        w = v * scale if isinstance(scale, (int, float)) else V(v.x * scale[0], v.y * scale[1], v.z * scale[2])
        out.append(loc + (m @ w if m is not None else w))
    return out


def ribbon_pts(path, widths, up=None, cross=False):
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
        out[i] = path[i] - s * widths[i]
        out[i + n] = path[i] + s * widths[i]
    return out


def ribbon_topo(n):
    fs = []; uvs = []
    for i in range(n - 1):
        fs.append((i, i + 1, n + i + 1, n + i))
        uvs.append([(i / (n - 1), 0), ((i + 1) / (n - 1), 0), ((i + 1) / (n - 1), 1), (i / (n - 1), 1)])
    return [V(0, 0, 0)] * (2 * n), fs, uvs


HIDE = 0.001


def hidden(tm, p=None):
    return xf(tm[0], p if p is not None else V(0, 0, -2), scale=HIDE)


def align_q(d):
    if d.length < 1e-6:
        return Quaternion()
    return V(0, 0, 1).rotation_difference(d.normalized())


def blob_flight(tm, p0, v0, t0, sz, f, stretch=0.03, land_life=40, splat=(1.7, 0.28), shrink_end=None, floor=0.0):
    """yapiskan lav damlasi: yay cizerek ucar (hiz yonunde uzar), yere degince yassi yapisir ve yavasca soner"""
    t = (f - t0) / FPS
    if t < 0:
        return hidden(tm, p0)
    vz = v0.z
    # yere inis zamani
    disc = vz * vz + 2 * GR * (p0.z - floor)
    t_land = (vz + math.sqrt(max(disc, 0))) / GR
    if t < t_land:
        p = p0 + v0 * t + V(0, 0, -0.5 * GR * t * t)
        vel = v0 + V(0, 0, -GR * t)
        k = 1 + stretch * vel.length
        return xf(tm[0], p, align_q(vel), (sz / math.sqrt(k), sz / math.sqrt(k), sz * k))
    p = p0 + v0 * t_land + V(0, 0, -0.5 * GR * t_land * t_land)
    p.z = floor
    age = (t - t_land) * FPS
    spread = 1 - (1 - min(1.0, age / 6)) ** 2
    fade = 1.0 if shrink_end is None else (1 - ss(win(f, shrink_end - 12, shrink_end)))
    life = 1 - ss(win(age, land_life * 0.7, land_life)) if land_life else 1.0
    s = sz * fade * life + HIDE
    return xf(tm[0], p + V(0, 0, sz * splat[1] * 0.4), None, (s * (1 + (splat[0] - 1) * spread), s * (1 + (splat[0] - 1) * spread), s * (1 - (1 - splat[1]) * spread)))


# ====================================================================== sekil anahtari dizisi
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
        self.items.append((tmpl, fn, self.mat_index(m)))

    def times(self):
        ts = list(range(0, self.n + 1, self.step))
        if ts[-1] != self.n:
            ts.append(self.n)
        return ts

    def build(self, col, loop=False):
        ts = self.times()
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
        for (vs, fs, uvs), fn, mi in self.items:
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


FX = {}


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


def splash_crown(sq, rnd, m, c, n, r0, r1, f0, dur, hmax, seed, sz=(0.8, 1.6), cone_up=0.9):
    """carpma aninda yukari-disa sicrayan lav damlalari (yapisir)"""
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi); el = rnd.uniform(0.35, cone_up)
        sp = rnd.uniform(r0, r1)
        v0 = V(math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)) * sp
        s_ = rnd.uniform(*sz)
        tm = t_ico(1, 1, seed=seed + i, jit=0.25)
        t0 = f0 + rnd.uniform(0, 2)
        sq.add(tm, lambda f, tm=tm, v0=v0, s_=s_, t0=t0: blob_flight(tm, c + V(0, 0, 0.5), v0, t0, s_, f, land_life=dur), m)


# ====================================================================== BIJUDAMA (Son's_Tailed_Beast_Ball)
@fx("bijudama_charge", skill="bijudama", anchor="mouth", start="bijudama aksiyonu kare 0", loop=False,
    notes="kirmizi + mavi chakra topcuklari agiz onunde girdapla toplanir (0-64), mor-siyah top r 9 m'ye buyur (8-60), sikisir (64-72, r 3.6), yutulur (72-80). "
          "Agiz kenarinda sicak hava yerine koyu kizil enerji seritleri (Yonbi lav chakrasi)")
def fx_bijudama_charge(col):
    n = 96
    sq = Seq("son_goku_bijudama_charge", n)
    rnd = random.Random(41)
    m_r = mat("M_sgbc_red", tex_orb("sgbc_red", (0.66, 0.05, 0.06), (1.0, 0.6, 0.45)), emit=1.4)
    m_b = mat("M_sgbc_blue", tex_orb("sgbc_blue", (0.18, 0.40, 0.95), (0.8, 0.92, 1.0)), emit=1.5)
    m_c = mat_rim("M_sgbc_core", tex_chakra("sgbc_core", seed=17))
    m_w = mat("M_sgbc_wisp", tex_wisp("sgbc_wisp", (0.85, 0.30, 0.18), seed=19), emit=1.6, alpha=True)
    # Son's_Tailed_Beast_Ball: topun cevresinde kucuk kirmizi + mavi chakra kureleri (az sayida, seyrek)
    for i in range(46):
        r0 = rnd.uniform(14, 30); d = rnd_dir(rnd, 2.4, V(0, 1, 0.3).normalized())
        t0 = rnd.uniform(2, 50); dur = rnd.uniform(14, 22)
        spin = rnd.uniform(1.2, 2.6) * rnd.choice((-1, 1))
        sz = rnd.uniform(0.9, 1.8)
        tm = t_ico(1.0, 2, seed=i, jit=0.03)
        ax = d.cross(V(0, 0, 1)).normalized() if abs(d.z) < 0.95 else V(1, 0, 0)

        def fn(f, d=d, r0=r0, t0=t0, dur=dur, spin=spin, sz=sz, tm=tm, ax=ax):
            k = win(f, t0, t0 + dur)
            if f < t0 - 6 or k >= 1:
                return hidden(tm, V(0, 6, 4))
            ap = win(f, t0 - 6, t0)
            r = r0 * (1 - k ** 1.5)
            p = Quaternion(ax, spin * k * math.pi) @ (d * r) + V(0, 4.0 + 3.0 * k, 3.0)
            return xf(tm[0], p, scale=sz * ap * (1 - 0.5 * k))
        sq.add(tm, fn, m_r if i % 2 else m_b)
    tm = t_sphere(1.0, 32, 16)

    def core(f):
        g = ss(win(f, 8, 60)) * 9.0 * (1 - 0.6 * ss(win(f, 64, 72))) * (1 - ss(win(f, 72, 80))) + HIDE
        out = []
        for v in tm[0]:
            w = 1 + 0.06 * math.sin(v.x * 3 + f * 0.5) * math.sin(v.z * 4 + f * 0.35) + 0.05 * math.sin(v.y * 5 - f * 0.6)
            out.append(Quaternion(V(0.2, 0.3, 1).normalized(), f * 0.1) @ (v * g * w) + V(0, 4.0 + 6.0 * min(g, 9) / 9.0, 3.0) * (1 - ss(win(f, 72, 80))))
        return out
    sq.add(tm, core, m_c)
    for i in range(16):
        a0 = rnd.uniform(0, 6.28); el = rnd.uniform(-0.5, 0.9); r0 = rnd.uniform(14, 24); t0 = rnd.uniform(6, 46)
        tmr = ribbon_topo(12)

        def fn(f, a0=a0, el=el, r0=r0, t0=t0):
            k = win(f, t0, t0 + 18)
            path = []; ws = []
            for j in range(12):
                u = j / 11
                kk = max(0.0, k - 0.35 * u)
                r = r0 * (1 - kk) + 0.3
                a = a0 + 2.6 * kk
                path.append(V(math.cos(a) * math.cos(el) * r, 7.0 + math.sin(a) * math.cos(el) * r * 0.6, 3.0 + math.sin(el) * r))
                ws.append(0.5 * math.sin(math.pi * u) * math.sin(math.pi * k) + 0.001)
            return ribbon_pts(path, ws)
        sq.add(tmr, fn, m_w)
    return sq.build(col)


@fx("bijudama_shot", skill="bijudama", anchor="mouth -> hedef", start="bijudama aksiyonu kare 95", loop=True,
    notes="ucan top dongusu: r 9 m mor-siyah cekirdek, yorungede kirmizi / mavi topcuklar, arkada kizil-mor iz. Oneri hiz 120 m/s, carpma yaricapi 50 m")
def fx_bijudama_shot(col):
    n = 20
    sq = Seq("son_goku_bijudama_shot", n, step=2)
    rnd = random.Random(43)
    m_c = mat_rim("M_sgbs_core", tex_chakra("sgbs_core", seed=23), emit=1.2)
    m_r = mat("M_sgbs_red", tex_orb("sgbs_red", (0.66, 0.05, 0.06), (1.0, 0.6, 0.45)), emit=1.4)
    m_b = mat("M_sgbs_blue", tex_orb("sgbs_blue", (0.18, 0.40, 0.95), (0.8, 0.92, 1.0)), emit=1.5)
    m_w = mat("M_sgbs_trail", tex_wisp("sgbs_trail", (0.70, 0.18, 0.35), seed=29, lines=5), emit=1.6, alpha=True)
    tm = t_sphere(1.0, 32, 16)

    def core(f):
        ph = 2 * math.pi * f / n
        return [Quaternion(V(0, 1, 0), ph) @ (v * 9.0 * (1 + 0.05 * math.sin(v.x * 3 + ph) * math.sin(v.z * 4 + 2 * ph))) for v in tm[0]]
    sq.add(tm, core, m_c)
    for i in range(12):
        tmi = t_ico(1, 2, seed=60 + i, jit=0.03)
        ax = rnd_dir(rnd, 3.2); r = rnd.uniform(10.5, 13.0); ph0 = rnd.uniform(0, 6.28); sz = rnd.uniform(0.8, 1.5)
        b1 = ax.cross(V(0, 0, 1)).normalized() if abs(ax.z) < 0.9 else V(1, 0, 0); b2 = ax.cross(b1)
        sq.add(tmi, lambda f, b1=b1, b2=b2, r=r, ph0=ph0, sz=sz, tmi=tmi: xf(tmi[0], (b1 * math.cos(ph0 + 2 * math.pi * f / n) + b2 * math.sin(ph0 + 2 * math.pi * f / n)) * r, scale=sz),
               m_r if i % 2 else m_b)
    for i in range(6):
        a0 = 2 * math.pi * i / 6; tmr = ribbon_topo(10)

        def fn(f, a0=a0):
            path = []; ws = []
            for j in range(10):
                u = j / 9
                a = a0 + 2 * math.pi * f / n - u * 1.4
                r = 7.5 * (1 - 0.6 * u)
                path.append(V(math.cos(a) * r, -u * 36 - 3, math.sin(a) * r))
                ws.append(2.4 * (1 - u) + 0.05)
            return ribbon_pts(path, ws, up=V(0, 1, 0), cross=True)
        sq.add(tmr, fn, m_w)
    return sq.build(col, loop=True)


@fx("bijudama_blast", skill="bijudama", anchor="carpma noktasi (yer)", start="top hedefe carptiginda", loop=False,
    notes="0-3 sicak turuncu parlama yildizi; 2-24 kubbe (ic sari-turuncu lav isigi yumrulari, orta kizil-magenta, dis koyu mor yari saydam; R 50 m), "
          "24-46 kaynar, 46-70 soner; yerde 120 m'ye acilan turuncu sok halkasi; 6-80 erimis kaya puskurmesi (yay cizen parlak lav damlalari, "
          "yere yapisir); 120 koyu bazalt parcasi; 30'dan sonra kenari kizgin catlakli krater + lav birikintileri. BEYAZ / GRI TOZ YOK. Hasar yaricapi oneri 48 m")
def fx_bijudama_blast(col):
    n = 90
    sq = Seq("son_goku_bijudama_blast", n)
    rnd = random.Random(51)
    m_core = mat("M_sgbb_core", tex_band("sgbb_core", (1.0, 0.86, 0.42), (1.0, 0.66, 0.22), seed=31), emit=2.4)
    m_mid = mat("M_sgbb_mid", tex_band("sgbb_mid", (0.95, 0.32, 0.30), (0.70, 0.16, 0.38), seed=32, alpha=(0.35, 0.65)), emit=1.6, alpha=True)
    m_out = mat("M_sgbb_out", tex_band("sgbb_out", (0.34, 0.10, 0.40), (0.20, 0.05, 0.26), seed=33, alpha=(0.15, 0.5)), emit=0.9, alpha=True)
    m_fl = mat("M_sgbb_flash", tex_streak("sgbb_flash", tint=(1.0, 0.7, 0.3), hot=(1.0, 0.95, 0.75), seed=34, lines=1), emit=3.0, alpha=True)
    m_sh = mat("M_sgbb_shock", tex_streak("sgbb_shock", tint=(1.0, 0.45, 0.12), hot=(1.0, 0.8, 0.4), seed=35, lines=3), emit=1.8, alpha=True)
    m_lv = mat("M_sgbb_lava", tex_molten("sgbb_lava", crust_amt=0.2, seed=36), emit=1.8)
    m_rk = mat("M_sgbb_rock", tex_rock("sgbb_rock", seed=37, ember_amt=0.05))
    m_cr = mat("M_sgbb_crater", tex_crack("sgbb_crater", seed=38, core=(1.0, 0.55, 0.1), edge=(0.55, 0.12, 0.04), char=(0.10, 0.07, 0.06)), emit=0.9)
    R = 50.0
    grow = lambda f: 1 - (1 - win(f, 2, 24)) ** 2.4
    fade = lambda f: 1 - ss(win(f, 46, 72))
    for k in range(4):
        tmr = ribbon_topo(9)
        a = k * math.pi / 2

        def fn(f, a=a, k=k):
            e = (1 - win(f, 0, 4)) if f <= 4 else 0.0
            Ln = (64 if k % 2 == 0 else 40) * (0.6 + 0.4 * win(f, 0, 2))
            d = V(math.cos(a), 0, math.sin(a))
            path = [V(0, 0, 14) + d * (Ln * (j / 8 - 0.5) * 2) for j in range(9)]
            return ribbon_pts(path, [3.2 * e * (1 - abs(j / 4 - 1)) ** 2.5 + 0.001 for j in range(9)], up=V(0, 1, 0))
        sq.add(tmr, fn, m_fl)
    tiers = ((18, 0.42, (15, 21), m_core, 0.0), (18, 0.82, (9, 13), m_mid, 0.05), (26, 1.0, (7, 11), m_out, 0.12))
    for ti, (cnt, rf, rr_, m, lag) in enumerate(tiers):
        for i in range(cnt):
            d = rnd_dir(rnd, 1.5, V(0, 0, 1)); d.z = abs(d.z) * 0.85 + 0.1; d.normalize()
            rr = rnd.uniform(*rr_); ph = rnd.uniform(0, 6.28)
            tm = t_ico(1, 2, seed=100 + ti * 50 + i, jit=0.06)

            def fn(f, d=d, rr=rr, ph=ph, tm=tm, rf=rf, lag=lag, ti=ti):
                g = grow(f - lag * 20)
                fd = fade(f - ti * 4) if ti else (1 - ss(win(f, 34, 56)))
                s_ = rr * (0.12 + 0.88 * g) * (1 + 0.08 * math.sin(f * 0.35 + ph)) * fd + HIDE
                c = d * (R * rf * g * (0.85 + 0.15 * fd)) + V(0, 0, -6 * (1 - fd))
                return xf(tm[0], c, Quaternion(V(0, 0, 1), f * 0.01 + ph), s_)
            sq.add(tm, fn, m)
    tg = t_grid(48, 1)

    def ring(f, z0=0.6, r0=12, r1=120, f0=3, f1=30, w0=10.0):
        k = 1 - (1 - win(f, f0, f1)) ** 2
        e = (1 - ss(win(f, f1 - 8, f1 + 4))) * (1 if f >= f0 else 0)
        rr = r0 + (r1 - r0) * k; w = w0 * e + 0.001
        out = []
        for j in range(2):
            for i in range(49):
                a = 2 * math.pi * i / 48
                q = rr + (j - 0.5) * w
                out.append(V(math.cos(a) * q, math.sin(a) * q, z0))
        return out
    sq.add(tg, ring, m_sh)
    # erimis kaya puskurmesi: parlak lav damlalari yay cizer, yere yapisir
    for i in range(80):
        a = rnd.uniform(0, 2 * math.pi); el = rnd.uniform(0.6, 1.35); sp = rnd.uniform(24, 46)
        v0 = V(math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)) * sp
        s_ = rnd.uniform(1.4, 3.2); t0 = rnd.uniform(6, 18)
        tm = t_ico(1, 1, seed=300 + i, jit=0.25)
        sq.add(tm, lambda f, tm=tm, v0=v0, s_=s_, t0=t0: blob_flight(tm, V(0, 0, 8), v0, t0, s_, f, land_life=0, shrink_end=90), m_lv)
    for i in range(120):
        d = rnd_dir(rnd, 1.2, V(0, 0, 1)); sp = rnd.uniform(25, 70); sz = rnd.uniform(0.6, 2.6)
        tm = t_ico(1, 0, seed=500 + i, jit=0.35, stretch=(1, rnd.uniform(0.6, 1.3), rnd.uniform(0.5, 0.9)))
        ax = rnd_dir(rnd, 3.2); spin = rnd.uniform(4, 12); t0 = rnd.uniform(4, 10)

        def fn(f, d=d, sp=sp, sz=sz, tm=tm, ax=ax, spin=spin, t0=t0):
            t = max(0.0, (f - t0) / FPS)
            p = d * sp * t + V(0, 0, -0.5 * GR * t * t) + V(0, 0, 2)
            if p.z < sz * 0.5:
                p.z = sz * 0.5
            vis = 1.0 if f >= t0 else HIDE
            return xf(tm[0], p, Quaternion(ax, spin * t), sz * vis * (1 - ss(win(f, 76, 90))) + HIDE)
        sq.add(tm, fn, m_rk)
    td = t_disk(40, 8)
    rnd2 = [random.Random(77).uniform(0, 6.28) for _ in range(3)]

    def crater(f):
        k = ss(win(f, 28, 48))
        return disk_pts(V(0, 0, 0), 40, 8, lambda u, a: 40 * u * (0.3 + 0.7 * k) * (1 + 0.05 * math.sin(a * 7 + rnd2[0])) + 0.01,
                        lambda u, a: (0.15 + 1.8 * math.exp(-((u - 0.9) / 0.08) ** 2) * k) if k > 0.01 else -0.5)
    sq.add(td, crater, m_cr)
    return sq.build(col)


# ====================================================================== KAKOGAN (Lava_Release_Fiery_Rock_Bullet)
@fx("kakogan_bullet", skill="kakogan", anchor="mouth -> hedef", start="sk_kakogan kareler 14, 21, 28 (her biri bir mermi) / cast kare 11", loop=True,
    notes="dev lav kaya mermisi: r 4.5 m koyu kabuk hucreli top, hucre dikislerinde sari-turuncu lav; arkasinda yapiskan lav damlalari + kizil iz. Oneri hiz 80 m/s")
def fx_kakogan_bullet(col):
    n = 16
    sq = Seq("son_goku_kakogan_bullet", n, step=1)
    rnd = random.Random(61)
    m_r = mat("M_sgkb_rock", tex_crust_rock("sgkb_rock", cells=7, seam=0.09, seed=61), emit=1.5)
    m_d = mat("M_sgkb_drop", tex_molten("sgkb_drop", crust_amt=0.12, seed=62), emit=1.8)
    m_t = mat("M_sgkb_trail", tex_streak("sgkb_trail", tint=(0.95, 0.30, 0.06), seed=63), emit=1.8, alpha=True)
    tm = t_sphere(1, 28, 14)
    rj = [random.Random(k).uniform(-0.08, 0.08) for k in range(len(tm[0]))]

    def ball(f):
        ph = 2 * math.pi * f / n
        q = Quaternion(V(1, 0.2, 0).normalized(), ph)
        return [q @ (v * 4.5 * (1 + rj[i] + 0.04 * math.sin(ph * 2 + v.z * 3))) for i, v in enumerate(tm[0])]
    sq.add(tm, ball, m_r)
    for i in range(14):
        tmd = t_ico(1, 1, seed=70 + i, jit=0.2)
        off = V(rnd.uniform(-2.5, 2.5), 0, rnd.uniform(-2.5, 2.5)); ph0 = rnd.uniform(0, 1); sz = rnd.uniform(0.5, 1.1)

        def fn(f, tmd=tmd, off=off, ph0=ph0, sz=sz):
            k = ((f / n) + ph0) % 1.0
            p = V(off.x * (1 + k), -4.0 - 22 * k, off.z * (1 + k) - 5 * k * k)
            return xf(tmd[0], p, align_q(V(0, -1, -0.3)), (sz * (1 - k), sz * (1 - k), sz * (1.8 - k)))
        sq.add(tmd, fn, m_d)
    for i in range(2):
        tmr = ribbon_topo(10)

        def fn(f, i=i):
            ph = 2 * math.pi * f / n
            path = [V(0.6 * math.sin(ph + j * 0.6), -2.0 - 3.4 * j, -0.25 * j * j * 0.2) for j in range(10)]
            return ribbon_pts(path, [3.4 * (1 - j / 10) + 0.05 for j in range(10)], up=V(0, 1, 0), cross=(i == 1))
        sq.add(tmr, fn, m_t)
    return sq.build(col, loop=True)


@fx("kakogan_muzzle", skill="kakogan", anchor="mouth", start="her atista (sk_kakogan 14 / 21 / 28)", loop=False,
    notes="agizdan cikista yapiskan lav sicrantisi: koni icinde one sacilan damlalar, cene altina sarkan lav ipleri")
def fx_kakogan_muzzle(col):
    n = 18
    sq = Seq("son_goku_kakogan_muzzle", n, step=1)
    rnd = random.Random(65)
    m_d = mat("M_sgkm_drop", tex_molten("sgkm_drop", crust_amt=0.08, seed=66, streak=5), emit=2.0)
    for i in range(22):
        d = rnd_dir(rnd, 0.55, V(0, 1, -0.15).normalized()); sp = rnd.uniform(18, 40); s_ = rnd.uniform(0.35, 0.9)
        tm = t_ico(1, 1, seed=80 + i, jit=0.2)

        def fn(f, tm=tm, d=d, sp=sp, s_=s_):
            t = f / FPS
            p = d * sp * t + V(0, 0, -0.5 * GR * t * t)
            k = 1 - ss(win(f, 8, 18))
            return xf(tm[0], p, align_q(d * sp + V(0, 0, -GR * t)), (s_ * k + HIDE, s_ * k + HIDE, s_ * k * 2.4 + HIDE))
        sq.add(tm, fn, m_d)
    for i in range(4):
        tmr = t_tube(6, 6)
        x0 = rnd.uniform(-2.5, 2.5)

        def fn(f, x0=x0, i=i):
            L = 2 + 7 * ss(win(f, 0, 12))
            th = 0.35 * (1 - ss(win(f, 10, 18))) + HIDE
            path = [V(x0, 0.5, -L * j / 6) for j in range(7)]
            return tube_pts(path, [th * (1 - j / 7) + 0.02 for j in range(7)], 6)
        sq.add(tmr, fn, m_d)
    return sq.build(col)


@fx("kakogan_impact", skill="kakogan", anchor="carpma noktasi (yer)", start="mermi carptiginda", loop=False,
    notes="kaya mermisi carpar: kabuk parcalara ayrilir (12 koyu kizgin kaya), lav tacı sicrar ve yere yapisir; sonra kakogan_pool kalir")
def fx_kakogan_impact(col):
    n = 30
    sq = Seq("son_goku_kakogan_impact", n, step=1)
    rnd = random.Random(67)
    m_d = mat("M_sgki_drop", tex_molten("sgki_drop", crust_amt=0.15, seed=68), emit=1.8)
    m_r = mat("M_sgki_shard", tex_crust_rock("sgki_shard", cells=4, seam=0.12, seed=69), emit=1.0)
    splash_crown(sq, rnd, m_d, V(0, 0, 0), 26, 14, 28, 0, 40, 20, 90, sz=(0.8, 1.8))
    for i in range(12):
        d = rnd_dir(rnd, 1.1, V(0, 0, 1)); sp = rnd.uniform(14, 30); sz = rnd.uniform(1.0, 2.2)
        tm = t_ico(1, 0, seed=110 + i, jit=0.3, stretch=(1, 0.8, 0.5)); ax = rnd_dir(rnd, 3.2)

        def fn(f, d=d, sp=sp, sz=sz, tm=tm, ax=ax):
            t = f / FPS
            p = d * sp * t + V(0, 0, 2 - 0.5 * GR * t * t)
            p.z = max(p.z, sz * 0.4)
            return xf(tm[0], p, Quaternion(ax, 8 * t), sz)
        sq.add(tm, fn, m_r)
    return sq.build(col)


@fx("kakogan_pool", skill="kakogan", anchor="carpma noktasi (yer)", start="kakogan_impact kare 6'dan itibaren (oyun suresi boyunca dongu)", loop=True,
    notes="kalan lav golu r 9 m: kabarciklanan parlak yuzey + suruklenen koyu kabuk plakalari + patlayan kabarciklar. Hasar alani r 8 m. Sonu: oyun olcekle 0'a indirir")
def fx_kakogan_pool(col):
    n = 60
    sq = Seq("son_goku_kakogan_pool", n, step=2)
    rnd = random.Random(71)
    m_l = mat("M_sgkp_lava", tex_molten("sgkp_lava", crust_amt=0.05, seed=72, streak=3), emit=1.7)
    m_c = mat("M_sgkp_crust", tex_rock("sgkp_crust", base=(0.20, 0.11, 0.08), dark=(0.11, 0.06, 0.05), ember=(1.0, 0.5, 0.08), ember_amt=0.12, seed=73), emit=0.6)
    m_rim = mat("M_sgkp_rim", tex_rock("sgkp_rim", base=(0.16, 0.12, 0.11), dark=(0.09, 0.07, 0.06), ember_amt=0.03, seed=74))
    td = t_disk(36, 6)
    ph = [rnd.uniform(0, 6.28) for _ in range(5)]

    def pool(f):
        w = 2 * math.pi * f / n
        return disk_pts(V(0, 0, 0), 36, 6, lambda u, a: 9.0 * u * (1 + 0.08 * math.sin(a * 5 + ph[0]) + 0.05 * math.sin(a * 9 + ph[1])),
                        lambda u, a: 0.45 * (1 - u ** 3) + 0.12 * math.sin(a * 3 + w + u * 6) * (1 - u))
    sq.add(td, pool, m_l)
    tdr = t_tube(36, 2)

    def rim(f):
        path_r = []
        out = []
        for j, (rr, zz) in enumerate(((8.6, 0.2), (9.6, 0.9), (10.6, 0.1))):
            for i in range(37):
                a = 2 * math.pi * i / 36
                r = rr * (1 + 0.08 * math.sin(a * 5 + ph[0]) + 0.05 * math.sin(a * 9 + ph[1]))
                out.append(V(math.cos(a) * r, math.sin(a) * r, zz))
        return out
    sq.add(tdr, rim, m_rim)
    for i in range(9):
        tm = t_ico(1, 1, seed=120 + i, jit=0.25, stretch=(1, 0.8, 0.22))
        r0 = rnd.uniform(1.5, 6.5); a0 = rnd.uniform(0, 6.28); sz = rnd.uniform(1.0, 2.2); dr = rnd.choice((-1, 1))
        sq.add(tm, lambda f, tm=tm, r0=r0, a0=a0, sz=sz, dr=dr: xf(tm[0], V(math.cos(a0 + dr * 2 * math.pi * f / n) * r0, math.sin(a0 + dr * 2 * math.pi * f / n) * r0, 0.5),
                                                                 Quaternion(V(0, 0, 1), a0 + dr * 2 * math.pi * f / n), sz), m_c)
    for i in range(7):
        tm = t_sphere(1, 12, 6)
        p0 = V(rnd.uniform(-6, 6), rnd.uniform(-6, 6), 0.3); t0 = rnd.uniform(0, n); dur = rnd.uniform(14, 24); sz = rnd.uniform(0.6, 1.3)

        def fn(f, tm=tm, p0=p0, t0=t0, dur=dur, sz=sz):
            k = ((f - t0) % n) / dur
            if k > 1:
                return hidden(tm, p0)
            s = sz * math.sin(math.pi * min(1, k * 1.1)) ** 0.6
            return xf(tm[0], p0, None, (s, s, s * 0.75))
        sq.add(tm, fn, m_l)
    return sq.build(col, loop=True)


# ====================================================================== FUNKATSU (kaynak yok -> funkatsu_story.md)
@fx("funkatsu_eruption", skill="funkatsu", anchor="hedef alan merkezi (yer); oneri: canavar onunde 45 m", start="sk_funkatsu kare 22", loop=False,
    notes="0-10 yerden isinli catlaklar (8 kol, 30 m), yer kabarir (14 kaya plaka kalkar), 8-40 bes lav fiskirigi art arda patlar (25-40 m), "
          "ustte damlalara ayrilip geri yagar, yere yapisir; tasan kaya parcalari; 50-75 sonen. Firlatma alani r 22 m, en guclu merkez")
def fx_funkatsu(col):
    n = 76
    sq = Seq("son_goku_funkatsu_eruption", n)
    rnd = random.Random(81)
    m_cr = mat("M_sgfk_crack", tex_crack("sgfk_crack", seed=82), emit=1.4)
    m_sl = mat("M_sgfk_slab", tex_rock("sgfk_slab", base=(0.30, 0.22, 0.17), dark=(0.18, 0.13, 0.10), ember_amt=0.04, seed=83), emit=0.4)
    m_j = mat("M_sgfk_jet", tex_molten("sgfk_jet", crust_amt=0.1, seed=84, streak=6), emit=2.0)
    m_d = mat("M_sgfk_drop", tex_molten("sgfk_drop", crust_amt=0.2, seed=85, streak=3), emit=1.7)
    for k in range(8):
        a0 = 2 * math.pi * k / 8 + rnd.uniform(-0.2, 0.2); L = rnd.uniform(22, 32)
        tmr = ribbon_topo(10)
        jag = [rnd.uniform(-1.6, 1.6) for _ in range(10)]

        def fn(f, a0=a0, L=L, jag=jag):
            g = 1 - (1 - win(f, 0, 10)) ** 2
            e = 1 - ss(win(f, 56, 76))
            d = V(math.cos(a0), math.sin(a0), 0); s = V(-d.y, d.x, 0)
            path = [d * (L * g * j / 9) + s * jag[j] * (j / 9) + V(0, 0, 0.2) for j in range(10)]
            return ribbon_pts(path, [(1.6 * (1 - j / 10) + 0.1) * g * e + HIDE for j in range(10)])
        sq.add(tmr, fn, m_cr)
    for i in range(14):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(5, 18); sz = rnd.uniform(2.5, 4.5)
        tm = t_ico(1, 1, seed=130 + i, jit=0.2, stretch=(1, 0.8, 0.3))
        ax = V(-math.sin(a), math.cos(a), 0)

        def fn(f, a=a, r=r, sz=sz, tm=tm, ax=ax):
            k = ss(win(f, 3, 12))
            tilt = 40 * k * (1 - 0.5 * ss(win(f, 40, 70)))
            return xf(tm[0], V(math.cos(a) * r, math.sin(a) * r, 0.6 + 1.6 * k), Quaternion(ax, math.radians(tilt)), sz)
        sq.add(tm, fn, m_sl)
    jets = [(V(0, 0, 0), 8, 40), (V(8, 5, 0), 12, 30), (V(-7, 7, 0), 16, 28), (V(-4, -8, 0), 20, 32), (V(9, -6, 0), 24, 26)]
    for ji, (c, t0, H) in enumerate(jets):
        tmt = t_tube(12, 10)
        rw = [random.Random(ji * 7 + k).uniform(0, 6.28) for k in range(3)]

        def fn(f, c=c, t0=t0, H=H, rw=rw):
            up = ss(win(f, t0, t0 + 8)); dn = ss(win(f, t0 + 16, t0 + 30))
            h = H * up * (1 - dn) + HIDE
            r0 = 3.2 * (1 - 0.6 * dn) * up + HIDE
            path = [c + V(0.8 * math.sin(j * 0.7 + rw[0] + f * 0.3), 0.8 * math.cos(j * 0.6 + rw[1]), h * j / 10) for j in range(11)]
            return tube_pts(path, [r0 * (1.2 - 0.5 * j / 10 + 0.15 * math.sin(j * 1.3 + f * 0.6 + rw[2])) for j in range(11)], 12)
        sq.add(tmt, fn, m_j)
        for k in range(12):
            tm = t_ico(1, 1, seed=200 + ji * 20 + k, jit=0.25)
            a = rnd.uniform(0, 6.28); sp_h = rnd.uniform(4, 12); sz = rnd.uniform(1.0, 2.2)
            v0 = V(math.cos(a) * sp_h, math.sin(a) * sp_h, rnd.uniform(4, 14))
            p0 = c + V(0, 0, H * rnd.uniform(0.6, 1.0)); tt = t0 + 8 + rnd.uniform(0, 8)
            sq.add(tm, lambda f, tm=tm, p0=p0, v0=v0, tt=tt, sz=sz: blob_flight(tm, p0, v0, tt, sz, f, land_life=0, shrink_end=76), m_d)
    for i in range(30):
        d = rnd_dir(rnd, 0.8, V(0, 0, 1)); sp = rnd.uniform(20, 42); sz = rnd.uniform(0.6, 1.8)
        tm = t_ico(1, 0, seed=320 + i, jit=0.35); ax = rnd_dir(rnd, 3.2); t0 = rnd.uniform(8, 26)
        c = jets[i % 5][0]

        def fn(f, d=d, sp=sp, sz=sz, tm=tm, ax=ax, t0=t0, c=c):
            if f < t0:
                return hidden(tm, c)
            t = (f - t0) / FPS
            p = c + d * sp * t + V(0, 0, 1 - 0.5 * GR * t * t)
            p.z = max(p.z, sz * 0.4)
            return xf(tm[0], p, Quaternion(ax, 9 * t), sz * (1 - ss(win(f, 66, 76))) + HIDE)
        sq.add(tm, fn, m_sl)
    return sq.build(col)


# ====================================================================== YOTON NO YOROI (Lava_Release_Chakra_Mode, Shakugaikoken)
@fx("yoton_yoroi_burst", skill="yoton_yoroi", anchor="Son Goku koku (yer)", start="sk_yoton_yoroi kare 12", loop=False,
    notes="zirh olusurken ayaklarin cevresinden lav kabarir: halka seklinde yukari sicrayan damlalar + yerde kizgin halka catlagi. "
          "Govde kaplamasi modelde: SonGoku_lava_armor agi, 'armor_on' 0->1 (kare 12-40)")
def fx_yoroi_burst(col):
    n = 40
    sq = Seq("son_goku_yoton_yoroi_burst", n, step=1)
    rnd = random.Random(91)
    m_d = mat("M_sgyb_drop", tex_molten("sgyb_drop", crust_amt=0.1, seed=92), emit=2.0)
    m_c = mat("M_sgyb_ring", tex_crack("sgyb_ring", seed=93), emit=1.3)
    for i in range(40):
        a = 2 * math.pi * i / 40 + rnd.uniform(-0.05, 0.05)
        r = rnd.uniform(16, 22) if i % 2 else rnd.uniform(8, 13)
        c = V(math.cos(a) * r, math.sin(a) * r - 2, 0)
        v0 = V(math.cos(a) * rnd.uniform(2, 6), math.sin(a) * rnd.uniform(2, 6), rnd.uniform(10, 22))
        s_ = rnd.uniform(0.9, 1.8); t0 = rnd.uniform(0, 14)
        tm = t_ico(1, 1, seed=400 + i, jit=0.25)
        sq.add(tm, lambda f, tm=tm, c=c, v0=v0, s_=s_, t0=t0: blob_flight(tm, c, v0, t0, s_, f, land_life=24), m_d)
    tg = t_grid(60, 1)

    def ring(f):
        k = ss(win(f, 0, 12)); e = 1 - ss(win(f, 26, 40))
        out = []
        for j in range(2):
            for i in range(61):
                a = 2 * math.pi * i / 60
                rr = 22 * (0.4 + 0.6 * k) + (j - 0.5) * 2.2 * e + 0.3 * math.sin(a * 11)
                out.append(V(math.cos(a) * rr, math.sin(a) * rr - 2, 0.15))
        return out
    sq.add(tg, ring, m_c)
    return sq.build(col)


@fx("yoton_yoroi_drip", skill="yoton_yoroi", anchor="Son Goku koku (yer), modelle donmeli", start="zirh suresi boyunca dongu", loop=True,
    notes="zirhtan dusen lav damlalari (omuz, dirsek, yumruk, gobek, kuyruk koku konumlarindan) yere yapisip soner. Dinlenme pozuna gore konumlu")
def fx_yoroi_drip(col):
    n = 40
    sq = Seq("son_goku_yoton_yoroi_drip", n, step=1)
    rnd = random.Random(95)
    m_d = mat("M_sgyd_drop", tex_molten("sgyd_drop", crust_amt=0.15, seed=96), emit=1.9)
    src = []
    for sx in (1, -1):
        src += [V(24 * sx, -2, 34), V(28 * sx, -6, 24), V(25 * sx, 10, 8), V(26 * sx, 4, 16), V(12 * sx, 6, 20), V(10 * sx, -14, 22)]
    src += [V(0, 11, 22), V(0, 18, 34)]
    for i in range(30):
        p0 = src[i % len(src)] + V(rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5), 0)
        t0 = rnd.uniform(0, n); s_ = rnd.uniform(0.5, 1.0)
        tm = t_ico(1, 1, seed=450 + i, jit=0.2)

        def fn(f, tm=tm, p0=p0, t0=t0, s_=s_):
            ff = (f - t0) % n
            hang = win(ff, 0, 8)
            if ff < 8:
                return xf(tm[0], p0 - V(0, 0, 0.8 * hang), None, (s_ * hang + HIDE, s_ * hang + HIDE, s_ * (0.6 + 1.2 * hang) + HIDE))
            return blob_flight(tm, p0 - V(0, 0, 0.8), V(0, 0, 0), 8, s_, ff, land_life=n)
        sq.add(tm, fn, m_d)
    return sq.build(col, loop=True)


# ====================================================================== KAZAN-U (kaynak yok -> kazan_u_story.md)
@fx("kazan_u_launch", skill="kazan_u", anchor="mouth (yukari)", start="sk_kazan_u kare 24", loop=False,
    notes="agizdan goge kalin lav sutunu (90 m), tepede damlalara ve kayalara ayrilir; 30 kare puskurur, 50'de biter")
def fx_kazan_launch(col):
    n = 50
    sq = Seq("son_goku_kazan_u_launch", n, step=1)
    rnd = random.Random(101)
    m_j = mat("M_sgku_jet", tex_molten("sgku_jet", crust_amt=0.12, seed=102, streak=6), emit=2.2)
    m_r = mat("M_sgku_rock", tex_crust_rock("sgku_rock", cells=5, seam=0.11, seed=103), emit=1.2)
    tmt = t_tube(14, 14)

    def jet(f):
        up = ss(win(f, 0, 8)); dn = ss(win(f, 30, 44))
        top = 90 * up; bot = 90 * dn
        r0 = 3.4 * (1 - 0.7 * dn) + HIDE
        path = [V(0.8 * math.sin(j * 0.5 + f * 0.4), 1.5 + 0.08 * j, bot + (top - bot) * j / 14) for j in range(15)]
        return tube_pts(path, [r0 * (0.9 + 0.5 * j / 14 + 0.15 * math.sin(j + f * 0.7)) for j in range(15)], 14)
    sq.add(tmt, jet, m_j)
    for i in range(30):
        tm = t_ico(1, 1, seed=500 + i, jit=0.3)
        a = rnd.uniform(0, 6.28); sp = rnd.uniform(4, 14)
        v0 = V(math.cos(a) * sp, math.sin(a) * sp, rnd.uniform(6, 20)); t0 = rnd.uniform(6, 30); s_ = rnd.uniform(1.2, 2.6)

        def fn(f, tm=tm, v0=v0, t0=t0, s_=s_):
            if f < t0:
                return hidden(tm, V(0, 0, 80))
            t = (f - t0) / FPS
            p = V(0, 1.5, 80 + 10 * min(1, (f - t0) / 6)) + v0 * t + V(0, 0, -0.5 * GR * t * t)
            return xf(tm[0], p, align_q(v0 + V(0, 0, -GR * t)), (s_, s_, s_ * 1.5) if p.z > 30 else (HIDE, HIDE, HIDE))
        sq.add(tm, fn, m_r if i % 3 == 0 else m_j)
    return sq.build(col)


@fx("kazan_u_rain", skill="kazan_u", anchor="hedef alan merkezi (yer)", start="sk_kazan_u kare ~45 (launch'tan 20 kare sonra)", loop=False,
    notes="140 m yukseklikten 36 lav kayasi art arda (kare 0-70) duser: her biri kizgin kabuklu kaya + arkasinda uzun kizil iz, carpinca lav taci sicrar ve "
          "yerde lav birikintisi kalir (kare 150'ye kadar soner). Alan r 60 m. Epik")
def fx_kazan_rain(col):
    n = 150
    sq = Seq("son_goku_kazan_u_rain", n, step=2)
    rnd = random.Random(111)
    m_r = mat("M_sgkr_rock", tex_crust_rock("sgkr_rock", cells=6, seam=0.10, seed=112), emit=1.4)
    m_t = mat("M_sgkr_trail", tex_streak("sgkr_trail", tint=(0.95, 0.28, 0.05), seed=113), emit=2.0, alpha=True)
    m_d = mat("M_sgkr_drop", tex_molten("sgkr_drop", crust_amt=0.18, seed=114), emit=1.8)
    m_p = mat("M_sgkr_pool", tex_molten("sgkr_pool", crust_amt=0.35, seed=115, streak=3), emit=1.4)
    for i in range(36):
        a = rnd.uniform(0, 6.28); r = 60 * math.sqrt(rnd.random())
        land = V(math.cos(a) * r, math.sin(a) * r, 0)
        t_hit = 10 + 60 * i / 35 + rnd.uniform(-3, 3)
        drift = V(rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25), -1).normalized()
        sp = 95.0
        sz = rnd.uniform(2.4, 4.6)
        tm = t_ico(1, 2, seed=600 + i, jit=0.18)
        ax = rnd_dir(rnd, 3.2)

        def rock(f, land=land, t_hit=t_hit, drift=drift, sp=sp, sz=sz, tm=tm, ax=ax):
            dt = (t_hit - f) / FPS
            if dt < 0 or dt > 140 / sp:
                return hidden(tm, land)
            p = land - drift * sp * dt + V(0, 0, sz * 0.5)
            return xf(tm[0], p, Quaternion(ax, f * 0.2), sz)
        sq.add(tm, rock, m_r)
        tmr = ribbon_topo(8)

        def trail(f, land=land, t_hit=t_hit, drift=drift, sp=sp, sz=sz):
            dt = (t_hit - f) / FPS
            if dt < 0 or dt > 140 / sp:
                return [land + V(0, 0, -1)] * 16
            head = land - drift * sp * dt + V(0, 0, sz * 0.5)
            path = [head - drift * (sz * 7.0 * j / 7) for j in range(8)]
            return ribbon_pts(path, [sz * 0.9 * (1 - j / 8) + 0.02 for j in range(8)], up=V(1, 0, 0), cross=False)
        sq.add(tmr, trail, m_t)
        for k in range(5):
            tmd = t_ico(1, 1, seed=700 + i * 5 + k, jit=0.25)
            aa = rnd.uniform(0, 6.28); el = rnd.uniform(0.5, 1.1); vs = rnd.uniform(10, 20)
            v0 = V(math.cos(aa) * math.cos(el), math.sin(aa) * math.cos(el), math.sin(el)) * vs
            s_ = rnd.uniform(0.7, 1.4)
            sq.add(tmd, lambda f, tmd=tmd, land=land, v0=v0, t_hit=t_hit, s_=s_: blob_flight(tmd, land + V(0, 0, 0.5), v0, t_hit, s_, f, land_life=0, shrink_end=150), m_d)
        tmp = t_disk(14, 2)

        def pool(f, land=land, t_hit=t_hit, sz=sz):
            k = ss(win(f, t_hit, t_hit + 8)) * (1 - ss(win(f, 120, 150)))
            if k <= 0:
                return disk_pts(land + V(0, 0, -1), 14, 2, lambda u, a: HIDE, lambda u, a: 0)
            return disk_pts(land, 14, 2, lambda u, a: sz * 1.7 * u * k * (1 + 0.12 * math.sin(a * 4 + sz)), lambda u, a: 0.25 * (1 - u) + 0.05)
        sq.add(tmp, pool, m_p)
    return sq.build(col)


# ====================================================================== YOTON: FUNKA (Great_Blazing_Eruption + funka_story.md)
@fx("yoton_funka", skill="yoton_funka", anchor="Son Goku onu yer (kok + 20 m ileri), +Y boyunca", start="sk_yoton_funka kare 20", loop=False,
    notes="yer cizgi halinde yarilir (kare 0-40, 0 -> 150 m ileri), yarigin kenarlarinda kalkan kaya dudaklari; kare 6'dan itibaren her 3 karede bir "
          "12 m arayla lav sutunu fiskirir (12 sutun, 30-45 m), tepede damlalara ayrilir; yarik kizgin kalir, kare 110'da soner. Hasar seridi 14 m genis")
def fx_yoton_funka(col):
    n = 110
    sq = Seq("son_goku_yoton_funka", n)
    rnd = random.Random(121)
    m_cr = mat("M_sgyf_crack", tex_crack("sgyf_crack", seed=122, core=(1.0, 0.8, 0.3)), emit=1.6)
    m_lip = mat("M_sgyf_lip", tex_rock("sgyf_lip", base=(0.26, 0.19, 0.15), dark=(0.15, 0.11, 0.09), ember_amt=0.05, seed=123), emit=0.4)
    m_j = mat("M_sgyf_jet", tex_molten("sgyf_jet", crust_amt=0.1, seed=124, streak=7), emit=2.1)
    m_d = mat("M_sgyf_drop", tex_molten("sgyf_drop", crust_amt=0.22, seed=125, streak=3), emit=1.7)
    L = 150.0
    jag = [rnd.uniform(-2.0, 2.0) for _ in range(41)]
    tmr = ribbon_topo(41)

    def crack(f):
        reach = L * (1 - (1 - win(f, 0, 40)) ** 1.6)
        e = 1 - ss(win(f, 90, 110))
        path = [V(jag[j] * 0.6, min(reach, L * j / 40), 0.25) for j in range(41)]
        ws = [(4.5 * (0.5 + 0.5 * math.sin(j * 1.7) ** 2) * (1 if L * j / 40 <= reach else 0.05)) * e + HIDE for j in range(41)]
        return ribbon_pts(path, ws)
    sq.add(tmr, crack, m_cr)
    for i in range(26):
        y0 = L * (i + 0.5) / 26; sx = 1 if i % 2 else -1; sz = rnd.uniform(2.6, 4.2)
        tm = t_ico(1, 1, seed=800 + i, jit=0.2, stretch=(0.6, 1.4, 0.45))

        def fn(f, y0=y0, sx=sx, sz=sz, tm=tm):
            t_on = 40 * (1 - (1 - y0 / L) ** (1 / 1.6)) if y0 < L else 40
            k = ss(win(f, t_on, t_on + 6))
            if k <= 0:
                return hidden(tm, V(0, y0, -2))
            return xf(tm[0], V(sx * (4.5 + 0.8 * k), y0, 0.4 + 1.2 * k), Quaternion(V(0, 1, 0), math.radians(sx * 35 * k)), sz * k)
        sq.add(tm, fn, m_lip)
    for ci in range(12):
        y0 = 12 * ci + 8; t0 = 6 + 3 * ci; H = rnd.uniform(30, 45)
        tmt = t_tube(12, 10)
        rw = rnd.uniform(0, 6.28)

        def fn(f, y0=y0, t0=t0, H=H, rw=rw):
            up = ss(win(f, t0, t0 + 7)); dn = ss(win(f, t0 + 14, t0 + 30))
            h = H * up * (1 - dn) + HIDE; r0 = 3.6 * up * (1 - 0.6 * dn) + HIDE
            path = [V(0.7 * math.sin(j * 0.8 + rw + f * 0.35), y0 + 0.5 * math.cos(j * 0.6 + rw), h * j / 10) for j in range(11)]
            return tube_pts(path, [r0 * (1.15 - 0.4 * j / 10 + 0.18 * math.sin(j * 1.4 + f * 0.6 + rw)) for j in range(11)], 12)
        sq.add(tmt, fn, m_j)
        for k in range(8):
            tm = t_ico(1, 1, seed=900 + ci * 10 + k, jit=0.25)
            a = rnd.uniform(0, 6.28); sp = rnd.uniform(4, 11)
            v0 = V(math.cos(a) * sp, math.sin(a) * sp, rnd.uniform(3, 12)); s_ = rnd.uniform(1.0, 2.0)
            p0 = V(0, y0, H * rnd.uniform(0.7, 1.0)); tt = t0 + 7 + rnd.uniform(0, 6)
            sq.add(tm, lambda f, tm=tm, p0=p0, v0=v0, tt=tt, s_=s_: blob_flight(tm, p0, v0, tt, s_, f, land_life=0, shrink_end=110), m_d)
    return sq.build(col)


# ====================================================================== KAKAZAN (Kakazan.png, Youton_Shakuryuuhougan)
@fx("kakazan", skill="kakazan", anchor="Son Goku koku (yer), modelle donmeli", start="sk_kakazan kare 30", loop=False,
    notes="govde yanardag olur: sirttan / omuzlardan 3 lav fiskirigi (kare 0-40), 34 gozenekli lav bombasi (Kakazan.png: delikli kizgin kaya) "
          "kare 0-40 arasi her yone yay cizerek 40-120 m'ye duser; carpinca lav taci + kalici lav birikintisi (kare 120'ye kadar). Epik. Hasar: her inis r 9 m")
def fx_kakazan(col):
    n = 120
    sq = Seq("son_goku_kakazan", n, step=2)
    rnd = random.Random(131)
    m_b = mat("M_sgkz_bomb", tex_crust_rock("sgkz_bomb", cells=5, seam=0.12, seed=132, holes=1.0, glow=((1.0, 0.75, 0.25), (1.0, 0.45, 0.06))), emit=1.6)
    m_j = mat("M_sgkz_jet", tex_molten("sgkz_jet", crust_amt=0.15, seed=133, streak=6), emit=2.1)
    m_t = mat("M_sgkz_trail", tex_streak("sgkz_trail", tint=(0.9, 0.25, 0.05), seed=134), emit=1.8, alpha=True)
    m_p = mat("M_sgkz_pool", tex_molten("sgkz_pool", crust_amt=0.4, seed=135, streak=3), emit=1.3)
    m_d = mat("M_sgkz_drop", tex_molten("sgkz_drop", crust_amt=0.2, seed=136), emit=1.8)
    vents = [V(16, -4, 50), V(-16, -4, 50), V(0, -10, 48)]
    for vi, vp in enumerate(vents):
        tmt = t_tube(12, 8)

        def fn(f, vp=vp, vi=vi):
            up = ss(win(f, vi * 3, vi * 3 + 8)); dn = ss(win(f, 40, 60))
            h = 30 * up * (1 - dn) + HIDE; r0 = 3.0 * up * (1 - 0.6 * dn) + HIDE
            d = (vp - V(0, 0, 20)).normalized() * 0.3 + V(0, 0, 1)
            path = [vp + d.normalized() * (h * j / 8) + V(0.6 * math.sin(j + f * 0.5), 0, 0) for j in range(9)]
            return tube_pts(path, [r0 * (1.0 + 0.4 * j / 8 + 0.15 * math.sin(j * 1.3 + f * 0.6)) for j in range(9)], 12)
        sq.add(tmt, fn, m_j)
    for i in range(34):
        vp = vents[i % 3]
        a = rnd.uniform(0, 6.28); R = rnd.uniform(40, 120)
        t0 = rnd.uniform(0, 40)
        T_f = rnd.uniform(1.6, 2.6)
        land = V(math.cos(a) * R, math.sin(a) * R, 0)
        v0 = (land - vp) / T_f; v0.z = (0 - vp.z + 0.5 * GR * T_f * T_f) / T_f
        sz = rnd.uniform(2.4, 4.2)
        tm = t_ico(1, 2, seed=1000 + i, jit=0.2)
        ax = rnd_dir(rnd, 3.2)

        def bomb(f, vp=vp, v0=v0, t0=t0, T_f=T_f, sz=sz, tm=tm, ax=ax):
            t = (f - t0) / FPS
            if t < 0 or t > T_f:
                return hidden(tm, vp)
            p = vp + v0 * t + V(0, 0, -0.5 * GR * t * t)
            return xf(tm[0], p, Quaternion(ax, t * 4), sz * min(1, t * 6))
        sq.add(tm, bomb, m_b)
        tmr = ribbon_topo(8)

        def trail(f, vp=vp, v0=v0, t0=t0, T_f=T_f, sz=sz):
            t = (f - t0) / FPS
            if t < 0 or t > T_f:
                return [vp] * 16
            path = []
            for j in range(8):
                tt = max(0.0, t - 0.06 * j)
                path.append(vp + v0 * tt + V(0, 0, -0.5 * GR * tt * tt))
            return ribbon_pts(path, [sz * 0.8 * (1 - j / 8) * min(1, t * 6) + 0.02 for j in range(8)], up=V(0, 0, 1))
        sq.add(tmr, trail, m_t)
        th = t0 + T_f * FPS
        tmp = t_disk(14, 2)

        def pool(f, land=land, th=th, sz=sz):
            k = ss(win(f, th, th + 8))
            if k <= 0:
                return disk_pts(land + V(0, 0, -1), 14, 2, lambda u, a: HIDE, lambda u, a: 0)
            return disk_pts(land, 14, 2, lambda u, a: sz * 2.0 * u * k * (1 + 0.12 * math.sin(a * 5 + sz)), lambda u, a: 0.3 * (1 - u) + 0.05)
        sq.add(tmp, pool, m_p)
        for k in range(3):
            tmd = t_ico(1, 1, seed=1200 + i * 3 + k, jit=0.25)
            aa = rnd.uniform(0, 6.28); vs = rnd.uniform(8, 16)
            vv = V(math.cos(aa) * vs * 0.6, math.sin(aa) * vs * 0.6, vs * 0.8); s_ = rnd.uniform(0.7, 1.3)
            sq.add(tmd, lambda f, tmd=tmd, land=land, vv=vv, th=th, s_=s_: blob_flight(tmd, land + V(0, 0, 0.5), vv, th, s_, f, land_life=0), m_d)
    return sq.build(col)


# ====================================================================== EN'EN HOKA (kaynak yok -> enen_hoka_story.md)
@fx("enen_hoka_stream", skill="enen_hoka", anchor="mouth, +Y ileri (bas yonu)", start="sk_enen_hoka kare 18", loop=False,
    notes="agizdan kalin yapiskan lav-alev seli: agizdan asagi-ileri kivrilan, yere 45 m'de degip yerde 140 m'ye kadar akan parlak lav tupu "
          "(yuzeyi kayan sari-turuncu bantlar + koyu kabuk lekeleri), kenarindan kopan damlalar ve kucuk kor kivilcimlari. Alev dili yok. 0-8 cikar, 36 kare surer, 44-54 kopar")
def fx_enen_stream(col):
    n = 54
    sq = Seq("son_goku_enen_hoka_stream", n, step=1)
    rnd = random.Random(141)
    m_s = mat("M_sgeh_stream", tex_molten("sgeh_stream", crust_amt=0.14, seed=142, streak=9), emit=2.2)
    m_d = mat("M_sgeh_drop", tex_molten("sgeh_drop", crust_amt=0.1, seed=143, streak=4), emit=2.0)
    m_e = mat("M_sgeh_ember", tex_orb("sgeh_ember", (1.0, 0.55, 0.1), (1.0, 0.95, 0.6)), emit=3.0)
    NS = 30
    tmt = t_tube(14, NS)

    def path_at(u):
        # agiz (0,0,0) -> ileri-asagi yay -> yere (z = -39) 45 m'de, sonra yerde 140 m'ye
        if u < 0.35:
            k = u / 0.35
            return V(0, 45 * k, -39 * (k ** 1.6))
        k = (u - 0.35) / 0.65
        return V(1.5 * math.sin(k * 5), 45 + 95 * k, -39 + 1.2)

    def stream(f):
        head = ss(win(f, 0, 10)); tail = ss(win(f, 40, 54))
        out_path = []; rr = []
        for j in range(NS + 1):
            u = tail + (head - tail) * j / NS
            p = path_at(u)
            out_path.append(p + V(0.4 * math.sin(j * 0.9 + f * 0.8), 0, 0.3 * math.cos(j * 0.7 + f * 0.9)))
            base = 3.2 if u < 0.35 else 4.4 * (1 - 0.4 * ((u - 0.35) / 0.65))
            rr.append(base * (1 + 0.15 * math.sin(j * 1.1 - f * 0.9)) * (1 if head > 0.01 else HIDE) + HIDE)
        pts = tube_pts(out_path, rr, 14)
        # yerdeki kisim yassi akis (z ekseninde ezik)
        out = []
        for idx, q in enumerate(pts):
            j = idx // 15
            u = tail + (head - tail) * j / NS
            if u > 0.37:
                c = out_path[j]
                q = V(q.x + (q.x - c.x) * 0.6, q.y, c.z + (q.z - c.z) * 0.35)
            out.append(q)
        return out
    sq.add(tmt, stream, m_s)
    for i in range(30):
        tm = t_ico(1, 1, seed=1300 + i, jit=0.25)
        u0 = rnd.uniform(0.1, 0.6); t0 = rnd.uniform(4, 40); s_ = rnd.uniform(0.6, 1.4)
        side = rnd.uniform(-1, 1)

        def fn(f, tm=tm, u0=u0, t0=t0, s_=s_, side=side):
            p0 = path_at(u0)
            v0 = V(side * 8, 12, 6)
            return blob_flight(tm, p0, v0, t0, s_, f, land_life=20, floor=-39)
        sq.add(tm, fn, m_d)
    for i in range(40):
        tm = t_ico(1, 0, seed=1400 + i, jit=0.1)
        u0 = rnd.uniform(0.0, 0.9); t0 = rnd.uniform(2, 44); vv = V(rnd.uniform(-6, 6), rnd.uniform(4, 14), rnd.uniform(6, 16))

        def fn(f, tm=tm, u0=u0, t0=t0, vv=vv):
            if f < t0 or f > t0 + 10:
                return hidden(tm, path_at(u0))
            t = (f - t0) / FPS
            return xf(tm[0], path_at(u0) + vv * t, None, 0.35 * (1 - (f - t0) / 10) + HIDE)
        sq.add(tm, fn, m_e)
    return sq.build(col)


@fx("enen_hoka_ground", skill="enen_hoka", anchor="Son Goku koku (yer), +Y boyunca", start="sk_enen_hoka kare 24", loop=False,
    notes="selin dustugu cizgi boyunca yer yarilir ve tutusur: 45-150 m arasi zikzak kizgin yarik + yanlarinda erimis birikintiler, "
          "yarikta patlayan lav kabarciklari; 90 karede soner. Hasar seridi 10 m genis (yanma)")
def fx_enen_ground(col):
    n = 90
    sq = Seq("son_goku_enen_hoka_ground", n)
    rnd = random.Random(151)
    m_cr = mat("M_sgeg_crack", tex_crack("sgeg_crack", seed=152, core=(1.0, 0.75, 0.25), edge=(0.75, 0.18, 0.04)), emit=1.6)
    m_p = mat("M_sgeg_pool", tex_molten("sgeg_pool", crust_amt=0.3, seed=153, streak=3), emit=1.4)
    m_b = mat("M_sgeg_bub", tex_molten("sgeg_bub", crust_amt=0.0, seed=154, streak=2), emit=2.2)
    jag = [rnd.uniform(-2.5, 2.5) for _ in range(31)]
    for side in (0, 1):
        tmr = ribbon_topo(31)

        def fn(f, side=side):
            reach = 45 + 105 * ss(win(f, 0, 20))
            e = 1 - ss(win(f, 70, 90))
            path = [V(jag[j] + (1.5 if side else -1.5) * math.sin(j * 2.1), 45 + 105 * j / 30, 0.2 + 0.02 * side) for j in range(31)]
            ws = [(2.0 + 1.2 * math.sin(j * 1.3 + side) ** 2) * (1 if path[j].y <= reach else 0.02) * e + HIDE for j in range(31)]
            return ribbon_pts(path, ws)
        sq.add(tmr, fn, m_cr)
    for i in range(16):
        y0 = rnd.uniform(48, 148); x0 = rnd.uniform(-6, 6); sz = rnd.uniform(2.0, 4.0)
        tmp = t_disk(12, 2)

        def fn(f, y0=y0, x0=x0, sz=sz):
            t_on = 20 * (y0 - 45) / 105
            k = ss(win(f, t_on + 2, t_on + 10)) * (1 - ss(win(f, 70, 90)))
            return disk_pts(V(x0, y0, 0), 12, 2, lambda u, a: sz * u * k + HIDE, lambda u, a: 0.3 * (1 - u) + 0.08)
        sq.add(tmp, fn, m_p)
    for i in range(18):
        tm = t_sphere(1, 12, 6)
        y0 = rnd.uniform(48, 148); x0 = rnd.uniform(-3, 3); t0 = rnd.uniform(10, 70); s_ = rnd.uniform(0.8, 1.6)

        def fn(f, tm=tm, y0=y0, x0=x0, t0=t0, s_=s_):
            k = win(f, t0, t0 + 12)
            if k <= 0 or k >= 1:
                return hidden(tm, V(x0, y0, -1))
            s = s_ * math.sin(math.pi * k) ** 0.5
            return xf(tm[0], V(x0, y0, 0.2), None, (s, s, s * (0.6 + 0.8 * k)))
        sq.add(tm, fn, m_b)
    return sq.build(col)


# ====================================================================== SHAKUGARYUGAN (Shakugary_gan_no_Jutsu)
@fx("shakugaryugan_rock", skill="shakugaryugan", anchor="mouth -> hedef (yay cizerek)", start="sk_shakugaryugan kareler 12, 22, 32, 42", loop=True,
    notes="kizgin erimis kaya: parlak sari-turuncu govde ustunde koyu kabuk benekleri (kaynak: gozenekli parlak top), arkada uzun kizil-turuncu iz "
          "ve kopan damlalar. r 3 m. Oneri: 60 m/s, yay tepe 18 m")
def fx_shakugaryugan_rock(col):
    n = 12
    sq = Seq("son_goku_shakugaryugan_rock", n, step=1)
    rnd = random.Random(161)
    m_r = mat("M_sgsr_rock", tex_crust_rock("sgsr_rock", cells=9, seam=0.32, crust=((0.45, 0.12, 0.04), (0.62, 0.18, 0.05)), glow=((1.0, 0.95, 0.6), (1.0, 0.72, 0.22)), seed=162), emit=2.2)
    m_t = mat("M_sgsr_trail", tex_streak("sgsr_trail", tint=(0.92, 0.22, 0.05), hot=(1.0, 0.7, 0.25), seed=163, lines=2), emit=2.2, alpha=True)
    m_d = mat("M_sgsr_drop", tex_molten("sgsr_drop", crust_amt=0.05, seed=164), emit=2.0)
    tm = t_sphere(1, 24, 12)
    rj = [random.Random(k + 5).uniform(-0.1, 0.1) for k in range(len(tm[0]))]
    sq.add(tm, lambda f: [Quaternion(V(1, 0, 0), 2 * math.pi * f / n) @ (v * 3.0 * (1 + rj[i])) for i, v in enumerate(tm[0])], m_r)
    for i in range(3):
        tmr = ribbon_topo(12)

        def fn(f, i=i):
            ph = 2 * math.pi * f / n
            a = i * math.pi / 3
            path = [V(0.5 * math.sin(ph + j * 0.5), -1.5 - 3.6 * j, 0.5 * math.cos(ph + j * 0.4)) for j in range(12)]
            up = V(math.cos(a), 0, math.sin(a))
            return ribbon_pts(path, [2.6 * (1 - j / 12) ** 0.8 + 0.05 for j in range(12)], up=up)
        sq.add(tmr, fn, m_t)
    for i in range(10):
        tmd = t_ico(1, 1, seed=1500 + i, jit=0.2)
        off = V(rnd.uniform(-1.5, 1.5), 0, rnd.uniform(-1.5, 1.5)); ph0 = rnd.uniform(0, 1); sz = rnd.uniform(0.3, 0.7)

        def fn(f, tmd=tmd, off=off, ph0=ph0, sz=sz):
            k = ((f / n) + ph0) % 1.0
            return xf(tmd[0], V(off.x * (1 + 2 * k), -3 - 26 * k, off.z - 8 * k * k), None, sz * (1 - k) + HIDE)
        sq.add(tmd, fn, m_d)
    return sq.build(col, loop=True)


@fx("shakugaryugan_impact", skill="shakugaryugan", anchor="carpma noktasi", start="kaya carptiginda", loop=False,
    notes="kaya patlar: yapiskan lav damlalari yelpaze seklinde sicrar ve yere yapisir, kucuk kizgin leke 40 karede soner. Hasar r 10 m + yanma")
def fx_shakugaryugan_impact(col):
    n = 40
    sq = Seq("son_goku_shakugaryugan_impact", n, step=1)
    rnd = random.Random(171)
    m_d = mat("M_sgsi_drop", tex_molten("sgsi_drop", crust_amt=0.12, seed=172), emit=2.0)
    m_p = mat("M_sgsi_pool", tex_molten("sgsi_pool", crust_amt=0.3, seed=173, streak=3), emit=1.4)
    splash_crown(sq, rnd, m_d, V(0, 0, 0), 22, 12, 22, 0, 36, 20, 1600, sz=(0.6, 1.3), cone_up=1.1)
    tmp = t_disk(16, 3)

    def pool(f):
        k = ss(win(f, 0, 6)) * (1 - ss(win(f, 28, 40)))
        return disk_pts(V(0, 0, 0), 16, 3, lambda u, a: 5.5 * u * k * (1 + 0.15 * math.sin(a * 5)) + HIDE, lambda u, a: 0.3 * (1 - u) + 0.05)
    sq.add(tmp, pool, m_p)
    return sq.build(col)


# ====================================================================== YOKEN RENGEKI (Shakugaik_ken)
@fx("yoken_fist", skill="yoken_rengeki", anchor="hand.R ve hand.L (kemige bagli, kemikle doner)", start="sk_yoken_rengeki kare 0 -> 60 (her iki el)", loop=True,
    notes="yumrugu saran lav kili: kabaran parlak lav yumrulari + ustunde koyu kabuk plakalari, yumruktan sarkan ve kopan damlalar. Kemik ucu (yumruk) merkezli, r ~6 m")
def fx_yoken_fist(col):
    n = 24
    sq = Seq("son_goku_yoken_fist", n, step=1)
    rnd = random.Random(181)
    m_l = mat("M_sgyf2_lava", tex_molten("sgyf2_lava", crust_amt=0.0, seed=182, streak=5), emit=2.0)
    m_c = mat("M_sgyf2_crust", tex_crust_rock("sgyf2_crust", cells=4, seam=0.14, seed=183), emit=1.2)
    for i in range(16):
        d = rnd_dir(rnd, 3.2); sz = rnd.uniform(1.8, 3.0); ph = rnd.uniform(0, 6.28)
        tm = t_ico(1, 2, seed=1700 + i, jit=0.12)
        m = m_c if i % 3 == 0 else m_l

        def fn(f, d=d, sz=sz, ph=ph, tm=tm, i=i):
            w = 2 * math.pi * f / n
            r = 3.6 + 0.4 * math.sin(w + ph)
            return xf(tm[0], d * r, Quaternion(d, w * 0.5), sz * (1 + 0.12 * math.sin(w * 2 + ph)) * (0.85 if i % 3 == 0 else 1.0))
        sq.add(tm, fn, m)
    for i in range(6):
        tm = t_ico(1, 1, seed=1750 + i, jit=0.2)
        p0 = V(rnd.uniform(-3, 3), rnd.uniform(-3, 3), -3.5); t0 = rnd.uniform(0, n); s_ = rnd.uniform(0.5, 0.9)

        def fn(f, tm=tm, p0=p0, t0=t0, s_=s_):
            k = ((f - t0) % n) / n
            stretch = 1 + 3 * min(1, k * 2.5)
            p = p0 + V(0, 0, -(0 if k < 0.4 else 22 * (k - 0.4) ** 2 * 3))
            return xf(tm[0], p, None, (s_ * (1 - k * 0.6), s_ * (1 - k * 0.6), s_ * stretch * (1 - k * 0.5)))
        sq.add(tm, fn, m_l)
    return sq.build(col, loop=True)


@fx("yoken_impact", skill="yoken_rengeki", anchor="yumruk temas noktasi", start="sk_yoken_rengeki kareler 12, 22, 32", loop=False,
    notes="darbe: one acilan lav taci (yapiskan damlalar darbe yonunde), kirilan kabuk parcalari, kisa kizgin halka. Hasar r 8 m + yanma")
def fx_yoken_impact(col):
    n = 24
    sq = Seq("son_goku_yoken_impact", n, step=1)
    rnd = random.Random(191)
    m_d = mat("M_sgyi_drop", tex_molten("sgyi_drop", crust_amt=0.1, seed=192), emit=2.0)
    m_r = mat("M_sgyi_shard", tex_crust_rock("sgyi_shard", cells=4, seam=0.12, seed=193), emit=1.0)
    m_s = mat("M_sgyi_ring", tex_streak("sgyi_ring", tint=(1.0, 0.45, 0.1), seed=194, lines=2), emit=2.0, alpha=True)
    for i in range(20):
        d = rnd_dir(rnd, 0.9, V(0, 1, 0.1).normalized()); sp = rnd.uniform(18, 36); s_ = rnd.uniform(0.6, 1.4)
        tm = t_ico(1, 1, seed=1800 + i, jit=0.25)
        sq.add(tm, lambda f, tm=tm, d=d, sp=sp, s_=s_: blob_flight(tm, V(0, 0, 8), d * sp, 0, s_, f, land_life=0, shrink_end=24, floor=-8), m_d)
    for i in range(8):
        d = rnd_dir(rnd, 1.0, V(0, 1, 0.2).normalized()); sp = rnd.uniform(20, 34); sz = rnd.uniform(0.7, 1.4)
        tm = t_ico(1, 0, seed=1850 + i, jit=0.3); ax = rnd_dir(rnd, 3.2)
        sq.add(tm, lambda f, tm=tm, d=d, sp=sp, sz=sz, ax=ax: xf(tm[0], d * sp * f / FPS + V(0, 0, -0.5 * GR * (f / FPS) ** 2), Quaternion(ax, f * 0.4), sz * (1 - ss(win(f, 16, 24))) + HIDE), m_r)
    tg = t_grid(36, 1)

    def ring(f):
        k = 1 - (1 - win(f, 0, 10)) ** 2; e = 1 - ss(win(f, 6, 14))
        out = []
        for j in range(2):
            for i in range(37):
                a = 2 * math.pi * i / 36
                rr = 2 + 12 * k + (j - 0.5) * 2.0 * e
                out.append(V(math.cos(a) * rr, 1.0 + 3 * k, math.sin(a) * rr))
        return out
    sq.add(tg, ring, m_s)
    return sq.build(col)


@fx("yoken_launch", skill="yoken_rengeki", anchor="hedef (yer)", start="sk_yoken_rengeki kare 46 (son aparkat)", loop=False,
    notes="son darbe: hedefin altindan yukari yelpaze seklinde lav puskurur (25 m), kayalar ve damlalar yukari savrulur; hedef havaya firlatilir")
def fx_yoken_launch(col):
    n = 40
    sq = Seq("son_goku_yoken_launch", n, step=1)
    rnd = random.Random(201)
    m_j = mat("M_sgyl_jet", tex_molten("sgyl_jet", crust_amt=0.1, seed=202, streak=6), emit=2.1)
    m_d = mat("M_sgyl_drop", tex_molten("sgyl_drop", crust_amt=0.2, seed=203), emit=1.8)
    m_r = mat("M_sgyl_rock", tex_crust_rock("sgyl_rock", cells=4, seam=0.12, seed=204), emit=1.0)
    for k in range(5):
        tmt = t_tube(10, 8)
        a = math.radians(-30 + 15 * k)

        def fn(f, a=a, k=k):
            up = ss(win(f, k * 0.6, k * 0.6 + 6)); dn = ss(win(f, 14, 32))
            h = 25 * up * (1 - dn) * (1 - 0.15 * abs(k - 2)) + HIDE; r0 = 2.2 * up * (1 - 0.6 * dn) + HIDE
            d = V(math.sin(a), 0.3, math.cos(a)).normalized()
            path = [d * (h * j / 8) + V(0.4 * math.sin(j + f), 0, 0) for j in range(9)]
            return tube_pts(path, [r0 * (1.1 - 0.5 * j / 8 + 0.15 * math.sin(j * 1.5 + f * 0.6)) for j in range(9)], 10)
        sq.add(tmt, fn, m_j)
    for i in range(24):
        a = rnd.uniform(-0.9, 0.9); v0 = V(math.sin(a) * 14, rnd.uniform(0, 6), rnd.uniform(18, 32)); s_ = rnd.uniform(0.7, 1.5)
        tm = t_ico(1, 1, seed=1900 + i, jit=0.25)
        sq.add(tm, lambda f, tm=tm, v0=v0, s_=s_, t0=rnd.uniform(0, 6): blob_flight(tm, V(0, 0, 1), v0, t0, s_, f, land_life=0, shrink_end=40), m_d if i % 3 else m_r)
    return sq.build(col)


# ====================================================================== YOGANRYU (kaynak yok -> yoganryu_story.md)
@fx("yoganryu", skill="yoganryu", anchor="Son Goku onu yer (kok + 22 m ileri), +Y boyunca", start="sk_yoganryu kare 22", loop=False,
    notes="yer boylamasina yarilir (0-10), yariktan lav nehri cikar ve one akar: on lob kare 10-70 arasi 130 m ilerler, nehir 16-24 m genisler; yuzeyde "
          "yuzen koyu kabuk plakalari akisla suruklenir, kiyilarda sogumus koyu kaya setleri; 70-150 akar (yerinde dalga), 150-180 kabuklanip soner. "
          "Icinde kalan yanar + yavaslar")
def fx_yoganryu(col):
    n = 180
    sq = Seq("son_goku_yoganryu", n, step=3)
    rnd = random.Random(211)
    m_l = mat("M_sgyr_lava", tex_molten("sgyr_lava", crust_amt=0.18, seed=212, streak=10), emit=1.9)
    m_c = mat("M_sgyr_crust", tex_rock("sgyr_crust", base=(0.20, 0.11, 0.08), dark=(0.11, 0.06, 0.05), ember=(1.0, 0.55, 0.1), ember_amt=0.1, seed=213), emit=0.5)
    m_b = mat("M_sgyr_bank", tex_rock("sgyr_bank", base=(0.17, 0.13, 0.11), dark=(0.10, 0.08, 0.07), ember_amt=0.04, seed=214), emit=0.2)
    m_cr = mat("M_sgyr_crack", tex_crack("sgyr_crack", seed=215), emit=1.4)
    L = 130.0
    NU, NV = 8, 40
    tg = t_grid(NU, NV)
    wig = [rnd.uniform(-1, 1) for _ in range(NV + 1)]

    def front(f):
        return 8 + (L - 8) * (1 - (1 - win(f, 10, 70)) ** 1.5)

    def center_x(y):
        return 4.0 * math.sin(y / 30.0) + 1.5 * math.sin(y / 11.0)

    def river(f):
        fr = front(f); out = []
        cool = ss(win(f, 150, 180))
        for j in range(NV + 1):
            v = j / NV
            y = fr * v
            W = (8 + 4 * math.sin(y / 17 + 1) + 4 * min(1, y / 30)) * (0.25 + 0.75 * ss(win(f, 0, 12)))
            W *= 1 - 0.75 * max(0.0, (v - 0.88) / 0.12) ** 1.5           # on lob yuvarlak
            for i in range(NU + 1):
                u = i / NU * 2 - 1
                z = 0.9 * (1 - u * u) + 0.25 * math.sin(y * 0.3 - f * 0.35 + u * 2) * (1 - cool) + 0.2
                out.append(V(center_x(y) + u * W, y, z))
        return out
    sq.add(tg, river, m_l)
    for side in (-1, 1):
        tgb = t_grid(NV, 2)

        def bank(f, side=side):
            fr = front(f); out = []
            for j in range(3):
                for i in range(NV + 1):
                    v = i / NV
                    y = fr * v
                    W = (8 + 4 * math.sin(y / 17 + 1) + 4 * min(1, y / 30)) * (0.25 + 0.75 * ss(win(f, 0, 12)))
                    W *= 1 - 0.75 * max(0.0, (v - 0.88) / 0.12) ** 1.5
                    off = (W + (0.3, 1.8, 3.2)[j]) * side
                    out.append(V(center_x(y) + off, y, (0.4, 1.6, 0.1)[j] * min(1.0, y / 6.0 + 0.2)))
            return out
        sq.add(tgb, bank, m_b)
    for i in range(22):
        tm = t_ico(1, 1, seed=2000 + i, jit=0.22, stretch=(1, 1.3, 0.22))
        y0 = rnd.uniform(0, 1); u0 = rnd.uniform(-0.6, 0.6); sz = rnd.uniform(2.2, 4.0); sp = rnd.uniform(0.6, 1.0)

        def fn(f, tm=tm, y0=y0, u0=u0, sz=sz, sp=sp):
            fr = front(f)
            y = (y0 * L + f * sp * 1.6) % max(fr, 1.0)
            if fr < 12:
                return hidden(tm, V(0, 0, -2))
            W = 8 + 4 * math.sin(y / 17 + 1) + 4 * min(1, y / 30)
            grow = 1 + 0.8 * ss(win(f, 120, 175))
            return xf(tm[0], V(center_x(y) + u0 * W, y, 1.1), Quaternion(V(0, 0, 1), y * 0.05 + u0), sz * grow)
        sq.add(tm, fn, m_c)
    jag = [rnd.uniform(-1.5, 1.5) for _ in range(16)]
    tmr = ribbon_topo(16)

    def crack(f):
        k = ss(win(f, 0, 10)); e = 1 - ss(win(f, 20, 40))
        path = [V(jag[j], -2 + 20 * j / 15 * k, 0.3) for j in range(16)]
        return ribbon_pts(path, [2.4 * k * e + HIDE for j in range(16)])
    sq.add(tmr, crack, m_cr)
    return sq.build(col)


# ====================================================================== disa aktarma + bilgi
def export_obj(ob, path):
    bpy.context.view_layer.update()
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
    info_path = os.path.join(FXDIR, "son_goku_fx.json")
    allinfo = json.load(open(info_path, encoding="utf8")) if os.path.exists(info_path) else {}
    for name, (fn, info) in FX.items():
        if only and name not in only.split(","):
            continue
        ob = fn(col)
        p = os.path.join(FXDIR, "son_goku_%s.glb" % name)
        export_obj(ob, p)
        nv = len(ob.data.vertices); nt = sum(len(pp.vertices) - 2 for pp in ob.data.polygons)
        nk = len(ob.data.shape_keys.key_blocks) - 1
        d = dict(info); d.update({"glb": os.path.relpath(p, os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "son_goku")).replace("\\", "/"),
                                  "frames": ob["fx_frames"], "sec": round(ob["fx_frames"] / FPS, 3), "verts": nv, "tris": nt, "morph_keys": nk,
                                  "materials": [m.name for m in ob.data.materials], "scale_ref_head_top_m": 51.7,
                                  "rim_color": ([[round(float(c), 3) for c in m["rim_color"]] for m in ob.data.materials if "rim_color" in m][:1] or [None])[0]})
        allinfo[name] = d
        print("FX_OK", name, nv, nt, nk, round(os.path.getsize(p) / 1e6, 2), "MB")
    with open(info_path, "w", encoding="utf8") as fh:
        json.dump(allinfo, fh, indent=1, ensure_ascii=False)


# ====================================================================== goruntu: model + efekt
# (aksiyon, efekt basi karesi, yer, efekt kareleri, kamera)
SHOW = {
    "bijudama_charge": ("bijudama", 0, "mouth", (10, 30, 50, 66, 76), "q34"),
    "bijudama_shot": ("bijudama", 95, ("mouth_fly", 45), (0, 6, 12), "q34"),
    "bijudama_blast": (None, 0, ("target", 160), (2, 10, 20, 36, 60, 88), "far"),
    "kakogan_bullet": ("sk_kakogan", 14, ("mouth_fly", 20), (0, 5, 10), "q34"),
    "kakogan_muzzle": ("sk_kakogan", 14, "mouth", (2, 6, 10, 14), "q34"),
    "kakogan_impact": (None, 0, ("target", 110), (2, 8, 16, 28), "near"),
    "kakogan_pool": (None, 0, ("target", 110), (0, 20, 40), "near"),
    "funkatsu_eruption": ("sk_funkatsu", 22, ("target", 60), (6, 14, 24, 36, 56), "wide"),
    "yoton_yoroi_burst": ("sk_yoton_yoroi", 12, ("ground", 0), (4, 12, 24, 36), "q34_wide"),
    "yoton_yoroi_drip": ("sk_yoton_yoroi", 52, ("ground", 0), (0, 14, 28), "q34_wide"),
    "kazan_u_launch": ("sk_kazan_u", 24, "mouth", (4, 12, 24, 36), "high"),
    "kazan_u_rain": (None, 0, ("target", 150), (20, 40, 60, 80, 120), "far_high"),
    "yoton_funka": ("sk_yoton_funka", 20, ("ground", 20), (8, 20, 36, 60, 100), "wide"),
    "kakazan": ("sk_kakazan", 30, ("ground", 0), (8, 24, 40, 60, 100), "top_wide"),
    "enen_hoka_stream": ("sk_enen_hoka", 18, "mouth", (4, 12, 24, 36, 48), "wide"),
    "enen_hoka_ground": ("sk_enen_hoka", 24, ("ground", 0), (10, 24, 50, 80), "wide"),
    "shakugaryugan_rock": ("sk_shakugaryugan", 12, ("mouth_fly", 18), (0, 4, 8), "q34"),
    "shakugaryugan_impact": (None, 0, ("target", 100), (2, 8, 18, 34), "near"),
    "yoken_fist": ("sk_yoken_rengeki", 12, "hand.R", (0, 8, 16), "q34"),
    "yoken_impact": ("sk_yoken_rengeki", 12, "hand.R", (1, 5, 10, 18), "q34"),
    "yoken_launch": (None, 0, ("target", 40), (3, 10, 20, 32), "near"),
    "yoganryu": ("sk_yoganryu", 22, ("ground", 22), (6, 24, 48, 90, 170), "wide"),
}


def render(only=None):
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sys.argv = [sys.argv[0]]
    import son_goku as S
    arm = bpy.data.objects["SonGoku_rig"]
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    armor = bpy.data.objects.get("SonGoku_lava_armor")
    S.toonify()
    sc, co = G.render_setup()
    sc.render.resolution_x, sc.render.resolution_y = 800, 600
    sc.eevee.taa_render_samples = 8
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.30, 0.42, 0.62, 1)
    S.matte_ground()
    col = bpy.data.collections.new("fx"); sc.collection.children.link(col)
    os.makedirs(os.path.join(TMP, "tex"), exist_ok=True)
    os.makedirs(os.path.join(TMP, "render"), exist_ok=True)
    objs = {}
    for name, (fn, info) in FX.items():
        if only and name not in only.split(","):
            continue
        objs[name] = fn(col)
        objs[name].hide_render = True
        objs[name].visible_shadow = False
    camp = {"q34": ((-110, 130, 48), (0, 34, 30)), "wide": ((-170, 30, 70), (0, 75, 15)), "q34_wide": ((-130, 120, 55), (0, 10, 25)),
            "high": ((-150, 110, 70), (0, 20, 60)), "top_wide": ((-190, 170, 150), (0, 0, 10))}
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
            if armor is not None:
                armor.hide_render = act != "sk_yoton_yoroi"
                if act == "sk_yoton_yoroi":
                    armor.data.shape_keys.key_blocks["armor_on"].value = ss(win(f0 + fe, 12, 40))
            sc.frame_set(fe)
            mw = arm.matrix_world
            mouth = mw @ arm.pose.bones["mouth"].tail
            hand = mw @ arm.pose.bones["hand.R"].tail
            ob.rotation_euler = (0, 0, 0)
            if where == "mouth":
                ob.location = mouth
            elif where == "hand.R":
                ob.location = hand
            elif where[0] == "mouth_fly":
                ob.location = mouth + V(0, 1, -0.25).normalized() * (where[1] + 70.0 * fe / FPS)
            else:
                ob.location = V(0, where[1], 0)
            bpy.context.view_layer.update()
            cl, ct = camp.get(cam, ((0, 0, 0), (0, 0, 0)))
            if cam in ("far", "far_high", "near"):
                ty = where[1]
                cl, ct = {"far": ((-95, ty - 95, 60), (0, ty, 14)), "far_high": ((-130, ty - 130, 120), (0, ty, 0)),
                          "near": ((-45, ty - 45, 28), (0, ty, 4))}[cam]
            G.shoot(sc, co, os.path.join(TMP, "render", "%s_%03d.png" % (name, fe)), cl, ct, 30)
        ob.hide_render = True
        if armor is not None:
            armor.hide_render = True
    print("FX_RENDER_OK")


def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)
    info = json.load(open(os.path.join(FXDIR, "son_goku_fx.json"), encoding="utf8"))
    REF = {"bijudama": ["Son's_Tailed_Beast_Ball.png"], "kakogan": ["Lava_Release_Fiery_Rock_Bullet.png"],
           "shakugaryugan": ["Shakugary_gan_no_Jutsu.png"], "kakazan": ["Kakazan.png", "Youton_Shakuryuuhougan.png"],
           "yoton_yoroi": ["Lava_Release_Chakra_Mode.png"], "yoken_rengeki": ["Shakugaik_ken.png"], "yoton_funka": ["Great_Blazing_Eruption.png"],
           "funkatsu": [], "kazan_u": [], "enen_hoka": [], "yoganryu": []}

    def fit(p, w, h):
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h))
        bg = Image.new("RGB", (w, h), (30, 30, 30)); bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
        return bg
    skills = {}
    for name, d in info.items():
        skills.setdefault(d["skill"], []).append(name)
    for sk, parts in skills.items():
        refs = [os.path.join(REFS, r) for r in REF.get(sk, []) if os.path.exists(os.path.join(REFS, r))]
        story = os.path.join(FXDIR, "%s_story.md" % sk)
        rows = []
        for nm in parts:
            if nm not in SHOW:
                continue
            rows.append([(os.path.join(TMP, "render", "%s_%03d.png" % (nm, f)), "%s kare %d" % (nm, f)) for f in SHOW[nm][3]])
        W, H = 400, 300
        cols = max([len(r) for r in rows] + [max(1, len(refs)), 2])
        sh = Image.new("RGB", (W * cols, (H + 22) * (len(rows) + 1)), (16, 16, 16)); d_ = ImageDraw.Draw(sh)
        for i, p in enumerate(refs[:cols]):
            d_.text((i * W + 4, 4), "KAYNAK: " + os.path.basename(p), fill=(255, 255, 0)); sh.paste(fit(p, W, H), (i * W, 22))
        if os.path.exists(story):
            x0 = len(refs) * W
            txt = open(story, encoding="utf8").read()[:700].replace("**", "")
            lines = []
            for para in txt.split("\n"):
                while len(para) > 60:
                    lines.append(para[:60]); para = para[60:]
                lines.append(para)
            d_.text((x0 + 6, 6), ("KAYNAK YOK - sahne anlatimi (%s_story.md):\n" % sk if not refs else "sahne anlatimi:\n") + "\n".join(lines[:18]), fill=(255, 255, 0))
        for r_, row in enumerate(rows):
            for i, (p, lab) in enumerate(row):
                x = i * W; y = (r_ + 1) * (H + 22)
                d_.text((x + 4, y + 4), "MODEL: " + lab, fill=(255, 255, 255))
                if os.path.exists(p):
                    sh.paste(fit(p, W, H), (x, y + 22))
        out = os.path.join(SHOTS, "son_goku_teknik_%s.png" % sk)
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
