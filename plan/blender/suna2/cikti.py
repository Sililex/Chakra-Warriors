"""Sunagakure 2 oyun ciktisi: her bina icin glb = yakin ag + uzak ag + carpisma (uzak agdan); yikik hali ayri glb (2 yikim yonu).
Doku gomulmez: malzemeler oyunda ortak 4 .tres (icerik dosyasinda 'use_external'). Orijin = ana kapi onu zemin, on -Y (oyunda +Z)."""
import sys, os, json, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from binalar import *
KOK = 'D:/Naruto 3D Game/godot/'; D = KOK + 'assets/world_bl/suna2/'; os.makedirs(D, exist_ok=True)
IMP = open(KOK + 'assets/world_bl/konoha/konoha_res_block_a.glb.import', encoding='utf8').read()
# govde taban izi disinda kalan avlu: AVL_ON[ad] = onde ne kadar yer (kapi onu + avlu)


def yaz(ad, L, dx=0.):
    for o in bpy.data.objects:
        o.select_set(False)
    for o, n in L:
        bpy.context.scene.collection.objects.link(o); o.name = n; o.data.name = n; o.select_set(True)
        o.data.transform(Matrix.Translation((-dx, 0, 0)))
        if n.endswith('-colonly'):
            o.data.materials.clear()
    bpy.ops.export_scene.gltf(filepath=D + ad + '.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
    sub = ','.join('"%s": {"use_external/enabled": true,"use_external/path": "res://assets/world_bl/suna2/%s.tres"}' % (m, m) for m in ('S2_siva', 'S2_kaya', 'S2_beton', 'S2_parca', 'S2_bez', 'S2_tel'))
    s = re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', IMP).replace('konoha/konoha_res_block_a.glb', 'suna2/' + ad + '.glb').replace('_subresources={}', '_subresources={"materials": {%s}}' % sub).replace('ensure_tangents=true', 'ensure_tangents=false')
    if not os.path.exists(D + ad + '.glb.import'):
        open(D + ad + '.glb.import', 'w', encoding='utf8', newline='\n').write(s)
    print('CIKTI', ad, [o['ucgen'] for o, n in L if 'ucgen' in o])
    for o, n in L:
        bpy.data.objects.remove(o)


YALNIZ = (sys.argv[sys.argv.index('--') + 1:] + [''])[0] if '--' in sys.argv else ''
FP, YUK, TEL = {}, {}, {}
from mathutils.bvhtree import BVHTree


def olc(ad, o, dx):   # cati yuksekligi + tel diregi dikilebilecek cati noktalari (yukaridan isin)
    me = o.data; t = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); q = [v.co for v in me.vertices if v.co.z > 3]; zt = max(p.z for p in q)
    q = [p for p in q if .35 * zt < p.z]; x0, x1, y0, y1 = min(p.x for p in q), max(p.x for p in q), min(p.y for p in q), max(p.y for p in q); L = []
    for a, b in ((.22, .22), (.78, .22), (.22, .78), (.78, .78), (.5, .5)):
        x, y = x0 + (x1 - x0) * a, y0 + (y1 - y0) * b; n = t.ray_cast(V((x, y, 60)), V((0, 0, -1)))
        if n[0] and n[0].z > .4 * zt:
            L.append([round(x - dx, 2), round(-y, 2), round(n[0].z, 2)])
    YUK['k2_' + ad] = round(zt, 2); TEL['k2_' + ad] = L


def kutu_iz(o, z0=.15, z1=2.2):   # yerdeki iz (avlu esyasi dahil): x0, x1, arka, on (oyunda +z on)
    q = [v.co for v in o.data.vertices if z0 < v.co.z < z1] or [v.co for v in o.data.vertices if v.co.z < 2.2]; return [round(min(p.x for p in q), 2), round(max(p.x for p in q), 2), round(max(p.y for p in q), 2), round(-min(p.y for p in q), 2)]


import parca, ic_ev, esya
if YALNIZ == 'ev':   # yalniz oyuncu evinin ici
    lm = bitir(ic_ev.lamba(), 'lamba'); L = [(bitir(ic_ev.oda(), 'o'), 'oda'), (bitir(ic_ev.es(), 'e'), 'evli'), (lm, 'lamba'), (bitir(ic_ev.katilar(), 'k'), 'kaba-colonly')] + [(bitir(ic_ev.cocuk(i), 'c'), 'cocuk_%d' % i) for i in range(3)] + [(bitir(ic_ev.aile(i), 'a'), 'aile_%d' % i) for i in range(5)]
    lm.location = (0, 5.5, ic_ev.H); yaz('s2_int_ev', L)
    print('CIKTI_OK'); sys.exit(0)
DUV, AVL = {}, {}
if YALNIZ in ('', 'kaya'):
    for ad, sd, boy, yar in (('a', 3.3, 40., 13.), ('b', 8.1, 30., 11.), ('c', 15.7, 21., 9.)):
        yaz('s2_kaya_' + ad, [(parca.KAYALIK(sd, boy, yar), 'yakin'), (parca.KAYALIK(sd, boy, yar), 'kaba-colonly')])
if YALNIZ == 'kaya':
    sys.exit(0)
if YALNIZ != 'parca':
    for ad, f in B.items():
        if YALNIZ and YALNIZ != 'olcu' and ad not in YALNIZ.split(','):
            continue
        tas = f(False, 0, True); olc(ad.replace('k2_', ''), tas, 0); FP['s2_' + ad] = kutu_iz(f(False))
        if YALNIZ == 'olcu':
            continue
        yaz('s2_' + ad, [(f(False), 'yakin'), (f(False, 0, True), 'uzak'), (f(False, 0, True, True), 'kaba-colonly')])
        for t in (0, 1):
            yaz('s2_%s_yikik_%d' % (ad, t), [(f(True, t), 'yakin'), (f(True, t, True), 'uzak'), (f(True, t, True, True), 'kaba-colonly')])
YUK = {k.replace('k2_', 's2_'): v for k, v in YUK.items()}; TEL = {k.replace('k2_', 's2_'): v for k, v in TEL.items()}
for ad, f in parca.PA.items():
    if YALNIZ in ('', 'parca'):
        yaz('s2_' + ad, [(f(), 'yakin')] + ([(f(False, True), 'uzak')] if ad in ('kopru', 'kapi') else []) + ([(f(True), 'kaba-colonly')] if ad != 'direk_cati' else []))
if YALNIZ in ('', 'parca'):
    for t in (0, 1):
        yaz('s2_kopru_yikik_%d' % t, [(parca.PA['kopru'](False, False, True), 'yakin')])
    yaz('s2_kanyon', [(o, n) for n, o in parca.KANYON()])
    g = Ag(8); g.boru([(i / 14, 0, 0) for i in range(15)], .024, h('#24242a'), 4, DUZ); a = bitir(g, 't'); a.data.materials.clear(); m = bpy.data.materials.new('S2_tel'); a.data.materials.append(m)
    for p in a.data.polygons:
        p.material_index = 0
    yaz('s2_tel', [(a, 'tel')]); bpy.data.materials.remove(m)
    lm = bitir(ic_ev.lamba(), 'lamba'); L = [(bitir(ic_ev.oda(), 'o'), 'oda'), (bitir(ic_ev.es(), 'e'), 'evli'), (lm, 'lamba'), (bitir(ic_ev.katilar(), 'k'), 'kaba-colonly')] + [(bitir(ic_ev.cocuk(i), 'c'), 'cocuk_%d' % i) for i in range(3)] + [(bitir(ic_ev.aile(i), 'a'), 'aile_%d' % i) for i in range(5)]
    lm.location = (0, 5.5, ic_ev.H); yaz('s2_int_ev', L)
for ad, (f, yer) in esya.E.items():
    o = f(); xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]
    (DUV if yer == 'duvar' else AVL)['s2_esya_' + ad] = [round(v, 2) for v in (min(xs), max(xs), -min(ys), max(ys))]   # oyunda +z = -y
    if YALNIZ in ('', 'parca'):
        yaz('s2_esya_' + ad, [(o, 'yakin'), (f(True), 'kaba-colonly')])
if YALNIZ in ('', 'olcu'):
    KOP = {'s2_' + k: v for k, v in KOPRU.items()}
    open(KOK + 'scripts/world/s2_olcu.gd', 'w', encoding='utf8', newline='\r\n').write('extends RefCounted\n## plan/blender/suna2/cikti.py yazar (elle degistirme): Sunagakure binalarinin yerdeki izi [x_min, x_max, arka, on]\nconst FP := ' + json.dumps(FP) + '\n## en yuksek nokta; cati tel diregi yerleri [x, z, y]\nconst YUK := ' + json.dumps(YUK) + '\nconst TEL := ' + json.dumps(TEL) + '\n## kopru baglanan halka [merkez geride, dis yaricap, y]\nconst KOPRU := ' + json.dumps(KOP) + '\n## sokak esyasi [x_min, x_max, one, arkaya]: duvar dibi / avlu\nconst DUVAR := ' + json.dumps(DUV) + '\nconst AVLU := ' + json.dumps(AVL) + '\n')
print('CIKTI_OK')
