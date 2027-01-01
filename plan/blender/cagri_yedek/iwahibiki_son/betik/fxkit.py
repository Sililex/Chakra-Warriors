"""Teknik efekt kiti: her efekt tek ag + bicim anahtari dizisi (oyundaki fx okuyucusuyla ayni yol) + kendi boyali dokusu.
Burada hazir efekt YOK; yalniz ag sablonu / doku fircasi / cikis yardimcilari. Sekil ve hareket her teknigin kendi islevinde."""
from ortak import *

FXL = {}


def fx(name, clip, anchor, n, release=None, step=2, notes="", cam=None, kay=None, hold=None, normals=False, loop=False, uzak=20):
    def deco(fn):
        FXL[name] = dict(fn=fn, clip=clip, anchor=anchor, n=n, release=release, step=step, notes=notes, cam=cam, kay=kay, hold=hold, normals=normals, loop=loop, uzak=uzak); return fn
    return deco


def w01(f, a, b):
    return min(1.0, max(0.0, (f - a) / max(1e-6, b - a)))


def ss(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)


def eo(t, p=3):
    """hizli baslar, yavas biter"""
    return 1 - (1 - min(1.0, max(0.0, t))) ** p


class Sq:
    """parca listesi: sablon (n kose, ucgen, uv) + kare -> (N,3)"""
    def __init__(self, n, step):
        self.n = n; self.step = step; self.it = []; self.mats = []

    def add(self, T, uv, fn, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        self.it.append((np.asarray(T, int), np.asarray(uv, float), fn, self.mats.index(mat)))

    def build(self, name):
        ts = list(range(0, self.n + 1, self.step)); ts += [self.n] if ts[-1] != self.n else []
        off = 0; Ts = []; UV = []; MI = []
        for T, uv, fn, mi in self.it:
            Ts.append(T + off); UV.append(uv); MI += [mi] * len(T); off += len(uv)
        T = np.vstack(Ts); UV = np.vstack(UV); fr = [np.vstack([np.asarray(fn(t), float) for _, _, fn, _ in self.it]) for t in ts]
        assert all(len(x) == off for x in fr) and all(np.isfinite(x).all() for x in fr)
        o = mesh_obj(name, fr[0], T); me = o.data; uvl = me.uv_layers.new(name="UVMap"); lv = np.zeros(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", lv)
        uvl.data.foreach_set("uv", UV[lv].ravel().astype(np.float32)); me.polygons.foreach_set("material_index", np.array(MI, np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(MI), bool))
        for m in self.mats:
            me.materials.append(m)
        o.shape_key_add(name="Basis"); ks = []
        for t, x in zip(ts, fr):
            k = o.shape_key_add(name="f%03d" % t); k.data.foreach_set("co", x.ravel().astype(np.float32)); ks.append(k)
        sk = me.shape_keys; sk.animation_data_create(); act = bpy.data.actions.new(name)
        sk.animation_data.action = act
        for i, k in enumerate(ks):
            pts = [(ts[i - 1], 0.0)] if i else []
            pts.append((ts[i], 1.0))
            if i + 1 < len(ts):
                pts.append((ts[i + 1], 0.0))
            fc = act.fcurves.new('key_blocks["%s"].value' % k.name); fc.keyframe_points.add(len(pts)); fc.keyframe_points.foreach_set("co", np.array(pts, np.float32).ravel())
            fc.keyframe_points.foreach_set("interpolation", np.ones(len(pts), np.int32)); fc.update()
        sk.animation_data.action = None; tr = sk.animation_data.nla_tracks.new(); tr.name = name; tr.strips.new(name, 0, act)
        o["keys"] = len(ts); return o


# ---------------------------------------------------------------- sablonlar
def strip(n, across=2):
    """serit: n nokta boyunca, across koseli en. uv: (u boyunca, v enine)"""
    T = []; uv = []
    for i in range(n):
        for j in range(across):
            uv.append((i / (n - 1), j / (across - 1)))
    for i in range(n - 1):
        for j in range(across - 1):
            a = i * across + j; T += [(a, a + 1, a + across + 1), (a, a + across + 1, a + across)]
    return np.array(T), np.array(uv)


def strip_pts(C, W, N, across=2, bulge=None):
    """C (n,3) orta cizgi, W (n,) yari en, N (n,3) ya da (3,) yuzey normali"""
    C = np.asarray(C, float); T = unit(np.gradient(C, axis=0) + 1e-9); N = np.broadcast_to(np.asarray(N, float), C.shape); S = unit(np.cross(T, N)); W = np.asarray(W, float)
    out = []
    for j in range(across):
        v = -1 + 2 * j / (across - 1); p = C + S * (W * v)[:, None]
        if bulge is not None:
            p = p + unit(np.cross(S, T)) * (np.asarray(bulge) * (1 - v * v))[:, None]
        out.append(p)
    return np.stack(out, 1).reshape(-1, 3)


def chunk(seed, sub=1, jag=0.3, flat=(1, 1, 1)):
    """koseli kaya / toprak parcasi: duz yuzlu (kose paylasimsiz), uv kutu izdusumu"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0); r = random.Random(seed)
    for v in bm.verts:
        v.co *= 1 + r.uniform(-jag, jag); v.co.x *= flat[0]; v.co.y *= flat[1]; v.co.z *= flat[2]
    P = []; T = []; uv = []; ou, ov = r.random(), r.random()
    for f in bm.faces:
        i = len(P); n = np.abs(np.array(f.normal)); ax = int(n.argmax()); k = [(1, 2), (0, 2), (0, 1)][ax]
        for v in f.verts:
            P.append(tuple(v.co)); uv.append((0.5 + (v.co[k[0]] * 0.22 + ou * 0.5 - 0.25), 0.5 + (v.co[k[1]] * 0.22 + ov * 0.5 - 0.25)))
        T.append((i, i + 1, i + 2))
    bm.free(); return np.array(P), np.array(T), np.array(uv)


def rotm(ax, a):
    return np.array(Matrix.Rotation(a, 3, Vector(ax)))


def mesh_uv(P, T, loc):
    return np.asarray(P), np.asarray(T), np.c_[loc[:, 0], loc[:, 1] * 0.5 + 0.5]


# ---------------------------------------------------------------- doku (hepsi sayidan boyanir)
def grid_uv(w, h):
    u, v = np.meshgrid((np.arange(w) + 0.5) / w, (np.arange(h) + 0.5) / h); return u, v


def P2(u, v, sx, sy, z=0.0):
    return np.c_[(u * sx).ravel(), (v * sy).ravel(), np.full(u.size, z)]


def tex(d, name, rgb, a=None):
    return save_png(os.path.join(d, "tex", "fx_" + name + ".png"), rgb, a)


def build_all(ad, only=None):
    d = outdir(ad); info = {}; p = os.path.join(d, "bilgi.json"); old = json.load(open(p, encoding="utf8")).get("efektler", {}) if os.path.exists(p) else {}
    for nm, x in FXL.items():
        if only and nm not in only:
            continue
        reset(); sq = Sq(x["n"], x["step"]); x["fn"](sq, d); o = sq.build(nm); out = os.path.join(d, "fx", nm + ".glb")
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_yup=True, export_animations=True, export_morph=True, export_morph_normal=x["normals"],
                                  export_animation_mode='ACTIONS', export_force_sampling=True, export_frame_step=1, export_optimize_animation_size=True)
        kl = json.load(open(p, encoding="utf8"))["klipler"]; rel = x["release"] if x["release"] is not None else kl[x["clip"]]["release_frame"]
        old[nm] = {"glb": "fx/%s.glb" % nm, "hareket": x["clip"], "baglanti": x["anchor"], "baslangic_kare": rel, "kare": x["n"], "dongu": x["loop"], "ucgen": len(o.data.polygons), "kose": len(o.data.vertices),
                   "bicim_anahtari": o["keys"], "malzeme": [m.name for m in o.data.materials], "not": x["notes"], "MB": round(os.path.getsize(out) / 1e6, 2)}
        if x["hold"] is not None:
            old[nm]["tut_kare"] = x["hold"]
        if x["anchor"] == "hedef":
            old[nm]["goster_uzaklik"] = x["uzak"]
        if x["cam"]:
            old[nm]["kamera"] = x["cam"]
        if x["kay"]:
            old[nm]["kamera_kay"] = x["kay"]
        log("FX", nm, old[nm]["ucgen"], "ucgen", old[nm]["bicim_anahtari"], "anahtar", old[nm]["MB"], "MB")
    write_info(d, {"efektler": old})


def main(ad):
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build_all(ad, a[0].split(",") if a else None)
