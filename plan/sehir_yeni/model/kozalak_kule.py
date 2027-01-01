"""OZGUN SIMGE: yn_kozalak. Sicak kaynagin buharini toplayan kule: tas sekizgen ayak (dort kemerli agiz), ortada bakir baca, cevresinde kozalak gibi ust uste binen sedir kepenk halkalari
(buhar aralardan cikar, kepenk ici ot kurutma katlari), ayakta seyir balkonu. Malzemeler eldeki kaplica kitinden (yu_leader_hall / yu_house_a). Malzeme basina TEK parca.
blender -b -t 2 --python plan/sehir_yeni/model/kozalak_kule.py"""
import bpy, math, os, random, json
from mathutils import Vector, Matrix
K = 'D:/Naruto 3D Game/'; C = K + '_tmp/sehir_yeni/model/'; bpy.ops.wm.read_factory_settings(use_empty=True)
for f in ('villages/yu/yu_house_a', 'villages/yu/yu_leader_hall', 'common2/terrace_stone_masonry_straight_4'): bpy.ops.import_scene.gltf(filepath=K + 'godot/assets/world_bl/' + f + '.glb')
print('MALZEME', [m.name for m in bpy.data.materials]); M = {}
def sec(*ad):
    for a in ad:
        for m in bpy.data.materials:
            if a in m.name.lower(): return m
    return bpy.data.materials[0]
M['tahta'] = sec('m_cedar'); M['tas'] = sec('m_stone_yu'); M['cati'] = sec('roof_yu_dark')
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bk = bpy.data.materials.new('yn_bakir'); bk.use_nodes = True; b = bk.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.17, .36, .30, 1); b.inputs['Roughness'].default_value = .75; M['bakir'] = bk
R = random.Random(5)


class Ag:
    def __init__(s): s.P = {k: ([], [], [], []) for k in M}   # kose, yuz, uv, renk

    def yuz(s, m, Q, ton=1., olc=2.4):
        V, F, U, C_ = s.P[m]; a = len(V); V += [tuple(q) for q in Q]; F.append(tuple(range(a, a + len(Q)))); u = (Q[1] - Q[0]).normalized(); n = u.cross(Q[-1] - Q[0]).normalized(); w = n.cross(u)
        for q in Q: U.append(((q - Q[0]).dot(u) / olc, (q - Q[0]).dot(w) / olc)); C_.append((ton, ton, ton, 1))

    def kutu(s, m, T, x, y, z, ton=1.):   # yari olculer, T: donusum
        c = [T @ Vector((a * x, b * y, d * z)) for d in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): s.yuz(m, [c[i] for i in f], ton)

    def halka(s, m, pr, n, ton=1., don=0.):   # donel yuzey: pr = [(r, z)]
        for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
            for i in range(n):
                a, b = (don + i) * math.tau / n, (don + i + 1) * math.tau / n; Q = [Vector((r0 * math.cos(a), r0 * math.sin(a), z0)), Vector((r0 * math.cos(b), r0 * math.sin(b), z0)), Vector((r1 * math.cos(b), r1 * math.sin(b), z1)), Vector((r1 * math.cos(a), r1 * math.sin(a), z1))]
                if r1 < .01: Q = Q[:3]
                s.yuz(m, Q, ton)

    def obje(s, ad):
        O = []
        for m, (V, F, U, C_) in s.P.items():
            if not F: continue
            me = bpy.data.meshes.new(ad); me.from_pydata(V, [], F); me.uv_layers.new(name='UVMap'); me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER'); vi = [l.vertex_index for l in me.loops]   # basvurular katmanlar kurulduktan SONRA alinir
            me.uv_layers['UVMap'].data.foreach_set('uv', [w for i in vi for w in U[i]]); me.color_attributes['Color'].data.foreach_set('color', [min(1., w) for i in vi for w in C_[i]]); me.color_attributes.active_color_index = 0
            me.materials.append(M[m]); o = bpy.data.objects.new(ad + '_' + m, me); bpy.context.scene.collection.objects.link(o); O.append(o)
        return O


def R_kesit(z):   # kozalak profili: 6 -> 34 m
    t = (z - 6) / 28; return 7.4 * math.sin(math.pi * min(1, .23 + t * .80)) ** .8 * (1 - .28 * t) + .55


def kur(uzak=False):
    g = Ag(); n8 = 8
    # ayak: sekizgen, dort acik agiz
    for i in range(n8):
        a = i * math.tau / 8; T = Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((6.9, 0, 0)); w = 6.9 * math.tan(math.pi / 8)
        if i % 2: g.kutu('tas', T @ Matrix.Translation((0, 0, 1.6)), .7, w + .25, 3.1, .92)
        else:
            for s in (-1, 1): g.kutu('tas', T @ Matrix.Translation((0, s * (w - .35), 1.6)), .7, .62, 3.1, .95)
            g.kutu('tas', T @ Matrix.Translation((0, 0, 4.2)), .7, w - .9, .5, .85)
    g.halka('tas', [(8.5, 4.7), (8.5, 5.15), (0, 5.15)], 8, .9, .5); g.halka('tas', [(0, 4.7), (8.5, 4.7)], 8, .7, .5); g.halka('tas', [(8.5, -1.5), (8.5, .12), (0, .121)], 8, .85, .5)
    if not uzak:   # balkon korkulugu
        for i in range(16):
            a = (i + .5) * math.tau / 16; g.kutu('tahta', Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((7.9, 0, 5.75)), .1, .1, .6, .8)
        for z in (5.7, 6.3): g.halka('tahta', [(7.98, z - .06), (7.98, z + .06), (7.82, z + .06), (7.82, z - .06), (7.98, z - .06)], 16, .75, .5)
    g.halka('bakir', [(1.5, .2), (1.35, 6), (1.2, 33), (1.75, 34.4), (1.9, 36.6), (1.45, 36.6), (1.2, 34.6)], 8 if uzak else 14, 1.)   # baca + agiz
    g.halka('tahta', [(R_kesit(z) - 1.5, z) for z in ((6, 14, 24, 33) if uzak else (5.2, 9, 13, 18, 23, 28, 33))], 8 if uzak else 16, .38)   # ic govde: golgede kalan koyu cekirdek
    # kepenk halkalari
    kat = 7 if uzak else 11; z = 7.
    for k in range(kat):
        dz = 28.5 / kat * (1.12 - .24 * k / kat); r = R_kesit(z); n = 9 if uzak else max(9, int(r * 2.35)); boy = dz * 1.5; eg = math.radians(31 - 13 * k / kat)
        for i in range(n):
            a = (i + .5 * (k % 2)) * math.tau / n; en = math.pi * r / n * .94; ton = R.choice((.66, .8, .95)) * (1.05 - .02 * k); T = Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((r - .75, 0, z + dz * .75)) @ Matrix.Rotation(-eg, 4, 'Y')
            # pul: ust dar, alt genis, ucu sivri; kalinlikli
            pr = [(-en * .55, 0), (en * .55, 0), (en, -boy * .62), (0, -boy), (-en, -boy * .62)]; on = [T @ Vector((.16, y, w)) for y, w in pr]; ar = [T @ Vector((-.02, y, w)) for y, w in pr]
            g.yuz('tahta', on, ton, 1.9)
            if uzak: continue
            g.yuz('tahta', ar[::-1], ton * .55, 1.9)
            for j in range(5): e = (j + 1) % 5; g.yuz('tahta', [on[e], on[j], ar[j], ar[e]], ton * .72, 1.9)
            g.kutu('bakir', T @ Matrix.Translation((.2, 0, -boy * .30)), .05, en * .8, .09, .9)   # bakir serit
        z += dz
    return g


def carp():
    g = Ag(); T = Matrix.Identity(4)
    for i in range(8):
        a = i * math.tau / 8; Tb = Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((6.9, 0, 1.6)); w = 6.9 * math.tan(math.pi / 8)
        if i % 2: g.kutu('tas', Tb, .7, w + .25, 3.1)
        else: [g.kutu('tas', Tb @ Matrix.Translation((0, s * (w - .35), 0)), .7, .62, 3.1) for s in (-1, 1)]
    g.halka('tas', [(8.5, 4.7), (8.5, 5.15), (0, 5.15)], 8, 1, .5); g.halka('tas', [(0, 4.7), (8.5, 4.7)], 8, 1, .5); g.halka('tas', [(8.5, -1.5), (8.5, .12), (0, .121)], 8, 1, .5); g.halka('tas', [(R_kesit(z) - .2, z) for z in (5.1, 10, 16, 24, 34.5)] + [(0, 36.6)], 8); g.halka('tas', [(1.5, .1), (1.4, 5)], 8); return g


for k in ('tahta', 'tas'):   # kopya malzeme: kose rengi carpani ve metalik / isik ayari temiz
    n = M[k].node_tree.nodes.get('Principled BSDF')
    if n: n.inputs['Metallic'].default_value = 0; [M[k].node_tree.links.remove(l) for l in list(M[k].node_tree.links) if l.to_socket.name == 'Normal' and l.to_node == n]
L = kur().obje('yakin'); U = kur(True).obje('uzak'); X = carp().obje('kaba')
for o in X: o.name = 'kaba-colonly'; o.data.materials.clear()
tri = lambda O: sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in O); bpy.ops.object.select_all(action='DESELECT')
for o in L + U + X: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=C + 'yn_kozalak.glb', export_format='GLB', use_selection=True, export_yup=True, export_image_format='AUTO', export_vertex_color='ACTIVE'); print('KULE ucgen yakin/uzak/carpisma', tri(L), tri(U), tri(X), 'KB', os.path.getsize(C + 'yn_kozalak.glb') // 1024)
