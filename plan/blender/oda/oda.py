"""Kodla kurulan odalar -> Blender. Girdi: _tmp/oda/<ad>.json + .bin (tests/dbg_oda_kayit.gd). Cikti: godot/assets/world_bl/interiors/oda/<ad>.glb
Kutu: pahli kenar (kenar acik = asinma), buyuk yuz izgaraya bolunur; silindir: pahli, 20 dilim; geri kalan parca kayittaki gibi.
Her koseye isin atilip temas golgesi pisirilir. Doku kati ve olcegi yer.gdshader ile ayni (renk alfasi = (kat+1)/16, UV metre).
blender -b -t 2 --python plan/blender/oda/oda.py -- [ad,ad..]"""
import bpy, json, os, sys, math, time, re
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zemin
KOK = 'D:/Naruto 3D Game/'; G = KOK + '_tmp/oda/'; C = KOK + 'godot/assets/world_bl/interiors/oda/'
OL = np.array([(.33, .33), (.83, .42), (.5, .5), (1., 1.), (.8, .8), (.42, .42), (.2, .2), (.6, .6)])
SIVA, TAHTA, TAS, KUMAS, METAL, KIREMIT, KAYA, YOSUN = range(8)
rg = np.random.default_rng(7)


def uv(l, n, k, uz, s, kay):
    """mesh_builder.gd _uv ile ayni; l: metre, n: yuz normali (N,3)"""
    ax = np.argmax(np.abs(n), axis=1); i = np.arange(len(l)); o = OL[k]
    if k == TAHTA:
        v = np.where(uz != ax, uz, (ax + 1) % 3); u = 3 - v - ax; su = s[u]
        ince = su < .34
        U = np.where(ince, .03 + (l[i, u] / np.maximum(su, .001) + .5) * .2 + math.floor(kay[0] * 4) * .25, l[i, u] * o[0] + kay[0])
        V = np.where(ince, l[i, v] * .2 + kay[1], l[i, v] * o[1] + kay[1])
        return np.stack([U, V], 1)
    U = np.where(ax == 0, l[:, 2], l[:, 0]); V = np.where(ax == 1, l[:, 2], -l[:, 1])
    return np.stack([U * o[0] + kay[0], V * o[1] + kay[1]], 1)


def bol(L, b):
    """-L/2..L/2: pah siniri + en cok 0.55 m aralik"""
    h = L / 2; ic = h - b; n = max(1, int(math.ceil(2 * ic / .55))) if L > .9 else 1
    return np.linspace(-ic, ic, n + 1)


def kutu(s, k):
    """pahli kutu: (kose, normal, parlaklik carpani, ucgen). Pah normali yumusak: yuz normali duz kalir."""
    kc = float(min(s)); b = min(.03 if k in (TAS, SIVA) else .014, kc * .22)
    if k in (KUMAS, YOSUN): b = min(.03, kc * .3)
    V, N, R, I = [], [], [], []; t = 0
    ek = [bol(s[a], b) for a in range(3)]
    for a in range(3):
        u, w = (a + 1) % 3, (a + 2) % 3; A, B = ek[u], ek[w]
        for y in (-1, 1):   # yuz
            P = np.zeros((len(A) * len(B), 3)); P[:, a] = y * s[a] / 2; P[:, u] = np.repeat(A, len(B)); P[:, w] = np.tile(B, len(A))
            n = np.zeros_like(P); n[:, a] = y; V.append(P); N.append(n); R.append(np.ones(len(P)))
            for i in range(len(A) - 1):
                for j in range(len(B) - 1):
                    q = t + i * len(B) + j; f = [q, q + len(B), q + len(B) + 1, q + 1]
                    I += [f[0], f[1], f[2], f[0], f[2], f[3]] if y < 0 else [f[0], f[2], f[1], f[0], f[3], f[2]]
            t += len(P)
    if b > .0025:
        ac = {TAHTA: 1.16, TAS: 1.13, METAL: 1.35, SIVA: 1.05, KUMAS: 1.0}.get(k, 1.06)
        for a in range(3):   # a ekseni boyunca 4 kenar
            u, w = (a + 1) % 3, (a + 2) % 3; A = ek[a]
            for yu in (-1, 1):
                for yw in (-1, 1):
                    P = np.zeros((len(A) * 2, 3)); P[:, a] = np.repeat(A, 2); P[0::2, u] = yu * s[u] / 2; P[0::2, w] = yw * (s[w] / 2 - b); P[1::2, u] = yu * (s[u] / 2 - b); P[1::2, w] = yw * s[w] / 2
                    n = np.zeros_like(P); n[0::2, u] = yu * .92; n[0::2, w] = yw * .38; n[1::2, u] = yu * .38; n[1::2, w] = yw * .92
                    V.append(P); N.append(n); R.append(np.full(len(P), ac))
                    for i in range(len(A) - 1):
                        q = t + i * 2; f = [q, q + 1, q + 3, q + 2]
                        I += [f[0], f[1], f[2], f[0], f[2], f[3]] if yu * yw < 0 else [f[0], f[2], f[1], f[0], f[3], f[2]]
                    t += len(P)
        for x in (-1, 1):   # 8 kose ucgeni
            for y in (-1, 1):
                for z in (-1, 1):
                    d = np.array([x, y, z], float); h = s / 2; P = np.array([d * (h - b * (np.arange(3) != a)) for a in range(3)]); n = np.tile(d / math.sqrt(3), (3, 1))
                    V.append(P); N.append(n); R.append(np.full(3, ac)); I += [t, t + 1, t + 2] if x * y * z < 0 else [t, t + 2, t + 1]; t += 3
    return np.concatenate(V), np.concatenate(N), np.concatenate(R), np.array(I)


def silindir(s, k, kay, kind):
    """cyl / frustum: 20 dilim, ustte ve altta pah; UV govdede cevreyi sarar"""
    ust = .36 / .5 if kind == 'frustum' else 1.; S = 20 if max(s[0], s[2]) > .12 else 10; b = min(.02, min(s) * .18); h = s[1] / 2
    pr = [(1. - b / (s[0] / 2), -h), (1., -h + b), (ust, h - b), (ust - b / (s[0] / 2), h)]
    V, N, R, I, U = [], [], [], [], []; o = OL[k]; tur = max(1., round(math.pi * s[0] * o[0])); t = 0
    for (r0, y0), (r1, y1), par in ((pr[0], pr[1], 1.1), (pr[1], pr[2], 1.), (pr[2], pr[3], 1.14)):
        ny = {1.1: -.6, 1.: 0., 1.14: .6}[par]
        for i in range(S + 1):
            a = 2 * math.pi * i / S - math.pi; x, z = math.sin(a), math.cos(a)
            for r, y in ((r0, y0), (r1, y1)):
                V.append((x * r * s[0] / 2, y, z * r * s[2] / 2)); q = Vector((x / s[0], ny / max(s[0], .01), z / s[2])).normalized(); N.append(q); R.append(par); U.append((a / (2 * math.pi) * tur + kay[0], -y * o[1] + kay[1]))
            if i < S: q = t + i * 2; I += [q, q + 1, q + 3, q, q + 3, q + 2]
        t += (S + 1) * 2
    for r, y, d in ((pr[0][0], -h, -1), (pr[3][0], h, 1)):
        m = t; V.append((0, y, 0)); N.append((0, d, 0)); R.append(1.); U.append((kay[0], kay[1])); t += 1
        for i in range(S + 1):
            a = 2 * math.pi * i / S - math.pi; p = (math.sin(a) * r * s[0] / 2, y, math.cos(a) * r * s[2] / 2); V.append(p); N.append((0, d, 0)); R.append(1.); U.append((p[0] * o[0] + kay[0], p[2] * o[1] + kay[1]))
            if i < S: I += [m, t + i + 1, t + i] if d > 0 else [m, t + i, t + i + 1]
        t += S + 1
    return np.array(V), np.array([tuple(n) for n in N]), np.array(R), np.array(I), np.array(U)


def oku(ad):
    h = json.load(open(G + ad + '.json', encoding='utf8')); b = open(G + ad + '.bin', 'rb').read(); o = 0; out = []
    for nv, ni in (h['mb'], h['isik']):
        L = []
        for c, t, n in ((3, 'f4', nv), (3, 'f4', nv), (4, 'f4', nv), (2, 'f4', nv), (1, 'i4', ni)):
            L.append(np.frombuffer(b, t, n * c, o).reshape(-1, c) if c > 1 else np.frombuffer(b, t, n, o)); o += n * c * 4
        out.append(L)
    return h, out


def golge(V, N, I, mes=.75, isin=20):
    """kose basina yarimkure isini: yakin engel karartir (0.52..1)"""
    bv = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(t) for t in I.reshape(-1, 3)], all_triangles=True)
    yon = []; g = math.pi * (3 - math.sqrt(5))
    for i in range(isin): z = 1 - (i + .5) / isin * .92; r = math.sqrt(1 - z * z); yon.append((math.cos(g * i) * r, math.sin(g * i) * r, z))
    A = np.ones(len(V)); bel = {}
    for i in range(len(V)):
        n = Vector(N[i]); p = Vector(V[i]); a = (round(p.x * 50), round(p.y * 50), round(p.z * 50), round(n.x * 3), round(n.y * 3), round(n.z * 3))
        if a in bel: A[i] = bel[a]; continue
        n.normalize(); t = n.orthogonal().normalized(); b = n.cross(t); q = p + n * .012; k = 0.
        for x, y, z in yon:
            d = bv.ray_cast(q, t * x + b * y + n * z, mes)
            if d[0] is not None: k += (1 - d[3] / mes) ** .7
        A[i] = bel[a] = 1 - .52 * min(1, k / isin * 1.35)
    return A


def yap(ad, V, N, CO, U, I, mal):
    """Godot (y yukari) -> Blender (z yukari): (x,-z,y). UV: glTF V ters cevrilir"""
    me = bpy.data.meshes.new(ad); P = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1); T = I.reshape(-1, 3)[:, [0, 2, 1]]   # Godot on yuz saat yonu
    me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype('f4').ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index', T.ravel().astype('i4'))
    me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, T.size, 3, dtype='i4')); me.polygons.foreach_set('loop_total', np.full(len(T), 3, 'i4')); me.polygons.foreach_set('use_smooth', np.ones(len(T), bool))
    L = me.uv_layers.new(name='UVMap'); u = U[T.ravel()].astype('f4').copy(); u[:, 1] = 1 - u[:, 1]; L.data.foreach_set('uv', u.ravel())
    c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', CO.astype('f4').ravel()); me.color_attributes.active_color = c; me.color_attributes.render_color_index = 0
    me.update(); me.validate(clean_customdata=False)
    n = np.stack([N[:, 0], -N[:, 2], N[:, 1]], 1); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); me.normals_split_custom_set_from_vertices([tuple(x) for x in n])
    m = bpy.data.materials.get(mal) or bpy.data.materials.new(mal); me.materials.append(m)
    o = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(o); return o


def malzeme(ad, koy, kind, s, c):
    """kayit, kahverengi her parcayi tahta sayiyor: yere serili renkli hali ve kaya oyma duvar da tahta damarli cikiyordu (2026-12-25)"""
    r, g, b = c; mx = max(c); q = sorted(s)
    if kind == 'box' and s[1] <= .035 and q[1] > .9 and (g < r * .5 or g > r * 1.05 or b > r): return KUMAS
    if koy == 'tani' and mx > .42 and r - g < .17 and r - b < .31 and ('kage' in ad or 'konsey' in ad) and q[1] > .3: return KAYA   # vadi köyü: oda kayadan oyulmus
    if koy == 'iwa' and mx > .36 and r - g < .13 and r - b < .27 and (('kage' in ad or 'konsey' in ad) and q[1] > .3 or q[2] > 3 and q[1] > 2): return KAYA if q[1] > .5 else TAS
    if koy == 'suna' and q[2] > 3 and q[1] > 2 and mx > .36: return SIVA
    return TAHTA


def oda(ad):
    t0 = time.time(); h, ((v, n, c, u, ix), (gv, gn, gc, gu, gi)) = oku(ad); bpy.ops.wm.read_factory_settings(use_empty=True)
    kap = np.zeros(len(v), bool); L = []; t = 0
    # koye gore zemin: shell() ve ust katlarin tahta seritleri atilir, yerine zemin.py dosemesi
    ser = lambda p: p[0] == 'box' and p[10] <= .012 and p[11] > 4.5 and .3 < p[9] < .95 and abs(p[15] - 1) < .01; kt = {}
    for p in h['parca']:
        if ser(p): kt.setdefault(round(p[13], 2), []).append(p)
    kt = {y: q for y, q in kt.items() if len(q) >= 5}; koy = ad.split('_')[1]
    for y, q in sorted(kt.items()):
        x0, x1, z0, z1 = min(p[12] - p[9] / 2 for p in q), max(p[12] + p[9] / 2 for p in q), min(p[14] - p[11] / 2 for p in q), max(p[14] + p[11] / 2 for p in q); yt = float(q[0][13]) - q[0][10] / 2
        derz, PZ = zemin.doseme(koy, 'kage' in ad and y > 2, x0, x1, z0, z1, 7 + int(y))
        PZ = [(((x0 + x1) / 2, (z0 + z1) / 2), (x1 - x0, z1 - z0), zemin.TAS, derz, 0., .004)] + PZ
        for m, bo, k, ren, w, ust in PZ:
            if min(bo) < .01: continue
            s = np.array([bo[0], .003 if ust < .005 else .006, bo[1]]); a, b, r, i = kutu(s, k); uu = uv(a, b, k, 0 if bo[0] >= bo[1] else 2, s, (rg.random(), rg.random())); c_, s_ = math.cos(w), math.sin(w); B = np.array([[c_, 0, -s_], [0, 1, 0], [s_, 0, c_]])
            L.append((a @ B + np.array([m[0], yt + ust - s[1] / 2, m[1]]), b @ B, np.clip(np.outer(r, ren), 0, 1), uu, i + t, np.full(len(a), (k + 1) / 16.), np.zeros(len(a), bool))); t += len(a)
    for p in h['parca']:
        kind, vb, vn, ib, inn, k, uz, kx, ky = p[:9]; s = np.array(p[9:12], float); org = np.array(p[12:15]); B = np.array(p[15:24]).reshape(3, 3)   # satirlar: x,y,z eksenleri
        if ser(p) and round(p[13], 2) in kt: kap[vb:vb + vn] = True; continue
        if k == TAHTA: k = malzeme(ad, koy, kind, s, p[24:27])
        if kind not in ('box', 'cyl', 'frustum') or min(s) <= .0005 or k == KIREMIT: continue
        if kind == 'frustum' and s[0] > 3: continue
        if kind == 'box': a, b, r, i = kutu(s, k); uu = uv(a, b, k, uz, s, (kx, ky))
        else: a, b, r, i, uu = silindir(s, k, (kx, ky), kind)
        kap[vb:vb + vn] = True; ren = np.array(p[24:27]); ren = np.clip(ren * 1.75, 0, .62) if koy == 'ame' and ren.max() < .36 else ren; ren = np.clip(ren * 1.5, 0, .6) if koy == 'shimo' and ren.max() < .34 else ren; isa = c[vb, :3]   # isaret renkleri (yanan pencere / fener) bozulmasin
        parlak = ren.max() > .97 or tuple(np.round(isa, 2)) in ((.55, .72, .85), (.6, .76, .88), (.95, .92, .82), (.96, .9, .78))
        f = np.ones(len(a)) if parlak else r * (1 + rg.uniform(-.045, .045))
        L.append((a @ B + org, b @ B, np.clip(np.outer(f, ren), 0, 1), uu, i + t, np.full(len(a), (k + 1) / 16.), np.full(len(a), parlak))); t += len(a)
    dur = ~kap; yeni = np.cumsum(dur) - 1; tri = ix.reshape(-1, 3); tri = tri[dur[tri].all(axis=1)]
    L.append((v[dur], n[dur], c[dur, :3], u[dur], (yeni[tri] + t).ravel(), c[dur, 3], np.zeros(dur.sum(), bool)))
    V, N, R, U = (np.concatenate([x[j] for x in L]) for j in range(4)); I = np.concatenate([x[4] for x in L]).astype('i4'); K = np.concatenate([x[5] for x in L]); PR = np.concatenate([x[6] for x in L])
    A = golge(V, N, I); A[PR] = 1.; CO = np.concatenate([R * A[:, None], K[:, None]], 1)
    O = [yap('oda', V, N, CO, U, I, 'ODA')]
    if len(gv): O.append(yap('isik', gv, gn, gc, gu, gi, 'ISIK'))
    for o in O: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=C + ad + '.glb', export_format='GLB', use_selection=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
    t = open(KOK + 'godot/assets/world_bl/interiors/int/int_suna_academy.glb.import', encoding='utf8').read()
    t = re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', t).replace('interiors/int/int_suna_academy.glb', 'interiors/oda/' + ad + '.glb').replace('generate_lods=true', 'generate_lods=false').replace('ensure_tangents=true', 'ensure_tangents=false').replace('light_baking=1', 'light_baking=0')
    if not os.path.exists(C + ad + '.glb.import'): open(C + ad + '.glb.import', 'w', encoding='utf8', newline='\n').write(t)
    print('ODA', ad, 'kose', len(v), '->', len(V), 'ucgen', len(I) // 3, '%.1f sn' % (time.time() - t0), os.path.getsize(C + ad + '.glb') // 1024, 'KB', flush=True); return h['imza']


if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1].split(',') if '--' in sys.argv else sorted(x[:-5] for x in os.listdir(G) if x.startswith('oda_') and x.endswith('.json')); os.makedirs(C, exist_ok=True)
    T = KOK + 'godot/data/world/oda_imza.json'; M = json.load(open(T, encoding='utf8')) if os.path.exists(T) else {}
    for a in A:
        M[a] = oda(a); json.dump(M, open(T, 'w', encoding='utf8', newline='\n'), indent=0, sort_keys=True)
    json.dump(M, open(T, 'w', encoding='utf8', newline='\n'), indent=0, sort_keys=True); print('ODA_OK', len(A))
