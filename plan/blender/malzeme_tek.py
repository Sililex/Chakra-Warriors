"""Çok malzemeli modelleri TEK malzemeye indirir (2026-12-23). Dango dükkânı 35, kitapçı 28 malzemeydi: bina başına o kadar çizim,
Konoha caddesinde 49 bina = 840 çizim. Malzemelerin hepsi ortak birkaç dokunun farklı rengi; burada her örgünün mat, ışımayan
parçaları tek parça olur: renk köşe rengine (karekök, 8 bitte koyu tonlar basamak yapmasın), doku numarası + pürüz UV2'ye yazılır.
Doku takımı _doku/tek_dizi.png (kareler halinde), malzeme _doku/KB_tek.tres (yıpranmalı, konoha_*) / KT_tek.tres (düz).
Blender'dan yeniden çıkan modelde tekrar koşulur; işlenmiş örgüye dokunmaz. Doku takımının sırası SABİT: yeni doku sona eklenir.
  python plan/blender/malzeme_tek.py konoha [common2 rural ...]         -> yalnız sayar
  python plan/blender/malzeme_tek.py konoha ... yaz                     -> yazar (sonra içe aktarma)
"""
import glob, json, os, re, shutil, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_a = sys.argv; sys.argv = sys.argv[:1]
from doku_ortak import oku, yaz, KOK, ORT
sys.argv = _a
KLS = [a for a in sys.argv[1:] if a != 'yaz']
YAZ = 'yaz' in sys.argv[1:]
LST = ORT + '/tek_dizi.json'
SUT = 4
DT = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
EN = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT2': 4, 'MAT3': 9, 'MAT4': 16}


def ham(j, bn, i):
    """accessor'ı olduğu türde dizi olarak okur (aralıklı ve seyrek yazılmış olanlar dahil)"""
    a = j['accessors'][i]; t = np.dtype(DT[a['componentType']]); n = EN[a['type']]; c = a['count']
    if 'bufferView' in a:
        v = j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0) or t.itemsize * n
        r = np.ndarray((c, n), t, bn, o, (st, t.itemsize)).copy()
    else:
        r = np.zeros((c, n), t)
    s = a.get('sparse')
    if s:
        vi = j['bufferViews'][s['indices']['bufferView']]; vv = j['bufferViews'][s['values']['bufferView']]
        ix = np.frombuffer(bn, DT[s['indices']['componentType']], s['count'], vi.get('byteOffset', 0) + s['indices'].get('byteOffset', 0))
        r[ix] = np.frombuffer(bn, t, s['count'] * n, vv.get('byteOffset', 0) + s['values'].get('byteOffset', 0)).reshape(-1, n)
    return r


def ondalik(j, bn, i):
    a = j['accessors'][i]; r = ham(j, bn, i).astype('f4')
    return r / {5121: 255.0, 5123: 65535.0}.get(a['componentType'], 1.0) if a.get('normalized') else r


def doku_adi(j, m):
    t = m.get('pbrMetallicRoughness', {}).get('baseColorTexture')
    if t is None:
        return ''
    if t.get('extensions') or t.get('texCoord', 0):
        return None
    u = j['images'][j['textures'][t['index']]['source']].get('uri', '')
    return u.split('/')[-1] if '/_doku/' in u else None


def golge_ac(v, c, ix, nr):
    """Köşe renginde pişmiş gölge payı (AO) yalnız küçük üçgende yerel gölgedir. Dört köşesi çitin / duvarın dibinde kalan dev yüzde
    (park çimi, mezarlık zemini, rıhtım) bütün yüzü karartıyordu (kullanıcı 2026-12-24: "en çirkin yapı şu park"): kenarı uzun üçgenlerin
    köşesinde payın alt sınırı vardır: yukarı bakan yüzde 0,85, duvarda 0,55 (kenar 0,8 m'ye kadar dokunulmaz, 2,4 m'den uzunda tam)."""
    I = np.asarray(ix).reshape(-1, 3); en = np.max([np.linalg.norm(v[I[:, a]] - v[I[:, b]], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], axis=0)
    k = np.zeros(len(v), 'f4'); w = np.clip((en - .8) / 1.6, 0, 1).astype('f4')
    for a in range(3): np.maximum.at(k, I[:, a], w)
    yk = np.round(v, 3); _, t = np.unique(yk, axis=0, return_inverse=True); m = np.zeros(t.max() + 1, 'f4'); np.maximum.at(m, t.ravel(), k)   # aynı yerdeki bölünmüş köşeler birlikte (dikiş izi olmasın)
    k = np.where(k > 0, m[t.ravel()], k)[:, None]
    tb = np.where(nr[:, 1:2] > .7, .85, .55) * k; en_c = np.maximum(c.max(1, keepdims=True), 1e-3)
    return np.where(en_c < tb, (c / en_c * .35 + .65) * tb, c).astype('f4')


def uygun(j, m):
    if m.get('alphaMode', 'OPAQUE') != 'OPAQUE' or 'emissiveTexture' in m or 'normalTexture' in m or any(m.get('emissiveFactor', [0])) or m.get('extensions'):
        return False
    if m['name'] in ('KB_tek', 'KT_tek') or m['name'].startswith('M_bez_'):      # M_bez_*: rüzgârda dalgalanan bez, kendi malzemesi (cam_isik.py bağlar)
        return False
    d = doku_adi(j, m)
    return d is not None and (d == '' or boy(d))


_boy = {}
def boy(d):
    if d not in _boy:
        from PIL import Image
        _boy[d] = Image.open(ORT + '/' + d).size == (1024, 1024)
    return _boy[d]


def isle(p, L, malz):
    j, bn = oku(p)
    M = j.get('materials', []); once = sonra = 0
    kul = set(); yeni = {}   # yeni accessor verisi: numara -> (dizi, tür)
    ac = j['accessors']
    def ekle(d, tip, hedef):
        ac.append({'componentType': 5126 if d.dtype == np.dtype('<f4') else 5125, 'count': len(d), 'type': tip}); yeni[len(ac) - 1] = (d, hedef)
        if tip == 'VEC3':
            ac[-1]['min'] = [float(x) for x in d.min(0)]; ac[-1]['max'] = [float(x) for x in d.max(0)]
        return len(ac) - 1
    mi = None
    carp = {n['mesh'] for n in j.get('nodes', []) if 'mesh' in n and '-col' in n.get('name', '')}   # çarpışma: malzemesi basamak ayrımında okunuyor, çizilmiyor
    for ki, me in enumerate(j.get('meshes', [])):
        if ki in carp:
            continue
        pr = me['primitives']; once += len(pr)
        U = [q for q in pr if 'material' in q and uygun(j, M[q['material']]) and 'targets' not in q and 'JOINTS_0' not in q['attributes'] and q.get('mode', 4) == 4 and 'indices' in q]
        if len(U) < 2:
            sonra += len(pr); continue
        P, N, T, C, K, I, tab = [], [], [], [], [], [], 0
        for q in U:
            m = M[q['material']]; pb = m.get('pbrMetallicRoughness', {}); at = q['attributes']
            v = ondalik(j, bn, at['POSITION']); n = len(v)
            c = np.ones((n, 3), 'f4')
            if 'COLOR_0' in at:
                c = golge_ac(v, ondalik(j, bn, at['COLOR_0'])[:, :3], ham(j, bn, q['indices']), ondalik(j, bn, at['NORMAL']))
            c = np.sqrt(np.clip(c * np.array(pb.get('baseColorFactor', [1, 1, 1, 1])[:3], 'f4'), 0, 1))
            d = doku_adi(j, m)
            if d and d not in L:
                L.append(d)
            P.append(v); N.append(ondalik(j, bn, at['NORMAL'])); T.append(ondalik(j, bn, at['TEXCOORD_0']) if 'TEXCOORD_0' in at else np.zeros((n, 2), 'f4'))
            C.append(np.concatenate([c, np.full((n, 1), 1.0 - min(pb.get('metallicFactor', 1.0), 1.0), 'f4')], 1))
            K.append(np.tile(np.array([[L.index(d) + 1 if d else 0, pb.get('roughnessFactor', 1.0)]], 'f4'), (n, 1)))
            I.append(ham(j, bn, q['indices']).astype('<u4') + tab); tab += n
        if mi is None:
            mi = len(M); M.append({'name': malz, 'doubleSided': True})
        f = lambda X: np.concatenate(X).astype('<f4')
        q0 = {'attributes': {'POSITION': ekle(f(P), 'VEC3', 34962), 'NORMAL': ekle(f(N), 'VEC3', 34962), 'TEXCOORD_0': ekle(f(T), 'VEC2', 34962),
              'TEXCOORD_1': ekle(f(K), 'VEC2', 34962), 'COLOR_0': ekle(f(C), 'VEC4', 34962)}, 'indices': ekle(np.concatenate(I), 'SCALAR', 34963), 'material': mi, 'mode': 4}
        me['primitives'] = [q0] + [q for q in pr if not any(q is u for u in U)]; sonra += len(me['primitives'])
    if mi is None or not YAZ:
        return once, sonra
    # kullanılmayan malzeme / doku / veri atılır, kalanlar yeniden numaralanır
    def yeniden(ad, kullanan):
        l = sorted(set(kullanan)); no = {o: k for k, o in enumerate(l)}; j[ad] = [j[ad][o] for o in l]
        return no
    PR = [q for me in j['meshes'] for q in me['primitives']]
    no = yeniden('materials', [q['material'] for q in PR if 'material' in q])
    for q in PR:
        if 'material' in q: q['material'] = no[q['material']]
    TX = []
    def gez(o):
        if isinstance(o, dict):
            for k, x in o.items():
                if k.endswith('Texture') and isinstance(x, dict) and 'index' in x: TX.append(x)
                else: gez(x)
        elif isinstance(o, list):
            for x in o: gez(x)
    gez(j['materials'])
    if 'textures' in j:
        no = yeniden('textures', [x['index'] for x in TX])
        for x in TX: x['index'] = no[x['index']]
        no = yeniden('images', [t['source'] for t in j['textures']])
        for t in j['textures']: t['source'] = no[t['source']]
        if any('sampler' in t for t in j['textures']):
            no = yeniden('samplers', [t['sampler'] for t in j['textures'] if 'sampler' in t])
            for t in j['textures']:
                if 'sampler' in t: t['sampler'] = no[t['sampler']]
        else: j.pop('samplers', None)
        for k in ('textures', 'images'):
            if not j[k]: del j[k]
    assert not any('bufferView' in i for i in j.get('images', [])), p + ' gömülü doku'
    G = []   # (sözlük, anahtar) accessor göndermeleri
    for q in PR:
        G += [(q['attributes'], k) for k in q['attributes']] + ([(q, 'indices')] if 'indices' in q else []) + [(t, k) for t in q.get('targets', []) for k in t]
    for a in j.get('animations', []):
        G += [(s, k) for s in a['samplers'] for k in ('input', 'output')]
    G += [(s, 'inverseBindMatrices') for s in j.get('skins', []) if 'inverseBindMatrices' in s]
    hed = {q['indices']: 34963 for q in PR if 'indices' in q}; hed.update({x: 34962 for q in PR for x in q['attributes'].values()})
    say = sorted({s[k] for s, k in G}); no = {o: k for k, o in enumerate(say)}; A, V, B = [], [], bytearray()
    for o in say:
        d = yeni[o][0] if o in yeni else ham(j, bn, o); a = {k: x for k, x in ac[o].items() if k not in ('bufferView', 'byteOffset', 'sparse')}
        s = d.tobytes(); st = d.dtype.itemsize * d.shape[1] if d.ndim > 1 else 4
        v = {'buffer': 0, 'byteOffset': len(B), 'byteLength': len(s)}
        if o in hed:
            v['target'] = hed[o]
            if hed[o] == 34962 and st % 4:   # köşe verisi 4'ün katı aralık ister
                ek = 4 - st % 4; r = d.view('u1').reshape(len(d), -1); s = np.concatenate([r, np.zeros((len(d), ek), 'u1')], 1).tobytes(); v['byteStride'] = st + ek; v['byteLength'] = len(s)
        a['bufferView'] = len(V); V.append(v); A.append(a); B += s; B += b'\0' * (-len(B) % 4)
    for s, k in G: s[k] = no[s[k]]
    j['accessors'], j['bufferViews'], j['buffers'] = A, V, [{'byteLength': len(B)}]
    y = KOK_Y + '/' + os.path.relpath(p, KOK).replace('\\', '/')
    if not os.path.exists(y):
        os.makedirs(os.path.dirname(y), exist_ok=True); shutil.copy2(p, y)
    yaz(p, j, bytes(B))
    ip = p + '.import'; t = open(ip, encoding='utf8').read()
    if '"%s": {' % malz not in t:
        e = '"%s": {\n"use_external/enabled": true,\n"use_external/fallback_path": "res://assets/world_bl/_doku/%s.tres",\n"use_external/path": "res://assets/world_bl/_doku/%s.tres"\n}' % (malz, malz, malz)
        if '_subresources={}' in t: t = t.replace('_subresources={}', '_subresources={\n"materials": {\n' + e + '\n}\n}')
        else:
            assert '"materials": {\n' in t, ip; t = t.replace('"materials": {\n', '"materials": {\n' + e + ',\n', 1)
        open(ip, 'w', encoding='utf8', newline='\n').write(t)
    return once, sonra


def dizi(L):
    from PIL import Image
    n = len(L); sat = (n + SUT - 1) // SUT; s = Image.new('RGB', (1024 * SUT, 1024 * sat), (230, 230, 230))
    for i, d in enumerate(L):
        s.paste(Image.open(ORT + '/' + d).convert('RGB'), ((i % SUT) * 1024, (i // SUT) * 1024))
    s.save(ORT + '/tek_dizi.png'); ip = ORT + '/tek_dizi.png.import'
    t = open(ip if os.path.exists(ip) else KOK + '/konoha2/k2_dizi.png.import', encoding='utf8').read()
    if not os.path.exists(ip):
        t = '[remap]\n\nimporter="2d_array_texture"\ntype="CompressedTexture2DArray"\n\n[deps]\n\nsource_file="res://assets/world_bl/_doku/tek_dizi.png"\n\n' + t[t.index('[params]'):]
    t = re.sub(r'slices/horizontal=\d+', 'slices/horizontal=%d' % SUT, t); t = re.sub(r'slices/vertical=\d+', 'slices/vertical=%d' % sat, t)
    open(ip, 'w', encoding='utf8', newline='\n').write(t)
    json.dump(L, open(LST, 'w', encoding='utf8', newline='\n'), indent=0)


KOK_Y = os.path.abspath(KOK + '/../../../_tmp/doku_yedek/malzeme_tek')
if __name__ == '__main__':
    L = json.load(open(LST, encoding='utf8')) if os.path.exists(LST) else []
    ilk = list(L); to = ts = 0; R = []
    for k in KLS:
        for p in sorted(glob.glob(KOK + '/' + k + '/**/*.glb', recursive=True)):
            a, b = isle(p, L, 'KB_tek' if os.path.basename(p).startswith('konoha_') else 'KT_tek'); to += a; ts += b
            if a - b > 8: R.append((a - b, a, b, os.path.basename(p)))
    if YAZ and (L != ilk or not os.path.exists(ORT + '/tek_dizi.png')): dizi(L)
    R.sort(reverse=True); print('parça', to, '->', ts, '| doku', len(L), L)
    for r in R[:25]: print(r)
