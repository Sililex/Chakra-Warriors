"""glb'deki bütün görünür parçaları malzeme başına tek parçaya indirir (CLAUDE.md 22). Çarpışma düğümleri (-colonly / -col) aynen kalır,
animasyon atılır (parçalar birleşince oynatılamaz). Hem görünen hem katı (-col) parça: görüntüsü birleşir, çarpışması kalır.
Yaprak kartlarının ışığı parçanın taç ortasından hesaplanıyordu: birleşen yaprakta bu yön köşe normaline yazılır, ağ adı "govde_tacn" olur
(flora_bl.yaprak_sahne bunu tanır). Blender'dan yeniden çıkarılan modele aynı araç yeniden uygulanmalı. Kullanım: python tools/glb_tek_parca.py model.glb [...]   (yedek: _tmp/glb_yedek/)"""
import json, os, shutil, struct, sys
import numpy as np
CT = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
YAPRAK = ('leaf', 'foliage', 'needle', 'hedge', 'azalea', 'ivy', 'shrub', 'bush')   # flora_bl.YAPRAK_AD ile aynı
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def mat(x):
    if 'matrix' in x: return np.array(x['matrix'], float).reshape(4, 4).T
    m = np.eye(4); q = x.get('rotation', [0, 0, 0, 1]); s = x.get('scale', [1, 1, 1]); X, Y, Z, W = q
    r = np.array([[1-2*(Y*Y+Z*Z), 2*(X*Y-Z*W), 2*(X*Z+Y*W)], [2*(X*Y+Z*W), 1-2*(X*X+Z*Z), 2*(Y*Z-X*W)], [2*(X*Z-Y*W), 2*(Y*Z+X*W), 1-2*(X*X+Y*Y)]])
    m[:3, :3] = r * np.array(s); m[:3, 3] = x.get('translation', [0, 0, 0]); return m
def isle(yol):
    b = open(yol, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); bn = b[28+n:]
    if j.get('skins'): raise SystemExit(yol + ': iskeletli model, dokunulmaz')
    def al(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; d = np.dtype('<' + CT[a['componentType']]); k = NC[a['type']]
        o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0) or d.itemsize * k
        r = np.lib.stride_tricks.as_strided(np.frombuffer(bn, d, offset=o, count=(len(bn) - o) // d.itemsize), (a['count'], k), (st, d.itemsize)).copy() if st % d.itemsize == 0 else None
        if a.get('normalized'): r = r.astype('f4') / np.iinfo(d).max
        return r
    grup, col, onc, tacn = {}, [], 0, False
    # dokusuz, ışıksız, metal olmayan düz renkler tek malzemede: renkleri köşe rengine yazılır
    duz = [i for i, q in enumerate(j.get('materials', [])) if q.get('alphaMode', 'OPAQUE') == 'OPAQUE' and not any(q.get('emissiveFactor', [0])) and 'normalTexture' not in q
           and not {'baseColorTexture', 'metallicRoughnessTexture'} & set(q.get('pbrMetallicRoughness', {})) and q.get('pbrMetallicRoughness', {}).get('metallicFactor', 1) < 0.35
           and not any(w in q.get('name', '').lower() for w in ('water', 'glow', 'bulb', 'lamba', 'glass'))]
    renk = {i: j['materials'][i].get('pbrMetallicRoughness', {}).get('baseColorFactor', [1, 1, 1, 1]) for i in duz} if len(duz) > 1 else {}
    if renk:
        j['materials'].append({'name': 'M_duz', 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorFactor': [1, 1, 1, 1], 'metallicFactor': 0, 'roughnessFactor': 0.85}}); duz_no = len(j['materials']) - 1
    def gez(i, m):
        nonlocal onc, tacn
        x = j['nodes'][i]; w = m @ mat(x); ad = x.get('name', '')
        if 'mesh' in x:
            if ad.endswith('colonly') or ad.endswith('-col'): col.append((ad if ad.endswith('only') else ad + 'only', w, x['mesh']))
            if not ad.endswith('colonly'):
                pp = np.vstack([al(p['attributes']['POSITION']) for p in j['meshes'][x['mesh']]['primitives']]).astype('f4'); mn, mx = pp.min(0), pp.max(0)
                tac = np.array([(mn[0] + mx[0]) / 2, round((mn[1] + (mx[1] - mn[1]) * 0.45) * 4) / 4, (mn[2] + mx[2]) / 2])
                for p in j['meshes'][x['mesh']]['primitives']:
                    onc += 1; at = {k: al(v) for k, v in p['attributes'].items()}; nv = len(at['POSITION'])
                    ix = al(p['indices']).ravel().astype('u4') if 'indices' in p else np.arange(nv, dtype='u4')
                    mt = j['materials'][p['material']] if 'material' in p else {}
                    if mt.get('alphaMode') == 'MASK' and any(q in mt.get('name', '').lower() for q in YAPRAK) and 'NORMAL' in at:
                        q = (at['POSITION'] - tac + 1e-4) @ w[:3, :3].T @ w[:3, :3]; at['NORMAL'] = q.astype('f4'); tacn = True
                    at = {k: v for k, v in at.items() if k in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'COLOR_0')}
                    at.setdefault('COLOR_0', np.ones((nv, 4), 'f4')); at.setdefault('TEXCOORD_0', np.zeros((nv, 2), 'f4'))
                    at['POSITION'] = (at['POSITION'] @ w[:3, :3].T + w[:3, 3]).astype('f4'); it = np.linalg.inv(w[:3, :3])
                    if 'NORMAL' in at:
                        q = at['NORMAL'] @ it; at['NORMAL'] = (q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)).astype('f4')
                    if 'TANGENT' in at:
                        q = at['TANGENT'].astype('f4'); t = q[:, :3] @ w[:3, :3].T; q[:, :3] = t / np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); at['TANGENT'] = q
                    if 'COLOR_0' in at and at['COLOR_0'].shape[1] == 3: at['COLOR_0'] = np.hstack([at['COLOR_0'], np.ones((nv, 1), 'f4')])
                    mno = p.get('material', -1)
                    if mno in renk: at['COLOR_0'] = (at['COLOR_0'] * np.array(renk[mno], 'f4')).astype('f4'); mno = duz_no
                    if np.linalg.det(w[:3, :3]) < 0: ix = ix.reshape(-1, 3)[:, ::-1].ravel()
                    grup.setdefault((mno, tuple(sorted(at))), []).append((at, ix))
        for c in x.get('children', []): gez(c, w)
    for i in j['scenes'][j.get('scene', 0)]['nodes']: gez(i, np.eye(4))
    out = bytearray(); bv, acc = [], []
    def koy(d, hedef=None):
        while len(out) % 4: out.append(0)
        v = {'buffer': 0, 'byteOffset': len(out), 'byteLength': len(d)}
        if hedef: v['target'] = hedef
        out.extend(d); bv.append(v); return len(bv) - 1
    def yaz(a, tip, hedef, sinir=False):
        e = {'bufferView': koy(a.tobytes(), hedef), 'componentType': {'f4': 5126, 'u4': 5125, 'u2': 5123}[a.dtype.str[1:]], 'count': len(a), 'type': tip}
        if sinir: e['min'] = a.min(0).tolist(); e['max'] = a.max(0).tolist()
        acc.append(e); return len(acc) - 1
    def ilkel(at, ix, m):
        p = {'attributes': {k: yaz(np.ascontiguousarray(v.astype('f4')), 'VEC%d' % v.shape[1], 34962, k == 'POSITION') for k, v in at.items()},
             'indices': yaz(ix.astype('u2') if len(at['POSITION']) < 65536 else ix.astype('u4'), 'SCALAR', 34963)}
        if m >= 0: p['material'] = m
        return p
    pr, uc = [], 0
    for (m, ks), l in sorted(grup.items(), key=lambda e: e[0][0]):
        o, ixs = 0, []
        for at, ix in l: ixs.append(ix + o); o += len(at['POSITION'])
        ix = np.concatenate(ixs); uc += len(ix) // 3; pr.append(ilkel({k: np.vstack([at[k] for at, _ in l]) for k in ks}, ix, m))
    meshes, nodes = [{'name': 'govde_tacn' if tacn else 'govde', 'primitives': pr}], [{'name': 'govde', 'mesh': 0}]
    for ad, w, mi in col:
        me = {'name': j['meshes'][mi].get('name', ad), 'primitives': []}
        for p in j['meshes'][mi]['primitives']:
            v = al(p['attributes']['POSITION']); me['primitives'].append(ilkel({'POSITION': v, **({'NORMAL': al(p['attributes']['NORMAL'])} if 'NORMAL' in p['attributes'] else {})}, al(p['indices']).ravel().astype('u4'), p.get('material', -1)))
        meshes.append(me); nodes.append({'name': ad, 'mesh': len(meshes) - 1, 'matrix': w.T.ravel().tolist()})
    for im in j.get('images', []):
        if 'bufferView' in im:
            v = j['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); im['bufferView'] = koy(bn[o:o + v['byteLength']])
    j.pop('animations', None); j.update(meshes=meshes, nodes=nodes, accessors=acc, bufferViews=bv, scenes=[{'name': 'Scene', 'nodes': list(range(len(nodes)))}], scene=0)
    while len(out) % 4: out.append(0)
    j['buffers'] = [{'byteLength': len(out)}]; js = json.dumps(j, ensure_ascii=False).encode(); js += b' ' * (-len(js) % 4)
    yd = os.path.join(KOK, '_tmp', 'glb_yedek'); os.makedirs(yd, exist_ok=True); y = os.path.join(yd, os.path.basename(yol))
    if not os.path.exists(y): shutil.copy2(yol, y)
    open(yol, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(out)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(out), 0x004E4942) + bytes(out))
    print('%s: %d çizim -> %d, %d üçgen, çarpışma %d' % (os.path.basename(yol), onc, len(pr), uc, len(col)))
for y in sys.argv[1:]: isle(y)
