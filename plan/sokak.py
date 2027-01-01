"""KÖY SOKAKLARI (2026-12-23, kullanıcı: "şehirler çok boş", örnek refs/sokak/kirisokak.png): tezgâh, duvar dibi köşesi, afiş, tabela, kablo, fener, ızgara, kaldırım + işinin başındaki kişiler.
Yer seçimi: yol boyunca kenardan dışa ışın atılır, binanın GERÇEK duvar kesitine (modelden) değdiği yere, duvara dik konur; kapı önü, kavşak, ağaç ve başka eşya boş kalır.
sehir_<köy>.py + agac_mesafe.py'den SONRA: python plan/sokak.py kiri     Çıktı: sehir/<köy>.json içine "sokak" bölümü (eskisi silinip yeniden yazılır)."""
import json, math, os, sys, random, collections, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); ARG = sys.argv; sys.argv = [ARG[0]]
import agac_mesafe as am
from halk_is import is_adi
sys.argv = ARG; S = am.S; KES = {}
# köy: kablo yüksekliği, yerini yeni parçaya bırakan eski eşya, kaldırılan eski eşya. Parça listesi, işi ve müşterisi modelden gelir (sokak_olcu.json)
ORT = ['konoha_fish_stall', 'vending_cart', 'npc_st_fish_table', 'crates_barrels', 'npc_st_supply_stack', 'konoha_life_rain_barrel', 'bench_red', 'konoha_life_crates_sacks', 'konoha_life_potted_bamboo', 'konoha_life_signpost', 'konoha_life_notice_board', 'konoha_market_stall_a', 'konoha_market_stall_b', 'konoha_market_stall_c']
AYAR = dict(
    kiri=dict(ip=(7.5, 11.), eski={'kiri_lamp': 'fener_direk'}, sil=['kiri_stall_fish', 'kiri_stall_fruit', 'kiri_stall_tools']),
    ame=dict(ip=(8., 13.), eski={'ame_lamp': 'am_direk'}, sil=['ame_stall_tools', 'ame_stall_cloth', 'ame_stall_fish', 'ame_bench', 'ame_rain_gutter']),
    iwa=dict(ip=(7., 10.5), eski={'iwa_lamp': 'fener_direk'}, sil=['iwa_stall_spice', 'iwa_stall_fruit', 'iwa_stall_tools', 'iwa_bench']),
    # lambası olmayan köylerde direkleri bu plan diker (direk: iki direk arası, m)
    kusa=dict(ip=(4.5, 7.), eski={'street_lamp': 'fener_direk'}, sil=[]),
    taki=dict(ip=(4.5, 7.), eski={}, sil=[], direk=24), oto=dict(ip=(5., 8.), eski={}, sil=[], direk=26), yu=dict(ip=(4.5, 7.), eski={}, sil=[], direk=20),
    suna=dict(ip=(5., 8.), eski={}, sil=[], direk=18, yok=['cit'], ip_hw=3.3, tz_k=.9, ip_ara=(16, 26), ip_ara2=(20, 38)), nami=dict(ip=(4.5, 7.), eski={'street_lamp': 'fener_direk'}, sil=[]), tetsu=dict(ip=(4.5, 7.5), eski={}, sil=[], direk=26),
    konoha=dict(ip=(6.5, 8.5), eski={}, sil=[], direk=30, tz_k=1.15, ip_ara=(11, 17), ip_dolu=.92, kal_dis=-.1),     # hedef refs/sokak/konoha_sokak.png: caddeyi aşan bayrak + fener dizileri, taş kaldırım, sık tezgâh;      # elektrik direği + kemerli fener dizisi zaten var: fener direği seyrek
    kumo=dict(ip=(5.5, 8.5), eski={'eski_lamba': 'fener_direk'}, sil=[], direk=30, yok=['kaldirim', 'cit']),      # iğne tepeler: çizili yol yok, taş döşeme
    uzushio=dict(ip=(4.5, 7.), eski={}, sil=[], direk=52, seyrek=4.5),      # yıkık köy: birkaç geri dönen
    shimo=dict(ip=(4.5, 7.), eski={}, sil=[], direk=24), tani=dict(ip=(4.5, 8.), eski={}, sil=[], direk=26),
)
OLC = json.load(open(S + 'sokak_olcu.json', encoding='utf8'))


def takim(k):
    A = dict(AYAR[k]); T = {a[len('sk_%s_' % k):]: v for a, v in OLC.items() if a.startswith('sk_%s_' % k)}; g = lambda y: [a for a, v in T.items() if v['yer'] == y]; r = lambda y: next((a for a, v in T.items() if v.get('rol') == y), None); g2 = lambda y: [a for a, v in T.items() if v.get('rol') == y]
    A.update(tz=g('tezgah'), dv=g('duvar'), av=g('avlu'), asma=g('asma'), izgara=r('izgara'), kaldirim=r('kaldirim'), cit=r('cit'), direk_ad=r('direk'), ip_ad=r('ip'), afis=r('afis'), afisler=g2('afis'), is_={a: v['is'] for a, v in T.items() if v.get('is')}, mus={a for a, v in T.items() if v.get('mus')}); A['sil'] = A['sil'] + (ORT if k not in ('konoha', 'kumo') else []); [A.update({q: None}) for q in A.get('yok', ())]; return A


def kesit(ad, h):
    """binanın h yüksekliğindeki gerçek dış çizgisi: model uzayında parçalar [[x0, z0, x1, z1]]"""
    if ad in SANAL:
        if (ad, h) not in KES: m, o = SANAL[ad]; c = ORTA[m]; KES[ad, h] = (kesit(m, round(h / o, 2)) - np.array([c[0], c[1], c[0], c[1]])) * o
        return KES[ad, h]
    if (ad, h) not in KES:
        P = []
        import struct
        b = open(am.YOL[ad], 'rb').read(); m = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + m]); bi = b[28 + m:]
        for n in j['nodes']:
            if 'mesh' not in n or not n['name'].startswith('yakin'): continue
            for pr in j['meshes'][n['mesh']]['primitives']:
                f = lambda i, t, k: np.array(np.ndarray((j['accessors'][i]['count'], k), t, bi, j['bufferViews'][j['accessors'][i]['bufferView']].get('byteOffset', 0) + j['accessors'][i].get('byteOffset', 0)))
                v = f(pr['attributes']['POSITION'], '<f4', 3); ix = f(pr['indices'], {5123: '<u2', 5125: '<u4'}[j['accessors'][pr['indices']]['componentType']], 1).ravel().astype(int); T = v[ix].reshape(-1, 3, 3); T = T[(T[:, :, 1].min(1) < h) & (T[:, :, 1].max(1) > h)]
                for t in T:
                    q = [t[a] + (t[c] - t[a]) * (h - t[a][1]) / (t[c][1] - t[a][1]) for a, c in ((0, 1), (1, 2), (2, 0)) if (t[a][1] - h) * (t[c][1] - h) < 0]
                    if len(q) == 2: P.append([q[0][0], q[0][2], q[1][0], q[1][2]])
        KES[ad, h] = np.array(P).reshape(-1, 4)
    return KES[ad, h]


def kumo_oku():
    """iğne tepeler: binalar kumo_plan.json'dan (ortasından konur, ölçekli), yollar yaya ağından (köprüsüz). Eski lamba / tezgâh / bank planı terk eder, yerine sokak takımı gelir."""
    W = am.K + 'data/world/'; H = json.load(open(S + 'kumo.json', encoding='utf8')); P = json.load(open(W + 'kumo_plan.json', encoding='utf8')); T = [q for q in P['needles']]; d = dict(yapi=[], oda={}, agac=[], esya=[], yol=[], meydan=H['meydan'], ana=set())
    gider = ('kumo_lamp', 'kumo_stall_meat', 'kumo_stall_fruit', 'kumo_stall_cloth', 'kumo_bench'); H.setdefault('lamba', [[b['x'], b['z'], b['r']] for b in P['b'] if b['a'] == 'kumo_lamp']); once = len(P['b'])
    P['b'] = [b for b in P['b'] if b['a'] not in gider or b['n'] == 'farm']
    if len(P['b']) != once: json.dump(P, open(W + 'kumo_plan.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('kumo planından kalkan eski eşya', once - len(P['b']))
    r = lambda q, a: q['r'] * float(np.interp(a % (2 * math.pi) / (2 * math.pi) * len(q['sh']), range(len(q['sh']) + 1), q['sh'] + q['sh'][:1])); ust = lambda x, z: next((i for i, q in enumerate(T) if math.hypot(x - q['x'], z - q['z']) < r(q, math.atan2(z - q['z'], x - q['x'])) * .94), -1)
    for b in P['b']:
        if b['n'] == 'farm': continue
        if 'm' in b and b['m'] in am.YOL:
            if b['m'] not in ORTA: V = np.vstack([v for n, v in am.glb(b['m']) if n.startswith('yakin')]); ORTA[b['m']] = (V[:, 0].min() + V[:, 0].max()) / 2, (V[:, 2].min() + V[:, 2].max()) / 2
            ad = 'kumo#%d' % len(d['yapi']); SANAL[ad] = b['m'], float(b['ms']); d['yapi'].append([ad, b['x'], b['z'], math.radians(b['r'] + 180.)])
        else: d['esya'].append([b['a'], b['x'], b['z'], math.radians(b['r'] + 180.)])
    for t in P['agac']: d['agac'].append([t[0], t[1], t[2], t[3], t[4]])
    for x, z, ya in H['lamba']: d['esya'].append(['eski_lamba', x, z, math.radians(ya + 180.)])
    for y in json.load(open(S + 'kumo_yaya.json', encoding='utf8'))['yol']:
        L, k = [], None
        for q in y['pts'] + [None]:
            t = ust(*q) if q else None
            if t != k or t in (None, -1):
                if len(L) > 1:
                    if y['ana']: d['ana'].add(len(d['yol']))
                    d['yol'].append([L, y['hw']])
                L = []
            k = t
            if q and t != -1: L.append(q)
    d['ust'] = ust; return d, H


BUYUK = {'kumo_raikage_tower': 24., 'kumo_gate': 8., 'kumo_training_ground': 16., 'kumo_lightning_training_ground': 16., 'kumo_cemetery': 12., 'kumo_market_stall': 2.4, 'kumo_water_tank': 2.}
ORTA, SANAL = {}, {}      # iğne tepeli köy: bina ortası, sanal ad -> (model, ölçek)


class Koy:
    def __init__(s, k):
        s.k = k; s.d, s.cik = kumo_oku() if k == 'kumo' else (json.load(open(S + k + '.json', encoding='utf8')), None); s.cik = s.cik or s.d; s.d.setdefault('oda', {}); s.kage = [s.d['kage'][:4]] if 'kage' in s.d else []; fp, yk = am.olculer(k); s.yk = yk; s.R = random.Random(k + 'sokak2'); s.Y = []; s.H = collections.defaultdict(list); s.OLC = json.load(open(S + 'sokak_olcu.json', encoding='utf8'))
        for y in s.d['yapi'] + [q[:4] for q in s.d['oda'].values()] + s.kage:
            if y[0] in SANAL: m, o = SANAL[y[0]]; q = fp[m]; e, t = (q[1] - q[0]) / 2 * o, (q[2] + (q[3] if len(q) > 3 else 0)) / 2 * o; fp[y[0]] = [-e, e, t, t]; yk[y[0]] = yk.get(m, 12.) * o
            elif y[0] not in am.YOL or y[0] not in fp: continue
            f = fp[y[0]]; r = max(abs(q) for q in f) * 1.45; i = len(s.Y); s.Y.append((y[0], y[1], y[2], y[3], r)); [s.H[a, b].append(i) for a in range(int((y[1] - r) // 24), int((y[1] + r) // 24) + 1) for b in range(int((y[2] - r) // 24), int((y[2] + r) // 24) + 1)]
        s.dolu = collections.defaultdict(list); [s.koy(e[1], e[2], BUYUK.get(e[0], 1.1)) for e in s.d['esya']]; [s.koy(t[1], t[2], .9) for t in s.d['agac']]; [s.koy(y[1] + math.sin(y[3]) * s.kapi(y), y[2] + math.cos(y[3]) * s.kapi(y), 1.9) for y in s.Y]
        [s.koy(q[1] + math.sin(q[3]) * a, q[2] + math.cos(q[3]) * a, 2.6) for q in list(s.d['oda'].values()) + s.kage for a in (3., 7.)]
        s.yol = collections.defaultdict(list)
        for i, (P, hw, *_) in enumerate(s.d['yol']): [s.yol[int(p[0] // 12), int(p[1] // 12)].append((p[0], p[1], hw, i)) for p in P]

    def kapi(s, y): return (1.2 if y[0] not in SANAL else 1.2 + s.on(y))
    def on(s, y): m, o = SANAL[y[0]]; return max(0., -ORTA[m][1] * o)      # ortasından konan binada cephe önde kalır
    def koy(s, x, z, r): s.dolu[int(x // 8), int(z // 8)].append((x, z, r))
    def bos(s, x, z, r): return ('ust' not in s.d or s.d['ust'](x, z) >= 0) and all(math.hypot(q[0] - x, q[1] - z) > r + q[2] for a in (-1, 0, 1) for b in (-1, 0, 1) for q in s.dolu[int(x // 8) + a, int(z // 8) + b])
    def evler(s, x, z, r=34):      # çevredeki yapı sayısı: evsiz yolda tezgâh, sancak, satıcı olmaz
        return len({i for a in range(int((x - r) // 24), int((x + r) // 24) + 1) for b in range(int((z - r) // 24), int((z + r) // 24) + 1) for i in s.H[a, b] if math.hypot(s.Y[i][1] - x, s.Y[i][2] - z) < r})
    def yolda(s, x, z, pay, haric=-1): return any(math.hypot(q[0] - x, q[1] - z) < q[2] + pay and q[3] != haric for a in (-1, 0, 1) for b in (-1, 0, 1) for q in s.yol[int(x // 12) + a, int(z // 12) + b])

    def isin(s, x, z, dx, dz, en, h):
        """(uzaklık, normal x, z, bina) en yakın duvar"""
        iy = None; gor = set()
        for t in np.arange(0, en + 12, 12.):
            for i in s.H[int((x + dx * t) // 24), int((z + dz * t) // 24)]:
                if i in gor: continue
                gor.add(i); ad, bx, bz, ya, r = s.Y[i]; ex, ez = bx - x, bz - z; b = ex * dx + ez * dz
                if b < -r or b > en + r or abs(ex * dz - ez * dx) > r or s.yk.get(ad, 0) < h: continue
                c, sn = math.cos(ya), math.sin(ya); f = lambda u, w: (u * c - w * sn, u * sn + w * c); (ox, oz), (qx, qz) = f(-ex, -ez), f(dx, dz); K = kesit(ad, h)
                if not len(K): continue
                sx, sz = K[:, 2] - K[:, 0], K[:, 3] - K[:, 1]; pay = qx * sz - qz * sx; pay = np.where(abs(pay) < 1e-9, 1e-9, pay); t_ = ((K[:, 0] - ox) * sz - (K[:, 1] - oz) * sx) / pay; u = ((K[:, 0] - ox) * qz - (K[:, 1] - oz) * qx) / pay; ok = (u >= 0) & (u <= 1) & (t_ > .02) & (t_ < en)
                if not ok.any(): continue
                e = np.where(ok, t_, 1e9).argmin()
                if iy is None or t_[e] < iy[0]:
                    nx, nz = sz[e], -sx[e]; l = math.hypot(nx, nz) or 1; g = -1 if nx * qx + nz * qz > 0 else 1; nx, nz = nx * g / l, nz * g / l; iy = (float(t_[e]), float(nx * c + nz * sn), float(-nx * sn + nz * c), i)
        return iy

    def kur(s):
        A = takim(s.k); R = s.R; O = dict(esya=[], asma=[], ip=[], usta=[], musteri=[]); nm = lambda a: 'sk_%s_%s' % (s.k, a); say = collections.Counter(); son = [None, None]; sonip = [None]
        s.d['esya'] = [[nm(A['eski'][e[0]]), *e[1:]] if e[0] in A['eski'] else e for e in s.d['esya'] if e[0] not in A['sil'] and not e[0].startswith('sk_%s_' % s.k) or e[0] in A['eski'] or e[0] in [nm(q) for q in A['eski'].values()]]; carsi = [(m[1], m[2], max(m[3], m[4]) + 75) for m in s.d['meydan']]
        def ekle(a, x, z, ya, mus=True):
            f = s.OLC[nm(a)]['fp']; O['esya'].append([nm(a), round(x, 2), round(z, 2), round(ya, 3)]); g = max(f[1] - f[0], 1) / 2; s.koy(x + math.sin(ya) * .8, z + math.cos(ya) * .8, g + .35); say[a] += 1; c, sn = math.cos(ya), math.sin(ya)
            for sn_, (lx, on, bk, i) in enumerate(A['is_'].get(a, ())): O['usta'].append([round(x + lx * c + on * sn, 2), round(z - lx * sn + on * c, 2), round(ya + bk, 2), is_adi(s.k, a, sn_, i)])
            if a in A['mus'] and mus:
                for _ in range(R.choice((0, 1, 1, 2)) if not A.get('seyrek') else R.choice((0, 0, 1))): lx = R.uniform(-1., 1.); on = R.uniform(2.2, 2.7); O['musteri'].append([round(x + lx * c + on * sn, 2), round(z - lx * sn + on * c, 2), round(ya + math.pi + R.uniform(-.3, .3), 2)])
        Y = sorted(range(len(s.d['yol'])), key=lambda i: -s.d['yol'][i][1]); ana = s.d['yol'][Y[0]][1]
        for i in Y:
            P, hw = s.d['yol'][i][:2]; buyuk = i in s.d['ana'] if 'ana' in s.d else hw > ana - 1.8; tezg = {-1: R.uniform(2, 8), 1: R.uniform(2, 8)}; duv = {-1: R.uniform(2, 14), 1: R.uniform(2, 14)}; asm = {-1: R.uniform(0, 9), 1: R.uniform(0, 9)}; dir_ = R.uniform(4, 14); dy = R.choice((-1, 1)); ipt = R.uniform(8, 22); izg = R.uniform(3, 14); kal = 0.
            if hw < 3: tezg = {-1: 1e9, 1: 1e9}      # dar ara: yalnız duvar dibi ve asılı parça
            dar = max(0., hw - 5.2)      # geniş caddede tezgâh yola taşar: ortada 10 m boş kalır, sokak dolar
            for a, b in zip(P, P[1:]):
                l = math.dist(a, b)
                if l < .01: continue
                tx, tz = (b[0] - a[0]) / l, (b[1] - a[1]) / l; cars = hw >= 3.4 and any(math.hypot(a[0] - m[0], a[1] - m[1]) < m[2] for m in carsi)      # meydana yakın sokak = çarşı
                if A.get('direk'):      # iki yana sırayla fener direği
                    dir_ -= l
                    if dir_ <= 0:
                        x, z = a[0] - tz * dy * (hw + .55), a[1] + tx * dy * (hw + .55)
                        if s.bos(x, z, .5) and not s.yolda(x, z, .5): O['esya'].append([nm(A['direk_ad']), round(x, 2), round(z, 2), round(math.atan2(tz * dy, -tx * dy), 3)]); s.koy(x, z, .5); say['direk'] += 1; dy = -dy; dir_ = A['direk'] * R.uniform(.85, 1.15) * (1 if buyuk or cars else 1.6)
                for yn in (-1, 1):
                    nx, nz = -tz * yn, tx * yn; tezg[yn] -= l; duv[yn] -= l; asm[yn] -= l; kx, kz = a[0] + nx * hw, a[1] + nz * hw; kavsak = s.yolda(kx + nx * 1.6, kz + nz * 1.6, .8, i)
                    if min(tezg[yn], duv[yn], asm[yn]) > 0 or kavsak: continue
                    v = s.isin(a[0], a[1], nx, nz, hw + (11 if buyuk else 7.5), 1.3); duvar = v is not None and -(v[1] * nx + v[2] * nz) > .8; yer = v[0] - hw if v else 99.
                    if duvar: wx, wz = a[0] + nx * v[0], a[1] + nz * v[0]; ya = math.atan2(v[1], v[2])
                    if tezg[yn] <= 0 and s.evler(a[0], a[1]) < 3: tezg[yn] = 6.
                    if tezg[yn] <= 0:
                        if duvar and yer > 1.9 - dar and yer < 5.5: x, z, y_ = wx + v[1] * .12, wz + v[2] * .12, ya
                        elif (buyuk or cars) and (v is None or yer > 3.9 - dar * .75): x, z, y_ = a[0] + nx * (hw + 2.0 - dar * .75), a[1] + nz * (hw + 2.0 - dar * .75), math.atan2(-nx, -nz)
                        else: x = None
                        if x is not None and s.bos(x + math.sin(y_) * .9, z + math.cos(y_) * .9, 1.75): t = [q for q in A['tz'] if q != son[0]]; son[0] = R.choice(t); ekle(son[0], x, z, y_); tezg[yn] = (R.uniform(8.5, 15) if buyuk else R.uniform(13, 26) if cars else R.uniform(38, 80)) * A.get('seyrek', A.get('tz_k', 1)); duv[yn] = max(duv[yn], 3.); continue
                    if duv[yn] <= 0 and duvar and yer > .9 - dar * .5:
                        t = [q for q in A['dv'] if q != son[1]]; q = R.choice(t)
                        if s.bos(wx + v[1] * .5, wz + v[2] * .5, 1.55) and yer - 1.2 + dar > 0: son[1] = q; ekle(q, wx + v[1] * .06, wz + v[2] * .06, ya); duv[yn] = R.uniform(5, 10) if buyuk or cars else R.uniform(8, 16)
                    if asm[yn] <= 0:
                        h = R.uniform(5.2, 6.6); q = R.choice(A['asma']); h = h if 'sancak' in q else R.uniform(4.2, 5.); u = s.isin(a[0], a[1], nx, nz, hw + 8, 4.0); w = s.isin(a[0], a[1], nx, nz, hw + 8, round(h * 2) / 2)
                        if u and w and abs(u[0] - w[0]) < .6 and -(w[1] * nx + w[2] * nz) > .72: t = min(u[0], w[0]); O['asma'].append([nm(q), round(a[0] + nx * t + w[1] * .06, 2), round(h, 2), round(a[1] + nz * t + w[2] * .06, 2), round(math.atan2(w[1], w[2]), 3)]); say[q] += 1; asm[yn] = R.uniform(9, 18) if buyuk else R.uniform(20, 42)
                ipt -= l; izg -= l; kal -= l
                if A['ip_ad'] and ipt <= 0 and hw > A.get('ip_hw', 3.9):
                    h = round(R.uniform(*A['ip']) * 2) / 2; e = R.uniform(-.28, .28); c, sn = math.cos(e), math.sin(e); n0 = (-tz * c - tx * sn, tx * c - tz * sn); u, w = s.isin(a[0], a[1], *n0, 24, h), s.isin(a[0], a[1], -n0[0], -n0[1], 24, h)
                    if u and w and u[3] != w[3]:
                        afis = A['afis'] and R.random() < A.get('ip_dolu', .5 if buyuk else .3); sec = A['afis'] if len(A['afisler']) < 2 else R.choice([q for q in A['afisler'] if q != sonip[0]]) if buyuk or cars else 'yol_fener'; sonip[0] = sec if afis else sonip[0]; O['ip'].append([nm(A['ip_ad']), round(a[0] + n0[0] * (u[0] + .1), 2), h, round(a[1] + n0[1] * (u[0] + .1), 2), round(a[0] - n0[0] * (w[0] + .1), 2), round(h - R.uniform(0, 1.2) * (not afis), 2), round(a[1] - n0[1] * (w[0] + .1), 2), nm(sec) if afis else '']); say['ip'] += 1; say['yol_afis'] += bool(afis); ipt = R.uniform(*A.get('ip_ara', (16, 26))) if buyuk else R.uniform(*A.get('ip_ara2', (40, 90)))
                if A.get('izgara') and izg <= 0 and not s.yolda(a[0], a[1], 0, i): yn = R.choice((-1, 1)); O['esya'].append([nm(A['izgara']), round(a[0] - tz * yn * (hw - .9 - dar * .6), 2), round(a[1] + tx * yn * (hw - .9 - dar * .6), 2), round(math.atan2(-tz, tx), 3)]); say['izgara'] += 1; izg = R.uniform(13, 24) if buyuk else R.uniform(30, 60)
            if buyuk and A.get('kaldirim'):      # caddenin iki kenarında kaldırım taşı (3 m)
                C = np.array(P); cum = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]
                for u in np.arange(1.5, cum[-1] - 1.5, 3.):
                    q = [np.array([np.interp(u + e, cum, C[:, 0]), np.interp(u + e, cum, C[:, 1])]) for e in (-1.5, 0, 1.5)]; t = (q[2] - q[0]) / max(np.hypot(*(q[2] - q[0])), 1e-6)
                    for yn in (-1, 1):
                        n = np.array([-t[1], t[0]]) * yn; k = q[1] + n * (hw + A.get('kal_dis', 0.))
                        if s.yolda(k[0] + n[0] * 1.5, k[1] + n[1] * 1.5, .6, i) or any(((k[0] - m[1]) / (m[3] + 1)) ** 2 + ((k[1] - m[2]) / (m[4] + 1)) ** 2 < 1 for m in s.d['meydan']): continue
                        O['esya'].append([nm(A['kaldirim']), round(k[0], 2), round(k[1], 2), round(math.atan2(-n[0], -n[1]), 3)]); say['kaldirim'] += 1
        for m in s.d['meydan']:      # meydanlar: ortası açık, kenarında avlu işleri + tezgâh halkası
            n = max(3, int((m[3] + m[4]) / 7)); a0 = R.uniform(0, 6)
            for q in range(n):
                a = a0 + q * 2 * math.pi / n; k = .74 if m[3] > 30 else .66; x, z = m[1] + m[3] * k * math.sin(a), m[2] + m[4] * k * math.cos(a); p = A['av'][q % len(A['av'])] if A['av'] and (q % 3 == 1 or A.get('seyrek') and q % 5) else R.choice(A['tz'])
                if s.bos(x, z, 2.3) and not s.isin(x, z, 1, 0, 1.8, 1.3) and not s.isin(x, z, -1, 0, 1.8, 1.3): ekle(p, x, z, math.atan2(m[1] - x, m[2] - z) + (0 if p in A['tz'] else R.uniform(-.4, .4)))
        for i in Y[1:]:      # ev araları: boş yol kenarında avlu işleri ve çit
            P, hw = s.d['yol'][i][:2]; k = R.uniform(6, 24)
            for a, b in zip(P, P[1:]):
                l = math.dist(a, b); k -= l
                if k > 0 or l < .01: continue
                yn = R.choice((-1, 1)); k = 4.; nx, nz = -(b[1] - a[1]) / l * yn, (b[0] - a[0]) / l * yn; e = hw + 2.6; x, z = a[0] + nx * e, a[1] + nz * e
                if s.evler(a[0], a[1], 45) < 2: k = 12.; continue
                if s.bos(x, z, 2.2) and not s.yolda(x, z, 1.6) and not any(s.isin(x, z, math.sin(q), math.cos(q), 2.4, 1.3) for q in (0, 1.57, 3.14, 4.71)):
                    if A['av'] and R.random() < .55: ekle(R.choice(A['av']), x, z, math.atan2(-nx, -nz))
                    elif A.get('cit'): tx, tz = (b[0] - a[0]) / l, (b[1] - a[1]) / l; [O['esya'].append([nm(A['cit']), round(a[0] + nx * (hw + .7) + tx * 2.4 * q, 2), round(a[1] + nz * (hw + .7) + tz * 2.4 * q, 2), round(math.atan2(-nx, -nz), 3)]) for q in range(3) if not any(s.yolda(a[0] + nx * (hw + .7) + tx * (2.4 * q + u), a[1] + nz * (hw + .7) + tz * (2.4 * q + u), .15) for u in (-1.2, 0, 1.2))]; say['cit'] += 3     # duvar yola taşmaz
                    k = R.uniform(20, 42)
        s.cik['sokak'] = O; json.dump(s.cik, open(S + s.k + '.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False); print(s.k, 'parça', len(O['esya']), 'asma', len(O['asma']), 'ip', len(O['ip']), 'iş başında', len(O['usta']), 'müşteri', len(O['musteri']), dict(say))


if __name__ == '__main__':
    for k in ARG[1:]: Koy(k).kur()
