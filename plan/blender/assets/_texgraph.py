"""Doku kütüphanesi için düğüm grafiği kurucusu + Cycles EMIT bake (tex_library.py kullanır).

Tüm desenler UV (0..1) üstünde DÖNEMLİ kurulur -> dikişsiz döşeme:
- noise / voronoi4: UV düz Clifford torusuna gömülür (4B gürültü: x,y,z = vektör, w = W) -> u=0 ile u=1 aynı nokta.
- pvor: 3x3 komşuluklu, hücre indisleri mod N sarılmış kendi Voronoi'm (eşit boylu taş / plaka).
- cells: tam sayılı satır/sütun tuğla ızgarası (satır sayısı çift -> şaşırtma da sarılır).
Renkler sRGB sayıları olarak doğrudan taşınır (Non-Color bake, dönüşüm yok).
"""
import bpy, math
import numpy as np

TAU = 2 * math.pi
Sock = bpy.types.NodeSocket


class G:
    def __init__(self, mat):
        self.mat = mat
        self.nt = mat.node_tree
        for n in list(self.nt.nodes):
            self.nt.nodes.remove(n)
        tc = self.nt.nodes.new("ShaderNodeTexCoord")
        sp = self.nt.nodes.new("ShaderNodeSeparateXYZ")
        self.nt.links.new(tc.outputs["UV"], sp.inputs[0])
        self.u, self.v = sp.outputs[0], sp.outputs[1]
        em = self.nt.nodes.new("ShaderNodeEmission")
        out = self.nt.nodes.new("ShaderNodeOutputMaterial")
        self.nt.links.new(em.outputs[0], out.inputs[0])
        self.em = em

    # --- temel
    def put(self, sock, val):
        if isinstance(val, Sock):
            self.nt.links.new(val, sock)
        elif isinstance(val, (tuple, list)) and len(val) == 3 and sock.type == 'RGBA':
            sock.default_value = (*val, 1)
        else:
            sock.default_value = val

    def m(self, op, a, b=0.0, c=0.0, clamp=False):
        n = self.nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        self.put(n.inputs[0], a); self.put(n.inputs[1], b); self.put(n.inputs[2], c)
        return n.outputs[0]

    def add(self, a, b): return self.m('ADD', a, b)
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def mul(self, a, b): return self.m('MULTIPLY', a, b)
    def mad(self, a, b, c): return self.m('MULTIPLY_ADD', a, b, c)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def floor(self, a): return self.m('FLOOR', a)
    def fract(self, a): return self.m('FRACT', a)
    def fmod(self, a, b): return self.m('FLOORED_MODULO', a, b)
    def clamp01(self, a): return self.m('ADD', a, 0.0, clamp=True)
    def smooth(self, e0, e1, x):
        n = self.nt.nodes.new("ShaderNodeMapRange"); n.interpolation_type = 'SMOOTHSTEP'
        self.put(n.inputs[0], x); n.inputs[1].default_value = e0; n.inputs[2].default_value = e1
        n.inputs[3].default_value = 0; n.inputs[4].default_value = 1
        return n.outputs[0]

    def comb(self, x, y, z):
        n = self.nt.nodes.new("ShaderNodeCombineXYZ")
        self.put(n.inputs[0], x); self.put(n.inputs[1], y); self.put(n.inputs[2], z)
        return n.outputs[0]

    def sep_rgb(self, col):
        n = self.nt.nodes.new("ShaderNodeSeparateColor")
        self.put(n.inputs[0], col)
        return n.outputs[0], n.outputs[1], n.outputs[2]

    # --- dönemli gürültü
    def tor(self, u, v, nu, nv, seed=0.0):
        a = self.mul(u, TAU); b = self.mul(v, TAU)
        ru, rv = nu / TAU, nv / TAU
        x = self.mad(self.m('COSINE', a), ru, seed * 13.7)
        y = self.mad(self.m('SINE', a), ru, seed * 7.3)
        z = self.mad(self.m('COSINE', b), rv, seed * 3.1)
        w = self.mad(self.m('SINE', b), rv, seed * 5.9)
        return self.comb(x, y, z), w

    def noise(self, nu, nv=None, detail=2.0, rough=0.5, seed=0.0, dist=0.0, u=None, v=None, color=False):
        nv = nu if nv is None else nv
        vec, w = self.tor(self.u if u is None else u, self.v if v is None else v, nu, nv, seed)
        n = self.nt.nodes.new("ShaderNodeTexNoise"); n.noise_dimensions = '4D'
        self.put(n.inputs["Vector"], vec); self.put(n.inputs["W"], w)
        n.inputs["Scale"].default_value = 1.0
        n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
        n.inputs["Distortion"].default_value = dist
        return n.outputs["Color"] if color else n.outputs["Fac"]

    def white(self, x, y, z=0.0):
        n = self.nt.nodes.new("ShaderNodeTexWhiteNoise"); n.noise_dimensions = '3D'
        self.put(n.inputs[0], self.comb(x, y, z))
        return n.outputs["Value"], n.outputs["Color"]

    def pvor(self, nu, nv=None, jit=0.9, seed=0.0, u=None, v=None):
        """Dönemli 2B Voronoi: (F1, F2-F1 kenar, hücre rastgele 0..1, hücre rengi)."""
        nv = nu if nv is None else nv
        U = self.mul(self.u if u is None else u, nu); V = self.mul(self.v if v is None else v, nv)
        fu, fv = self.floor(U), self.floor(V)
        F1 = None; F2 = None; ID = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                cx = self.add(fu, dx); cy = self.add(fv, dy)
                wx = self.fmod(cx, nu); wy = self.fmod(cy, nv)
                _, col = self.white(wx, wy, seed + 0.123)
                rx, ry, rz = self.sep_rgb(col)
                px = self.add(cx, self.mad(rx, jit, 0.5 - jit / 2))
                py = self.add(cy, self.mad(ry, jit, 0.5 - jit / 2))
                ddx = self.sub(U, px); ddy = self.sub(V, py)
                d = self.m('SQRT', self.add(self.mul(ddx, ddx), self.mul(ddy, ddy)))
                if F1 is None:
                    F1, F2, ID = d, 1e3, rz
                else:
                    sel = self.lt(d, F1)
                    F2 = self.mn(self.mx(F1, d), F2)
                    ID = self.mix_f(sel, ID, rz)
                    F1 = self.mn(F1, d)
        return F1, self.sub(F2, F1), ID

    def mix_f(self, t, a, b):
        n = self.nt.nodes.new("ShaderNodeMix"); n.data_type = 'FLOAT'; n.clamp_factor = True
        self.put(n.inputs[0], t); self.put(n.inputs[2], a); self.put(n.inputs[3], b)
        return n.outputs[0]

    def cells(self, C, R, stagger=0.5, u=None, v=None, seed=0.0):
        """Tuğla ızgarası: (fx, fy, kenar uzaklığı [tile birimi, x/C y/R], hücre rastgele, satır indisi)."""
        U = self.mul(self.u if u is None else u, 1.0); V = self.v if v is None else v
        y = self.mul(V, R); iy = self.floor(y); fy = self.sub(y, iy)
        off = self.mul(self.fmod(iy, 2), stagger)
        x = self.add(self.mul(U, C), off); ix = self.floor(x); fx = self.sub(x, ix)
        ixw = self.fmod(ix, C); iyw = self.fmod(iy, R)
        r, col = self.white(ixw, iyw, seed + 0.5)
        ex = self.mul(self.mn(fx, self.sub(1, fx)), 1.0 / C)
        ey = self.mul(self.mn(fy, self.sub(1, fy)), 1.0 / R)
        return fx, fy, self.mn(ex, ey), r, iyw, col, ex, ey

    # --- renk
    def ramp(self, fac, stops, interp='CONSTANT'):
        """stops: [(konum, (r,g,b))...] sRGB sayıları."""
        n = self.nt.nodes.new("ShaderNodeValToRGB")
        cr = n.color_ramp; cr.interpolation = interp
        while len(cr.elements) < len(stops):
            cr.elements.new(0.5)
        for e, (p, c) in zip(cr.elements, stops):
            e.position = p; e.color = (*c, 1)
        self.put(n.inputs[0], fac)
        return n.outputs[0]

    def mix(self, t, a, b, blend='MIX'):
        n = self.nt.nodes.new("ShaderNodeMix"); n.data_type = 'RGBA'; n.blend_type = blend; n.clamp_result = True
        self.put(n.inputs[0], t); self.put(n.inputs[6], a); self.put(n.inputs[7], b)
        return n.outputs[2]

    def shade(self, col, k):
        """renk * k (k soket/float)."""
        return self.mix(1.0, col, self.comb(k, k, k), 'MULTIPLY')

    def tint(self, col, rgb, amt):
        return self.mix(amt, col, rgb)


# ------------------------------------------------------------------ bake
_plane = None


def plane():
    global _plane
    if _plane is None:
        bpy.ops.mesh.primitive_plane_add(size=2)
        _plane = bpy.context.object
    return _plane


def setup_cycles(samples=4):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = False
    sc.render.bake.margin = 0
    sc.view_settings.view_transform = 'Standard'


def bake(g, sock, res, kind='color'):
    """sock'u emisyona bağla, res x res float görüntüye pişir, numpy (H,W,4) döndür (satır 0 = alt)."""
    p = plane()
    p.data.materials.clear(); p.data.materials.append(g.mat)
    if kind == 'color':
        g.nt.links.new(sock, g.em.inputs["Color"])
    else:
        g.nt.links.new(sock, g.em.inputs["Color"])  # float -> gri
    img = bpy.data.images.new("bk", res, res, float_buffer=True, alpha=True)
    img.colorspace_settings.name = 'Non-Color'
    tn = g.nt.nodes.new("ShaderNodeTexImage"); tn.image = img
    g.nt.nodes.active = tn
    bpy.ops.object.select_all(action='DESELECT')
    p.select_set(True); bpy.context.view_layer.objects.active = p
    bpy.ops.object.bake(type='EMIT', margin=0)
    a = np.empty(res * res * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    g.nt.nodes.remove(tn)
    bpy.data.images.remove(img)
    return a.reshape(res, res, 4)


def save_png(arr, path, alpha=False):
    """arr (H,W,3|4) 0..1 sRGB sayıları, satır 0 = alt (Blender düzeni)."""
    h, w = arr.shape[:2]
    out = np.ones((h, w, 4), dtype=np.float32)
    out[..., :arr.shape[2] if arr.shape[2] <= 4 else 4] = np.clip(arr[..., :4], 0, 1)
    if not alpha:
        out[..., 3] = 1
    img = bpy.data.images.new("sv", w, h, alpha=True)
    img.colorspace_settings.name = 'sRGB'
    img.pixels.foreach_set(out.ravel())
    img.filepath_raw = path; img.file_format = 'PNG'
    img.save()
    bpy.data.images.remove(img)


def normal_from_height(h, strength=4.0, out_res=512):
    """h (H,W) 0..1, dönemli sarılarak (np.roll) -> dikişsiz OpenGL normal (Godot, Y+)."""
    H = h.shape[0]
    f = H // out_res
    if f > 1:
        h = h.reshape(out_res, f, out_res, f).mean(axis=(1, 3))
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * out_res / 64.0
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * out_res / 64.0   # satır yukarı = +v
    n = np.dstack([-dx * strength, -dy * strength, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5
