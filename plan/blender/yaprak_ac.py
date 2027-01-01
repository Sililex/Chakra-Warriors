"""Koyu kalmış ağaçları açar (2026-12-23, kullanıcı: "ölüm ormanı hâlâ çok karanlık, atmosferik olsun dedik karartmışın").
1) dev orman ağaçlarının yakın yaprağı öbür ağaçların üçte biri parlaklıktaydı: köşe rengi hedef ortalamaya çekilir; kabuk / yosun da açılır
2) uzak kartı yakın yaprağından belirgin koyu olan türlerde kart dokusu yakın yaprağın ortalamasına çekilir (yaklaşınca renk atlaması da biter)
Ölçer ve farkı kapatır: ikinci kez koşulunca bir şey değiştirmez. Blender'dan bu ağaçlar yeniden çıkarsa tekrar koşulur, sonra içe aktarma."""
import contextlib, glob, io, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = sys.argv[:1]
with contextlib.redirect_stdout(io.StringIO()): import malzeme_tek as M
import numpy as np
from PIL import Image
K = M.KOK + '/'; YDK = os.path.abspath(K + '../../../_tmp/doku_yedek/yaprak_ac') + '/'
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
PAR = lambda c: float(np.dot(c, (.2126, .7152, .0722)))
HEDEF = {'tree_deathforest_giant_': (62, 100, 40), 'flora_giant_forest_': (66, 108, 36)}   # Konoha devlerinden (75, 116, 37) biraz derin, siyah değil
KABUK = {'M_bark_deathforest': (.56, .45, .33), 'M_fc_barkcard_bark_broadleaf_3': (.42, .37, .2), 'M_moss_deathforest': (.13, .27, .05)}


def yedek(p):
    y = YDK + os.path.relpath(p, K)
    if not os.path.exists(y): os.makedirs(os.path.dirname(y), exist_ok=True); shutil.copy2(p, y)


_t = {}
def ort(p, j, bn):
    T = np.zeros(3); W = 0.
    for me in j['meshes']:
        for q in me['primitives']:
            if 'material' not in q or 'TEXCOORD_0' not in q['attributes']: continue
            m = j['materials'][q['material']]
            if m.get('alphaMode') != 'MASK': continue
            pb = m['pbrMetallicRoughness']; u = os.path.normpath(os.path.join(os.path.dirname(p), j['images'][j['textures'][pb['baseColorTexture']['index']]['source']]['uri']))
            if u not in _t: _t[u] = np.asarray(Image.open(u).convert('RGBA').resize((256, 256))) / 255.
            im = _t[u]; uv = M.ondalik(j, bn, q['attributes']['TEXCOORD_0']); ix = M.ham(j, bn, q['indices']).reshape(-1, 3); P = M.ondalik(j, bn, q['attributes']['POSITION'])
            c = M.ondalik(j, bn, q['attributes']['COLOR_0'])[:, :3] if 'COLOR_0' in q['attributes'] else np.ones((len(uv), 3))
            A = np.linalg.norm(np.cross(P[ix[:, 1]] - P[ix[:, 0]], P[ix[:, 2]] - P[ix[:, 0]]), axis=1)
            for a, b in ((.2, .2), (.6, .2), (.2, .6), (.33, .33)):
                t = (uv[ix[:, 0]] * (1 - a - b) + uv[ix[:, 1]] * a + uv[ix[:, 2]] * b) % 1.
                px = im[(t[:, 1] * 255).astype(int), (t[:, 0] * 255).astype(int)]; al = (px[:, 3] > .5) * A
                T += (lin(px[:, :3]) * c[ix].mean(1) * np.array(pb.get('baseColorFactor', [1, 1, 1, 1])[:3]) * al[:, None]).sum(0); W += al.sum()
    return T / max(W, 1e-9)


for on, hd in HEDEF.items():
    for p in sorted(glob.glob(K + 'nature/' + on + '?.glb')):
        j, bn = M.oku(p); o = ort(p, j, bn); g = lin(np.array(hd) / 255.) / np.maximum(o, 1e-5); bn = bytearray(bn); deg = PAR(o) < .85 * PAR(lin(np.array(hd) / 255.))
        yap = set()
        for me in j['meshes']:
            for q in me['primitives']:
                if 'material' in q and j['materials'][q['material']].get('alphaMode') == 'MASK' and deg: yap.add(q['attributes']['COLOR_0'])
        for i in yap:
            a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; assert 'sparse' not in a
            n = M.EN[a['type']]; t = np.dtype(M.DT[a['componentType']]); st = v.get('byteStride', 0) or t.itemsize * n; ust = 1. if t.kind == 'f' else np.iinfo(t).max
            r = np.ndarray((a['count'], n), t, bn, v.get('byteOffset', 0) + a.get('byteOffset', 0), (st, t.itemsize))
            r[:, :3] = np.clip(r[:, :3].astype('f8') / ust * g, 0, 1) * ust
        for m in j['materials']:
            if m['name'] in KABUK and m['pbrMetallicRoughness']['baseColorFactor'][0] < KABUK[m['name']][0] - .02: m['pbrMetallicRoughness']['baseColorFactor'][:3] = KABUK[m['name']]; deg = True
        if deg: yedek(p); M.yaz(p, j, bytes(bn))
        print(os.path.basename(p), (srgb(o) * 255).round(), '->', (srgb(ort(p, *M.oku(p))) * 255).round())
for u in sorted(glob.glob(K + 'uzak/*.glb')):
    nm = os.path.basename(u)[:-4]; y = K + 'nature/' + nm + '.glb'
    if not os.path.exists(y) or 'snow' in nm: continue
    a = ort(u, *M.oku(u)); b = ort(y, *M.oku(y))
    if PAR(b) < 1e-4 or PAR(a) > .72 * PAR(b): continue
    j, bn = M.oku(u); d = os.path.normpath(os.path.join(os.path.dirname(u), j['images'][0]['uri'])); yedek(d)
    im = Image.open(d).convert('RGBA'); r = np.asarray(im).astype('f8') / 255.
    for _ in range(4):   # kırpılan parlak yerler yüzünden birkaç tur
        g = b / np.maximum(a, 1e-5); L = lin(r[..., :3]); r[..., :3] = srgb(np.clip(np.maximum(L, .0015) * g, 0, 1)); _t[d] = np.asarray(Image.fromarray((r * 255).round().astype('u1')).resize((256, 256))) / 255.; a2 = a; a = ort(u, j, bn)
    Image.fromarray((np.clip(r, 0, 1) * 255).round().astype('u1')).save(d); print('uzak', nm, (srgb(a2) * 255).round(), '->', (srgb(a) * 255).round(), 'yakin', (srgb(b) * 255).round())


# --- 3) kabuk: dev orman gövdeleri ve kök kemerleri 44-72 parlaklıkta, gölgede simsiyah kalıyordu; malzeme başına ortalama hedefe çekilir
GOVDE = {'tree_deathforest_giant_': (114, 95, 68), 'root_deathforest_arch_': (152, 132, 90), 'log_fallen_gian': (140, 120, 84), 'flora_giant_forest_': (98, 78, 54)}
YOSUN = (104, 142, 62)


def kat(p, j, bn, q, m):
    pb = m['pbrMetallicRoughness']; t = np.ones(3)
    if 'baseColorTexture' in pb:
        u = os.path.normpath(os.path.join(os.path.dirname(p), j['images'][j['textures'][pb['baseColorTexture']['index']]['source']]['uri']))
        if ('k', u) not in _t: _t['k', u] = lin(np.asarray(Image.open(u).convert('RGB').resize((128, 128))) / 255.).reshape(-1, 3).mean(0)
        t = _t['k', u]
    c = M.ondalik(j, bn, q['attributes']['COLOR_0'])[:, :3].mean(0) if 'COLOR_0' in q['attributes'] else np.ones(3)
    return t * c


for on, hd in GOVDE.items():
    for p in sorted(glob.glob(K + 'nature/' + on + '?.glb')):
        j, bn = M.oku(p); G = {}; deg = False
        for me in j['meshes']:
            for q in me['primitives']:
                m = j['materials'][q['material']] if 'material' in q else {}
                if m and m.get('alphaMode') != 'MASK': G.setdefault(q['material'], []).append(q)
        bn = bytearray(bn); carp = {}
        for k, L in G.items():
            m = j['materials'][k]; pb = m['pbrMetallicRoughness']; f = np.array(pb.get('baseColorFactor', [1, 1, 1, 1])[:3], 'f8'); o = np.mean([kat(p, j, bytes(bn), q, m) for q in L], 0)
            h = lin(np.array(YOSUN if 'moss' in m['name'] else hd) / 255.)
            if PAR(o * f) > .85 * PAR(h): continue
            deg = True; g = h / np.maximum(o * f, 1e-5); fy = np.minimum(1., f * g); pb['baseColorFactor'] = [float(v) for v in fy] + [1.0]; kalan = f * g / fy
            for q in L:
                if 'COLOR_0' in q['attributes']: carp.setdefault(q['attributes']['COLOR_0'], kalan)
        for i, g in carp.items():
            if g.max() < 1.01: continue
            a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; n = M.EN[a['type']]; t = np.dtype(M.DT[a['componentType']]); st = v.get('byteStride', 0) or t.itemsize * n; ust = 1. if t.kind == 'f' else np.iinfo(t).max
            r = np.ndarray((a['count'], n), t, bn, v.get('byteOffset', 0) + a.get('byteOffset', 0), (st, t.itemsize)); r[:, :3] = np.clip(r[:, :3].astype('f8') / ust * g, 0, 1) * ust
        if deg: yedek(p); M.yaz(p, j, bytes(bn)); print('kabuk', os.path.basename(p), '%d malzeme' % len(G))
