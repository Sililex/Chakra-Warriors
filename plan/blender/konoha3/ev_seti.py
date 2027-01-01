"""KONOHA EV SETI (2026-12-19): kullanicinin begendigi beyaz sivali, renkli kiremitli evler (assets/world_bl/konoha) sehir icin hafifletilir.
Ev basina tek ag + tek malzeme (doku dizisi K3), uzak hali, carpisma, 2 yikik hali. Model bicimi degismez. Cikti: konoha2/k3_*.glb + k3_olcu.gd"""
import bpy, bmesh, sys, os, re, json, math, random, struct
import numpy as np
from mathutils import Vector as V, Matrix, noise
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import teras
EV_AD = [a for a in os.environ.get('EV_AD', '').split(',') if a]      # yalniz bu evler yeniden yazilir (olcu tablosu hepsinden)
KOK = 'D:/Naruto 3D Game/godot/'; S = KOK + 'assets/world_bl/konoha/'; D = KOK + 'assets/world_bl/konoha2/'
SET = dict(ev_a='home_a', ev_b='home_b', ev_c='home_c', kule_a='res_tower_a', kule_b='res_tower_b', kule_c='res_tower_c', blok_a='res_block_a', blok_b='res_block_b', uchiha_a='uchiha_house_a', uchiha_b='uchiha_house_b', oyuncu_ev='home_player')
ESKI = dict(ev_a=(-1.7, 8.1, 8.1), ev_b=(-3.1, 5.7, 10.6), ev_c=(-6.1, 6.1, 9.9), kule_a=(-4.4, 7.3, 8.0), kule_b=(-4.8, 7.6, 8.8), kule_c=(-5.2, 8.0, 9.6), blok_a=(-6.5, 3.7, 7.9), blok_b=(-7.0, 4.2, 8.5), uchiha_a=(-5.4, 5.8, 9.1), uchiha_b=(-5.9, 5.9, 10.0), oyuncu_ev=(-4.6, 8.6, 10.6))   # merdiven / sahanlik dahil
DEPOSUZ = ('kule_a', 'kule_b', 'blok_a')   # kullanici: su deposu cok fazla
KAT = ['plaster_hi', 'plaster', 'wood', 'flora_rock', 'metal_dark', 'roof_tile', 'concrete', 'duz']
IMP = open(S + 'konoha_res_block_a.glb.import', encoding='utf8').read(); DOKU = {}; FP, YUK, TEL = {}, {}, {}


def oku(p):
    b = open(p, 'rb').read(); L = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + L]); bn = b[28 + L:]; M = {}
    sd = lambda n: re.sub(r'^o_|_[0-9a-f]{6}$', '', n).replace('D_M_', '').replace('D_', '')      # doku_ortak.py ortak dosya adı: o_D_M_plaster_hi_a01c80
    for i in j.get('images', []):
        if 'bufferView' not in i: continue      # doku ortak dosyada; K3 doku dizisi hazır
        k = sd(i['name']); v = j['bufferViews'][i['bufferView']]
        if k in KAT and k not in DOKU: DOKU[k] = bn[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
    for m in j['materials']:
        q = m['pbrMetallicRoughness']; t = q.get('baseColorTexture'); k = sd(j['images'][j['textures'][t['index']]['source']]['name']) if t else 'duz'
        M[m['name']] = (q.get('baseColorFactor', [1, 1, 1, 1])[:3], KAT.index(k) if k in KAT else 7)
    return M


def birles(obs, M):   # dunya konumunda tek bmesh: renk, uv, uv2 (katman, cati parlakligi)
    g = bmesh.new(); uv = g.loops.layers.uv.new('UVMap'); u2 = g.loops.layers.uv.new('K'); cl = g.loops.layers.float_color.new('Col')
    for o in obs:
        me = o.data; b = bmesh.new(); b.from_mesh(me); b.transform(o.matrix_world); su = b.loops.layers.uv.active; sc = b.loops.layers.float_color.active or b.loops.layers.color.active; vs = {}
        ters = o.matrix_world.determinant() < 0
        for f in b.faces:
            mt = me.materials[f.material_index].name.split('.')[0] if me.materials else ''; fk, ly = M.get(mt, ([.5, .5, .5], 7)); cati = 1. if 'roof_tile' in mt else .62 if 'roof_rib' in mt else 0.
            vv = [vs.setdefault(v.index, None) or vs.__setitem__(v.index, g.verts.new(v.co)) or vs[v.index] for v in f.verts]
            try: n = g.faces.new(vv[::-1] if ters else vv)
            except ValueError: continue
            n.smooth = f.smooth; LL = list(f.loops)[::-1] if ters else f.loops
            for a, q in zip(n.loops, LL):
                a[uv].uv = q[su].uv if su else (0, 0); c = q[sc] if sc else (1, 1, 1); a[cl] = (fk[0] * c[0], fk[1] * c[1], fk[2] * c[2], 1); a[u2].uv = ((ly + .5) / 8, cati)
        b.free()
    return g


def adalar(g):
    g.faces.ensure_lookup_table(); gor = set(); L = []
    for f in g.faces:
        if f in gor: continue
        st, A = [f], []; gor.add(f)
        while st:
            q = st.pop(); A.append(q)
            for e in q.edges:
                for w in e.link_faces:
                    if w not in gor: gor.add(w); st.append(w)
        p = np.array([v.co for q in A for v in q.verts]); L.append((A, p.min(0), p.max(0)))
    return L


def sil(g, F):
    bmesh.ops.delete(g, geom=list(F), context='FACES')


def nesne(g, ad, mat):
    me = bpy.data.meshes.new(ad); g.to_mesh(me); o = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
    me.color_attributes.active_color_index = 0; me.color_attributes.render_color_index = 0; return o


def sade(o, hedef):
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.004); bmesh.ops.dissolve_limit(b, angle_limit=.09, use_dissolve_boundaries=False, verts=b.verts, edges=b.edges, delimit={'UV', 'SHARP'}); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(o.data); b.free()
    n = sum(len(p.vertices) - 2 for p in o.data.polygons); print('DUZ', o.name, n)
    if n > hedef:
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = hedef / n; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); o.select_set(False)
    return o


def yaz(ad, L):
    for o in bpy.data.objects: o.select_set(False)
    for o, n in L: o.name = n; o.data.name = n; o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=D + ad + '.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
    sub = ','.join('"%s": {"use_external/enabled": true,"use_external/path": "res://assets/world_bl/konoha2/%s.tres"}' % (m, m) for m in ('K3', 'K3_yikik'))
    s = re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', IMP).replace('konoha/konoha_res_block_a.glb', 'konoha2/' + ad + '.glb').replace('_subresources={}', '_subresources={"materials": {%s}}' % sub).replace('ensure_tangents=true', 'ensure_tangents=false')
    if not os.path.exists(D + ad + '.glb.import'): open(D + ad + '.glb.import', 'w', encoding='utf8', newline='\n').write(s)
    print('CIKTI', ad, [(n, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o, n in L])
    for o, n in L: bpy.data.objects.remove(o)


def kutu(g, M, renk, ly):
    uv, u2, cl = g.loops.layers.uv['UVMap'], g.loops.layers.uv['K'], g.loops.layers.float_color['Col']; v = [g.verts.new(M @ V((a, b, c))) for a in (-.5, .5) for b in (-.5, .5) for c in (-.5, .5)]
    for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        f = g.faces.new([v[i] for i in q]); n = f.normal_update() or f.normal
        for l in f.loops:
            p = l.vert.co; l[uv].uv = (p.x + p.z * .3, p.y + p.z) if abs(n.z) > .5 else (p.x + p.y, p.z); l[u2].uv = ((ly + .5) / 8, 0); l[cl] = (*renk, 1)


def yik(g0, t, H, lo, hi):   # kosesi cokmus: 4 egik duzlem keser, ic dosemeler gorunur, dibe moloz
    g = g0.copy(); R = random.Random(t * 7 + int(H * 100)); cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2; w, d = hi[0] - lo[0], hi[1] - lo[1]; s = -1 if t == 0 else 1
    KIR, TAS, AHS = (.5, .42, .3), (.34, .3, .24), (.2, .1, .05); z = 2.9
    while z < H - 2.2:   # katlar
        kutu(g, Matrix.Translation((cx, cy, z)) @ Matrix.Diagonal((w * .82, d * .82, .22, 1)), KIR, 6); z += 2.9
    kutu(g, Matrix.Translation((cx - s * w * .1, cy + d * .05, H * .32)) @ Matrix.Diagonal((.2, d * .75, H * .62, 1)), (.62, .55, .42), 1)
    kos = V((cx + s * w * .5, cy - d * .5, 0))
    for k in range(4):   # her duzlem kosenin ustunu baska egimle alir
        a = math.atan2(-d * .5, s * w * .5) + R.uniform(-.75, .75); n = V((math.cos(a), math.sin(a), R.uniform(.55, 1.5))).normalized(); p = kos + V((-s * w * R.uniform(.12, .42), d * R.uniform(.1, .42), H * R.uniform(.3, .62)))
        bmesh.ops.bisect_plane(g, geom=g.verts[:] + g.edges[:] + g.faces[:], plane_co=p, plane_no=n, clear_outer=True)
    sil(g, [f for A, a, b in adalar(g) if (max(b - a) < 1.6 and a[2] > 2.2 and R.random() < .45) or (a[2] > max(2.6, H * .3) and (sorted(b - a)[0] < .5 or sorted(b - a)[1] < 1.2) and max(b - a) < 14 and H > 6) for f in A])
    for i in range(80):   # moloz: cokmus koseye yigili
        r = abs(R.gauss(0, .42)); a = R.uniform(0, 6.283); x, y = kos.x - s * w * .12 + r * w * .55 * math.cos(a), kos.y + d * .12 + r * d * .5 * math.sin(a); b = R.uniform(.25, 1.1); yk = max(0, 1.5 * (1 - r * 1.3)) * R.random(); tip = R.random()
        ol = (b * 2.6, .16, .16) if tip < .25 else (b, b * R.uniform(.5, 1), b * R.uniform(.3, .6)); M = Matrix.Translation((x, y, yk + ol[2] * .3)) @ Matrix.Rotation(R.uniform(0, 6.28), 4, 'Z') @ Matrix.Rotation(R.uniform(-.5, .5), 4, 'X') @ Matrix.Diagonal((*ol, 1))
        kutu(g, M, *((AHS, 2) if tip < .25 else ((.6, .16, .06), 5) if tip < .42 else ((.85, .8, .68), 1) if tip < .72 else (TAS, 3)))
    return g


for ad, kaynak in SET.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); p = S + 'konoha_' + kaynak + '.glb'; M = oku(p); bpy.ops.import_scene.gltf(filepath=p); bpy.context.view_layer.update(); H_ = [o for o in bpy.data.objects if o.type == 'MESH']
    col = [o for o in H_ if 'colonly' in o.name]; g = birles([o for o in H_ if o not in col], M); kg = birles(col, {}); pre = 'k3_' + ad
    if ad in DEPOSUZ:
        u2 = g.loops.layers.uv['K']; AD = adalar(g); T = [(a, b) for A, a, b in AD if A[0].loops[0][g.loops.layers.float_color['Col']][2] > .5 and abs(A[0].loops[0][u2].uv.x * 8 - 4.5) < .1 and max(b - a) > .8]
        if T:
            lo, hi = np.min([a for a, b in T], 0) - .5, np.max([b for a, b in T], 0) + .5; zt = min(a[2] for a, b in T) - 2.2
            sil(g, [f for A, a, b in AD if (a[:2] > lo[:2]).all() and (b[:2] < hi[:2]).all() and a[2] > zt and max(b - a) < 4 for f in A]); kA = adalar(kg)
            sil(kg, [f for A, a, b in kA if (a[:2] > lo[:2] - .4).all() and (b[:2] < hi[:2] + .4).all() and a[2] > zt for f in A])
    teras.uygula(g, kg, ad, M)      # duz cati, tel korkuluk, su deposu (hedef refs/sokak/konoha_sokak.png)
    q = np.array([v.co for f in g.faces for v in f.verts]); lo, hi = q.min(0), q.max(0); H = float(hi[2])
    gov = np.array([v.co for f in kg.faces for v in f.verts]); gov = gov[(gov[:, 2] > .3) & (gov[:, 2] < 2.6)]
    FP[pre] = list(ESKI[ad]); YUK[pre] = round(H, 2)
    bv = BVHTree.FromBMesh(g); L = []; ust = q[q[:, 2] > H * .5]; a0, a1 = ust.min(0), ust.max(0)
    for a, b in ((.25, .3), (.75, .3), (.25, .7), (.75, .7), (.5, .5)):
        x, y = a0[0] + (a1[0] - a0[0]) * a, a0[1] + (a1[1] - a0[1]) * b; r = bv.ray_cast(V((x, y, 60)), V((0, 0, -1)))
        if r[0] and r[0].z > .5 * H: L.append([round(x, 2), round(-y, 2), round(r[0].z, 2)])
    TEL[pre] = L

    def uzak(g, hedef):
        u = g.copy(); k = u.loops.layers.uv['K']; sil(u, [f for f in u.faces if .5 < f.loops[0][k].uv.y < .7]); sil(u, [f for A, a, b in adalar(u) if max(b - a) < .75 or sorted(b - a)[1] < .16 for f in A]); return sade(nesne(u, 'uzak', 'K3'), hedef)
    if EV_AD and ad not in EV_AD: continue
    yaz(pre, [(nesne(g, 'yakin', 'K3'), 'yakin'), (uzak(g, 3400 if 'kule' in ad else 2400), 'uzak'), (nesne(kg, 'kaba', None), 'kaba-colonly')])
    for t in (0, 1):
        y = yik(g, t, H, gov.min(0), gov.max(0)); u = uzak(y, 1300); c = uzak(y, 1300); c.data.materials.clear(); u.data.materials[0] = bpy.data.materials.get('K3_yikik') or bpy.data.materials.new('K3_yikik')
        yaz('%s_yikik_%d' % (pre, t), [(nesne(y, 'yakin', 'K3_yikik'), 'yakin'), (u, 'uzak'), (c, 'kaba-colonly')])
os.makedirs('D:/Naruto 3D Game/_tmp/sehir/tex', exist_ok=True)
for k, b in DOKU.items(): open('D:/Naruto 3D Game/_tmp/sehir/tex/%s.img' % k, 'wb').write(b)
open(KOK + 'scripts/world/k3_olcu.gd', 'w', encoding='utf8', newline='\r\n').write('extends RefCounted\n## plan/blender/konoha3/ev_seti.py yazar (elle degistirme)\nconst FP := ' + json.dumps(FP) + '\nconst YUK := ' + json.dumps(YUK) + '\nconst TEL := ' + json.dumps(TEL) + '\n')
print('CIKTI_OK', list(DOKU), FP)
