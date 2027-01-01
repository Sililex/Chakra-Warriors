"""Pencere camlarını gece yanacak biçimde işaretler (2026-12-24, kullanıcı: "Hokage binasında ışık yok, Kage binalarının camlarına ışık ekle").
Konoha modelleri (KB_tek): malzeme_tek.py camı düz koyu renge indiriyordu, gece yanamıyordu. Cam yüzü renk + pürüz imzasından bulunur;
UV2.x = 100 + yanma payı * 99, UV.x = pencere numarası (0..1023), UV.y = camın içindeki yükseklik (0 alt, 1 üst). kb_tek.gdshader okur.
Kage yapıları (köy atlası): cam karesinin UV2.y'si 0,5 -> 0,9 = "resmî yapı", odaların çoğu yanar (k2_tek.gdshader okur).
Yeniden çalıştırmak zararsız. Model Blender'dan yeniden çıkınca: malzeme_tek.py yaz -> cam_isik.py -> plan/isik_nokta.py -> içe aktarma."""
import glob, json, os, struct, sys
import numpy as np
R = 'D:/Naruto 3D Game/godot/assets/world_bl/'
CAM = [(.073, .147, .214, .25), (.171, .448, .711, .3), (.01, .013, .017, .3), (.022, .025, .033, .3), (.171, .507, .393, .3), (.022, .033, .055, .2), (.147, .342, .448, .15), (.133, .214, .274, .1), (.1, .477, .507, .2)]
PAY = {'konoha_archive': .8, 'konoha_hokage_tower': .8, 'konoha_hospital': .75, 'konoha_uchiha_police': .7, 'konoha_admin_tower': .55, 'konoha_mission_office': .6, 'konoha_inn': .6, 'konoha_hotel': .6, 'konoha_ramen': 1., 'konoha_anbu_hq': .35, 'konoha_academy': .2, 'konoha_library': .3}
# camı olmayan pencere (parmaklıklı ambar: içi düz koyu kutu): kutuların yeri elle, gece içerideki lamba görünür
EK = {'konoha_archive': [((x - .4, 4.6, z), (x + .4, 5.4, z + .1)) for x in (-3.5, 3.5) for z in (-1.65, -10.05)] + [((x, 4.6, z), (x + .1, 5.4, z + .8)) for x in (-6.05, 5.95) for z in (-4.4, -8.0)]}
YOK = ('konoha_pharmacy', 'konoha_life_meter_box', 'konoha_life_vending_machine')
KUMO = ['kumo_raikage_tower', 'kumo_academy', 'kumo_hospital', 'kumo_gate']   # tek malzemeye indirilmemiş: cam malzemesi _doku/cam_gece.tres olur
KAGE = ['kiri2/ki_mizukage', 'iwa2/iw_tsuchikage', 'ame2/am_lider', 'kusa2/ks_salon', 'taki2/tk_salon', 'oto2/ot_salon', 'yu2/yu_salon', 'shimo2/sm_salon', 'tani2/tn_salon', 'nami2/nm_salon']
DT = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def ac(f):
    b = bytearray(open(f, 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; return b, json.loads(bytes(b[20:20 + n])), 28 + n


def gor(b, j, o, i):
    """accessor'a yazılabilir bakış"""
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(DT[a['componentType']]); c = NC[a['type']]
    return np.ndarray((a['count'], c), t, b, o + v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', 0) or t.itemsize * c, t.itemsize)), a


def parca(ix, P):
    """aynı yerdeki köşeleri birleştirip bağlı cam parçalarına ayırır; dönen: köşe -> parça numarası"""
    _, t = np.unique(np.round(P, 3), axis=0, return_inverse=True); t = t.ravel(); E = np.arange(t.max() + 1)
    def kok(x):
        while E[x] != x: E[x] = E[E[x]]; x = E[x]
        return x
    for a, b, c in t[ix]:
        r = kok(a)
        for y in (b, c): E[kok(y)] = r
    return np.array([kok(x) for x in t])


def konoha(f):
    ad = os.path.basename(f)[:-4]; b, j, o = ac(f); n = 0
    if ad in YOK: return 0
    for me in j['meshes']:
        for q in me['primitives']:
            if 'material' not in q or j['materials'][q['material']]['name'] != 'KB_tek': continue
            at = q['attributes']; u2, _ = gor(b, j, o, at['TEXCOORD_1']); uv, au = gor(b, j, o, at['TEXCOORD_0']); co, ca = gor(b, j, o, at['COLOR_0'])
            assert u2.dtype == '<f4' and uv.dtype == '<f4', ad
            c = co[:, :3].astype('f4') / (1 if ca['componentType'] == 5126 else np.iinfo(co.dtype).max); c = c * c
            cam = u2[:, 0] >= 99.5
            for r, g, bl, p in CAM:   # pişmiş gölge payı renge çarpılmış olabilir: oran aynı kalır
                w = np.array([r, g, bl]); k = (c @ w) / (w @ w); cam |= (u2[:, 0] < .5) & (np.abs(u2[:, 1] - p) < .012) & (np.abs(c - k[:, None] * w).max(1) < .02) & (k > .3) & (k < 1.15)
            Pk = np.array(gor(b, j, o, at['POSITION'])[0])
            for lo, hi in EK.get(ad, ()): cam |= ((Pk > np.array(lo) - .02) & (Pk < np.array(hi) + .02)).all(1)
            if not cam.any(): continue
            ix = gor(b, j, o, q['indices'])[0].reshape(-1, 3).astype(int); ix = ix[cam[ix].all(1)]; P = np.array(gor(b, j, o, at['POSITION'])[0]); no = np.unique(ix)
            es = np.zeros(len(P), int); es[no] = np.arange(len(no)); g = parca(es[ix], P[no])
            for z in np.unique(g):
                s = no[g == z]; m = P[s].mean(0); y = P[s, 1]
                # aynı pencerenin kanatları (2 m'lik göz, aynı kat) aynı odadır
                oda = np.floor(m / np.array([2.4, 2.6, 2.4])).astype(int); h = (int(oda[0]) * 73856093 ^ int(oda[1]) * 19349663 ^ int(oda[2]) * 83492791) & 1023
                uv[s, 0] = h; uv[s, 1] = (y - y.min()) / max(np.ptp(y), .05); n += 1
            u2[no, 0] = 100. + PAY.get(ad, .4) * 99
            if 'min' in au: au['min'] = [float(x) for x in uv.min(0)]; au['max'] = [float(x) for x in uv.max(0)]
    if n: yaz(f, b, j, o)
    return n


def kumo(f):
    b, j, o = ac(f); n = 0
    for me in j['meshes']:
        for q in me['primitives']:
            if 'material' not in q or j['materials'][q['material']]['name'] != 'M_kumo_glass': continue
            at = q['attributes']; uv, au = gor(b, j, o, at['TEXCOORD_0']); assert uv.dtype == '<f4'; P = np.array(gor(b, j, o, at['POSITION'])[0]); g = parca(gor(b, j, o, q['indices'])[0].reshape(-1, 3).astype(int), P)
            for z in np.unique(g):
                s = np.flatnonzero(g == z); y = P[s, 1]; oda = np.floor(P[s].mean(0) / np.array([2.4, 2.6, 2.4])).astype(int)
                uv[s, 0] = (int(oda[0]) * 73856093 ^ int(oda[1]) * 19349663 ^ int(oda[2]) * 83492791) & 1023; uv[s, 1] = (y - y.min()) / max(np.ptp(y), .05); n += 1
            if 'min' in au: au['min'] = [float(x) for x in uv.min(0)]; au['max'] = [float(x) for x in uv.max(0)]
    if n:
        yaz(f, b, j, o); ip = f + '.import'; t = open(ip, encoding='utf8').read()
        if 'cam_gece' not in t:
            assert '_subresources={}' in t, ip
            t = t.replace('_subresources={}', '_subresources={\n"materials": {\n"M_kumo_glass": {\n"use_external/enabled": true,\n"use_external/fallback_path": "res://assets/world_bl/_doku/cam_gece.tres",\n"use_external/path": "res://assets/world_bl/_doku/cam_gece.tres"\n}\n}\n}')
            open(ip, 'w', encoding='utf8', newline='\n').write(t)
    return n


def yaz(f, b, j, o):
    s = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode('utf8'); s += b' ' * (-len(s) % 4); g = bytes(b[o - 8:])
    y = struct.pack('<4sIIII', b'glTF', 2, 20 + len(s) + len(g), len(s), 0x4E4F534A) + s + g
    open(f, 'wb').write(y)


def kage(f):
    b, j, o = ac(f); n = 0
    for me in j['meshes']:
        for q in me['primitives']:
            at = q['attributes']
            if 'material' not in q or not j['materials'][q['material']]['name'].endswith('_tek') or 'TEXCOORD_1' not in at: continue
            u2, a2 = gor(b, j, o, at['TEXCOORD_1']); uv, _ = gor(b, j, o, at['TEXCOORD_0']); ix = gor(b, j, o, q['indices'])[0].reshape(-1, 3).astype(int)
            fr = uv[ix].mean(1); fr = fr - np.floor(fr); ok = (np.floor(u2[ix].mean(1)[:, 0] * 4) == 3) & (fr < .25).all(1)
            ok &= u2[ix].mean(1)[:, 1] < .95; u2[np.unique(ix[ok]), 1] = .9   # 1 = duvar feneri (kage_fener.py)
            n += int(ok.sum())
            if 'min' in a2: a2['min'] = [float(x) for x in u2.min(0)]; a2['max'] = [float(x) for x in u2.max(0)]
    if n: yaz(f, b, j, o)
    return n


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    T = {os.path.basename(f)[:-4]: konoha(f) for f in sorted(glob.glob(R + 'konoha/konoha_*.glb'))}
    # hazır malzemeye bağlanan parçalar: dalgalanan bezler
    BAGLA = {'konoha_set_b': {'M_bez_kirmizi': 'bez_kirmizi', 'M_bez_krem': 'bez_krem'}, 'konoha_kapi': {'M_bez_kirmizi': 'bez_kapi_kirmizi', 'M_bez_krem': 'bez_kapi_krem'}}
    for k, D in BAGLA.items():
        ip = R + 'konoha/' + k + '.glb.import'
        if not os.path.exists(ip): print('BEKLIYOR (once ice aktar):', k); continue
        t = open(ip, encoding='utf8').read()
        for m, tr in D.items():
            y = 'res://assets/world_bl/_doku/%s.tres' % tr
            if y in t: continue
            blok = '"%s": {\n"use_external/enabled": true,\n"use_external/fallback_path": "%s",\n"use_external/path": "%s"\n}' % (m, y, y)
            if '_subresources={}' in t: t = t.replace('_subresources={}', '_subresources={\n"materials": {\n' + blok + '\n}\n}')
            else: assert t.count('"materials": {\n') == 1, ip; t = t.replace('"materials": {\n', '"materials": {\n' + blok + ',\n')
        open(ip, 'w', encoding='utf8', newline='\n').write(t)
    print('Konoha pencere:', {k: v for k, v in T.items() if v}); print('Kumo:', {k: kumo(R + 'villages/kumo/' + k + '.glb') for k in KUMO}); print('Kage cam yüzü:', {k: kage(R + k + '.glb') for k in KAGE})
