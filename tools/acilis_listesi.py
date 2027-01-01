"""Açılışta yüklenen model / doku listesini çıkarır: godot/data/world/acilis_yukle.json (scripts/core/hizli_tur.gd ilk saniyeden arka
planda ister). kullanım: oyunu --verbose ile menüye kadar koştur, çıktısını ver:  python tools/acilis_listesi.py <çıktı.txt>"""
import json, os, re, sys
KOK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'godot')
gor, s = [], set()
for l in open(sys.argv[1], encoding='utf8', errors='replace'):
    if 'menü hazır' in l:
        break
    m = re.search(r"Loading resource: (res://\S.*?) remapped", l)
    if not m:
        continue
    p = m.group(1)
    if p in s or p.startswith('res://.godot/') or p.rsplit('.', 1)[-1] not in ('glb', 'gltf', 'png', 'jpg', 'res', 'tres'):
        continue
    s.add(p)
    if os.path.exists(os.path.join(KOK, p[6:])):
        gor.append(p)
# modelin içinden kendiliğinden gelen dokular da listede: zararsız (önbellekten döner)
yol = os.path.join(KOK, 'data', 'world', 'acilis_yukle.json')
with open(yol, 'w', encoding='utf8', newline='\n') as f:
    json.dump({'liste': gor}, f, ensure_ascii=False, indent=0)
print(len(gor), 'dosya ->', yol)
