"""Bütün jutsuların chakra bedeli + hasar dengesi (sayaçsız sistem, 2026-12-22).
Bedel: rütbe hedefi x eski bekleme süresi (uzun bekleyen pahalı olur) x tekniğin kendi karakteri. Hasar: ölçülen hasar -> bedelin hak ettiği hasar.
  python tools/jutsu_denge.py            deneme: yalnız döküm (_tmp/denge_dokum.json)
  python tools/jutsu_denge.py yaz        jutsu.json bedelleri + balance.json çarpanları
Girdi: _tmp/denge_temel.json (ilk koşuda alınan özgün bedeller: tekrar koşunca üst üste binmez), _tmp/jutsu_dmg.json (tests/dbg_jdmg.gd)
"""
import json, os, re, sys, statistics as st, collections as C
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J, B = K + '/godot/data/jutsu.json', K + '/godot/data/balance.json'
TEMEL, OLCUM = K + '/_tmp/denge_temel.json', K + '/_tmp/jutsu_dmg_2026.json'
BEDEL = [4, 8, 14, 24, 42, 72]          # oyunda 2 katı ödenir
HASAR = [12.0, 20.0, 34.0, 54.0, 88.0, 140.0]   # bir atışın toplamı (güç 1)
CD_ORT = [5.5, 5.2, 8.0, 11.5, 16.3, 35.5]
YARDIM = {'transform', 'stealth', 'sensor', 'utility', 'teleport', 'clone', 'counter', 'dash'}   # dövüş içi kısa araç: ucuz kalır
ALAN = {'aoe', 'field', 'wall', 'cone', 'line'}   # çok kişiye değer: kişi başı biraz az vurur
sik = lambda x, a, b: max(a, min(b, x))
raw = open(J, 'rb').read().decode('utf-8')
d = {k: v for k, v in json.loads(raw).items() if isinstance(v, dict) and 'tier' in v}
if not os.path.exists(TEMEL):
    json.dump({'cost': {k: v['cost'] for k, v in d.items()}, 'bal': json.load(open(B, encoding='utf-8'))}, open(TEMEL, 'w', encoding='utf-8'))
temel = json.load(open(TEMEL, encoding='utf-8'))
esk, bal0 = temel['cost'], temel['bal']
olc = json.load(open(OLCUM, encoding='utf-8')) if os.path.exists(OLCUM) else {}
med = {t: st.median([esk.get(k, v['cost']) for k, v in d.items() if v['tier'] == t]) for t in range(6)}
yeni, bal, dok, olmayan = {}, dict(bal0), {}, []
for k, v in d.items():
    t = int(sik(v['tier'], 0, 5)); e = esk.get(k, v['cost'])
    if e <= 0:
        yeni[k] = v['cost']; continue
    kar = sik((e / med[t]) ** 0.4, 0.75, 1.35) * sik((float(v.get('cd', CD_ORT[t])) / CD_ORT[t]) ** 0.3, 0.8, 1.3)
    c = BEDEL[t] * kar * (0.7 if v.get('shape') in YARDIM else 1.0)
    if v.get('category') == 'taijutsu':   # stamina öder (x2.5, depo 100): dev tekniğe de yetmeli
        c = min(c, 24.0)
    c = max(2, int(round(c))); yeni[k] = c
    o = olc.get(k)
    if o and o['dmg'] > 5000:
        pass   # infaz tekniği: hasarla değil şartıyla dengelenir
    elif o and o['dmg'] > HASAR[t] * 0.2:
        h = HASAR[t] * kar ** 0.8 * (0.85 if v.get('shape') in ALAN else 1.0)
        bal[k] = round(sik((h / o['dmg']) ** 0.9, 0.15, 3.0), 3)
        dok[k] = [t, e, c, o['dmg'], round(o['dmg'] * bal0.get(k, 1.0), 1), round(o['dmg'] * bal[k], 1)]
    elif o and o['dmg'] > 0.5:
        olmayan.append(k)
json.dump(dok, open(K + '/_tmp/denge_dokum.json', 'w', encoding='utf-8'), indent=0)
q = lambda x: '%4d kişi  %6.1f / %6.1f / %6.1f' % (len(x), min(x), st.median(x), max(x)) if x else '-'
for t in range(6):
    ks = [k for k in d if d[k]['tier'] == t]
    print('kademe', t, 'bedel eski', q([esk.get(k, 0) for k in ks]), '| yeni', q([yeni[k] for k in ks]))
    r = [x for x in dok.values() if x[0] == t]
    if r: print('          hasar eski', q([x[4] for x in r]), '| yeni', q([x[5] for x in r]))
print('ölçülen', len(olc), 'hasarı ayarlanan', len(dok), 'zayıf ölçüm (dokunulmadı)', len(olmayan))
if 'yaz' in sys.argv:
    s, n = raw, 0
    for k, c in yeni.items():
        i = s.index('"%s"' % k + ':') if '"%s"' % k + ':' in s else -1
        assert i >= 0, k
        m = re.compile(r'"cost"\s*:\s*[-\d.]+').search(s, i)
        s = s[:m.start()] + '"cost": %d' % c + s[m.end():]; n += 1
    chk = json.loads(s); assert all(chk[k]['cost'] == c for k, c in yeni.items()); a = json.loads(raw)
    for k in d: a[k]['cost'] = chk[k]['cost'] = 0
    assert a == chk, 'bedel dışında alan değişti'
    open(J, 'wb').write(s.encode('utf-8'))
    json.dump(bal, open(B, 'w', encoding='utf-8'), indent=0, sort_keys=True)
    print('YAZILDI', n)
