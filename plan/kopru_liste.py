"""Yabandaki yol koprulerinin tabliyesi: godot/data/world/kopru_dunya.json = [[ax, az, bx, bz, yari_en, y0..y8], ...] (dunya, iki uc arasi 9 esit nokta).
Oyun acilista kaydeder (Game.dunya_kopruleri): kisi / araba koprude dere dibine degil tabliyeye konur, eskort kopruyu bulur (2026-12-31).
kopru_uc.py bitince kendisi calisir; kare verisi her degistiginde yeniden kosulmali."""
import json, re, sys, numpy as np, math, collections
sys.stdout.reconfigure(encoding='utf8')
exec(open('D:/Naruto 3D Game/plan/kopru_uc.py', encoding='utf8').read().split('say = collections')[0].split('def model(ad)')[0])
PR = {}


def profil(ad):   # (eksen, lo, hi, yari en, 9 tabliye kotu); kopru_uc.model ile ayni okuma
    if ad in PR: return PR[ad]
    b = open(glob.glob(KOK + 'godot/assets/world_bl/*/%s.glb' % ad)[0], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; T = []
    def oku(i, t, w): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; return np.frombuffer(B, t, a['count'] * w, v.get('byteOffset', 0) + a.get('byteOffset', 0))
    for q in j['nodes']:
        if 'mesh' not in q or 'uzak' in q['name'] or q.get('rotation'): continue
        for x in j['meshes'][q['mesh']]['primitives']: T.append((oku(x['attributes']['POSITION'], '<f4', 3).reshape(-1, 3) + np.array(q.get('translation', [0, 0, 0])))[oku(x['indices'], {5121: 'u1', 5123: '<u2', 5125: '<u4'}[j['accessors'][x['indices']]['componentType']], 1)].reshape(-1, 3, 3))
    T = np.vstack(T); lo, hi = T.min((0, 1)), T.max((0, 1)); ax = 0 if hi[0] - lo[0] > hi[2] - lo[2] else 2; dk = 2 - ax; A, B_, C = T[:, 0][:, [ax, dk]], T[:, 1][:, [ax, dk]], T[:, 2][:, [ax, dk]]; D = (B_[:, 0] - A[:, 0]) * (C[:, 1] - A[:, 1]) - (C[:, 0] - A[:, 0]) * (B_[:, 1] - A[:, 1]); D = np.where(abs(D) < 1e-9, 1e-9, D)
    def ust(u, w): l1 = ((u - A[:, 0]) * (C[:, 1] - A[:, 1]) - (C[:, 0] - A[:, 0]) * (w - A[:, 1])) / D; l2 = ((B_[:, 0] - A[:, 0]) * (w - A[:, 1]) - (u - A[:, 0]) * (B_[:, 1] - A[:, 1])) / D; m = (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1); y = (T[:, 0, 1] + (T[:, 1, 1] - T[:, 0, 1]) * l1 + (T[:, 2, 1] - T[:, 0, 1]) * l2)[m]; return y.max() if len(y) else np.nan
    e = hi[dk] - lo[dk]; mr = (hi[dk] + lo[dk]) / 2; L = hi[ax] - lo[ax]; y = [float(np.nanmedian([ust(lo[ax] + .3 + (L - .6) * i / 8, mr + w * e) for w in (-.13, -.06, .02, .07, .14)])) for i in range(9)]
    PR[ad] = (ax, float(lo[ax]), float(hi[ax]), float(e) / 2, y); print(ad, 'boy %.1f en %.1f' % (L, e), np.round(y, 2)); return PR[ad]


O_ = []; say = collections.Counter()
for k in list(kar):
    j = kar[k]; n = j['buyuk'] + j['kucuk']; q = coz(k) if n else None
    if q is None: continue
    e = q[0][6 * NN:]; c = lambda i: e[2 * i * n:(2 * i + 1) * n].astype(int) | (e[(2 * i + 1) * n:(2 * i + 2) * n].astype(int) << 8); no = c(0); ix = np.flatnonzero(np.isin(no, K))
    if not len(ix): continue
    cx, cz, cy, cw, cs = [c(i) for i in range(1, 6)]
    for i in ix:
        ad = AD[no[i]]; ax, lo, hi, en, pr = profil(ad)
        if ad == 'bridge_root' or not np.isfinite(pr).all(): say[ad + ' olculemedi'] += 1; continue
        x, z, y, yaw, sc = X0 + k[0] * BO - 200 + cx[i] / 43, Z0 + k[1] * BO - 200 + cz[i] / 43, -100 + cy[i] * .02, cw[i] * 1e-4, cs[i] * 5e-4; d = (math.cos(yaw), -math.sin(yaw)) if ax == 0 else (math.sin(yaw), math.cos(yaw))
        O_.append([round(v, 2) for v in (x + d[0] * lo * sc, z + d[1] * lo * sc, x + d[0] * hi * sc, z + d[1] * hi * sc, en * sc, *[y + p * sc for p in pr])]); say[ad] += 1
open(KOK + 'godot/data/world/kopru_dunya.json', 'w').write(json.dumps(O_, separators=(',', ':'))); print('kopru listesi', len(O_), dict(say))
