"""Konoha 2 oyun ciktisi: her bina icin glb = yakin ag + uzak ag + carpisma (uzak agdan); yikik hali ayri glb (2 yikim yonu).
Doku gomulmez: malzemeler oyunda ortak 4 .tres (icerik dosyasinda 'use_external'). Orijin = ana kapi onu zemin, on -Y (oyunda +Z)."""
import sys, os, json, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from binalar import *
import sur   # koy suru: B tablosuna sur_duz / sur_kule / sur_kapi / sur_nehir ekler
KOK = 'D:/Naruto 3D Game/godot/'; D = KOK + 'assets/world_bl/konoha2/'; os.makedirs(D, exist_ok=True)
IMP = open(KOK + 'assets/world_bl/konoha/konoha_res_block_a.glb.import', encoding='utf8').read()
KAPI = dict(dar_ev=-1.2, kanatli_ev=-2., blok_c=-8 * .28, blok_d=-10 * .28, ev_a=-8.5 * .25, ev_b=-7 * .25, ev_c=-9.5 * .25, sutunlu=0)
TAB = dict(kule_kahve=(8.6, 8.6), kule_gri=(9.4, 9.4), yuvarlak_kat=(11.4, 11.4), kure_depo=(10.7, 10.6), sutunlu=(12.2, 11.3), blok_a=(9.2, 8.2), blok_b=(11.2, 9.2), blok_c=(8.2, 9.2), blok_d=(10.2, 8.7), blok_e=(7.2, 7.7), ev_a=(8.7, 7.2), ev_b=(7.2, 7.7), ev_c=(9.7, 7.7))


KAT4 = ('K2_siva', 'K2_cati', 'K2_beton', 'K2_parca')


def tekle(o):   # bina basina TEK cizim: doku katmani UV2.x'te, malzeme K2_tek (doku dizisi)
    me = o.data; ad = [m.name.split('.')[0] if m else '' for m in me.materials]
    if not any(a in KAT4 for a in ad) or any(a not in KAT4 for a in ad):
        return
    u = me.uv_layers.new(name='UV2'); k = []
    for p in me.polygons:
        k += [(KAT4.index(ad[p.material_index]) + .5) / 4, .5] * len(p.loop_indices)
    u.data.foreach_set('uv', k); me.uv_layers.active_index = 0; me.materials.clear(); me.materials.append(bpy.data.materials.get('K2_tek') or bpy.data.materials.new('K2_tek'))
    me.polygons.foreach_set('material_index', [0] * len(me.polygons)); me.update()


def yaz(ad, L, dx=0.):
    for o in bpy.data.objects:
        o.select_set(False)
    for o, n in L:
        bpy.context.scene.collection.objects.link(o); o.name = n; o.data.name = n; o.select_set(True)
        o.data.transform(Matrix.Translation((-dx, 0, 0)))
        if n.endswith('-colonly'):
            o.data.materials.clear()
        else:
            tekle(o)
    bpy.ops.export_scene.gltf(filepath=D + ad + '.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
    sub = ','.join('"%s": {"use_external/enabled": true,"use_external/path": "res://assets/world_bl/konoha2/%s.tres"}' % (m, m) for m in ('K2_siva', 'K2_cati', 'K2_beton', 'K2_parca', 'K2_fener', 'K2_bayrak', 'K2_tel', 'K2_tek'))
    s = re.sub(r'_subresources=\{.*?\n\}(?=\n)', '_subresources={}', re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', IMP), flags=re.S).replace('konoha/konoha_res_block_a.glb', 'konoha2/' + ad + '.glb').replace('_subresources={}', '_subresources={"materials": {%s}}' % sub).replace('ensure_tangents=true', 'ensure_tangents=false')
    if not os.path.exists(D + ad + '.glb.import'):
        open(D + ad + '.glb.import', 'w', encoding='utf8', newline='\n').write(s)
    print('CIKTI', ad, [o['ucgen'] for o, n in L if 'ucgen' in o])
    for o, n in L:
        bpy.data.objects.remove(o)


YALNIZ = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else ''   # 'esya': yalniz sokak esyasi
if YALNIZ == 'berber':   # her koyun berberi (ic_berber.py)
    import ic_berber as ib
    for koy in ib.KOY:
        yaz('k2_int_berber_' + koy, [(bitir(ib.oda(koy), 'o'), 'oda'), (bitir(ib.katilar(), 'k'), 'kaba-colonly')])
        yaz('k2_berber_tabela_' + koy, [(bitir(ib.tabela(koy), 't'), 'tabela'), (bitir(ib.tabela(koy, True), 'k'), 'kaba-colonly')])
    print('CIKTI_OK'); sys.exit(0)
if YALNIZ == 'zirve':   # Bes Kage zirvesi salonlari (ic_zirve.py)
    import ic_zirve as iz
    for tip in ('koy', 'tetsu'):   # altinci koltuk
        g_, S_, k_ = iz.alti(tip); yaz('k2_int_zirve_alti_' + tip, [(bitir(g_, 'o'), 'koltuk')] + [(bitir(s, 's'), 'sancak_' + k) for k, s, _ in S_] + [(bitir(b, 'b'), 'sapka_' + k) for k, _, b in S_] + [(bitir(k_, 'k'), 'kaba-colonly')])
    if 'alti' in sys.argv: print('CIKTI_OK'); sys.exit(0)
    for koy in iz.SALON:
        yaz('k2_int_zirve_' + koy, [(bitir(iz.SALON[koy](), 'oda'), 'oda')] + [(bitir(g, 's'), 'sapka_' + k) for k, g in iz.sapkalar(koy)] + [(bitir(iz.katilar(koy), 'k'), 'kaba-colonly')])
    print('CIKTI_OK'); sys.exit(0)
if YALNIZ == 'ev':   # yalniz oyuncu evinin ici
    import ic_ev
    lm = bitir(ic_ev.lamba(), 'lamba'); L = [(bitir(ic_ev.oda(), 'o'), 'oda'), (bitir(ic_ev.es(), 'e'), 'evli'), (lm, 'lamba'), (bitir(ic_ev.katilar(), 'k'), 'kaba-colonly')] + [(bitir(ic_ev.cocuk(i), 'c'), 'cocuk_%d' % i) for i in range(3)] + [(bitir(ic_ev.aile(i), 'a'), 'aile_%d' % i) for i in range(5)]
    lm.location = (0, 5.5, ic_ev.H); yaz('k2_int_ev', L)
    print('CIKTI_OK'); sys.exit(0)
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


SUR = '--' in sys.argv and sys.argv[-1] == 'sur'   # yalniz sur glb'leri (olcu tablosu degismez)
for ad, f in B.items():
    if ad.startswith('sur_'):
        yaz('k2_' + ad, [(f(False), 'yakin'), (f(False, 0, True), 'uzak'), (f(False, 0, True), 'kaba-colonly')])
        for t in (0, 1):
            yaz('k2_%s_yikik_%d' % (ad, t), [(f(True, t), 'yakin'), (f(True, t, True), 'uzak'), (f(True, t, True), 'kaba-colonly')])
        continue
    if SUR:
        continue
    dx = KAPI.get(ad, 0.); tas = f(False, 0, True); olc(ad, tas, dx)
    if ad in TAB:
        w, d = TAB[ad]; FP['k2_' + ad] = [round(-w / 2 - dx, 2), round(w / 2 - dx, 2), round(d, 2)]
    else:
        q = [v.co for v in tas.data.vertices if .3 < v.co.z < 2.6]; FP['k2_' + ad] = [round(min(p.x for p in q) - dx, 2), round(max(p.x for p in q) - dx, 2), round(max(p.y for p in q), 2)]
    if YALNIZ:
        continue
    if os.environ.get('K2_AD') and ad not in os.environ['K2_AD'].split(','):   # yalniz verilen binalar yeniden yazilir (olcu tablosu hepsinden)
        continue
    yaz('k2_' + ad, [(f(False), 'yakin'), (f(False, 0, True), 'uzak'), (f(False, 0, True), 'kaba-colonly')], dx)
    for t in (0, 1):
        yaz('k2_%s_yikik_%d' % (ad, t), [(f(True, t), 'yakin'), (f(True, t, True), 'uzak'), (f(True, t, True), 'kaba-colonly')], dx)
if os.environ.get('K2_AD') and not SUR:      # olcu tablosunda yalniz yukseklik + tel yerleri tazelenir
    q = KOK + 'scripts/world/k2_olcu.gd'; t = open(q, encoding='utf8', newline='').read()
    for k_, d_ in (('YUK', YUK), ('TEL', TEL)): t = re.sub(r'(const %s := )\{.*?\}(?=\r?\n)' % k_, lambda m: m.group(1) + json.dumps(d_), t, count=1)
    open(q, 'w', encoding='utf8', newline='').write(t)
if SUR or os.environ.get('K2_AD'):
    print('CIKTI_OK'); sys.exit(0)
# fener dizisi: iki ahsap direk arasi sarkan kablo; diziyi malzemenin ruzgari sallar (direkte 0, ortada en cok)
for ad, L in () if YALNIZ else (('k2_fener_genis', 15.6), ('k2_fener_dar', 9.4)):
    g = Ag(5); n = 14; P = [V((-L / 2 + L * i / n, 0, 5.5 - 1.1 * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]; g.boru(P, .022, h('#2a2a30'), 4)
    for p in P[1:-1]:
        fener(g, p.x, p.y, p.z - .42, .22)
    a = bitir(g, 'dizi'); a.data.materials.clear(); m = bpy.data.materials.new('K2_fener'); a.data.materials.append(m)
    for p in a.data.polygons:
        p.material_index = 0
    g = Ag(6); k = Ag(6)
    for s in (-1, 1):
        for i in range(n):   # kablonun ustunde yurunur
            a_, b_ = P[i], P[i + 1]; k.yuz([a_ + V((0, -.16, .03)), b_ + V((0, -.16, .03)), b_ + V((0, .16, .03)), a_ + V((0, .16, .03))], BETON, [(0, 0)] * 4, GRI, (0, 0, 1))
        g.boru([(s * L / 2, 0, -.4), (s * L / 2, 0, 5.75)], .09, AHSK, 7, AHSAP); g.kutu((s * L / 2, 0, .15), (.34, .34, .3), BETON, GRI); g.kutu((s * L / 2, 0, 5.8), (.3, .3, .08), CATI, CATIK); k.kutu((s * L / 2, 0, 2.8), (.2, .2, 5.8), BETON, GRI)
    yaz(ad, [(a, 'dizi_cloth'), (bitir(g, 'd'), 'direk'), (bitir(k, 'k'), 'kaba-colonly')])
    bpy.data.materials.remove(m)
# elektrik: cati diregi (3 izolatorlu kol) + 1 birimlik tel (oyunda boyu / sarkmasi verilir)
g = Ag(7); g.boru([(0, 0, -.5), (0, 0, 2.1)], .06, AHSK, 7, AHSAP); g.kutu((0, 0, 1.75), (.1, 1.15, .1), PARCA, AHSK, AHSAP); g.kutu((.0, 0, 1.25), (.3, .24, .36), PARCA, BORU, METAL)
for y in (-.45, 0, .45):
    g.boru([(0, y, 1.78), (0, y, 2.0 if y else 2.18)], .05, h('#e9e4d6'), 7, DUZ)
yaz('k2_direk_cati', [(bitir(g, 'd'), 'direk')])
g = Ag(8); g.boru([(i / 14, 0, 0) for i in range(15)], .024, h('#24242a'), 4, DUZ); a = bitir(g, 't'); a.data.materials.clear(); m = bpy.data.materials.new('K2_tel'); a.data.materials.append(m)
for p in a.data.polygons:
    p.material_index = 0
yaz('k2_tel', [(a, 'tel')]); bpy.data.materials.remove(m)
import ic_ev   # oyuncu evinin ici
lm = bitir(ic_ev.lamba(), 'lamba'); L = [(bitir(ic_ev.oda(), 'o'), 'oda'), (bitir(ic_ev.es(), 'e'), 'evli'), (lm, 'lamba'), (bitir(ic_ev.katilar(), 'k'), 'kaba-colonly')] + [(bitir(ic_ev.cocuk(i), 'c'), 'cocuk_%d' % i) for i in range(3)] + [(bitir(ic_ev.aile(i), 'a'), 'aile_%d' % i) for i in range(5)]
lm.location = (0, 5.5, ic_ev.H); yaz('k2_int_ev', L)
import esya
DUV, AVL, TUM = {}, {}, {}
for ad, (f, yer) in esya.E.items():
    o = f(); xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]
    TUM['k2_esya_' + ad] = (DUV if yer == 'duvar' else AVL if yer == 'avlu' else {})['k2_esya_' + ad] = [round(v, 2) for v in (min(xs), max(xs), -min(ys), max(ys))]   # oyunda +z = -y
    yaz('k2_esya_' + ad, [(o, 'yakin'), (f(True), 'kaba-colonly')])
open(KOK + 'scripts/world/k2_olcu.gd', 'w', encoding='utf8', newline='\r\n').write('extends RefCounted\n## plan/blender/konoha2/cikti.py yazar (elle degistirme): yeni Konoha binalarinin taban izi [x_min, x_max, derinlik]\nconst FP := ' + json.dumps(FP) + '\n## en yuksek nokta; cati tel diregi yerleri [x, z, y]\nconst YUK := ' + json.dumps(YUK) + '\nconst TEL := ' + json.dumps(TEL) + '\n## sokak esyasi [x_min, x_max, one, arkaya]: duvar dibi / avlu\nconst DUVAR := ' + json.dumps(DUV) + '\nconst AVLU := ' + json.dumps(AVL) + '\n## isleve gore bina esyasi + butun esya olculeri\nconst MEKAN := ' + json.dumps({'konoha_' + a: ['k2_esya_' + x for x in b] for a, b in esya.MEKAN.items()}) + '\nconst ESYA := ' + json.dumps(TUM) + '\n')
print('CIKTI_OK')
