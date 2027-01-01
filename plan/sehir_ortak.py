"""SEHIR MOTORU (2026-12-19): butun koyler ayni sirayla planlanir: simge yapilar -> omurga cadde + meydan -> koru / bosluk -> ada -> bitisik ev -> avlu -> agac.
Koyun kendi dosyasi (sehir_<ad>.py) yalniz tasarimi verir. Yerel koordinat: koy merkezi 0,0; x dogu, z guney. Yon (yaw): modelin +z yuzu."""
import json, math, random, re, struct, os
import numpy as np
from scipy import ndimage as nd
KOK = 'D:/Naruto 3D Game/'; pi = math.pi


def sinir(p):   # glb -> [x0, x1, arka, on]
    b = open(p, 'rb').read(); L = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + L]); N = j['nodes']; lo, hi = np.full(3, 1e9), np.full(3, -1e9)

    def mat(n):
        if 'matrix' in n: return np.array(n['matrix'], float).reshape(4, 4).T
        x, y, z, w = n.get('rotation', (0, 0, 0, 1)); s = n.get('scale', (1, 1, 1)); M = np.eye(4)
        M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(s); M[:3, 3] = n.get('translation', (0, 0, 0)); return M

    def gez(i, T):
        nonlocal lo, hi
        n = N[i]; M = T @ mat(n)
        if 'mesh' in n and not re.search(r'col|uzak', n.get('name', '').lower()):
            for q in j['meshes'][n['mesh']]['primitives']:
                a = j['accessors'][q['attributes']['POSITION']]; m, M2 = a['min'], a['max']
                for c in range(8):
                    v = (M @ np.array([m[0] if c & 1 else M2[0], m[1] if c & 2 else M2[1], m[2] if c & 4 else M2[2], 1.]))[:3]; lo, hi = np.minimum(lo, v), np.maximum(hi, v)
        for k in n.get('children', []): gez(k, M)
    for i in j['scenes'][j.get('scene', 0)]['nodes']: gez(i, np.eye(4))
    return [round(float(q), 2) for q in (lo[0], hi[0], -lo[2], hi[2])] + [round(float(hi[1]), 2)]


ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def egri(p, adim=4.):
    p = [np.array(q, float) for q in p]; o = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]; n = max(2, int(np.hypot(*(c - b)) / adim))
        for k in range(n):
            t = k / n; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [p[-1]])


def kose(x, z, yaw, x0, x1, z0, z1):
    c, s = math.cos(yaw), math.sin(yaw); return [(x + a * c + b * s, z - a * s + b * c) for a, b in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]


class Sehir:
    def __init__(s, ad, R, FP, MAH, OL, EV, ARA, tohum=7, alan=None, dalga=22., RK=None):
        s.ad, s.Rk, s.FP, s.MAH, s.OL, s.EV, s.ARA, s.dalga, s.RK = ad, R, FP, MAH, OL, EV, ARA, dalga, RK or {}; s.R = random.Random(tohum); s.M0 = -int(R) - 12; s.W = 2 * -s.M0 + 1
        s.X, s.Z = np.meshgrid(np.arange(s.W) + s.M0, np.arange(s.W) + s.M0); s.D = np.hypot(s.X, s.Z); s.ALAN = s.D < R - 6
        if alan is not None: s.ALAN &= alan(s.X, s.Z)
        s.KENDI = {}   # 2026-12-21 kullanici "1000+ asset var niye kullanilmiyor": koyun kendi klasorundeki modeller (villages/<ad>/) plana acik
        import glob as _g
        for p in sorted(_g.glob(KOK + f'godot/assets/world_bl/villages/{ad}/*.glb')):
            if '_yikik_' not in p: n = os.path.basename(p)[:-4]; s.KENDI[n] = sinir(p); s.FP.setdefault(n, s.KENDI[n][:4])
        s.DOLU = np.zeros((s.W, s.W), bool); s.OTO = np.zeros((s.W, s.W), bool); s.MES = np.full((s.W, s.W), -6., np.float32); s.YOL = []; s.YAPI = []; s.SAB = []; s.ESY = []; s.AGAC = []; s.MEY = {}; s.KOR = []; s.ODA = {}; s.KOP = []

    def mah(s, x, z):
        px, pz = x + s.dalga * math.sin(z / 47), z + s.dalga * math.sin(x / 53); return min(s.MAH, key=lambda m: (px - m[1]) ** 2 + (pz - m[2]) ** 2)[0]

    def maske(s, x, z, yaw, x0, x1, z0, z1, pay=0.):
        q = kose(x, z, yaw, x0 - pay, x1 + pay, z0 - pay, z1 + pay); a0, a1 = int(min(p[0] for p in q)) - 1 - s.M0, int(max(p[0] for p in q)) + 2 - s.M0; b0, b1 = int(min(p[1] for p in q)) - 1 - s.M0, int(max(p[1] for p in q)) + 2 - s.M0
        if a0 < 0 or b0 < 0 or a1 >= s.W or b1 >= s.W: return None
        dx, dz = s.X[b0:b1, a0:a1] - x, s.Z[b0:b1, a0:a1] - z; c, si = math.cos(yaw), math.sin(yaw); u, v = dx * c - dz * si, dx * si + dz * c
        return (slice(b0, b1), slice(a0, a1)), (u >= x0 - pay) & (u <= x1 + pay) & (v >= z0 - pay) & (v <= z1 + pay)

    def mes(s, x, z):
        a, b = int(round(x)) - s.M0, int(round(z)) - s.M0; return float(s.MES[b, a]) if 0 <= a < s.W and 0 <= b < s.W else -6.

    def sabit(s, nm, x, z, yaw=0., pay=1.5, fp=None, yaz=True, on=0.):   # simge yapi; on: onunde acik kalan derinlik
        f = fp or s.FP[nm]; q = s.maske(x, z, yaw, f[0], f[1], -f[2], f[3] + on, pay); s.DOLU[q[0]] |= q[1]; s.SAB.append([nm, x, z, yaw, f])
        if yaz: s.YAPI.append([nm, round(x, 2), round(z, 2), round(yaw, 4)])

    def daire(s, x, z, r, tur=None): s.DOLU |= np.hypot(s.X - x, s.Z - z) < r * (1 + (.12 * np.sin(3 * np.arctan2(s.Z - z, s.X - x) + x) if tur else 0)); tur and s.KOR.append((x, z, r, tur))

    def ciz(s, p, hw):
        for a, b in zip(p, p[1:]):
            pad = hw + 6; x0, x1 = max(0, int(min(a[0], b[0]) - pad) - s.M0), min(s.W, int(max(a[0], b[0]) + pad) + 2 - s.M0); z0, z1 = max(0, int(min(a[1], b[1]) - pad) - s.M0), min(s.W, int(max(a[1], b[1]) + pad) + 2 - s.M0)
            if x1 <= x0 or z1 <= z0: continue
            k = (slice(z0, z1), slice(x0, x1)); ab = b - a; t = np.clip(((s.X[k] - a[0]) * ab[0] + (s.Z[k] - a[1]) * ab[1]) / max(ab @ ab, 1e-4), 0, 1); s.MES[k] = np.maximum(s.MES[k], hw - np.hypot(s.X[k] - a[0] - ab[0] * t, s.Z[k] - a[1] - ab[1] * t))

    def yol(s, p, hw, tur, duz=False): p = np.asarray(p, float) if duz else egri(p); s.YOL.append([p, hw, tur]); s.ciz(p, hw); return p

    def meydan(s, ad, x, z, a, b):
        th = np.arctan2(s.Z - z, s.X - x); r = 1 + .10 * np.sin(3 * th + x) + .07 * np.sin(5 * th + z); s.MES = np.maximum(s.MES, np.clip((r - np.hypot((s.X - x) / a, (s.Z - z) / b)) * min(a, b), -6, 6)); s.MEY[ad] = (x, z, a, b)

    def adalar(s):   # omurganin arasi mahallenin olcusune inene dek bolunur
        R = s.R
        for tur in range(45):
            et, n = nd.label(s.ALAN & ~s.DOLU & (s.MES < 0)); kes = 0
            for i, k in enumerate(nd.find_objects(et), 1):
                m = et[k] == i; al = int(m.sum())
                if al < 500: continue
                zz, xx = np.nonzero(m); cx, cz = xx.mean() + k[1].start + s.M0, zz.mean() + k[0].start + s.M0; hedef, hw, tr = s.OL[s.mah(cx, cz)]
                if al < hedef * 1.55: continue
                ew, ev = np.linalg.eigh(np.cov(np.stack([xx - xx.mean(), zz - zz.mean()]))); uz, kis = ev[:, 1], ev[:, 0]; aci = R.uniform(-.26, .26); c, si = math.cos(aci), math.sin(aci); kis = np.array([kis[0] * c - kis[1] * si, kis[0] * si + kis[1] * c])
                du = nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]; ii = np.indices(m.shape); sk = np.where(m, (du * 6. if al > 40000 else np.minimum(du, 25) * 3.) - np.hypot(ii[0] - zz.mean(), ii[1] - xx.mean()), -1e9); oz, ox = np.unravel_index(sk.argmax(), m.shape); boy = 3.2 * math.sqrt(ew[1]) + 60; bel = R.uniform(-1, 1) * min(9, .10 * math.sqrt(al)); o = np.array([ox + k[1].start + s.M0, oz + k[0].start + s.M0], float); L = []
                for yon in (-1, 1):
                    q = []; t = 0.
                    while t < boy:
                        p = o + kis * yon * t + uz * bel * math.cos(t / 26.); a, b = int(round(p[0])) - s.M0 - k[1].start, int(round(p[1])) - s.M0 - k[0].start; q.append(p)
                        if not (0 <= b < m.shape[0] and 0 <= a < m.shape[1]) or not m[b, a]:
                            if t > 3: break
                        t += 2.
                    L.append(q)
                p = np.array(L[0][::-1] + L[1][1:])
                if len(p) < 6: continue
                s.YOL.append([p, hw, tr]); s.ciz(p, hw); kes += 1
            if not kes: break
        s.SOK = s.MES > -.15; s.YASAK = s.DOLU | ~s.ALAN

    def dene(s, nm, x, z, yaw, yasak=True, pay=.05, yaz=True):
        f = s.FP[nm]; q = s.maske(x, z, yaw, f[0], f[1], -f[2], f[3], pay)
        if q is None: return False
        k, m = q
        if (s.OTO[k] & m).any() or (s.SOK[k] & m).any() or (yasak and (s.YASAK[k] & m).any()): return False
        s.OTO[k] |= m
        if yaz: s.YAPI.append([nm, round(x, 2), round(z, 2), round(yaw, 4)])
        return True

    ODA_KENDI = dict(pharmacy=['pharmacy'], weapon_shop=['weapon_shop'], tailor=['tailor'], inn=['inn', 'inn_a'], library=['library'], gamble=['gamble'], home_player=['player_home'],
                     ramen=['eatery', 'food'], teahouse=['food'], contract_hall=['mission_office'], secret_hq=['police'], scrolls=['shop', 'shop_adobe'])

    def oda(s, room, nm, x, z, onu=4.):   # islevli bina: istenen yere en yakin sokak cephesi; koyun kendi o ise ozel modeli varsa o
        for k in s.ODA_KENDI.get(room, ()):
            k = s.ad + '_' + k
            if k in s.KENDI and k not in [o[0] for o in s.ODA.values()] and s._oda(room, k, x, z): return True
        return s._oda(room, nm, x, z)

    def _oda(s, room, nm, x, z):
        ad = []; f = s.FP[nm]
        for p, hw, tr in s.YOL:
            d = np.hypot(p[:, 0] - x, p[:, 1] - z)
            for i in np.nonzero(d[:-1] < 260)[0]: ad.append((d[i], hw, p[i], p[i + 1] - p[i]))
        for d, hw, c, t in sorted(ad, key=lambda q: q[0]):
            t = t / max(np.hypot(*t), 1e-6)
            for yan in (-1, 1):
                n = np.array([-t[1], t[0]]) * yan; yaw = math.atan2(-n[0], -n[1])
                for ek in (.8, 2., 3.5):
                    o = c + n * (hw + f[3] + ek)
                    if s.dene(nm, *o, yaw, pay=.8, yaz=False): s.ODA[room] = [nm, round(float(o[0]), 2), round(float(o[1]), 2), round(yaw, 4)]; return True
        print('YER YOK', room, nm); return False

    def kendi_esya(s, ad, n, yer='yol', pay=2.):   # koyun kendi sokak esyasi / kucuk yapisi: yol kenarina (yuzu yola) ya da meydan kenarina
        nm = s.ad + '_' + ad
        if nm not in s.KENDI: return 0
        f = s.FP[nm]; k = 0
        for _ in range(n * 60):
            if k >= n: break
            if yer == 'meydan' and s.MEY:
                mx, mz, a, b = s.MEY[s.R.choice(list(s.MEY))]; th = s.R.uniform(0, 6.283); c = np.array([mx + (a + f[3] + pay) * math.sin(th), mz + (b + f[3] + pay) * math.cos(th)]); yaw = math.atan2(mx - c[0], mz - c[1])
            else:
                p, hw, t = s.R.choice(s.YOL); i = s.R.randrange(len(p) - 1); t_ = p[i + 1] - p[i]; L = math.hypot(*t_)
                if L < .5: continue
                yan = s.R.choice((-1, 1)); n_ = np.array([-t_[1], t_[0]]) / L * yan; c = p[i] + n_ * (hw + f[3] + pay); yaw = math.atan2(-n_[0], -n_[1])
            if s.dene(nm, float(c[0]), float(c[1]), yaw, pay=.3, yaz=False):
                s.ESY.append([nm, round(float(c[0]), 2), round(float(c[1]), 2), round(yaw, 3)]); k += 1
        return k

    def yuru(s, p, hw, sira=None, mh0=None, yanlar=(1, -1)):
        R = s.R; cum = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; at = lambda u: np.array([np.interp(u, cum, p[:, 0]), np.interp(u, cum, p[:, 1])])
        for yan in yanlar:
            t, say, son = .5, 0, ''
            while t < cum[-1] - 2:
                c = at(t); mh = mh0 or s.mah(*c); a0, a1, kac, gec, geri, bos = s.ARA[mh]; l = s.EV[mh]; ad = [n for n in l if n != son]; R.shuffle(ad); ad = ad[:4] + sorted(set(ad[4:] + l), key=lambda n: s.FP[n][1] - s.FP[n][0])[:2]; oldu = False
                for nm in ad:
                    f = s.FP[nm]; w = f[1] - f[0]
                    if t + w > cum[-1] + 2: continue
                    c = at(t + w / 2); d = at(t + w / 2 + 2) - at(t + w / 2 - 2); d = d / max(np.hypot(*d), 1e-6); n = np.array([-d[1], d[0]]) * yan; yaw = math.atan2(-n[0], -n[1]); ax = np.array([math.cos(yaw), -math.sin(yaw)])
                    for ek in (0, 1.2, 2.6):
                        o = c + n * (hw + f[3] + geri + ek) - ax * ((f[0] + f[1]) / 2)
                        if s.dene(nm, o[0], o[1], yaw): oldu = True; break
                    if oldu: break
                if oldu:
                    say += 1; son = nm; t += w + R.uniform(a0, a1)
                    if say % kac == 0: t += gec
                    if R.random() < bos: t += R.uniform(6, 11)
                else: t += 1.

    def evler(s):
        for p, hw, tr in sorted(s.YOL, key=lambda q: -q[1]): s.yuru(p, hw)

    def arka(s, OR, dene=5000, en=7.5):   # avlu ici ikinci sira
        bos = s.ALAN & ~s.DOLU & ~s.SOK & ~s.OTO; u = nd.distance_transform_edt(bos); n = 0
        for _ in range(dene):
            z, x = divmod(s.R.randrange(s.W * s.W), s.W)
            if u[z, x] < en: continue
            xx, zz = x + s.M0, z + s.M0; mh = s.mah(xx, zz)
            if s.R.random() > OR.get(mh, 0): continue
            nm = s.R.choice(s.EV[mh]); f = s.FP[nm]; g = (s.MES[min(z + 4, s.W - 1), x] - s.MES[z - 4, x], s.MES[z, min(x + 4, s.W - 1)] - s.MES[z, x - 4]); yaw = math.atan2(g[1], g[0]) if abs(g[0]) + abs(g[1]) > .01 else s.R.uniform(0, 6)
            n += s.dene(nm, xx + (f[2] - f[3]) / 2 * math.sin(yaw), zz + (f[2] - f[3]) / 2 * math.cos(yaw), yaw)
        print('arka ev', n)

    def kule(s, ad, nm):   # meydana bakan yuksek yapi
        x, z, a, b = s.MEY[ad]; f = s.FP[nm]
        for d in np.arange(0, 16, .7):
            for k in range(48):
                th = k * pi / 24 + .4; px, pz = x + (a + d + f[3]) * math.sin(th), z + (b + d + f[3]) * math.cos(th)
                if s.dene(nm, px, pz, math.atan2(x - px, z - pz)): return True
        return False

    def koy(s, ad, nm, dx, dz, yaw=0.): x, z = s.MEY[ad][:2] if ad else (0, 0); s.ESY.append([nm, round(x + dx, 2), round(z + dz, 2), round(yaw, 3)])

    def halka(s, ad, nm, r, n, bas=0., ic=False):
        for i in range(n): a = bas + 2 * pi * i / n; s.koy(ad, nm, r * math.sin(a), r * math.cos(a), a + (pi if ic else 0))

    def koru(s, TUR, ara=9.):   # TUR: tur -> [agac adlari]
        for x, z, b, tur in s.KOR:
            kk = []
            if tur not in TUR or tur == 'talim': continue   # talim sahasinin icine agac dikilmez (plan/talim_alani.py)
            for _ in range(900):
                a, d = s.R.uniform(0, 6.283), (b - 4) * math.sqrt(s.R.uniform(.04, 1)); p = (x + d * math.sin(a), z + d * math.cos(a))
                if math.hypot(*p) > s.Rk - 14 or s.mes(*p) > -1.5: continue
                if all(math.hypot(p[0] - q[0], p[1] - q[1]) > ara for q in kk): kk.append(p); s.AGAC.append([s.R.choice(TUR[tur]), round(p[0], 1), round(p[1], 1), round(a, 2), round(s.R.uniform(.9, 1.25), 2)])

    def avlu_agac(s, AT, OR, ust=700, ilk=2.6):
        bos = s.ALAN & ~s.OTO & ~s.SOK & ~s.DOLU; u = nd.distance_transform_edt(bos); say = {}; n = 0
        for i in s.R.sample(range(s.W * s.W), min(300000, s.W * s.W)):
            z, x = divmod(i, s.W)
            if u[z, x] < ilk or n >= ust: continue
            xx, zz = x + s.M0, z + s.M0; mh = s.mah(xx, zz); g = (int(xx // 9), int(zz // 9))
            if mh not in AT or any((g[0] + a, g[1] + b) in say for a in (-1, 0, 1) for b in (-1, 0, 1)) or s.R.random() > OR.get(mh, .5): continue
            say[g] = 1; n += 1; s.AGAC.append([s.R.choice(AT[mh]), xx, zz, round(s.R.uniform(0, 6.28), 2), round(min(1.15, .5 + u[z, x] * .1) * s.R.uniform(.9, 1.1), 2)])

    def avlu_esya(s, ES, OR, ust=600, ilk=2.6):   # avludaki is esyasi: bos kalan topragin anlami olsun
        s.avlu_bak = None; bos = s.ALAN & ~s.OTO & ~s.SOK & ~s.DOLU
        for a in s.AGAC:
            q = s.maske(a[1], a[2], 0, -1.5, 1.5, -1.5, 1.5)
            if q: bos[q[0]] &= ~q[1]
        u = nd.distance_transform_edt(bos); say = {}; n = 0
        for i in s.R.sample(range(s.W * s.W), min(300000, s.W * s.W)):
            z, x = divmod(i, s.W)
            if u[z, x] < ilk or u[z, x] > 9 or n >= ust: continue
            xx, zz = x + s.M0, z + s.M0; mh = s.mah(xx, zz); g = (int(xx // 7), int(zz // 7))
            if mh not in ES or any((g[0] + a, g[1] + b) in say for a in (-1, 0, 1) for b in (-1, 0, 1)) or s.R.random() > OR.get(mh, .5): continue
            say[g] = 1; n += 1; gz = (s.MES[z + 3, x] - s.MES[z - 3, x], s.MES[z, x + 3] - s.MES[z, x - 3]); s.ESY.append([s.R.choice(ES[mh]), xx, zz, round(math.atan2(gz[1], gz[0]) if abs(gz[0]) + abs(gz[1]) > .01 else s.R.uniform(0, 6.28), 2)])

    def meydan_doldur(s):   # ciplak kalan meydan ve durak yerlerine ulkesine uygun esya: kenarda kumeler, ortasi yuruyuse acik
        T = dict(soguk=dict(orta='well_stone', kume=['konoha_life_firewood', 'crates_barrels', 'npc_st_supply_stack', 'konoha_life_crates_sacks'], tek=['konoha_life_notice_board', 'stone_toro', 'bench_red', 'konoha_life_signpost', 'vending_cart']),
                 kiyi=dict(orta='well_stone', kume=['npc_st_fish_table', 'crates_barrels', 'konoha_life_rain_barrel', 'npc_st_supply_stack'], tek=['konoha_life_notice_board', 'bench_red', 'stone_toro', 'konoha_fish_stall', 'vending_cart']),
                 orman=dict(orta='well_stone', kume=['konoha_life_veg_box', 'crates_barrels', 'konoha_life_firewood', 'konoha_life_potted_bamboo'], tek=['bench_red', 'konoha_life_notice_board', 'stone_toro', 'planter_bonsai', 'vending_cart']),
                 kent=dict(orta='well_stone', kume=['konoha_life_rain_barrel', 'crates_barrels', 'konoha_life_crates_sacks', 'konoha_life_potted_bamboo'], tek=['konoha_life_notice_board', 'bench_red', 'planter_bonsai', 'konoha_life_signpost', 'vending_cart']))
        t = T[dict(tetsu='soguk', shimo='soguk', kumo='soguk', iwa='soguk', kiri='kiyi', nami='kiyi', uzushio='kiyi', ame='kent', oto='kent').get(s.ad, 'orman')]; R = random.Random(s.ad + 'meydan')
        for ad, (x, z, a, b) in s.MEY.items():
            ic = [e for e in s.ESY if abs(e[1] - x) < a and abs(e[2] - z) < b]; bos = lambda px, pz, r: all(math.hypot(e[1] - px, e[2] - pz) > r for e in s.ESY)
            if ad != 'ana' and not ic and min(a, b) > 8: s.ESY.append([t['orta'], round(x, 2), round(z, 2), 0.])
            n = int(min(14, 2 * math.pi * math.sqrt(a * b) / 13)) - len(ic) // 2; w = R.random() * 6
            for i in range(max(0, n)):
                q = w + 2 * math.pi * i / max(1, n); px, pz = x + math.sin(q) * a * .8, z + math.cos(q) * b * .8; yaw = math.atan2(x - px, z - pz)
                if any(abs(math.sin((q - round(q / (math.pi / 2)) * (math.pi / 2)))) < .16 for _ in (0,)) or not bos(px, pz, 4.5): continue   # dort yon giris cikisa acik
                if i % 3 == 2:
                    for k in range(R.choice((2, 3))):
                        u = k * 2.3 - 2.3; s.ESY.append([t['kume'][(i + k) % len(t['kume'])], round(px + math.cos(yaw) * u, 2), round(pz - math.sin(yaw) * u, 2), round(yaw + R.uniform(-.3, .3), 3)])
                else: s.ESY.append([t['tek'][i % len(t['tek'])], round(px, 2), round(pz, 2), round(yaw, 3)])

    def yaz(s, **ek):
        from collections import Counter
        s.meydan_doldur()
        d = dict(yapi=s.YAPI, oda=s.ODA, kopru=s.KOP, esya=s.ESY, agac=s.AGAC, yol=[[np.round(p, 1).tolist(), round(hw, 2), t] for p, hw, t in s.YOL], meydan=[[a, *map(float, q)] for a, q in s.MEY.items()], koru=s.KOR); d.update(ek)
        import temizle; s.ad in ('tetsu', 'taki', 'kusa', 'oto', 'yu', 'shimo', 'tani', 'nami') and temizle.sokak(d, s.ad); temizle.temizle(d)
        json.dump(d, open(KOK + f'godot/data/world/sehir/{s.ad}.json', 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False)
        if s.KENDI and not os.path.exists(KOK + f'godot/data/world/sehir/{s.ad}_olcu.json'): print('olcu dosyasi yok, atlandi:', sorted(s.KENDI))   # Suna olculeri s2_olcu.gd'de
        elif s.KENDI:   # oyun yapi / oda olculerini koyun olcu dosyasindan okur: kullanilan kendi modelleri oraya (kit cikti.py olcuyu yeniden yazarsa plan da yeniden kosulur)
            po = KOK + f'godot/data/world/sehir/{s.ad}_olcu.json'; ol = json.load(open(po))
            for n, b in s.KENDI.items(): ol['FP'][n] = b[:4]; ol['YUK'][n] = b[4]
            json.dump(ol, open(po, 'w'))
        print(s.ad, 'sokak', len(s.YOL), 'yapi', len(s.YAPI), 'oda', len(s.ODA), 'esya', len(s.ESY), 'agac', len(s.AGAC), 'adada doluluk %.2f' % ((s.OTO & s.ALAN).sum() / max(1, (s.ALAN & ~s.SOK & ~s.DOLU).sum())), Counter(s.mah(q[1], q[2]) for q in s.YAPI))
        from PIL import Image, ImageDraw
        K = 2 if s.W < 1500 else 1.5; T = lambda a, b: ((a - s.M0) * K, (b - s.M0) * K); zem = s.RK.get('zemin', (214, 178, 120)); im = np.full((s.W, s.W, 3), zem, np.uint8); im[s.MES > 0] = s.RK.get('yol', (176, 132, 82)); im[s.DOLU] = s.RK.get('dolu', (200, 160, 100)); im[~s.ALAN & ~s.DOLU] = s.RK.get('dis', (140, 95, 60))
        if 'su' in s.RK: im[s.RK['su']] = (80, 140, 190)
        im = Image.fromarray(im).resize((int(s.W * K),) * 2, 0); d = ImageDraw.Draw(im)
        for nm, x, z, yaw in [q[:4] for q in s.YAPI] + [q[:4] for q in s.ODA.values()]:
            f = s.FP[nm]; c = s.RK.get(s.mah(x, z), (235, 215, 170)); c = (250, 80, 60) if [nm, x, z, yaw] in list(s.ODA.values()) else c; d.polygon([T(a, b) for a, b in kose(x, z, yaw, f[0], f[1], -f[2], f[3])], fill=c, outline=(60, 45, 30))
        for nm, x, z, yaw, f in s.SAB: d.polygon([T(a, b) for a, b in kose(x, z, yaw, f[0], f[1], -f[2], f[3])], fill=(250, 235, 120), outline=(60, 50, 20))
        for nm, x, z, *_ in s.AGAC: d.ellipse([*T(x - 2.5, z - 2.5), *T(x + 2.5, z + 2.5)], fill=(60, 125, 55))
        for nm, x, z, *_ in s.ESY: d.ellipse([*T(x - 1, z - 1), *T(x + 1, z + 1)], fill=(200, 40, 90))
        for a, b in s.KOP: d.line([T(*a), T(*b)], fill=(120, 60, 30), width=4)
        im.save(KOK + f'_tmp/sehir/{s.ad}.png'); im.resize((1500, 1500)).save(KOK + f'_tmp/sehir/{s.ad}_k.png')
