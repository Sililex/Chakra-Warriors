"""python zaman.py [id...] : her videoda kamera bölümleri + bırakış / olay anları (saniye), önizlemenin kendi olay akışından ölçülür -> _tmp/futon_yeni/zamanlar.json"""
import sys, os, json, glob, importlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from hava import CIK, V3
O = {}
for k in sys.argv[1:] or sorted(os.path.basename(f)[2:-3] for f in glob.glob(os.path.dirname(os.path.abspath(__file__)) + '/j_*.py')):
    M = importlib.import_module('j_' + k); M.el = lambda t, *a, **q: (V3(.3, .5, 1.2), np.eye(3)); T = np.arange(-M.PRE - .1, M.SON if hasattr(M, 'SON') else 1.4, 1 / 30); n = len(T); b0 = M.PRE + .1; ilk = {}; onceki = {}
    for t in np.arange(-M.PRE - .1, T[-1], 1 / 240):
        say = {}
        for e in M.olaylar(float(t), lambda q: V3(0, .5, 1.3)):
            if e[1] >= 0: say[e[0]] = say.get(e[0], 0) + 1
        for a, c in say.items():
            for _ in range(max(0, c - onceki.get(a, 0))): ilk.setdefault(a, []).append(round(float(t), 3))
        onceki = say
    kam = list(getattr(M, 'VIDEO', ('uc', 'yan'))); vur = None
    if hasattr(M, 'kukla'): vur = next((round(float(t), 3) for t in np.arange(0, 1, 1 / 1000) if M.kukla(t)[0]), None)
    O[k] = dict(video='video_%s.mp4' % k, kare=n, bolum_sn=round(n / 30, 3), birakis_bolum_ici=round(b0, 3), kameralar=[dict(ad=c, bas=round(i * n / 30, 3), birakis=round(i * n / 30 + b0, 3)) for i, c in enumerate(kam)], olaylar_birakisa_gore=ilk, hedef_ilk_tepki=vur)
    v = os.path.join(CIK, 'video_%s.mp4' % k); print(k, 'bölüm %.3f' % (n / 30), [(c['ad'], c['bas'], c['birakis']) for c in O[k]['kameralar']], '| hedef', vur, '|', {a: q[:9] for a, q in ilk.items()})
json.dump(O, open(os.path.join(CIK, 'zamanlar.json'), 'w', encoding='utf8'), indent=1, ensure_ascii=False)
