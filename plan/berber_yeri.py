"""Her planli koye berber (oda "berber"): terziye en yakin, hicbir isi olmayan ev / kucuk bina berber olur. Bina yerinde kalir,
yalniz 'yapi' listesinden 'oda' listesine gecer (kapisi acilir). Koy plani yeniden uretilince (plan/sehir_*.py) bu betik de kosulur.
Kumo'da binalar kumo_plan.json'dadir: yalniz kapi kaydi yazilir. Konoha'nin berberi oyunda secilir (konoha_bl_link.gd)."""
import json, math
K = 'D:/Naruto 3D Game/godot/data/world/'
for v in 'ame iwa kiri kusa nami oto shimo suna taki tani tetsu uzushio yu kumo'.split():
    p = K + 'sehir/%s.json' % v; d = json.load(open(p, encoding='utf8')); o = d['oda']
    if 'berber' in o:
        print(v, 'var', o['berber']); continue
    t = o['tailor']; uz = lambda x, z: math.hypot(x - t[1], z - t[2])
    if v == 'kumo':
        P = json.load(open(K + 'kumo_plan.json', encoding='utf8'))
        b = min((b for b in P['b'] if b['a'].startswith('kumo_house_') and 'm' in b), key=lambda b: uz(b['x'], b['z'])); o['berber'] = [b['m'], b['x'], b['z'], round(math.radians(b['r'] + 180), 3)]
    else:
        uy = lambda a: ('_ev_' in a or a.endswith('_ev') or 'kucuk' in a or 'kerpic' in a or 'alcak' in a or 'yassi' in a) and '_y1_' not in a and '_y2_' not in a
        e = min((e for e in d['yapi'] if uy(e[0]) and uz(e[1], e[2]) > 6), key=lambda e: uz(e[1], e[2]) * (1. if 'kucuk' in e[0] or '_a' in e[0][-2:] else 1.15)); d['yapi'].remove(e); o['berber'] = e[:4]
    open(p, 'w', encoding='utf8', newline='').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); print(v, 'yeni', o['berber'], 'terziye', round(uz(o['berber'][1], o['berber'][2])), 'm')
