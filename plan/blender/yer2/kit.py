"""Mekan / oda kurucusunun Blender parcalari (birim kutu -.5...5, Godot ekseni): kavisli kiremit cati, 6 kaya, 5 kaya sutunu, 2 yaprak kumesi -> godot/data/world/yer_kit.json
Kose: konum, normal, renk carpani, kat (-1: rengine gore secilir)."""
import bpy, bmesh, json, math, random
from mathutils import Vector, noise
bpy.ops.wm.read_factory_settings(use_empty=True); CK = {}


def ver(ad, bm, aci=38, renk=None, kat=None):
    lr = bm.faces.layers.float.new('rk'); lk = bm.faces.layers.int.new('kt'); j = 0; bm.faces.ensure_lookup_table()
    for f in bm.faces: f[lr] = renk[j] if renk else 1.; f[lk] = kat[j] if kat else -1; j += len(f.verts) - 2   # ucgenleme yuz sirasini bozar: renk / kat yuzde tasinir
    if kat: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004)
    bmesh.ops.triangulate(bm, faces=bm.faces); rk = [f[lr] for f in bm.faces]; kt = [f[lk] for f in bm.faces]; me = bpy.data.meshes.new(ad); bm.to_mesh(me)
    for p in me.polygons: p.use_smooth = aci > 0
    if aci > 0: me.set_sharp_from_angle(angle=math.radians(aci))
    V, N, C, K, I, ix = [], [], [], [], [], {}
    for p in me.polygons:
        q = []
        for l in p.loop_indices:
            v = me.vertices[me.loops[l].vertex_index].co; n = me.corner_normals[l].vector; a = tuple(round(c, 4) for c in (*v, *n, rk[p.index], kt[p.index]))
            if a not in ix: ix[a] = len(ix); V += a[:3]; N += a[3:6]; C.append(a[6]); K.append(a[7])
            q.append(ix[a])
        I += [q[0], q[2], q[1]]   # Godot: on yuz saat yonu
    CK[ad] = dict(v=V, n=N, c=C, k=K, i=I); print(ad, len(ix), 'kose', len(I) // 3, 'ucgen')


def birim(bm):
    lo = [min(v.co[i] for v in bm.verts) for i in range(3)]; hi = [max(v.co[i] for v in bm.verts) for i in range(3)]
    for v in bm.verts: v.co = Vector((v.co[i] - lo[i]) / (hi[i] - lo[i]) - .5 for i in range(3))


# ---------------------------------------------------------------- cati: mahya Z boyunca, egim X; kavisli sacak, mahya kutugu, geri cekik kalkan
bm = bmesh.new(); RK, KT = [], []
def yuz(P, r=1., k=5): bm.faces.new([bm.verts.new(p) for p in P]); RK.extend([r] * (len(P) - 2)); KT.extend([k] * (len(P) - 2))
NN = 7; kes = [(i / NN * .5, .44 - .9 * (1 - (1 - i / NN) ** 1.45) - .0) for i in range(NN + 1)]; kal = .07
for s in (-1, 1):
    for i in range(NN):
        (x0, y0), (x1, y1) = kes[i], kes[i + 1]; a = [(s * x0, y0, -.5), (s * x1, y1, -.5), (s * x1, y1, .5), (s * x0, y0, .5)]; yuz(a if s < 0 else a[::-1])
        b = [(s * x0, y0 - kal, -.5), (s * x1, y1 - kal, -.5), (s * x1, y1 - kal, .5), (s * x0, y0 - kal, .5)]; yuz(b[::-1] if s < 0 else b, .55, 1)
        for z in (-.5, .5): c = [(s * x0, y0, z), (s * x1, y1, z), (s * x1, y1 - kal, z), (s * x0, y0 - kal, z)]; yuz(c if (s > 0) == (z > 0) else c[::-1], .72, 1)
    x, y = kes[-1]; c = [(s * x, y, -.5), (s * x, y, .5), (s * x, y - kal, .5), (s * x, y - kal, -.5)]; yuz(c if s < 0 else c[::-1], .7, 1)
for z in (-.44, .44):   # kalkan duvari
    for s in (-1, 1):
        for i in range(NN):
            (x0, y0), (x1, y1) = kes[i], kes[i + 1]; c = [(s * x0, y0 - kal, z), (s * x1, y1 - kal, z), (s * x1, -.5, z), (s * x0, -.5, z)]; yuz(c if (s > 0) == (z > 0) else c[::-1], 1.15, 0)
R = .055   # mahya
for i in range(8):
    a0, a1 = math.pi * i / 8, math.pi * (i + 1) / 8; p = lambda a, z: (math.cos(a) * R * .6, .44 + math.sin(a) * R, z); yuz([p(a0, -.5), p(a1, -.5), p(a1, .5), p(a0, .5)][::-1], .82, 4)
    for z in (-.5, .5): c = [(0, .42, z), p(a0, z), p(a1, z)]; yuz(c if z > 0 else c[::-1], .82, 4)
ver('cati', bm, 30, RK, KT)
# ---------------------------------------------------------------- kayalar: duz kirik yuzler, yumusak kenar
for s in range(6):
    r = random.Random(s + 3); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.)
    D = [(Vector((r.gauss(0, 1), r.gauss(0, .8), r.gauss(0, 1))).normalized(), r.uniform(.62, .86)) for _ in range(11)] + [(Vector((r.uniform(-.2, .2), 1, r.uniform(-.2, .2))).normalized(), .7), (Vector((0, -1, 0)), .6)]
    for v in bm.verts:
        for n, d in D:
            h = v.co.dot(n)
            if h > d: v.co -= n * (h - d) * .93
        v.co *= 1 + .05 * noise.noise(v.co * 2.2 + Vector((s * 7, 0, 0))); v.co.y += .018 * math.sin(v.co.y * 13 + 2 * noise.noise(v.co * 1.3))
    birim(bm); ver(f'kaya{s}', bm, 28)
for s in range(5):   # sutun / sarp kaya: dikine yivli, katman katman daralan
    r = random.Random(s + 40); bm = bmesh.new(); A, H = 18, 14; G = []
    for h in range(H + 1):
        t = h / H; G.append([])
        kt_ = round(t * 5) / 5; rr = (.5 - .24 * (kt_ * .6 + t * .4) ** 1.3)
        for a in range(A):
            q = 2 * math.pi * a / A; d = Vector((math.cos(q), 0, math.sin(q))); k = 1 + .30 * noise.noise(d * 1.7 + Vector((s * 5, t * .5, 0))) + .12 * noise.noise(d * 4 + Vector((0, t * 2.2, s * 3))) + (.05 if h % 3 == 1 else 0); ust = -.10 * abs(noise.noise(d * 1.2 + Vector((9, s, 0)))) * (1 if h == H else 0)
            G[-1].append(bm.verts.new((d.x * rr * k + .07 * t * t * math.sin(s), t - .5 + ust, d.z * rr * k + .07 * t * t * math.cos(s * 2))))
    for h in range(H):
        for a in range(A): bm.faces.new([G[h][a], G[h + 1][a], G[h + 1][(a + 1) % A], G[h][(a + 1) % A]])
    c = bm.verts.new(sum((v.co for v in G[-1]), Vector()) / A + Vector((0, .03, 0))); [bm.faces.new([G[-1][a], c, G[-1][(a + 1) % A]]) for a in range(A)]
    birim(bm); ver(f'sutun{s}', bm, 26)
for s in range(2):   # yaprak kumesi: ic govde + disa bakan sivri yapraklar
    r = random.Random(s + 90); bm = bmesh.new(); RK, KT = [], []
    for i in range(150):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); p = d * r.uniform(.26, .42); yn = d.cross(Vector((r.random(), r.random(), r.random()))).normalized(); u = (d * r.uniform(.25, .7) + yn).normalized(); w = u.cross(d).normalized(); L, B = r.uniform(.13, .2), r.uniform(.045, .07); t = .72 + .5 * (d.y * .5 + .5) + r.uniform(-.06, .06)
        P = [p - u * L * .4, p + w * B + d * .01, p + u * L, p - w * B + d * .01]
        for q in (P, P[::-1]): yuz([tuple(x) for x in q], t, 7)
    ver(f'yaprak{s}', bm, 0, RK, KT)
# ---------------------------------------------------------------- terzi mankeni: omuzda duran kivrimli kimono, sarkan kollar, kusak, V yaka
bm = bmesh.new(); RK, KT = [], []; A = 56
PR = [(-.5, .235, .165), (-.42, .225, .155), (-.25, .205, .135), (-.08, .185, .115), (.0, .178, .11), (.06, .178, .112), (.12, .186, .118), (.26, .215, .13), (.36, .225, .12), (.42, .19, .1), (.46, .1, .075), (.5, .062, .06)]
def hal(i, a): y, rx, rz = PR[i]; k = 1 + (.07 * max(0, -y) * 2 + .012) * math.sin(a * 7 + y * 1.5); return (rx * k * math.sin(a), y, -rz * k * math.cos(a))
for i in range(len(PR) - 1):
    for j in range(A):
        a, b = 2 * math.pi * j / A, 2 * math.pi * (j + 1) / A; y = (PR[i][0] + PR[i + 1][0]) / 2; kus = -.08 < y < .06; on = abs((j + .5) / A - .5) > .5 - (.03 + .16 * max(0, (y - .1) / .4)); yuz([hal(i, a), hal(i + 1, a), hal(i + 1, b), hal(i, b)], 1.55 if on and y > .1 else .5 if kus else .95 + .1 * (math.sin((a+b)/2*7+y*1.5) > .5), 3)
for s in (-1, 1):   # kollar: omuzdan asagi genisleyen tup
    L = [((.17 * s, .39, 0), .06, .07), ((.28 * s, .3, 0), .062, .085), ((.37 * s, .16, -.01), .07, .105), ((.42 * s, .02, -.02), .078, .125)]; n = 12; H = [[(o[0] + rx * math.cos(2 * math.pi * k / n) * .9, o[1] + rx * math.cos(2 * math.pi * k / n) * .45 * s, o[2] + rz * math.sin(2 * math.pi * k / n)) for k in range(n)] for o, rx, rz in L]
    for i in range(3):
        for k in range(n): c = [H[i][k], H[i + 1][k], H[i + 1][(k + 1) % n], H[i][(k + 1) % n]]; yuz(c if s > 0 else c[::-1], .9 + .12 * (k % 12 == 0), 3)
    c = H[-1][:]; yuz(c if s < 0 else c[::-1], .35, 3)
ver('manken', bm, 50, RK, KT)
json.dump(CK, open('D:/Naruto 3D Game/godot/data/world/yer_kit.json', 'w'), separators=(',', ':')); print('KIT_OK')
