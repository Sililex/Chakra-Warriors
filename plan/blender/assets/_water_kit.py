"""Su assetleri (şelale S/M/L, dere çağlayanı, nehir kıyısı modülleri) için ortak kurucu.

asset_kit + _nature + _prop_anim üstüne; onları değiştirmez. Her şey betikte üretilir:
- Dokular numpy ile (dönemli FFT gürültüsü -> dikişsiz), _tmp/assets/tex/wf_*.png:
  wf_sheet  : şelale gövdesi (anime: koyu camgöbeği / açık camgöbeği / beyaz dikey bantlar, yarı saydam)
  wf_streak : ön katman ince beyaz akış çizgileri (alfa kesim)
  wf_foam   : köpük öbekleri (alfa kesim)
  wf_mist   : serpinti bulutu (yumuşak alfa)
- Akış = doku kaydırma (Mapping Location -> glTF KHR_texture_transform ofseti, KHR_animation_pointer ile tek
  "<ad>_loop" animasyonu). 240 kare (4 sn), her katman tam sayı döşeme kayar -> kusursuz döngü.
- Uçurum: YZ profil halkası x boyunca süpürülür (kapalı katı), gürültüyle yontulur, düz gölgeli (anime kaya yüzü),
  kanal oyuğu, dudak altı oyuk (şelale arkası), yanlara doğru geri kıvrılan at nalı kanatlar. Çarpışma = kendisi (-col).
- Havuz: çanak zemin (-col) + su yüzeyi + çıkış oluğu (-Y yönü) + kıyı taşları (-col).
"""
import math, random, os, json, struct
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, noise
import asset_kit as K
import _nature as N

LOOP = 240
TEXD = K.TEX_DIR


# ================================================================== dokular
def _pnoise(res, sx, sy, seed):
    """Dönemli (dikişsiz) gürültü: frekans uzayında Gauss süzgeç. sx, sy = x / y yönündeki tipik frekans (döşeme başına).
    Sıra-normalleştirilmiş (değerler 0..1 düzgün dağılım) -> eşikler alan oranı olur."""
    rng = np.random.default_rng(seed)
    a = rng.standard_normal((res, res)) + 1j * rng.standard_normal((res, res))
    ky = np.fft.fftfreq(res) * res
    kx = np.fft.fftfreq(res) * res
    KX, KY = np.meshgrid(kx, ky)
    f = np.exp(-0.5 * ((KX / sx) ** 2 + (KY / sy) ** 2))
    f[0, 0] = 0
    n = np.real(np.fft.ifft2(a * f))
    r = n.ravel().argsort().argsort().reshape(n.shape) / (n.size - 1.0)
    return r


def _ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def _save_rgba(name, rgb, a):
    res = a.shape[0]
    path = os.path.join(TEXD, name + ".png")
    im = bpy.data.images.new(name + "_gen", res, res, alpha=True)
    px = np.dstack([rgb[..., 0], rgb[..., 1], rgb[..., 2], a]).astype(np.float32)
    im.pixels = px.ravel()
    im.filepath_raw = path
    im.file_format = 'PNG'
    im.save()
    bpy.data.images.remove(im)
    return path


def make_textures(force=False):
    os.makedirs(TEXD, exist_ok=True)
    if not force and all(os.path.exists(os.path.join(TEXD, n + ".png")) for n in ("wf_sheet", "wf_streak", "wf_foam", "wf_mist")):
        return
    R = 512
    # gövde: dikey bantlar (x'te sık, y'de çok seyrek frekans = uzun dikey şeritler), 3 kademe cel ton
    s = _pnoise(R, 14, 1.6, 1) * 0.7 + _pnoise(R, 40, 3.0, 2) * 0.3
    s = s.ravel().argsort().argsort().reshape(s.shape) / (s.size - 1.0)
    deep = np.array((0.40, 0.72, 0.85)); mid = np.array((0.70, 0.90, 0.96)); wht = np.array((0.97, 0.99, 1.0))
    t1 = _ss(0.30, 0.33, s)[..., None]; t2 = _ss(0.58, 0.61, s)[..., None]
    rgb = deep * (1 - t1) + mid * t1
    rgb = rgb * (1 - t2) + wht * t2
    a = 0.62 + 0.18 * t1[..., 0] + 0.17 * t2[..., 0]
    _save_rgba("wf_sheet", rgb, a)
    # ön çizgiler: ince uzun beyaz çizgiler + arada kısa kırık parçalar
    c = _pnoise(R, 34, 2.2, 3)
    d = _pnoise(R, 6, 5, 4)
    a = _ss(0.80, 0.83, c) * _ss(0.25, 0.30, d)
    rgb = np.ones((R, R, 3)) * np.array((0.98, 1.0, 1.0))
    _save_rgba("wf_streak", rgb, a)
    # köpük: öbekler (iki ölçek), kenarı hafif camgöbeği gölge
    f = _pnoise(R, 9, 9, 5) * 0.65 + _pnoise(R, 26, 26, 6) * 0.35
    f = f.ravel().argsort().argsort().reshape(f.shape) / (f.size - 1.0)
    a = _ss(0.42, 0.45, f)
    sh = _ss(0.45, 0.62, f)[..., None]
    rgb = np.array((0.78, 0.92, 0.98)) * (1 - sh) + np.array((0.99, 1.0, 1.0)) * sh
    _save_rgba("wf_foam", rgb, a)
    # serpinti: yumuşak bulut, kenarları sönük
    m = _pnoise(R, 3, 3, 7) * 0.6 + _pnoise(R, 9, 9, 8) * 0.4
    m = m.ravel().argsort().argsort().reshape(m.shape) / (m.size - 1.0)
    a = _ss(0.30, 0.85, m) * 0.75
    rgb = np.ones((R, R, 3)) * np.array((0.93, 0.97, 1.0))
    _save_rgba("wf_mist", rgb, a)
    print("WF_TEX_OK")


# ================================================================== malzemeler
def flow_mat(name, tex, mode='BLEND', rough=0.3, alpha_mul=1.0):
    """Kayan dokulu su malzemesi (Mapping -> KHR_texture_transform). mode BLEND (yarı saydam) / CLIP (alfa kesim) / OPAQUE."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.3
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "flow_map"
    nt.links.new(tc.outputs["UV"], mp.inputs[0])
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(os.path.join(TEXD, tex + ".png"), check_existing=True)
    nt.links.new(mp.outputs[0], ti.inputs[0])
    nt.links.new(ti.outputs["Color"], b.inputs["Base Color"])
    if mode == 'BLEND':
        if alpha_mul != 1.0:
            mu = nt.nodes.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = alpha_mul
            nt.links.new(ti.outputs["Alpha"], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs["Alpha"])
        else:
            nt.links.new(ti.outputs["Alpha"], b.inputs["Alpha"])
        m.blend_method = 'BLEND'
        m.surface_render_method = 'BLENDED'
    elif mode == 'CLIP':
        rd = nt.nodes.new("ShaderNodeMath"); rd.operation = 'ROUND'
        nt.links.new(ti.outputs["Alpha"], rd.inputs[0]); nt.links.new(rd.outputs[0], b.inputs["Alpha"])
        m.blend_method = 'CLIP'
    m.use_backface_culling = False
    return m, mp


class Mats:
    """Bir asset'in tüm malzemeleri (tek yerde, aynı adlar her su asset'inde)."""
    def __init__(self, rock_tile=1.0):
        make_textures()
        self.flows = []   # (mapping, dv)
        self.rock = K.mat_tex("M_cliff_rock", "flora_rock_streak", rough=0.9, tint=(0.78, 0.77, 0.74))
        self.wet = K.mat_tex("M_cliff_rock_wet", "flora_rock_streak", rough=0.35, tint=(0.47, 0.51, 0.55))
        self.boulder = K.mat_tex("M_rock_wet", "ground_rock", rough=0.35, tint=(0.58, 0.62, 0.66))
        self.boulder_dry = K.mat_tex("M_ground_rock", "ground_rock")
        self.moss = K.mat_tex("M_moss", "ground_grass", normal=False, tint=(0.66, 0.74, 0.50))
        self.grass = K.mat_tex("M_ground_grass", "ground_grass", normal=False)
        self.dirt = K.mat_tex("M_ground_dirt", "ground_dirt", normal=False)
        self.dirt_wet = K.mat_tex("M_ground_dirt_wet", "ground_dirt", normal=False, rough=0.4, tint=(0.55, 0.52, 0.50))
        self.bed = K.mat_tex("M_stream_bed", "ground_cobble", rough=0.4, tint=(0.62, 0.68, 0.70))
        self.pebble = K.mat_tex("M_ground_gravel", "ground_sand", normal=False, tint=(0.80, 0.80, 0.76))
        self._fl = {}

    def flow(self, key, name, tex, mode, dv, rough=0.3, alpha_mul=1.0):
        if key not in self._fl:
            m, mp = flow_mat(name, tex, mode, rough, alpha_mul)
            self._fl[key] = m
            self.flows.append((mp, dv))
            if key == "mist":
                m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
        return self._fl[key]

    # şelale gövdesi (arka, yoğun) + ön çizgiler (hızlı) + katı köpük + köpük halkası + serpinti + akarsu
    def sheet(self):
        return self.flow("sheet", "M_water_fall", "wf_sheet", 'BLEND', 4, 0.25)

    def streak(self):
        return self.flow("streak", "M_water_fall_streak", "wf_streak", 'CLIP', 6, 0.3)

    def foam_ring(self):
        return self.flow("foam", "M_water_foam_ring", "wf_foam", 'CLIP', 1, 0.6)

    def mist(self):
        if "mist" not in self._fl:
            m = self.flow("mist", "M_water_mist", "wf_mist", 'BLEND', 1, 1.0, 0.45)
            m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
            m.use_backface_culling = True       # yalnız ön yüz: iç içe kabuk görünmesin
            m.show_transparent_back = False
        return self._fl["mist"]

    def stream(self):
        return self.flow("stream", "M_water_stream", "water_stream", 'BLEND', 2, 0.15)

    def pool(self):
        return self.flow("pool", "M_water_pool", "water_stream", 'BLEND', 1, 0.15)

    def foam_solid(self):
        if "fsolid" not in self._fl:
            self._fl["fsolid"] = K.mat("M_water_foam_solid", (0.95, 0.99, 1.0), rough=0.6)
        return self._fl["fsolid"]


# ================================================================== yardımcılar
def ss(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def box_uv(bm, tile, uvl=None):
    uvl = uvl or bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co
            uv = (c.x, c.y) if ax == 2 else ((c.x, c.z) if ax == 1 else (c.y, c.z))
            l[uvl].uv = (uv[0] / tile, uv[1] / tile)
    return uvl


def resample(pts, step):
    """[(y, z, kind, attrs)] çoklu çizgisini adım uzunluğunda örnekle; köşeler korunur. kind/attrs doğrusal geçer."""
    out = []
    for i in range(len(pts) - 1):
        a = pts[i]; b = pts[i + 1]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        st = step * (3.0 if a[2] == 'base' and b[2] == 'base' else 1.0)
        n = max(1, int(math.ceil(L / st)))
        for k in range(n):
            t = k / n
            att = {kk: a[3].get(kk, 0.0) * (1 - t) + b[3].get(kk, 0.0) * t for kk in set(a[3]) | set(b[3])}
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] if t < 0.5 else b[2], att))
    return out   # kapalı halka: son nokta = ilk nokta olduğundan eklenmez


# ================================================================== uçurum
class Cliff:
    """tiers: yukarıdan aşağı [{'y':dudak y, 'z':dudak z, 'w':şelale genişliği, 'rec':dudak altı oyuk, 'cd':kanal derinliği}].
    z0: en alt (havuz tabanı). back: plato derinliği (dudaktan geri). X: yarı genişlik. s: ölçek (S=1)."""
    def __init__(self, tiers, z0, back, X, s, seed=1, wing=(0.0, 0.0), bulge=0.0, amp=0.5, step=0.6):
        self.t = tiers; self.z0 = z0; self.back = back; self.X = X; self.s = s; self.seed = seed
        self.wing = wing; self.bulge = bulge; self.amp = amp; self.step = step

    def chan(self, x, ti):
        w = self.t[ti]['w']; e = 0.25 * w
        return 1.0 - ss(w / 2 - 0.4 * e, w / 2 + 0.6 * e, abs(x))

    def alcove(self, x, ti):
        w = self.t[ti]['w']
        return 1.0 - ss(w / 2, w / 2 + 0.35 * w, abs(x))

    def yshift(self, x):
        xf, k = self.wing
        b = self.bulge
        wb = self.t[0]['w'] * 0.8
        return k * max(0.0, abs(x) - xf) ** 2 - b * max(0.0, 1 - (x / wb) ** 2)

    def water_z(self, ti):
        t = self.t[ti]
        return t['z'] - t['cd'] * 0.35

    def tier_of_z(self, z):
        for i, t in enumerate(self.t):
            lo = self.t[i + 1]['z'] if i + 1 < len(self.t) else self.z0
            if lo - 0.5 < z <= t['z'] + 1.0:
                return i
        return len(self.t) - 1

    def profile(self):
        s = self.s; P = []
        n = len(self.t)
        last = self.t[-1]
        P.append((last['y'] + last['rec'] * 0.6 - 2.0 * s, self.z0 - 1.5 * s, 'base', {}))
        for i in range(n - 1, -1, -1):
            t = self.t[i]; y = t['y']; z = t['z']; rec = t['rec']
            zl = self.z0 if i == n - 1 else self.t[i + 1]['z']
            h = z - zl
            T = {'tier': float(i)}
            P.append((y + rec * 0.6, zl, 'face', dict(T, al=1.0, dip=1.0 if i < n - 1 else 0.0)))
            P.append((y + rec, zl + h * 0.35, 'face', dict(T, al=1.0)))
            P.append((y + rec * 0.55, z - h * 0.14, 'face', dict(T, al=0.6)))
            P.append((y - 0.15 * s, z - min(0.9 * s, h * 0.08), 'lip', dict(T, al=0.0, dip=0.5)))
            P.append((y + 0.25 * s, z, 'top', dict(T, dip=0.55)))
            if i > 0:
                up = self.t[i - 1]
                P.append(((y + up['y'] + up['rec'] * 0.6) / 2, z, 'top', dict(T, dip=1.0)))
            else:
                P.append((y + 1.5 * s, z, 'top', dict(T, dip=1.0)))
                P.append((y + self.back, z, 'top', dict(T, dip=1.0)))
                # arka kenar: plato yüksekliğinde arazi / yukarı dere bağlantısı (oyunda yamaç araziye gömülür);
                # görünen kısmı yontuk kaya
                hb = z - self.z0
                P.append((y + self.back + 0.08 * hb, z - 0.5 * hb, 'face', dict(T, al=0.0)))
                P.append((y + self.back + 0.15 * hb, -0.5 * s, 'face', dict(T, al=0.0)))
                P.append((y + self.back + 0.15 * hb, self.z0 - 1.5 * s, 'base', {}))
        P.append(P[0])
        return resample(P, self.step)

    def build(self, root, M, name="cliff"):
        s = self.s
        prof = self.profile()
        nX = max(8, int(2 * self.X / self.step))
        xs = [-self.X + 2 * self.X * i / nX for i in range(nX + 1)]
        bm = bmesh.new()
        Mn = len(prof)
        nrm2 = []
        for j in range(Mn):
            a = prof[j - 1]; b = prof[(j + 1) % Mn]
            ty, tz = b[0] - a[0], b[1] - a[1]
            L = math.hypot(ty, tz) or 1
            nrm2.append((-tz / L, ty / L))
        sd = Vector((self.seed * 7.13, self.seed * 3.1, 0))
        grid = []
        for x in xs:
            col = []
            ys = self.yshift(x)
            for j, (y, z, kind, att) in enumerate(prof):
                ti = int(round(att.get('tier', 0)))
                ny, nz = nrm2[j]
                c = self.chan(x, ti)
                dz = -self.t[ti]['cd'] * att.get('dip', 0.0) * c
                dy = self.t[ti]['rec'] * 0.9 * att.get('al', 0.0) * self.alcove(x, ti)
                amp = {'face': 1.0, 'lip': 0.6, 'top': 0.45, 'base': 0.0}[kind] * self.amp
                p = Vector((x, y + ys + dy, z + dz))
                if p.z > 0:      # uçlara doğru omuz alçalır (kesik uç küçülür, tepe gibi biter)
                    p.z *= 1 - 0.55 * ss(0.55 * self.X, self.X, abs(x))
                big = noise.noise(p * (0.07 / s) + sd)
                small = noise.noise(p * (0.30 / s) + sd * 2.0)
                d = amp * (0.9 * big + 0.3 * small)
                if kind in ('face', 'lip'):
                    # anime kaya: yatay katman blokları (her bant kendi derinliğinde) + dikey çatlak olukları
                    bh = 1.7 * s
                    band = math.floor((p.z + 0.6 * s * noise.noise(Vector((p.x * 0.12 / s, 0, self.seed)))) / bh)
                    d += amp * 0.9 * noise.noise(Vector((p.x * 0.11 / s + band * 3.7, band * 1.3, self.seed + 2)))
                    cr = noise.noise(Vector((p.x * 0.45 / s, self.seed + 5, band * 0.3)))
                    d -= amp * 0.9 * max(0.0, 1 - abs(cr) * 7)
                if kind == 'face':
                    d -= abs(amp) * 0.25      # yüz hep biraz içeri yontuk (dudak öne çıkar)
                p += Vector((0, ny * d, nz * d))
                col.append(bm.verts.new(p))
            grid.append(col)
        for i in range(nX):
            for j in range(Mn):
                j1 = (j + 1) % Mn
                bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j1], grid[i][j1]))
        for i in (0, nX):
            bm.faces.new(grid[i])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        for f in bm.faces:
            c = f.calc_center_median(); n = f.normal
            ti = self.tier_of_z(c.z)
            under_fall = abs(c.x) < self.t[ti]['w'] / 2 + 1.6 * s
            pool_line = c.z < getattr(self, 'pool_wl', 0.0) + (1.4 + 0.9 * noise.noise(Vector((c.x * 0.3 / s, c.y * 0.3 / s, 7)))) * s
            ledge_line = any(abs(c.z - t['z']) < 1.2 * s and abs(c.x) < t['w'] * 0.75 + 2 * s for t in self.t[1:])
            if n.z > 0.6:
                ch = self.chan(c.x, ti)
                if ch > 0.35 and c.z > self.z0 + 0.5 * s:
                    f.material_index = 3
                else:
                    f.material_index = 2
            elif under_fall or pool_line or ledge_line:
                f.material_index = 1
            else:
                f.material_index = 0
        box_uv(bm, 3.0 * s)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        for m in (M.rock, M.wet, M.moss, M.bed):
            me.materials.append(m)
        o = bpy.data.objects.new(name + "-col", me)
        K._link(o, root)
        return o

    def back_end(self):
        """Arka yamacın zemine indiği y (havuz / zemin örtüsü buraya kadar uzanmalı)."""
        t = self.t[0]
        return t['y'] + self.back + 0.15 * (t['z'] - self.z0)

    def lip_point(self, ti, x):
        t = self.t[ti]
        return Vector((x, t['y'] + self.yshift(x) - 0.2 * self.s, self.water_z(ti)))


# ================================================================== su perdesi
def fall_sheet(root, M, name, cliff, ti, x0, x1, z_end, throw, spread=0.12, ncol=10, nrow=16, fold=0.15,
               seed=0, layers=True, crest_back=0.8):
    """Gerçek eğri perde: dudak yayı (cliff.yshift), atış eğrisi y = -throw*sqrt(t), aşağıda yayılma, dikey kıvrımlar.
    İki katman: arka gövde (wf_sheet, yarı saydam) + öndeki hızlı çizgiler (wf_streak). UV v = yay uzunluğu (m)."""
    s = cliff.s
    rnd = random.Random(seed)
    tile_w = 2.0 * s; tile_h = 4.0 * s
    xc = (x0 + x1) / 2
    ph = rnd.uniform(0, 6.28)
    objs = []
    for layer, mat, off, wsc in ((0, M.sheet(), 0.0, 1.0), (1, M.streak(), -0.10 * s, 0.97)):
        if layer == 1 and not layers:
            continue
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
        cols = []
        for i in range(ncol + 1):
            u = i / ncol
            x = x0 + (x1 - x0) * u
            x = xc + (x - xc) * wsc
            lp = cliff.lip_point(ti, x)
            z0 = lp.z
            pts = [Vector((x, lp.y + crest_back * s, z0 + 0.02 * s))]
            for j in range(nrow + 1):
                t = (j / nrow) ** 1.5
                z = z0 - (z0 - z_end) * t
                yy = lp.y - throw * math.sqrt(t)
                fx = fold * s * (0.25 + 0.75 * math.sqrt(t)) * (math.sin(x * 2.1 / s + ph) * 0.7 + math.sin(x * 5.3 / s + ph * 2) * 0.3)
                edge = 1 - abs(2 * u - 1)
                xx = xc + (x - xc) * (1 + spread * t)
                if i in (0, ncol):
                    xx += (1 if i == ncol else -1) * s * 0.25 * t * noise.noise(Vector((x, j * 0.7, seed)))
                pts.append(Vector((xx, yy + fx + off - 0.05 * s * edge, z)))
            cols.append(pts)
        verts = []; arcs = []
        for pts in cols:
            L = 0; vs = []; al = []
            for k, p in enumerate(pts):
                if k:
                    L += (p - pts[k - 1]).length
                vs.append(bm.verts.new(p)); al.append(L)
            verts.append(vs); arcs.append(al)
        for i in range(ncol):
            for k in range(len(verts[0]) - 1):
                f = bm.faces.new((verts[i][k], verts[i + 1][k], verts[i + 1][k + 1], verts[i][k + 1]))
                for l, (ii, kk) in zip(f.loops, ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))):
                    l[uvl].uv = (verts[ii][kk].co.x / tile_w + layer * 0.37, arcs[ii][kk] / tile_h)
        me = bpy.data.meshes.new(name + "_%d" % layer); bm.to_mesh(me); bm.free()
        me.materials.append(mat)
        for p in me.polygons:
            p.use_smooth = True
        o = bpy.data.objects.new(name + ("_body" if layer == 0 else "_streak"), me)
        K._link(o, root); objs.append(o)
    return objs


def strands(root, M, name, cliff, ti, xs, z_end, throw, width, seed=0):
    """Perde kenarından kopan ince su lifleri (kenar düzensizliği)."""
    rnd = random.Random(seed)
    out = []
    for k, x in enumerate(xs):
        w = width * rnd.uniform(0.6, 1.2)
        out += fall_sheet(root, M, "%s_%d" % (name, k), cliff, ti, x - w / 2, x + w / 2, z_end + rnd.uniform(0, 0.4) * cliff.s,
                          throw * rnd.uniform(0.5, 0.9), spread=0.3, ncol=2, nrow=12, fold=0.05, seed=seed + k, layers=False)
    return out


# ================================================================== köpük + serpinti
def foam_ring(root, M, name, c, rx, ry, z, s, n_ang=28, seed=0):
    """Çarpma köpüğü: içte kabarık katı köpük tepeciği (kaynayan su), dışta dışa kayan alfa kesimli köpük halkası."""
    c = Vector(c)
    rnd = random.Random(seed)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    rings = []
    RS = (0.35, 0.6, 0.82, 1.0, 1.18)
    for r in RS:
        ring = []
        for k in range(n_ang):
            a = 2 * math.pi * k / n_ang
            jit = 1 + 0.12 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, seed + r)))
            ring.append(bm.verts.new(c + Vector((math.cos(a) * rx * r * jit, math.sin(a) * ry * r * jit, z + 0.03 * s))))
        rings.append(ring)
    uk = max(4, int(round(2 * math.pi * (rx + ry) / 2 / (2.0 * s))))
    for i in range(len(RS) - 1):
        for k in range(n_ang):
            k1 = (k + 1) % n_ang
            f = bm.faces.new((rings[i][k], rings[i][k1], rings[i + 1][k1], rings[i + 1][k]))
            u0 = k / n_ang * uk; u1 = (k + 1) / n_ang * uk
            v0 = RS[i] * (rx + ry) / 2 / (2.0 * s); v1 = RS[i + 1] * (rx + ry) / 2 / (2.0 * s)
            for l, uv in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                l[uvl].uv = uv
    me = bpy.data.meshes.new(name + "_ring"); bm.to_mesh(me); bm.free()
    me.materials.append(M.foam_ring())
    o1 = bpy.data.objects.new(name + "_ring", me); K._link(o1, root)
    bm = bmesh.new()
    for b in range(14):
        a = rnd.uniform(0, 6.28); rr = rnd.uniform(0, 0.55)
        p = c + Vector((math.cos(a) * rx * rr, math.sin(a) * ry * rr * 0.8, z))
        r = min(rx, ry) * rnd.uniform(0.18, 0.34)
        g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for v in g["verts"]:
            n = v.co.normalized()
            v.co = n * (1 + 0.4 * noise.noise(n * 2.6 + Vector((b, seed, 0))))
            v.co.x *= r * 1.3; v.co.y *= r; v.co.z *= r * rnd.uniform(0.4, 0.6)
            v.co += p
            v.co.z = max(v.co.z, z - 0.25 * s)
    me = bpy.data.meshes.new(name + "_boil"); bm.to_mesh(me); bm.free()
    me.materials.append(M.foam_solid())
    o2 = bpy.data.objects.new(name + "_boil", me); K._link(o2, root)
    return [o1, o2]


def mist(root, M, name, c, rx, ry, h, s, n=5, seed=0):
    """Serpinti: tabanda geniş, yukarı daralan çok sayıda küçük kabarık bulut (yumuşak, düşük alfa, parlamasız);
    doku yukarı kayar (yükselen buğu)."""
    c = Vector(c)
    rnd = random.Random(seed)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    for i in range(n * 3):
        t = rnd.random() ** 1.6
        zc = c.z + h * (0.05 + 0.8 * t)
        spread = (1.0 - 0.5 * t)
        p = c + Vector((rnd.uniform(-1, 1) * rx * spread, rnd.uniform(-0.6, 0.9) * ry * spread - 0.25 * ry * t, 0))
        p.z = zc
        r = min(rx, ry) * rnd.uniform(0.35, 0.6) * (1 - 0.35 * t)
        g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for v in g["verts"]:
            nn = v.co.normalized()
            v.co = nn * (1 + 0.4 * noise.noise(nn * 2.2 + Vector((i * 3.3, seed, 0))))
            v.co.x *= r * 1.4; v.co.y *= r; v.co.z *= r * 0.8
            v.co += p
    tile = 3.0 * s
    for f in bm.faces:
        for l in f.loops:
            co = l.vert.co
            l[uvl].uv = (co.x / tile + co.y / tile * 0.5, (co.z - c.z) / tile)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(M.mist())
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me); K._link(o, root)
    return o


def bank_rocks(root, M, name, cliff, ti, y_from, y_to, n, seed=0, size=(0.8, 1.6)):
    """Kanal kıyısı / dudak yanı kayaları: suyun iki yanında, kısmen kıyıya gömülü; dudak yanındakiler ıslak."""
    rnd = random.Random(seed)
    t = cliff.t[ti]; s = cliff.s
    out = []
    for k in range(n):
        sg = -1 if k % 2 else 1
        y = y_from + (y_to - y_from) * (k / max(1, n - 1)) + rnd.uniform(-0.5, 0.5) * s
        x = sg * (t['w'] / 2 + rnd.uniform(0.05, 0.35) * t['w'])
        sz = s * rnd.uniform(*size)
        z = t['z'] - t['cd'] * 0.5 * cliff.chan(x, ti)
        out.append(N.rock_obj(root, "%s%d" % (name, k), (sz * 1.3, sz, sz * 0.75), seed * 17 + k,
                              (x, y + cliff.yshift(x), z), rnd.uniform(0, 6.28), M.boulder, M.moss,
                              tile=sz * 1.5, sink=0.3, moss_dot=0.65))
    return out


# ================================================================== havuz
def pool(root, M, name, cliff, yc, rx, ry, depth, wl, X, y0, y1, s, outlet_w, step=0.5, seed=0, rocks=12):
    """Çanak havuz zemini (x -X..X, y y0..y1), -Y yönüne çıkış oluğu, su yüzeyi (wl), kıyı taşları."""
    def zf(x, y):
        e = math.sqrt((x / rx) ** 2 + ((y - yc) / ry) ** 2)
        e += 0.08 * noise.noise(Vector((x * 0.3 / s, y * 0.3 / s, seed)))
        d1 = depth * (1 - ss(0.45, 1.0, e))
        d2 = 0.0
        if y < yc:
            d2 = (depth * 0.45) * (1 - ss(0.55, 1.0, abs(x) / outlet_w))
        z = -max(d1, d2)
        z += 0.06 * s * noise.noise(Vector((x * 0.7 / s, y * 0.7 / s, seed + 4)))
        return z
    nx = int(2 * X / step); ny = int((y1 - y0) / step)
    bm = bmesh.new()
    G = [[bm.verts.new((-X + 2 * X * i / nx, y0 + (y1 - y0) * j / ny, zf(-X + 2 * X * i / nx, y0 + (y1 - y0) * j / ny)))
          for i in range(nx + 1)] for j in range(ny + 1)]
    wet_faces = []
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
            zs = [v.co.z for v in f.verts]
            zmin = min(zs); zm = sum(zs) / 4
            f.material_index = 0 if zm < wl - 0.1 * s else (1 if zm < wl + 0.16 * s else 2)
            if zmin < wl:
                wet_faces.append((i, j))
    bm.normal_update()
    box_uv(bm, 3.0 * s)
    me = bpy.data.meshes.new(name + "_ground"); bm.to_mesh(me); bm.free()
    for m in (M.bed, M.dirt_wet, M.grass):
        me.materials.append(m)
    g = bpy.data.objects.new(name + "_ground-col", me); K._link(g, root)
    # su yüzü: yalnız suya değen hücreler; v = -y (çıkışa doğru akar)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    vmap = {}
    def V(i, j):
        if (i, j) not in vmap:
            vmap[(i, j)] = bm.verts.new((-X + 2 * X * i / nx, y0 + (y1 - y0) * j / ny, wl))
        return vmap[(i, j)]
    tile = 4.0 * s
    for (i, j) in wet_faces:
        f = bm.faces.new((V(i, j), V(i + 1, j), V(i + 1, j + 1), V(i, j + 1)))
        for l in f.loops:
            l[uvl].uv = (l.vert.co.x / tile, -l.vert.co.y / tile)
    me = bpy.data.meshes.new(name + "_water"); bm.to_mesh(me); bm.free()
    me.materials.append(M.pool())
    w = bpy.data.objects.new(name + "_water", me); K._link(w, root)
    # kıyı taşları: su çizgisinde halka (uçurum tarafı ve çıkış ağzı hariç) + suyun içinde birkaç ıslak kaya
    rnd = random.Random(seed + 9)
    k = 0
    for i in range(rocks):
        a = math.pi * (1.05 + 0.9 * (i + rnd.uniform(-0.3, 0.3)) / rocks) if i < rocks else 0
        a = -math.pi / 2 + (i / rocks - 0.5) * 2 * math.pi * 0.86 + rnd.uniform(-0.12, 0.12)
        if abs(math.sin(a)) > 0.05 and math.sin(a) > 0.55:
            continue
        x = math.cos(a) * rx * 0.92; y = yc + math.sin(a) * ry * 0.92
        if y < yc and abs(x) < outlet_w * 1.3:
            continue
        sz = s * rnd.uniform(0.9, 1.9)
        N.rock_obj(root, "%s_rim%d" % (name, k), (sz * 1.3, sz, sz * 0.8), seed * 31 + k, (x, y, zf(x, y)),
                   rnd.uniform(0, 6.28), M.boulder, M.moss, tile=sz * 1.5, sink=0.3, moss_dot=0.7)
        k += 1
    return g, w, zf


# ================================================================== kanal suyu (plato / ara düzlük)
def channel_water(root, M, name, cliff, ti, y_from, y_to, s, nx=6, ny=8):
    t = cliff.t[ti]
    w = t['w'] / 2 + 0.05 * t['w']
    wz = cliff.water_z(ti)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    G = []
    for j in range(ny + 1):
        y = y_from + (y_to - y_from) * j / ny
        G.append([bm.verts.new((-w + 2 * w * i / nx, y + cliff.yshift(-w + 2 * w * i / nx), wz)) for i in range(nx + 1)])
    tile = 3.0 * s
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
            for l in f.loops:
                l[uvl].uv = (l.vert.co.x / tile, -l.vert.co.y / tile)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(M.stream())
    o = bpy.data.objects.new(name, me); K._link(o, root)
    return o


# ================================================================== çıktı
def lower_preview_ground(z):
    orig = K._scene_for_render

    def f(r):
        sc, lo, hi = orig(r)
        bpy.data.objects["_scale_ground"].location.z = z
        return sc, lo, hi
    K._scene_for_render = f


def export_loop(root, name, M, rig=None, closeups=()):
    """K.finish (görüntü + video; doku kayması videoda oynar) + yakın çekimler + glb'yi tek '<ad>_loop'
    animasyonu ile yeniden aktar (KHR_animation_pointer)."""
    N.animate_flow(M.flows, LOOP, tiles=1.0)
    sc = bpy.context.scene
    sc.frame_start = 0; sc.frame_end = LOOP - 1
    sc.frame_set(0)
    K.finish(root, name)
    for tag, aim, off, lens in closeups:
        N.closeup(name, aim, off, tag, lens=lens)
    glb = os.path.join(K.OUT_GLB, name + ".glb")
    lc = bpy.context.view_layer.layer_collection.children[name]
    bpy.context.view_layer.active_layer_collection = lc
    sc.frame_start = 0; sc.frame_end = LOOP
    for o in list(bpy.data.objects):
        if o.name.startswith("_scale"):
            bpy.data.objects.remove(o, do_unlink=True)
    sc.name = name + "_loop"
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_active_collection=True, export_apply=False, export_yup=True,
                              export_animation_mode='SCENE', export_pointer_animation=True)
    with open(glb, "rb") as fh:
        data = fh.read()
    ln = struct.unpack("<I", data[12:16])[0]
    js = json.loads(data[20:20 + ln])
    rest = data[20 + ln:]
    anims = js.get("animations", [])
    if len(anims) > 1:
        merged = {"name": name + "_loop", "channels": [], "samplers": []}
        for an in anims:
            off = len(merged["samplers"])
            merged["samplers"] += an["samplers"]
            for ch in an["channels"]:
                ch = dict(ch); ch["sampler"] += off
                merged["channels"].append(ch)
        js["animations"] = [merged]
    elif anims:
        anims[0]["name"] = name + "_loop"
    jb = json.dumps(js, separators=(",", ":")).encode("utf-8")
    jb += b" " * ((4 - len(jb) % 4) % 4)
    out = data[:12] + struct.pack("<I", len(jb)) + b"JSON" + jb + rest
    out = out[:8] + struct.pack("<I", len(out)) + out[12:]
    with open(glb, "wb") as fh:
        fh.write(out)
    tris = 0
    for m in js["meshes"]:
        for p in m["primitives"]:
            if "indices" in p:
                tris += js["accessors"][p["indices"]]["count"] // 3
    for an in js.get("animations", []):
        ptrs = [c["target"].get("extensions", {}).get("KHR_animation_pointer", {}).get("pointer") for c in an["channels"]]
        durs = [js["accessors"][s_["input"]].get("max", [0])[0] for s_ in an["samplers"]]
        print("GLB_ANIM", an.get("name"), "channels=%d" % len(an["channels"]), "pointers=%d" % len([p for p in ptrs if p]), "dur=%.3f" % max(durs))
    cols = [nd["name"] for nd in js["nodes"] if nd.get("name", "").endswith("-col")]
    print("GLB_SUMMARY", name, "tris_total=%d" % tris, "col_nodes=%d" % len(cols), "mats=%s" % [(m["name"], m.get("alphaMode", "OPAQUE")) for m in js["materials"]])


# ================================================================== nehir kıyısı modülleri
def bank_profile(d, beach=0.0):
    """Kıyı kesiti (d: su çizgisinden kara yönüne metre; su yüzü z=0). Standart: dik kesikli toprak kıyı;
    beach=1: sığ çakıllı kumsal. Uçlarda beach -> 0 (modüller aynı kesitle birleşir)."""
    if d < 0:
        std = max(-1.9, -0.12 + d * 0.42)
        bch = max(-1.9, -0.06 + d * 0.22)
    else:
        std = -0.12 + 0.95 * ss(0.0, 1.6, d) + 0.25 * ss(1.6, 8.0, d)
        bch = -0.06 + 0.07 * d + 0.25 * ss(6.0, 9.0, d)
    return std * (1 - beach) + bch * beach


class Bank:
    """kind: 'straight' (20 m, +Y), 'curve' (90 derece dış kıyı, su çizgisi yarıçapı R), 'beach' (20 m çakıllı kumsal).
    Kesit her uçta aynı (bank_profile, beach=0) -> modüller uç uca eklenir; d<0 tarafı nehir (su yüzü z=0)."""
    def __init__(self, kind, L=20.0, R=20.0, D0=-6.0, D1=10.0, seed=1):
        self.kind = kind; self.R = R; self.D0 = D0; self.D1 = D1; self.seed = seed
        self.L = R * math.pi / 2 if kind == 'curve' else L

    def P(self, u, d, z):
        if self.kind == 'curve':
            th = u / self.R
            r = self.R + d
            return Vector((-self.R + r * math.cos(th), r * math.sin(th), z))
        return Vector((d, u, z))

    def fade(self, u, w=3.0):
        return ss(0.0, w, u) * ss(0.0, w, self.L - u)

    def beach_k(self, u):
        return self.fade(u, 5.0) if self.kind == 'beach' else 0.0

    def zf(self, u, d):
        f = self.fade(u)
        # kıyı çizgisi ve kesik yüksekliği boyunca dalgalı (uçlarda standart kesite döner)
        d = d - f * 0.55 * noise.noise(Vector((u * 0.13, self.seed, 5.0)))
        z = bank_profile(d, self.beach_k(u))
        if d > 0:
            z *= 1 + f * 0.35 * noise.noise(Vector((u * 0.2, self.seed, 9.0)))
        if d > 0.3:
            z += f * 0.14 * noise.noise(Vector((u * 0.25, d * 0.25, self.seed)))
        else:
            z += f * 0.06 * noise.noise(Vector((u * 0.5, d * 0.5, self.seed + 3)))
        return z

    def wet_d(self, u):
        return 0.75 + 0.25 * noise.noise(Vector((u * 0.4, self.seed, 1.0))) * self.fade(u) + self.fade(u) * 0.55 * noise.noise(Vector((u * 0.13, self.seed, 5.0)))

    def build(self, root, M, name):
        L = self.L
        nu = max(8, int(L / 0.4)); nd = int((self.D1 - self.D0) / 0.3)
        bm = bmesh.new()
        G = []
        for i in range(nu + 1):
            u = L * i / nu
            G.append([bm.verts.new(self.P(u, self.D0 + (self.D1 - self.D0) * j / nd, self.zf(u, self.D0 + (self.D1 - self.D0) * j / nd)))
                      for j in range(nd + 1)])
        for i in range(nu):
            u = L * (i + 0.5) / nu
            bk = self.beach_k(u)
            for j in range(nd):
                d = self.D0 + (self.D1 - self.D0) * (j + 0.5) / nd
                f = bm.faces.new((G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]))
                if d < -0.25:
                    mi = 0                                     # nehir yatağı (çakıl)
                elif d < self.wet_d(u):
                    mi = 1                                     # ıslak çizgi (koyu ıslak toprak)
                elif bk > 0.3 and d < 6.5 * bk + 0.3 * noise.noise(Vector((u * 0.6, d * 0.6, 4))):
                    mi = 3                                     # kumsal çakılı
                elif d < 1.45 and bk < 0.3:
                    mi = 2                                     # kıyı kesiği (toprak)
                else:
                    mi = 4                                     # çim
                f.material_index = mi
        bm.normal_update()
        box_uv(bm, 3.0)
        me = bpy.data.meshes.new(name + "_ground"); bm.to_mesh(me); bm.free()
        for m in (M.bed, M.dirt_wet, M.dirt, M.pebble, M.grass):
            me.materials.append(m)
        g = bpy.data.objects.new(name + "_ground-col", me); K._link(g, root)
        # su: nehir şeridi (d D0..0,7 -> kıyıya gömülür), v = akış boyunca yay uzunluğu (su çizgisinde)
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
        wd = [self.D0 + (0.7 - self.D0) * j / 10 for j in range(11)]
        W_ = [[bm.verts.new(self.P(L * i / nu, d, 0.0)) for d in wd] for i in range(nu + 1)]
        tile = 3.0
        for i in range(nu):
            for j in range(10):
                f = bm.faces.new((W_[i][j], W_[i][j + 1], W_[i + 1][j + 1], W_[i + 1][j]))
                for l, (ii, jj) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))):
                    l[uvl].uv = (wd[jj] / tile, L * ii / nu / tile)
        me = bpy.data.meshes.new(name + "_water"); bm.to_mesh(me); bm.free()
        me.materials.append(M.stream())
        w = bpy.data.objects.new(name + "_water", me); K._link(w, root)
        # kıyı köpük çizgisi (anime: su kenarında ince beyaz şerit), akışla kayar
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
        rows = []
        for i in range(nu + 1):
            u = L * i / nu
            dd = -0.05 + 0.06 * noise.noise(Vector((u * 0.7, 2, self.seed)))
            rows.append((bm.verts.new(self.P(u, dd - 0.38, 0.012)), bm.verts.new(self.P(u, dd + 0.02, 0.012)), u))
        for i in range(nu):
            a, b, u0 = rows[i]; c, d_, u1 = rows[i + 1]
            f = bm.faces.new((a, b, d_, c))
            for l, uv in zip(f.loops, ((0, u0 / 2.0), (0.2, u0 / 2.0), (0.2, u1 / 2.0), (0, u1 / 2.0))):
                l[uvl].uv = uv
        me = bpy.data.meshes.new(name + "_shore_foam"); bm.to_mesh(me); bm.free()
        me.materials.append(M.foam_ring())
        o = bpy.data.objects.new(name + "_shore_foam", me); K._link(o, root)
        return g

    def rocks(self, root, M, name, n_edge=6, n_bank=3, n_pebble=0, seed=0):
        rnd = random.Random(seed)
        k = 0
        for i in range(n_edge):        # su çizgisinde yarı batık kayalar
            u = self.L * (i + rnd.uniform(0.15, 0.85)) / n_edge
            d = rnd.uniform(-0.6, 0.5)
            sz = rnd.uniform(0.5, 1.3)
            N.rock_obj(root, "%s_edge%d" % (name, k), (sz * 1.3, sz, sz * 0.75), seed * 13 + k, self.P(u, d, self.zf(u, d)),
                       rnd.uniform(0, 6.28), M.boulder, M.moss, tile=sz * 1.5, sink=0.3, moss_dot=0.7)
            k += 1
        for i in range(n_bank):        # kıyı üstünde büyük kayalar
            u = self.L * (i + rnd.uniform(0.2, 0.8)) / n_bank
            d = rnd.uniform(2.5, 7.5)
            sz = rnd.uniform(1.0, 2.0)
            N.rock_obj(root, "%s_bank%d" % (name, k), (sz * 1.3, sz, sz * 0.8), seed * 13 + k, self.P(u, d, self.zf(u, d)),
                       rnd.uniform(0, 6.28), M.boulder_dry, M.moss, tile=sz * 1.5, sink=0.25, moss_dot=0.62)
            k += 1
        if n_pebble:                   # kumsal çakılları: küçük, çarpışmasız (ayak altında yürünür), tek mesh
            bm = bmesh.new()
            for i in range(n_pebble):
                u = rnd.uniform(2.0, self.L - 2.0)
                d = rnd.uniform(-0.5, 6.0 * self.beach_k(u))
                sz = rnd.uniform(0.12, 0.38)
                pb = N.rock_mesh((sz * 1.3, sz, sz * 0.6), seed * 7 + i, cuts=4, sub=1)
                bmesh.ops.rotate(pb, cent=(0, 0, 0), matrix=Matrix.Rotation(rnd.uniform(0, 6.28), 3, 'Z'), verts=pb.verts)
                bmesh.ops.translate(pb, vec=self.P(u, d, self.zf(u, d) - sz * 0.2), verts=pb.verts)
                me = bpy.data.meshes.new("_tmp"); pb.to_mesh(me); pb.free()
                bm.from_mesh(me); bpy.data.meshes.remove(me)
            bm.normal_update()
            box_uv(bm, 0.6)
            me = bpy.data.meshes.new(name + "_pebbles"); bm.to_mesh(me); bm.free()
            me.materials.append(M.boulder_dry)
            o = bpy.data.objects.new(name + "_pebbles", me); K._link(o, root)

    def plants(self, root, M, name, n_reed=8, n_tuft=14, seed=0):
        """Sazlar (su çizgisinde, suya eğik) + çim tutamları (kıyı üstünde): gerçek yaprak geometrisi, kemikle salınır."""
        import _prop_anim as A
        rnd = random.Random(seed)
        m_reed = N.vc_mat("M_reed", (0.44, 0.62, 0.28))
        m_cat = K.mat("M_cattail", (0.42, 0.27, 0.16))
        m_gr = N.vc_mat("M_grass_blade", (0.42, 0.66, 0.30))
        mb = N.MB()
        rig = A.Rig(root, name)
        rig.bone("root", (0, 0, -1.0), (0, 0, -0.7))
        spots = []
        for i in range(n_reed):
            u = self.L * (i + rnd.uniform(0.1, 0.9)) / n_reed
            spots.append((u, rnd.uniform(-0.25, 0.45), 'reed'))
        for i in range(n_tuft):
            u = self.L * (i + rnd.uniform(0.1, 0.9)) / n_tuft
            bk = self.beach_k(u)
            spots.append((u, rnd.uniform(1.4 + 6.5 * bk, 9.0), 'tuft'))
        for k, (u, d, kind) in enumerate(spots):
            base = self.P(u, d, self.zf(u, d))
            water_dir = (self.P(u, d - 1, 0) - self.P(u, d, 0)).normalized()
            bn = "%s%d" % (kind, k)
            h = 1.2 if kind == 'reed' else 0.45
            rig.bone(bn, tuple(base), tuple(base + Vector((0, 0, h))), "root")
            wf = lambda t, bn=bn: {bn: min(1.0, t) ** 1.3, "root": 1 - min(1.0, t) ** 1.3}
            nb = 12 if kind == 'reed' else 16
            for i in range(nb):
                a = rnd.uniform(0, 6.28); rr = rnd.uniform(0, 0.22 if kind == 'reed' else 0.15)
                p = base + Vector((math.cos(a) * rr, math.sin(a) * rr, -0.04))
                dd = Vector((math.cos(a), math.sin(a), 0)) + (water_dir * 0.6 if kind == 'reed' else Vector())
                tone = rnd.choice((1.0, 0.88, 0.76))
                if kind == 'reed':
                    N.blade(mb, p, dd, rnd.uniform(0.7, 1.3), rnd.uniform(0.03, 0.045), rnd.uniform(0.15, 0.35), 0, wf,
                            (0.40 * tone, 0.46 * tone, 0.36 * tone), (tone, tone * 1.02, tone * 0.95))
                else:
                    N.blade(mb, p, dd, rnd.uniform(0.35, 0.7), rnd.uniform(0.035, 0.06), rnd.uniform(0.3, 0.6), 2, wf,
                            (0.45 * tone, 0.55 * tone, 0.40 * tone), (tone, tone * 1.05, tone * 0.9))
            if kind == 'reed':
                for i in range(2):     # kamış başı (koyu kahve) + sapı
                    p = base + Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), -0.04))
                    hh = rnd.uniform(1.0, 1.35)
                    N.tube(mb, [p, p + Vector((0, 0, hh))], [0.008, 0.006], 0, segs=3, u_rep=1, v_len=1,
                           wfn=lambda ii, t, q, wf=wf: wf(t), cap_end=False)
                    N.tube(mb, [p + Vector((0, 0, hh * 0.78)), p + Vector((0, 0, hh * 0.93))], [0.022, 0.022], 1, segs=6,
                           u_rep=1, v_len=1, wfn=lambda ii, t, q, wf=wf: wf(0.85))
        rig.done()
        o = mb.build(root, name + "_plants", [m_reed, m_cat, m_gr])
        rig._attach(o)
        names = [b.name for b in rig.obj.pose.bones if b.name != "root"]
        rig.animate(LOOP, lambda f, p: {b: N.wind_rot(p, 4.0 if b.startswith('reed') else 6.0, i * 1.1, 1, 3, 0.3)
                                         for i, b in enumerate(names)})
        return rig, mb.tris()
