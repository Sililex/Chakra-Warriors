"""Raiton jutsularının listesi -> _tmp/raiton_yeni/LISTE.md (jutsu.json + çizen işlevler okunur, hiçbir şey değiştirilmez)"""
import json, re, glob, os
K = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); G = K + '/godot/'; J = json.load(open(G + 'data/jutsu.json', encoding='utf8')); J = J.get('jutsu', J) if isinstance(J, dict) and 'jutsu' in J else J
S = {os.path.basename(p): open(p, encoding='utf8').read() for p in glob.glob(G + 'scripts/combat/**/*.gd', recursive=True)}; pj = S['path_jutsu.gd']
BITTI = {f[2:-5] for f in os.listdir(K + '/_tmp/raiton_yeni/paket/data/anim/cagiran') if f.startswith('r_') and not f.endswith('_tut.json')} & {f[:-4] for f in os.listdir(K + '/_tmp/raiton_yeni/paket/assets/fx_bl/raiton') if f.endswith('.glb')}
def ciz(i):
    m = re.search(r'^func p_%s\(.*?\n(.*?)(?=^func |^static func |\Z)' % re.escape(i), pj, re.S | re.M); o = []
    if m:
        o.append('path_jutsu.gd:%d p_%s' % (pj[:m.start()].count('\n') + 1, i)); o += ['%s.%s' % x for x in re.findall(r'LazyFx\.g\("(\w+)"\)\.(\w+)', m.group(1))][:3]
    for f, s in S.items():
        for m in re.finditer(r'^(?:static )?func (_?%s)\(' % re.escape(i), s, re.M): o.append('%s:%d' % (f, s[:m.start()].count('\n') + 1))
    if not o:
        for f, s in S.items():
            m = re.search(r'"%s"' % re.escape(i), s)
            if m and f != 'limbs.gd': o.append('%s:%d (ad geçiyor)' % (f, s[:m.start()].count('\n') + 1))
    return ', '.join(dict.fromkeys(o[:4])) or 'bulunamadı (genel biçim çizimi)'
R = []
for i, j in (J.items() if isinstance(J, dict) else ((x['id'], x) for x in J)):
    if not isinstance(j, dict): continue
    e = j.get('elements') or [j.get('element', '')]; e = e if isinstance(e, list) else [e]
    if 'raiton' in e or j.get('element') == 'raiton': R.append((i, j, e))
IL = ['raiton_nagashi', 'raikyu', 'raigeki', 'raiton_ikazuchi_unagi', 'raiton_raiju_tsuiga', 'raisen', 'thunderbolt']; zor = {'mode': .5, 'melee': 0, 'projectile': 0, 'beam': .2, 'bind': .3, 'rush': .1}
yol = lambda j: 0 if str(j.get('learn', '')).split(':')[0] in ('element', 'scroll') else 1 if 'trainer' in str(j.get('learn', '')) else 2
sira = lambda r: (IL.index(r[0]) if r[0] in IL else 99, r[1].get('tier', 9), yol(r[1]), zor.get(r[1].get('shape'), .4), r[0]); SUS = {'susanoo_chidori', 'indora_no_ya'}
tek = sorted([r for r in R if len(r[2]) < 2 and r[0] not in SUS], key=sira); kar = sorted([r for r in R if len(r[2]) > 1], key=sira); sus = [r for r in R if r[0] in SUS]
def tablo(L, n0=1):
    o = ['| Sıra | Jutsu | Kimlik | Biçim | Kademe | Ne yapar | Bugün çizen işlev | Durum |', '|---|---|---|---|---|---|---|---|']
    for n, (i, j, e) in enumerate(L, n0): o.append('| %d | %s | %s | %s | T%s %s | %s | %s | %s |' % (n, j.get('name', ''), i, j.get('shape', ''), j.get('tier', ''), j.get('rank', ''), str(j.get('desc', '')).replace('|', '/'), ciz(i), '2. TUR HAZIR, onay bekliyor (oyunda denenmedi)' if i in ('raigeki', 'raikyu') else '1. tur reddedildi, yeni dille baştan yapılacak' if i in BITTI else 'bekliyor'))
    return '\n'.join(o)
open(K + '/_tmp/raiton_yeni/LISTE.md', 'w', encoding='utf8').write('# Raiton jutsuları (toplam %d)\n\nSıra: önce en çok kullanılan ve temel olanlar, sonra büyükler.\n\n## Yalnız raiton (%d)\n\n%s\n\n## Karışık doğalar, sonraya (%d)\n\n%s\n\n## Dev koruyucu (Susanoo) ile atılanlar: kapsam dışı (%d)\n\n%s\n' % (len(R), len(tek), tablo(tek), len(kar), tablo(kar), len(sus), tablo(sus))); print(len(R), len(tek), len(kar), len(sus), sorted(BITTI))
