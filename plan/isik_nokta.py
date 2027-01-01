"""Modellerin gece ışık veren yerleri -> godot/data/world/isik_nokta.json (2026-12-24, kullanıcı: "bazı fenerler ışık vermiyor",
"pencere de aydınlatsın"). Model adı -> {"f": fenerler [x,y,z,boy], "p": alt kat pencereleri [x,y,z,nx,nz,en,zar]} (model uzayı, Godot ekseni).
Fener: ışıyan malzemeli küçük küme. zar: 0 hep yanar, 1 oda zarı (model uzayı 2,4 x 2,8 x 2,4 m), 2 Suna oda zarı (dünya uzayı 3,1 m). Pencere: köy atlasının cam karesi (k2_tek / k3 / s2 gölgelendiricisinin gece yaktığı yüzler), y 0,3..5 m.
Pencerenin yanıp yanmadığını oyun, gölgelendiriciyle aynı tam sayılı zarla bulur (oda_zar).   python plan/isik_nokta.py"""
import glob, json, os, re, struct, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
K = 'D:/Naruto 3D Game/godot/'; R = K + 'assets/world_bl/'
CT = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
FEN = re.compile(r'lantern|lamp|fener|toro|bulb|paper_.*glow|paper_white|M_paper\.001|forge_glow|lamp_glow|flame|ember|torch|brazier|lighthouse_lens', re.I); PEN = re.compile(r'window|shoji|pencere|emissive_warm|warm_glow|_paper$', re.I)
ATLA = re.compile(r'^int_|yikik|_uzak$|^npc_(?!sh_)|^f_|_room|corridor|_ic$', re.I); KLS = 'konoha konoha2 kiri2 kumo2 iwa2 kusa2 taki2 oto2 yu2 shimo2 tani2 nami2 uzushio2 tetsu2 suna2 ame2 common common2 rural sokak villages ozel2 sinav2'.split()
KAGE = {'konoha_hokage_tower', 'kumo_raikage_tower', 's2_kazekage', 'ki_mizukage', 'iw_tsuchikage', 'am_lider', 'sm_salon', 'ot_salon', 'tk_salon'}   # yüksek kat pencereleri de cepheyi aydınlatır


GUC = {'konoha_meydan_fener': 1.5}      # yüksek meydan feneri: ışığı ve menzili bu kadar kat


# modelin kendi dosyasında yeri belli taş / kâğıt fenerler (talim_saha.py: blender x, y, z -> oyun x, z, -y)
EL = {'k2_talim_saha': [[x, 1.5, -y, .5] for x, y in ((-3.8, -34), (3.8, -26), (-12.5, -11.5), (12.5, -11.5), (-13, 11), (13, 11), (-30.5, 9.5), (-37.5, 9.5), (2.4, 19.), (27, 14.5), (38.5, 12.5), (-34, -17), (24, -11.5))] + [[-3., 3.4, 42., .5], [3., 3.4, 42., .5], [-27., 2.4, 26., .5]]}


def mat(n):
    if 'matrix' in n: return np.array(n['matrix'], float).reshape(4, 4).T
    x, y, z, w = n.get('rotation', (0, 0, 0, 1)); M = np.eye(4)
    M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get('scale', (1, 1, 1)))
    M[:3, 3] = n.get('translation', (0, 0, 0)); return M


def acc(j, b, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; c = NC[a['type']]; t = np.dtype(CT[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0) or t.itemsize * c
    x = np.ndarray((a['count'], c), t, b, o, (st, t.itemsize)).astype('f8')
    return x / {'u1': 255., 'u2': 65535., 'i1': 127., 'i2': 32767.}.get(t.str[1:], 1.) if a.get('normalized') else x


def kume(P, uz):
    """üçgen merkezlerini uz m'den yakın olanlar birleşecek biçimde kümeler"""
    n = len(P); et = -np.ones(n, int); s = 0; hz = {}
    for i, k in enumerate(map(tuple, np.floor(P / uz).astype(int))): hz.setdefault(k, []).append(i)
    for i in range(n):
        if et[i] >= 0: continue
        et[i] = s; yg = [i]
        while yg:
            q = yg.pop(); c = np.floor(P[q] / uz).astype(int)
            for d in np.ndindex(3, 3, 3):
                for r in hz.get((c[0] + d[0] - 1, c[1] + d[1] - 1, c[2] + d[2] - 1), ()):
                    if et[r] < 0 and np.sum((P[r] - P[q]) ** 2) < uz * uz: et[r] = s; yg.append(r)
        s += 1
    return et, s


def bir(f):
    ad = os.path.basename(f)[:-4]; raw = open(f, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; j = json.loads(raw[20:20 + n]); b = raw[28 + n:]; F, W = [], []
    dun = {}      # düğüm -> dünya dönüşümü (kemikler için)
    def dol(i, M):
        dun[i] = M = M @ mat(j['nodes'][i])
        for c in j['nodes'][i].get('children', ()): dol(c, M)
    for r in j['scenes'][j.get('scene', 0)]['nodes']: dol(r, np.eye(4))
    def deri(q, at, v, M):
        """hareketli parça (sallanan fener, köprü lambası): düğümün değil kemiğin yerinde durur"""
        if 'skin' not in q or 'JOINTS_0' not in at: return v @ M[:3, :3].T + M[:3, 3]
        sk = j['skins'][q['skin']]; T = acc(j, b, sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); T = np.stack([dun[k] @ t for k, t in zip(sk['joints'], T)]); J, W_ = acc(j, b, at['JOINTS_0']).astype(int), acc(j, b, at['WEIGHTS_0']); X = np.einsum('nk,nkij->nij', W_ / np.maximum(W_.sum(1, keepdims=True), 1e-9), T[J]); return np.einsum('nij,nj->ni', X[:, :3, :3], v) + X[:, :3, 3]
    def gez(i, M):
        q = j['nodes'][i]; M = M @ mat(q); a = q.get('name', '').lower()
        if a.startswith(('uzak', 'kaba')) or 'colonly' in a or a.endswith('-col'): return
        if 'mesh' in q:
            for pr in j['meshes'][q['mesh']]['primitives']:
                if 'indices' not in pr or 'material' not in pr: continue
                m = j['materials'][pr['material']]; mn = m['name']; at = pr['attributes']; isi = max(m.get('emissiveFactor', [0])) > .02
                tk = mn.endswith('_tek') and not mn.startswith(('KB', 'KT')); kb = mn in ('KB_tek', 'M_kumo_glass'); k3 = mn.startswith('K3') and 'yikik' not in mn; s2 = mn == 'S2_parca'; gecer = isi and (FEN.search(mn) or PEN.search(mn))
                if not (tk or kb or k3 or s2 or gecer): continue
                ix = acc(j, b, pr['indices']).astype(int).reshape(-1, 3); v = deri(q, at, acc(j, b, at['POSITION']), M); A, B, C = v[ix[:, 0]], v[ix[:, 1]], v[ix[:, 2]]; c = (A + B + C) / 3; nn = np.cross(B - A, C - A); al = np.linalg.norm(nn, axis=1) / 2; ok = al > 1e-4
                tur = 'f' if gecer and FEN.search(mn) else 'p'; zar = 3 if kb else 2 if s2 else 0 if gecer or mn == 'AM_tek' else 1; EK = None
                if tk or k3 or s2 or kb:
                    uv = acc(j, b, at['TEXCOORD_0'])[ix].mean(1); u2 = acc(j, b, at['TEXCOORD_1'])[ix].mean(1) if 'TEXCOORD_1' in at else np.zeros((len(ix), 2)); fr = uv - np.floor(uv)
                    if kb: mk = (v[ix].reshape(-1, 3).min(0) + v[ix].reshape(-1, 3).max(0)) / 2; u2 = np.full((len(ix), 2), 100 + 99 * .75) if mn == 'M_kumo_glass' else u2; ok &= (u2[:, 0] > 99.5) & ((nn * (c - mk))[:, [0, 2]].sum(1) > 0); EK = np.stack([uv[:, 0], (u2[:, 0] - 100) / 99], 1)
                    elif tk:
                        ok &= (np.floor(u2[:, 0] * 4) == 3) & (fr < .25).all(1); EK = np.where(u2[:, 1:2] > .8, .2, .6)
                        if mn == 'AM_tek' and 'COLOR_0' in at: ok &= acc(j, b, at['COLOR_0'])[ix].mean(1)[:, 0] > .55
                    elif s2: ok &= (np.floor(fr * 4) == 0).all(1)
                    else:
                        co = acc(j, b, at['COLOR_0'])[ix].mean(1); ok &= (np.floor(u2[:, 0] * 8) > 6.5) & ((co[:, 2] > co[:, 0] * 1.6) | ((co[:, 0] > .88) & (co[:, 1] > .8) & (co[:, 2] < .72)))
                        mk = (v[ix].reshape(-1, 3).min(0) + v[ix].reshape(-1, 3).max(0)) / 2; ok &= (nn * (c - mk))[:, [0, 2]].sum(1) > 0   # kutu camın iki yüzü birbirini götürüyordu: yalnız dışa bakan
                if tk:   # Kage yapısının duvar feneri (kage_fener.py: UV2.y = 1)
                    fe = ok & (u2[:, 1] > .95); ok &= ~fe
                    if fe.any():
                        et, sy = kume(c[fe], .9); T = np.concatenate([A[fe], B[fe], C[fe]]); et = np.tile(et, 3)
                        for k in range(sy): lo, hi = T[et == k].min(0), T[et == k].max(0); F.append([*((lo + hi) / 2), float((hi - lo).max())])
                if not ok.any(): continue
                c, nn, al, A, B, C = c[ok], nn[ok], al[ok], A[ok], B[ok], C[ok]; EK = np.zeros((len(c), 0)) if EK is None else EK[ok]
                if tur == 'p': d = (np.abs(nn[:, 1]) < al * 1.0) & (c[:, 1] > .3) & (c[:, 1] < (45. if ad in KAGE else 5.)) | bool(gecer); c, nn, al, A, B, C, EK = c[d], nn[d], al[d], A[d], B[d], C[d], EK[d]
                if not len(c) or len(c) > 60000: continue
                et, s = kume(c, .7 if tur == 'f' else .9)
                for k in range(s):
                    g = et == k; T = np.concatenate([A[g], B[g], C[g]]); lo, hi = T.min(0), T.max(0); o = (lo + hi) / 2; boy = float((hi - lo).max())
                    if tur == 'f':
                        if boy < 3.: F.append([*o, boy])
                        continue
                    y = nn[g].sum(0); y[1] = 0; u = np.linalg.norm(y)
                    if gecer and .1 < boy < .95 and u < .4 * al[g].sum(): F.append([*o, boy]); continue      # kapalı küçük gövde pencere değil fenerdir (kâğıt fener, iskele lambası)
                    if u < 1e-6 or al[g].sum() < .25: continue
                    if gecer and not (.3 < o[1] < (45. if ad in KAGE else 5.)): continue
                    W.append([*np.average(c[g], axis=0, weights=al[g]), y[0] / u, y[2] / u, boy, zar, *EK[np.flatnonzero(g)[al[g].argmax()]]])
        for c in q.get('children', ()): gez(c, M)
    for r in j['scenes'][j.get('scene', 0)]['nodes']: gez(r, np.eye(4))
    Y = []          # aynı cephede 3,2 m'den yakın pencereler tek ışık (en genişi kalır)
    for w in sorted(W, key=lambda w: -w[5]):
        if all((w[0] - z[0]) ** 2 + (w[1] - z[1]) ** 2 + (w[2] - z[2]) ** 2 > 3.2 ** 2 or w[3] * z[3] + w[4] * z[4] < .5 for z in Y): Y.append(w)
    X = []
    for w in sorted(F, key=lambda w: -w[3]):
        if all((w[0] - z[0]) ** 2 + (w[1] - z[1]) ** 2 + (w[2] - z[2]) ** 2 > 1.5 ** 2 for z in X): X.append(w)
    return ad, [[round(float(v), 2) for v in w] for w in X[:48]], [[round(float(v), 2) for v in w[:6]] + [w[6]] + ([] if w[6] in (0, 2) or w[7:] == [.6] else [round(float(v), 2) for v in w[7:]]) for w in Y[:40]]


if __name__ == '__main__':
    L = [f for k in KLS for f in glob.glob(R + k + '/**/*.glb', recursive=True) if not ATLA.search(os.path.basename(f)[:-4])]
    with ProcessPoolExecutor(4) as p: S = list(p.map(bir, L, chunksize=8))
    O = {}
    for a, f, w in S:
        if a in GUC: f = [[*x, GUC[a]] for x in f]
        if a in EL: f = EL[a]
        if f or w: O[a] = {k: v for k, v in (('f', f), ('p', w)) if v}
    open(K + 'data/world/isik_nokta.json', 'w', newline='\n').write('{\n' + ',\n'.join('%s:%s' % (json.dumps(a), json.dumps(O[a], separators=(',', ':'))) for a in sorted(O)) + '\n}\n')
    print(len(L), 'model; fenerli', sum('f' in v for v in O.values()), 'nokta', sum(len(v.get('f', [])) for v in O.values()), '| pencereli', sum('p' in v for v in O.values()), 'nokta', sum(len(v.get('p', [])) for v in O.values()))
